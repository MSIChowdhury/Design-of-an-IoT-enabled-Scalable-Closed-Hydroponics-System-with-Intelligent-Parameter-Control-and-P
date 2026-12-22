"""Execute pinned Mycodo function modules with simulated I/O, never hardware."""
from __future__ import annotations

import bisect
import hashlib
import importlib.util
import logging
import math
import sys
from contextlib import contextmanager
from pathlib import Path
from types import ModuleType, SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "data/third_party/mycodo_v8.20.3"
HASHES = {
    "regulate_ph_ec": "e639456aa6a94f990ca997dce7872d27d227ef73e65a7e869deab2b2e69edc19",
    "verification": "d0334fc47d53da7e1d634681d3991aa962def52143daa7433d5e812537fe541c",
}
ARMS = ("direct", "withhold", "verification", "verification_short",
        "origin", "origin_short", "once_per_raw")


def latest_row(rows, query_time, max_age):
    """Flux lower-inclusive/upper-exclusive latest point, including A=0 fallback."""
    if (max_age is not None and (not math.isfinite(max_age) or max_age < 0)) or not math.isfinite(query_time):
        raise ValueError("finite query time and nonnegative age required")
    lower = query_time - (int(max_age) if max_age else 99999 * 86400)
    eligible = [r for r in rows if lower <= r["timestamp"] < query_time
                and r["available_at"] <= query_time]
    return max(eligible, key=lambda r: (r["timestamp"], r["available_at"]), default=None)


class _Thread:
    def __init__(self, target, args=(), kwargs=None):
        self.target, self.args, self.kwargs = target, args, kwargs or {}

    def start(self):
        self.target(*self.args, **self.kwargs)


class _Base:
    def __init__(self, function, **kwargs):
        self.unique_id = function["id"]
        self.harness = function["harness"]
        self.overrides = function["options"]
        self.options = {}
        self.logger = logging.getLogger("mycodo_study_null")
        self.logger.handlers = [logging.NullHandler()]
        self.logger.propagate = False
        self.channels_measurement = {0: SimpleNamespace(measurement="ph", unit="pH")}

    def setup_custom_options(self, options, unused):
        for option in options:
            if "id" in option:
                setattr(self, option["id"], option.get("default_value"))
        for key, value in self.overrides.items():
            setattr(self, key, value)

    def get_custom_option(self, key):
        return self.options.get(key, 0)

    def set_custom_option(self, key, value):
        self.options[key] = value
        return value

    def get_output_channel_from_channel_id(self, channel):
        return channel

    def get_last_measurement(self, device, measurement, max_age):
        return self.harness.query(device, max_age, self.unique_id)


@contextmanager
def _imports():
    values = {
        "flask_babel": dict(lazy_gettext=lambda value: value),
        "mycodo.databases.models": dict(CustomController=object, SMTP=object),
        "mycodo.functions.base_function": dict(AbstractFunction=_Base),
        "mycodo.mycodo_client": dict(DaemonControl=SimpleNamespace),
        "mycodo.utils.constraints_pass": dict(constraints_pass_positive_value=lambda *a: True),
        "mycodo.utils.database": dict(db_retrieve_table_daemon=lambda *a, **kw: None),
        "mycodo.utils.send_data": dict(send_email=lambda *a, **kw: None),
        "mycodo.utils.influx": dict(add_measurements_influxdb=lambda *a, **kw: None),
    }
    missing = object()
    previous = {name: sys.modules.get(name, missing) for name in values}
    try:
        for name, attrs in values.items():
            module = ModuleType(name)
            module.__dict__.update(attrs)
            sys.modules[name] = module
        yield
    finally:
        for name, module in previous.items():
            if module is missing:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = module


