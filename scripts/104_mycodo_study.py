"""Pinned Mycodo function study; numerical records only, no physical execution."""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import itertools
import json
import platform
import subprocess
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from aasvr.fixed_opportunity import realize_fixed_requests
from aasvr.mycodo_harness import ARMS, CACHE, HASHES, MycodoHarness

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/hydroponic/Hydroponics Data First Trial.csv"


def calls(phase, period, end):
    return [float(t)+.001 for t in np.arange(phase, end, period) if t+.001 <= end]


def summarize(h, horizon):
    issued = [r for r in h.requests if r["allowed"]]
    in_horizon = [r for r in issued if r["time"] <= horizon]
    raw = Counter(r["raw_id"] for r in in_horizon)
    stored = Counter(r["row_id"] for r in in_horizon)
    return dict(attempts=len(h.requests), allowed=len(issued), requests_in_horizon=len(in_horizon),
                controller_exceptions=len(h.errors),
                pending_after_horizon=len(issued)-len(in_horizon),
                blocked=len(h.requests)-len(issued), publications=len(h.publications),
                stored_derived_rows=len(h.rows["V"]), max_requests_per_raw=max(raw.values(), default=0),
                max_requests_per_stored_row=max(stored.values(), default=0),
                repeated_raw_requests=sum(n-1 for n in raw.values()),
                repeated_stored_requests=sum(n-1 for n in stored.values()),
                source_age_over_360=sum(r["source_age"] > 360 for r in in_horizon),
                max_source_age=max((r["source_age"] for r in in_horizon), default=0),
                last_request=max((r["time"] for r in issued), default=None))


