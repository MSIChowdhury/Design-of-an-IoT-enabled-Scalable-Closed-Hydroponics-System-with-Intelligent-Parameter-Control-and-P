"""Check pinned Mycodo queries against an isolated, real InfluxDB 2 fixture."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import csv
from datetime import datetime, timezone
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import time
from types import ModuleType, SimpleNamespace
from unittest.mock import patch
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/third_party/mycodo_v8.20.3/mycodo/utils/influx.py"
SOURCE_HASH = "284c45027306ba006b542ebfa623cfae74db267869e0ab7568bbb1e213ab7970"
IMAGE = "influxdb@sha256:b8d940ca9376f85118260f5b6bd236b8a00b1749c3350c5578d4cde8e27f31f2"
NOW = 1704110400.0  # Fixed fixture clock: 2024-01-01 12:00:00 UTC.
BUCKET = "mycodo_fixture"


def row(age, value=7.0, identity=None, available_delay=0):
    timestamp = NOW - age
    return dict(timestamp=timestamp, available_at=timestamp + available_delay,
                value=value, row_id=identity or f"row_{age}",
                raw_id=identity or f"raw_{age}", raw_time=timestamp)


def fixture_cases():
    cases = [
        ("lower_before", 360, [row(360.000001)]),
        ("lower_exact", 360, [row(360)]),
        ("lower_after", 360, [row(359.999999)]),
        ("stop_before", 360, [row(0.000001)]),
        ("stop_exact", 360, [row(0)]),
        ("stop_future", 360, [row(-0.000001)]),
        ("out_of_order", 360, [row(30, 5), row(10, 7), row(20, 6)]),
        ("expired_and_boundary", 360, [row(400, 5), row(360, 6)]),
        ("new_equal_value", 360, [row(100, 7, "old"), row(1, 7, "new")]),
        ("all_expired", 360, [row(500), row(400)]),
        ("empty", 360, []),
        ("short_lower_exact", 299, [row(299)]),
        ("short_lower_before", 299, [row(299.000001)]),
        ("zero_fallback", 0, [row(720)]),
        ("none_fallback", None, [row(720)]),
        ("integer_duration_cast", 299.9, [row(299.5)]),
        ("duplicate_point_upsert", 360, [row(20, 7, "first_write"), row(20, 8, "last_write")]),
        ("delayed_not_visible", 360, [row(30, available_delay=100)]),
        ("origin_preserved_expired", 360, [row(800)]),
        ("republished_old_origin", 360, [dict(row(30), raw_time=NOW-800, raw_id="old_origin")]),
    ]
    return [dict(case=name, age=age, rows=rows) for name, age, rows in cases]


def visible_points(rows):
    # Influx point identity is series plus timestamp; repeated writes update it.
    points = {}
    for item in rows:
        if item["available_at"] <= NOW:
            points[item["timestamp"]] = item
    return list(points.values())


def parse_flux_csv(body):
    text = "\n".join(line for line in body.splitlines()
                     if line and not line.startswith("#"))
    records = []
    for record in csv.DictReader(io.StringIO(text)):
        if not record.get("_time") or record["_time"] == "_time":
            continue
        records.append(SimpleNamespace(values={
            "_time": datetime.fromisoformat(record["_time"].replace("Z", "+00:00")),
            "_value": float(record["_value"])}))
    return [SimpleNamespace(records=records)] if records else []


@contextmanager
def original_helper(query_callback):
    """Execute the entire untouched helper module; replace only its dependencies."""
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != SOURCE_HASH:
        raise ValueError("Pinned Mycodo helper hash mismatch")
    settings = SimpleNamespace(measurement_db_name="influxdb", measurement_db_version="2",
                               measurement_db_host="127.0.0.1", measurement_db_port=8086,
                               measurement_db_user="fixture", measurement_db_password="unused",
                               measurement_db_dbname=BUCKET)

    class Client:
        def __init__(self, **kwargs):
            pass

        def query_api(self):
            return self

        def query(self, query):
            return query_callback(query)

        def close(self):
            pass

    attributes = {
        "mycodo": {}, "mycodo.databases": {}, "mycodo.utils": {},
        "mycodo.databases.models": {key: type(key, (), {}) for key in
                                     ("Conversion", "DeviceMeasurements", "Misc", "Output")},
        "mycodo.mycodo_client": {"DaemonControl": object},
        "mycodo.utils.database": {"db_retrieve_table_daemon": lambda *a, **k: settings},
        "mycodo.utils.system_pi": {"return_measurement_info": lambda *a: None},
        "influxdb_client": {"InfluxDBClient": Client},
    }
    modules = {}
    for name, contents in attributes.items():
        modules[name] = ModuleType(name)
        modules[name].__dict__.update(contents)
    with patch.dict(sys.modules, modules):
        spec = importlib.util.spec_from_file_location("mycodo_fixture_original_influx", SOURCE)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        yield module


class Database:
    def __init__(self):
        self.token = None
        self.queries = []

    def request(self, method, path, payload=None, content_type="application/json"):
        headers = {"Content-Type": content_type, "Accept": "application/csv"}
        if self.token:
            headers["Authorization"] = f"Token {self.token}"
        if isinstance(payload, dict):
            payload = json.dumps(payload)
        request = Request("http://127.0.0.1:8086" + path,
                          data=payload.encode() if payload is not None else None,
                          headers=headers, method=method)
        try:
            with urlopen(request, timeout=20) as response:
                return response.read().decode()
        except HTTPError as error:
            raise RuntimeError(f"Influx HTTP {error.code}: {error.read().decode()}") from None

    def setup(self):
        deadline = time.monotonic() + 45
        while True:
            try:
                health = json.loads(self.request("GET", "/health"))
                break
            except (URLError, RuntimeError):
                if time.monotonic() >= deadline:
                    raise
                time.sleep(0.2)
        if not json.loads(self.request("GET", "/api/v2/setup"))["allowed"]:
            raise RuntimeError("Refusing to use an already configured database")
        response = json.loads(self.request("POST", "/api/v2/setup", dict(
            username="fixture", password=secrets.token_hex(24), org=BUCKET,
            bucket=BUCKET, token=secrets.token_hex(32), retentionPeriodSeconds=0)))
        self.token = response["auth"]["token"]
        return health

    def write(self, name, rows):
        for item in rows:
            timestamp = round(item["timestamp"] * 1_000_000) * 1000
            point = (f"pH,device_id={name},channel=0,measure=ion_concentration "
                     f"value={float(item['value'])} {timestamp}")
            self.request("POST", "/api/v2/write?" + urlencode(dict(
                org=BUCKET, bucket=BUCKET, precision="ns")), point, "text/plain")

    def query(self, query):
        executed = "option now = () => 2024-01-01T12:00:00Z\n" + query
        self.queries.append(dict(generated=query, executed=executed))
        result = self.request("POST", "/api/v2/query?" + urlencode(dict(org=BUCKET)),
                              dict(query=executed, type="flux", dialect={
                                  "header": True, "annotations": []}))
        return parse_flux_csv(result)


def run(out):
    from aasvr.mycodo_harness import latest_row

    database = Database()
    health = database.setup()
    rows, failures = [], []
    with original_helper(database.query) as helper:
        for case in fixture_cases():
            points = visible_points(case["rows"]) + [
                r for r in case["rows"] if r["available_at"] > NOW]
            # Ordered writes intentionally test the database's overwrite behavior.
            database.write(case["case"], [r for r in case["rows"] if r["available_at"] <= NOW])
            expected = latest_row(points, NOW, case["age"])
            actual = helper.read_influxdb_single(case["case"], "pH", "0",
                measure="ion_concentration", duration_sec=case["age"], value="LAST")
            predicted = [None, None] if expected is None else [expected["timestamp"], expected["value"]]
            passed = actual == predicted
            result = dict(case=case["case"], max_age=case["age"],
                          expected_time=predicted[0], expected_value=predicted[1],
                          actual_time=actual[0], actual_value=actual[1],
                          expected_raw_id=expected["raw_id"] if expected else None,
                          passed=passed)
            rows.append(result)
            if not passed:
                failures.append(result)
    with (out / "boundary_checks.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for name, value in [("fixtures.json", fixture_cases()), ("queries.json", database.queries),
                        ("failures.json", failures), ("database_health.json", health)]:
        (out / name).write_text(json.dumps(value, indent=2) + "\n")
    return dict(cases=len(rows), passed=sum(r["passed"] for r in rows),
                mismatches=len(failures), actual_database=True,
                scope="Pinned query/read helper with real InfluxDB 2; not full Mycodo stack")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "results/mycodo_study/database")
    args = parser.parse_args()
    image_id = os.environ.get("MYCODO_INFLUX_IMAGE_ID")
    if not image_id or not image_id.startswith("sha256:"):
        parser.error("Set MYCODO_INFLUX_IMAGE_ID from docker image inspect")
    args.out.mkdir(parents=True, exist_ok=False)
    paths = [Path(__file__), SOURCE, ROOT / "src/aasvr/mycodo_harness.py",
             ROOT / "docs/theory/MYCODO_DATABASE_METHODS.md"]
    manifest = dict(started_utc=datetime.now(timezone.utc).isoformat(),
                    commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                    image=IMAGE, image_id=image_id,
                    source_sha256={str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                                               for p in paths})
    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    started = time.monotonic()
    try:
        summary = run(args.out)
    except Exception as error:
        (args.out / "failure.json").write_text(json.dumps(dict(error=str(error)), indent=2) + "\n")
        raise
    summary["elapsed_s"] = time.monotonic() - started
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    return int(summary["mismatches"] != 0)


if __name__ == "__main__":
    raise SystemExit(main())