def load_modules(cache=CACHE):
    modules = {}
    with _imports():
        for name, expected in HASHES.items():
            path = cache / "mycodo/functions" / f"{name}.py"
            if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
                raise ValueError(f"unrecognized source: {path}")
            spec = importlib.util.spec_from_file_location(f"study_{name}", path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            modules[name] = module
    return modules


class MycodoHarness:
    """One pH channel; actual constructors/initialize/loops, mocked framework I/O."""
    def __init__(self, arm="direct", phase=10, verification_phase=0, age=None, cache=CACHE):
        if arm not in ARMS or phase < 0 or verification_phase < 0:
            raise ValueError("unknown arm or negative phase")
        self.arm, self.now = arm, 0.0
        self.rows = {key: [] for key in ("A", "B", "V")}
        self.times = {key: [] for key in self.rows}
        self.publications, self.requests, self.queries, self.decisions, self.errors = [], [], [], [], []
        self.last = {}
        self.used = set()
        modules = load_modules(cache)
        for module in modules.values():
            module.time = SimpleNamespace(time=lambda: self.now)
        modules["regulate_ph_ec"].threading = SimpleNamespace(Thread=_Thread)
        modules["verification"].add_measurements_influxdb = self.store_verified
        source = "A" if arm in ("direct", "withhold") else "V"
        settings = dict(start_offset=phase,
                        select_measurement_ph_device_id=source,
                        select_measurement_ph_measurement_id="ph",
                        output_ph_raise_device_id="mock_base",
                        output_ph_lower_device_id="mock_acid",
                        output_ph_raise_channel_id=0, output_ph_lower_channel_id=0,
                        email_notification="")
        if age is not None or arm in ("verification_short", "origin_short"):
            settings["measurement_max_age_ph"] = age if age is not None else 299
        self.dosing = modules["regulate_ph_ec"].CustomModule(
            dict(id="dose", harness=self, options=settings), testing=True)
        self.dosing.control = SimpleNamespace(output_on_off=self.output)
        self.dosing.initialize()
        self.verifier = modules["verification"].CustomModule(
            dict(id="V", harness=self, options=dict(
                select_measurement_a_device_id="A", select_measurement_a_measurement_id="ph",
                select_measurement_b_device_id="B", select_measurement_b_measurement_id="ph")),
            testing=True)
        self.verifier.initialize()
        self.verifier.timer_loop = verification_phase

    def insert(self, stream, row):
        """Influx point identity is stream+timestamp, so repeated writes upsert."""
        timestamp = row["timestamp"]
        if not math.isfinite(timestamp) or row["available_at"] < timestamp:
            raise ValueError("invalid timestamp or visibility before timestamp")
        index = bisect.bisect_left(self.times[stream], timestamp)
        if index < len(self.times[stream]) and self.times[stream][index] == timestamp:
            self.rows[stream][index] = row
        else:
            self.times[stream].insert(index, timestamp)
            self.rows[stream].insert(index, row)

    def add_raw(self, timestamp, raw_id, value=5.0, other_value=5.0):
        for stream, reading in (("A", value), ("B", other_value)):
            if self.arm == "withhold" and self.rows[stream]:
                continue
            self.insert(stream, dict(timestamp=float(timestamp), available_at=float(timestamp),
                                     raw_time=float(timestamp), raw_id=f"{stream}:{raw_id}",
                                     row_id=f"{stream}:{float(timestamp)}", value=reading,
                                     validation_raw_id=f"{stream}:{raw_id}", validation_raw_time=float(timestamp)))

    def query(self, stream, max_age, caller):
        index = bisect.bisect_left(self.times[stream], self.now) - 1
        row = None
        while index >= 0:
            candidate = self.rows[stream][index]
            if candidate["available_at"] <= self.now:
                row = latest_row([candidate], self.now, max_age)
                break
            index -= 1
        self.last[stream] = row
        self.queries.append(dict(time=self.now, caller=caller, stream=stream, max_age=max_age,
                                 row_id=row["row_id"] if row else ""))
        return [row["timestamp"], row["value"]] if row is not None else [None, None]

    def store_verified(self, unique_id, measurements):
        a, b = self.last["A"], self.last["B"]
        timestamp = a["raw_time"] if self.arm in ("origin", "origin_short") else self.now
        row = dict(timestamp=timestamp, available_at=self.now, value=measurements[0]["value"],
                   raw_time=a["raw_time"], raw_id=a["raw_id"], row_id=f"V:{timestamp}",
                   validation_raw_id=b["raw_id"], validation_raw_time=b["raw_time"])
        self.insert("V", row)
        self.publications.append(dict(row, publication_time=self.now,
                                      validation_raw_time=b["raw_time"]))

    def output(self, device, state, **kwargs):
        stream = "A" if self.arm in ("direct", "withhold") else "V"
        row = self.last[stream]
        allowed = self.arm != "once_per_raw" or row["raw_id"] not in self.used
        self.used.add(row["raw_id"])
        self.requests.append(dict(time=self.now, device=device, state=state, allowed=allowed,
                                  source_age=self.now-row["raw_time"],
                                  max_input_age=self.now-min(row["raw_time"], row["validation_raw_time"]),
                                  stored_age=self.now-row["timestamp"],
                                  **kwargs, **row))

    def run(self, decision_calls, verification_calls=()):
        events = [(float(t), 1) for t in decision_calls]
        if self.arm not in ("direct", "withhold"):
            events += [(float(t), 0) for t in verification_calls]
        if any(not math.isfinite(t) or t < 0 for t, _ in events):
            raise ValueError("calls require finite nonnegative times")
        for timestamp, event in sorted(events):
            self.now = timestamp
            before = len(self.queries)
            try:
                (self.verifier if event == 0 else self.dosing).loop()
            except Exception as error:
                # The pinned controller wrapper logs loop exceptions and continues.
                stream = "A" if self.arm in ("direct", "withhold") else "V"
                row = self.last.get(stream)
                expected = event == 1 and isinstance(error, TypeError) and (row is None or row["value"] is None)
                self.errors.append(dict(time=timestamp, component="verification" if event == 0 else "dosing",
                                        type=type(error).__name__, message=str(error), expected=expected,
                                        row_id=row["row_id"] if row else ""))
                if not expected:
                    raise
            if event == 1 and len(self.queries) != before:
                self.decisions.append(timestamp)
        return self