def csv_write(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


class TraceWriter:
    def __init__(self, out):
        self.streams = [gzip.open(out/f"{kind}.csv.gz", "wt", newline="")
                        for kind in ("requests", "publications", "queries", "controller_errors")]
        self.writers = [None]*4

    def save(self, case, h):
        for index, rows in enumerate((h.requests, h.publications, h.queries, h.errors)):
            for source in rows:
                row = dict(case_id=case, **source)
                if self.writers[index] is None:
                    self.writers[index] = csv.DictWriter(self.streams[index], fieldnames=list(row))
                    self.writers[index].writeheader()
                self.writers[index].writerow(row)

    def close(self):
        for stream in self.streams:
            stream.close()


def grid(out, traces, smoke=False):
    rows = []
    scenarios = ("healthy15", "sparse300", "sparse600", "stopped", "disagreement")
    settings = itertools.product(scenarios, (0, 10, 60, 75, 299), (0, 15, 59),
                                 ("nominal", "first_late"), ARMS)
    if smoke:
        settings = [("stopped", 10, 0, "nominal", arm) for arm in ARMS]
    for number, (scenario, phase, vphase, pattern, arm) in enumerate(settings):
        h = MycodoHarness(arm, phase, vphase)
        period = 300 if scenario == "sparse300" else 600 if scenario == "sparse600" else 15
        times = [0] if scenario == "stopped" else range(0, 1801, period)
        for index, timestamp in enumerate(times):
            h.add_raw(timestamp, index, other_value=20 if scenario == "disagreement" and index else 5)
        decisions = calls(phase, 300, 3000)
        if pattern == "first_late":
            decisions[0] += 299
        h.run(decisions, calls(vphase, 60, 3000))
        case = f"grid_{number:04d}"
        rows.append(dict(case_id=case, scenario=scenario, arm=arm, phase=phase,
                         verification_phase=vphase, invocation_pattern=pattern, horizon=1800,
                         raw_samples=len(times), **summarize(h, 1800)))
        traces.save(case, h)
    csv_write(out/"cases.csv", rows)
    return dict(cases=len(rows))


def recorded(out, traces):
    stamps = pd.to_datetime(pd.read_csv(RAW, usecols=["Timestamp"]).Timestamp, utc=True, errors="raise")
    times = (stamps.astype("int64").to_numpy()-stamps.astype("int64").iloc[0])/1e9
    if np.any(np.diff(times) <= 0):
        raise ValueError("recorded clock not strictly increasing")
    horizon = float(times[-1])
    rows = []
    for arm in ARMS:
        h = MycodoHarness(arm)
        for index, timestamp in enumerate(times):
            h.add_raw(timestamp, index)
        h.run(calls(10, 300, horizon+1200), calls(0, 60, horizon+1200))
        case = f"recorded_{arm}"
        rows.append(dict(case_id=case, arm=arm, raw_samples=len(times), horizon=horizon,
                         **summarize(h, horizon)))
        traces.save(case, h)
    csv_write(out/"recorded_clock.csv", rows)
    return dict(arms=len(rows), samples=len(times), horizon=horizon)


def schedule_checks(out, traces):
    rows, failures = [], []
    settings = itertools.product((15, 300, 600), (0, 10, 75), (299, 300, 360, 361),
                                 ("110", "isolated"), ("compiler", "fixed_latest"))
    for number, (period, phase, age, pattern, policy) in enumerate(settings):
        times = list(range(0, 1801, period))
        decisions = calls(phase, 300, 3000)
        desired = tuple(i for i, t in enumerate(decisions) if t <= 1800
                        and (i % 3 < 2 if pattern == "110" else i % 2 == 0))
        witness = realize_fixed_requests(times, decisions, desired, age)
        accepted = witness
        if policy == "fixed_latest":
            accepted = tuple(sorted({max((i for i, s in enumerate(times) if s < decisions[j]),
                                        default=-1) for j in desired}-{ -1 }))
        h = MycodoHarness("direct", phase=phase, age=age)
        if accepted is not None:
            for index in accepted:
                h.add_raw(times[index], index)
            h.run(decisions)
        actual = tuple(decisions.index(r["time"]) for r in h.requests)
        if policy == "compiler" and accepted is not None and actual != desired:
            failures.append(dict(case=number, expected=desired, actual=actual))
        case = f"schedule_{number:03d}"
        rows.append(dict(case_id=case, period=period, phase=phase, age=age, pattern=pattern,
                         policy=policy, feasible=witness is not None, executed=accepted is not None,
                         targets=json.dumps(desired), requests=json.dumps(actual),
                         accepted=json.dumps(accepted), served=len(set(desired)&set(actual)),
                         missed=len(set(desired)-set(actual)), extras=len(set(actual)-set(desired)),
                         pending_after_horizon=sum(decisions[i] > 1800 for i in actual)))
        traces.save(case, h)
    csv_write(out/"schedule_cases.csv", rows)
    (out/"schedule_failures.json").write_text(json.dumps(failures, indent=2)+"\n")
    return dict(cases=len(rows), compiler_feasible=sum(r["feasible"] for r in rows if r["policy"] == "compiler"),
                mismatches=len(failures))


def precision(out, traces):
    rows = []
    scenarios = [("age359999", [0], [359.999], 360, 0),
                 ("age360", [0], [360], 360, 0),
                 ("age360001", [0], [360.001], 360, 0),
                 ("same_timestamp", [300], [300], 360, 300),
                 ("zero_age_fallback", [0], [10000], 0, 0),
                 ("timer_equality", [299], [300, 300.001], 360, 300),
                 ("late_short_spacing", [598], [599, 600], 299, 300)]
    for name, sources, calls_one, age, phase in scenarios:
        h = MycodoHarness("direct", phase=phase, age=age)
        for index, s in enumerate(sources):
            h.add_raw(s, index)
        h.run(calls_one)
        rows.append(dict(case_id=name, age=age, phase=phase, sources=sources,
                         calls=calls_one, requests=[r["time"] for r in h.requests],
                         next_timer=h.dosing.timer_loop))
        traces.save(name, h)
    (out/"precision.json").write_text(json.dumps(rows, indent=2)+"\n")
    return dict(cases=len(rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT/"results/mycodo_study/controller")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    paths = [Path(__file__).resolve(), ROOT/"src/aasvr/mycodo_harness.py",
             ROOT/"src/aasvr/fixed_opportunity.py", ROOT/"docs/theory/MYCODO_STUDY_METHODS.md", RAW,
             *[CACHE/"mycodo/functions"/f"{name}.py" for name in HASHES],
             CACHE/"mycodo/utils/influx.py", CACHE/"mycodo/functions/base_function.py",
             CACHE/"mycodo/abstract_base_controller.py", CACHE/"mycodo/controllers/controller_function.py"]
    manifest = dict(started_utc=datetime.now(timezone.utc).isoformat(),
                    commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                    python=platform.python_version(), packages=dict(numpy=np.__version__, pandas=pd.__version__),
                    smoke=args.smoke, source_sha256={str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    (args.out/"manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    traces = TraceWriter(args.out)
    try:
        result = dict(grid=grid(args.out, traces, args.smoke), precision=precision(args.out, traces))
        if not args.smoke:
            result.update(recorded=recorded(args.out, traces), schedule=schedule_checks(args.out, traces))
        result["elapsed_s"] = time.monotonic()-started
        (args.out/"summary.json").write_text(json.dumps(result, indent=2)+"\n")
        print(json.dumps(result, indent=2))
        return 1 if result.get("schedule", {}).get("mismatches") else 0
    except Exception as error:
        (args.out/"failure.json").write_text(json.dumps(
            dict(type=type(error).__name__, message=str(error), elapsed_s=time.monotonic()-started),
            indent=2)+"\n")
        raise
    finally:
        traces.close()


if __name__ == "__main__":
    raise SystemExit(main())
