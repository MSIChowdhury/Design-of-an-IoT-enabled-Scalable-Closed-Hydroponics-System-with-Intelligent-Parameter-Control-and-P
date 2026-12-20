"""Independent controller/MILP demonstrations for R7; numerical outputs only."""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.metadata
import json
import os
import platform
import random
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix

from aasvr.finite_age_windows import schedule_certificate, window_gate

ROOT = Path(__file__).resolve().parents[1]
SEED = 20261221
RAW = ROOT / "data/raw/hydroponic/Hydroponics Data First Trial.csv"


def elapsed_requests(times, accepted, persistence, cooldown, age):
    """Sample-evaluated, empty-state supervisor on declared sustained demand.

    Validity is evaluated after acceptance, once at each observation. There is
    no asynchronous expiry event between observations. This convention is an
    irregular-clock sensitivity model, not an extension of the tick theorem.
    """
    times = np.asarray(times, dtype=float)
    accepted = np.asarray(accepted, dtype=bool)
    if len(times) != len(accepted) or not np.isfinite(times).all():
        raise ValueError("finite times and matching acceptance length required")
    if np.any(np.diff(times) <= 0) or min(persistence, age) < 0 or cooldown <= 0:
        raise ValueError("strictly increasing times and valid timers required")
    source = start = None
    next_allowed = -np.inf
    requests = []
    for k, now in enumerate(times):
        if accepted[k]:
            source = now
        valid = source is not None and now - source <= age
        if not valid:
            start = None
        else:
            if start is None:
                start = now
            if now - start >= persistence and now >= next_allowed:
                requests.append(k)
                next_allowed = now + cooldown
    return requests


def acceptance_mask(intervals, length):
    accepted = np.zeros(length, dtype=bool)
    for first, last in intervals:
        accepted[first:last + 1] = True
    return accepted


def solver_windows(p, q, age, T, windows, permanent=False, limit=60.0):
    """Direct tick-logic MILP, independent of block/realizability inequalities.

    All binary variables are bounded in [0,1]. HiGHS solves a sequence of MILPs
    fixing one target's earliest tick at a time; a time limit is inconclusive.
    """
    if any(not isinstance(v, int) or isinstance(v, bool) for v in (p, q, age, T)):
        raise ValueError("integer parameters required")
    if p < 0 or q < 1 or age < 0 or T < 0 or not isinstance(permanent, bool):
        raise ValueError("invalid parameters")
    windows = [sorted(set(w)) for w in windows]
    if any(not isinstance(t, int) or t < 0 or t > T for w in windows for t in w):
        raise ValueError("window ticks must be integers within horizon")
    started = time.perf_counter()
    H = T + age if permanent else T
    length = H + 1
    A, V, M, R = (np.arange(i * length, (i + 1) * length) for i in range(4))
    z = []
    cursor = 4 * length
    for window in windows:
        z.append(list(range(cursor, cursor + len(window))))
        cursor += len(window)
    lower, upper = np.zeros(cursor), np.ones(cursor)
    upper[A[T + 1:]] = 0
    rows, cols, data, lows, highs = [], [], [], [], []

    def add(terms, low=-np.inf, high=np.inf):
        index = len(lows)
        for column, value in terms:
            rows.append(index)
            cols.append(int(column))
            data.append(value)
        lows.append(low)
        highs.append(high)

    for k in range(length):
        sources = A[max(0, k - age):k + 1]
        for source in sources:
            add([(V[k], 1), (source, -1)], low=0)
        add([(V[k], 1)] + [(x, -1) for x in sources], high=0)
        if k < p:
            upper[M[k]] = 0
        else:
            valid = V[k - p:k + 1]
            for x in valid:
                add([(M[k], 1), (x, -1)], high=0)
            add([(M[k], 1)] + [(x, -1) for x in valid], low=-p)
        previous = R[max(0, k - q + 1):k]
        add([(R[k], 1), (M[k], -1)], high=0)
        for x in previous:
            add([(R[k], 1), (x, 1)], high=1)
        add([(R[k], 1), (M[k], -1)] + [(x, 1) for x in previous], low=0)
    for target in z:
        add([(x, 1) for x in target], low=1, high=1)
    by_tick = [[] for _ in range(length)]
    for window, target in zip(windows, z):
        for tick, variable in zip(window, target):
            by_tick[tick].append(variable)
    for k in range(length):
        add([(R[k], 1)] + [(x, -1) for x in by_tick[k]], low=0, high=0)
    for i in range(len(windows) - 1):
        add([(x, t) for t, x in zip(windows[i + 1], z[i + 1])]
            + [(x, -t) for t, x in zip(windows[i], z[i])], low=1)
    matrix = coo_matrix((data, (rows, cols)), shape=(len(lows), cursor)).tocsc()
    # HiGHS requires 32-bit sparse indices in the installed SciPy version.
    matrix.indices = matrix.indices.astype(np.int32)
    matrix.indptr = matrix.indptr.astype(np.int32)
    stats = dict(variables=cursor, constraints=len(lows), nonzeros=matrix.nnz,
                 matrix_storage_bytes=matrix.data.nbytes + matrix.indices.nbytes
                 + matrix.indptr.nbytes, solves=0,
                 build_s=time.perf_counter() - started)
    constraints = [LinearConstraint(matrix, lows, highs)]
    result = None
    requested = []
    for i in range(max(1, len(windows))):
        objective = np.zeros(cursor)
        if windows:
            objective[z[i]] = windows[i]
        remaining = limit - (time.perf_counter() - started)
        if remaining <= 0:
            return dict(status="limit", requests=None, accepted=None,
                        elapsed_s=time.perf_counter() - started, **stats)
        result = milp(objective, integrality=np.ones(cursor),
                      bounds=Bounds(lower, upper), constraints=constraints,
                      options={"time_limit": remaining, "mip_rel_gap": 0.0})
        stats["solves"] += 1
        if result.status != 0:
            return dict(status="infeasible" if result.status == 2 else "limit_or_error",
                        solver_status=int(result.status), message=result.message,
                        requests=None, accepted=None,
                        elapsed_s=time.perf_counter() - started, **stats)
        if windows:
            chosen = int(round(sum(t * result.x[x] for t, x in zip(windows[i], z[i]))))
            requested.append(chosen)
            row = np.zeros(cursor)
            row[z[i]] = windows[i]
            constraints.append(LinearConstraint(row, chosen, chosen))
    accepted = np.flatnonzero(result.x[A[:T + 1]] > .5).tolist()
    return dict(status="optimal", requests=requested, accepted=accepted,
                elapsed_s=time.perf_counter() - started, **stats)


def fixed_cases():
    return [
        ("empty", 0, 1, 8, 0, []),
        ("empty_window", 2, 1, 0, 4, [set()]),
        ("greedy_trap", 2, 1, 0, 4, [{2, 3}, {4}]),
        ("overlap", 0, 1, 0, 2, [{0, 1}, {0, 1, 2}]),
        ("startup", 2, 4, 0, 8, [{1}]),
        ("cooldown", 2, 4, 0, 8, [{2}, {4}]),
        ("reset_gap", 3, 1, 0, 10, [{3}, {5}]),
        ("age_repair", 2, 4, 4, 20, [{2}, {8}, {12}, {16}]),
        ("age_failure", 2, 4, 6, 20, [{2}, {8}, {12}, {16}]),
        ("age_window", 2, 4, 6, 20, [{2}, {6, 8}, {12}, {16}]),
        ("terminal", 2, 1, 4, 2, [{2}]),
        ("nft_nominal", 2, 38, 4, 45, [{2}, {40}]),
    ]


def benchmark_cases():
    for case in fixed_cases():
        yield "fixed", case
    rng = random.Random(SEED)
    for i in range(120):
        p, q, age, T, N = rng.randrange(5), rng.randrange(1, 6), rng.randrange(10), rng.randrange(3, 20), rng.randrange(5)
        windows = [set(rng.sample(range(T + 1), rng.randrange(min(5, T + 1) + 1))) for _ in range(N)]
        if i % 2 == 0:
            witness = elapsed_requests(np.arange(T + 1), np.ones(T + 1), p, q, age)
            windows = [{tick, *rng.sample(range(T + 1), min(2, T + 1))} for tick in witness]
        yield "seeded", (f"seeded_{i:03d}", p, q, age, T, windows)
    for N in (4, 8, 16, 32):
        for width in (2, 4, 8):
            for family in ("spaced", "overlap"):
                windows = [set(range(2 + i * 6, 2 + i * 6 + width)) for i in range(N)]
                if family == "overlap":
                    windows = [set(range(2, 2 + width)) for _ in range(N)]
                T = 2 + (N - 1) * 6 + width + 4
                yield "scaling", (f"{family}_{N}_{width}", 2, 4, 3, T, windows)


def csv_write(path, rows):
    if not rows:
        return
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def solver_benchmark(out, smoke=False):
    rows, details, failures = [], [], []
    scaling_limits = 0
    cases = list(benchmark_cases())
    if smoke:
        cases = cases[:12]
    for group, (name, p, q, age, T, windows) in cases:
        for permanent in (False, True):
            start = time.perf_counter()
            expected = window_gate(p, q, T, windows, age, permanent=permanent)
            gate_time = time.perf_counter() - start
            if group == "scaling" and scaling_limits >= 3:
                result = dict(status="not_run_resource_cap", requests=None, accepted=None,
                              elapsed_s=0., build_s=0., variables=None, constraints=None,
                              nonzeros=None, matrix_storage_bytes=None, solves=0)
            else:
                result = solver_windows(p, q, age, T, windows, permanent)
                if group == "scaling" and result["status"] not in ("optimal", "infeasible"):
                    scaling_limits += 1
            resolved = result["status"] in ("optimal", "infeasible")
            expected_requests = None if expected is None else expected[0]
            agrees = resolved and result["requests"] == expected_requests
            witness_agrees = None
            if result["status"] == "optimal":
                H = T + age if permanent else T
                accepted = np.zeros(H + 1, dtype=bool)
                accepted[result["accepted"]] = True
                witness_agrees = elapsed_requests(np.arange(H + 1), accepted, p, q, age) == result["requests"]
            row = dict(group=group, case=name, p=p, q=q, age=age, T=T,
                       permanent=permanent, N=len(windows), K=sum(map(len, windows)),
                       feasible=expected is not None, status=result["status"],
                       resolved=resolved, agreement=agrees, witness_agreement=witness_agrees,
                       windowgate_s=gate_time, milp_s=result["elapsed_s"],
                       milp_build_s=result["build_s"],
                       milp_solve_and_lex_fix_s=result["elapsed_s"] - result["build_s"],
                       variables=result["variables"], constraints=result["constraints"],
                       nonzeros=result["nonzeros"], matrix_storage_bytes=result["matrix_storage_bytes"],
                       milp_solves=result["solves"])
            rows.append(row)
            details.append(dict(**row, windows=[sorted(w) for w in windows],
                                windowgate_requests=expected_requests, milp=result))
            if resolved and (not agrees or witness_agrees is False):
                failures.append(details[-1])
            print(f"solver {name} permanent={permanent} {result['status']} agree={agrees}", flush=True)
    csv_write(out / "solver_comparison.csv", rows)
    (out / "solver_cases.json").write_text(json.dumps(details, indent=2) + "\n")
    (out / "solver_failures.json").write_text(json.dumps(failures, indent=2) + "\n")
    return dict(cases=len(rows), resolved=sum(r["resolved"] for r in rows),
                infeasible=sum(r["status"] == "infeasible" for r in rows),
                unresolved=sum(not r["resolved"] for r in rows), mismatches=len(failures))


def design_examples(out):
    rows, traces = [], []
    for name, p, q, age, T, windows in fixed_cases():
        if not windows or any(len(w) != 1 for w in windows):
            continue
        desired = [next(iter(w)) for w in windows]
        for permanent in (False, True):
            cert = schedule_certificate(p, q, T, desired, age, permanent=permanent)
            realized = None
            if cert["feasible"]:
                H = T + age
                mask = acceptance_mask(cert["intervals"], H + 1)
                realized = elapsed_requests(np.arange(H + 1), mask, p, q, age)
                for tick in range(H + 1):
                    traces.append(dict(case=name, permanent=permanent, tick=tick,
                                       requested=tick in realized, accepted=bool(mask[tick]),
                                       within_horizon=tick <= T, desired=tick in desired))
            maximum = cert["max_age"]
            rows.append(dict(case=name, p=p, q=q, age=age, T=T, permanent=permanent,
                             gate_feasible=cert["feasible"], execution_interface="compiled_measurement_gate",
                             max_age="unbounded" if maximum == np.inf else maximum,
                             desired=json.dumps(desired), actual_including_tail=json.dumps(realized),
                             failures=json.dumps(cert["failures"])))
    # Identical requested output subset, with different intervention placements.
    for age in (0, 1, 3):
        p, q, T, desired = 2, 1, 10, [2, 4, 8]
        reference = elapsed_requests(np.arange(T + 1), np.ones(T + 1), p, q, age)
        selected = [t for t in reference if t in desired]
        cert = schedule_certificate(p, q, T, desired, age)
        rows.append(dict(case="placement", p=p, q=q, age=age, T=T, permanent=False,
                         gate_feasible=cert["feasible"], execution_interface="output_selector",
                         max_age=cert["max_age"],
                         desired=json.dumps(desired), actual_including_tail=json.dumps(selected),
                         failures=json.dumps(cert["failures"])))
    csv_write(out / "design_cases.csv", rows)
    csv_write(out / "design_traces.csv", traces)
    return dict(design_rows=len(rows), design_trace_rows=len(traces))


def timestamp_sensitivity(out):
    frame = pd.read_csv(RAW, usecols=["Timestamp"])
    stamps = pd.to_datetime(frame.Timestamp, utc=True, errors="raise")
    actual = (stamps.astype("int64").to_numpy() - stamps.astype("int64").iloc[0]) / 1e9
    if np.any(np.diff(actual) <= 0):
        raise ValueError("raw clock is not strictly increasing; do not silently repair")
    length = len(actual)
    nominal = np.arange(length) * 16.0
    rows, traces = [], []
    # Each period demands two q-spaced requests followed by a declared gap.
    for name, p, q, ages, period in (
        ("nft_nominal_timers", 2, 38, (0, 4, 37, 38, 42), 114),
        ("designed_fast_timers", 2, 4, (0, 2, 3, 4, 6), 12),
    ):
        desired = [tick for base in range(0, length, period)
                   for tick in (base + p, base + p + q) if tick < length]
        for age in ages:
            cert = schedule_certificate(p, q, length - 1, desired, age)
            # Same fixed acceptance decisions in every age/clock arm. This
            # age-zero witness intentionally exposes finite-age consequences.
            baseline = schedule_certificate(p, q, length - 1, desired, 0)
            assert baseline["feasible"]
            accepted = acceptance_mask(baseline["intervals"], length)
            for clock, times in (("nominal_16s", nominal), ("recorded", actual)):
                gate = elapsed_requests(times, accepted, p * 16, q * 16, age * 16)
                reference = elapsed_requests(times, np.ones(length), p * 16, q * 16, age * 16)
                selected = sorted(set(reference).intersection(desired))
                desired_set, gate_set = set(desired), set(gate)
                policies = [("fixed_age_zero_gate", gate), ("output_selector", selected)]
                if cert["feasible"]:
                    compiled = acceptance_mask(cert["intervals"], length)
                    policies.append(("age_specific_compiled_gate", elapsed_requests(
                        times, compiled, p * 16, q * 16, age * 16)))
                for interface, events in policies:
                    if clock == "nominal_16s" and interface != "fixed_age_zero_gate":
                        if events != desired:
                            raise AssertionError(f"nominal construction failed: {name}, {age}, {interface}")
                    event_set = set(events)
                    offsets = [float(times[k] - nominal[k]) for k in events]
                    rows.append(dict(scenario=name, parameter_status="nominal replay/design settings; not installed gate",
                                     clock=clock, interface=interface, p=p, q=q, age=age,
                                     persistence_s=p * 16, cooldown_s=q * 16, max_age_s=age * 16,
                                     period_ticks=period, samples=length, requested_targets=len(desired),
                                     total_requests=len(events), exact_row_matches=len(event_set & desired_set),
                                     missing_targets=len(desired_set - event_set),
                                     extra_requests=len(event_set - desired_set),
                                     universal_boundary=q >= max(p, age) + 1,
                                     specific_nominal_contract_feasible=cert["feasible"],
                                     fixed_gate_is_age_zero_witness=interface == "fixed_age_zero_gate",
                                     elapsed_clock_offset_at_requests_max_s=max(offsets, default=0.0)))
                # First 500 rows are selected a priori for optional future diagrams.
                for k in range(min(length, 500)):
                    traces.append(dict(scenario=name, clock=clock, age=age, sample=k,
                                       elapsed_s=float(times[k]), accepted=bool(accepted[k]),
                                       desired=k in desired_set, gate_request=k in gate_set,
                                       reference_request=k in reference, selected_output=k in selected))
    csv_write(out / "timestamp_sensitivity.csv", rows)
    csv_write(out / "timestamp_trace_first500.csv", traces)
    return dict(timestamp_rows=length, sensitivity_arms=len(rows), trace_rows=len(traces),
                actual_span_s=float(actual[-1]), nominal_span_s=float(nominal[-1]),
                note="Declared sustained demand on recorded clocks, not measured-demand or plant replay.")


def run(out, smoke=False):
    out.mkdir(parents=True, exist_ok=False)
    started = time.perf_counter()
    paths = [Path(__file__), ROOT / "src/aasvr/finite_age_windows.py", RAW,
             ROOT / "src/aasvr/window_gate.py", ROOT / "docs/theory/R7_RUN_PROTOCOL.md",
             ROOT / "docs/theory/R7_CONTROLLER_METHODS.md"]
    manifest = dict(created_utc=datetime.now(timezone.utc).isoformat(), smoke=smoke,
                    seed=SEED, command=sys.argv, status="running",
                    python=platform.python_version(), numpy=np.__version__,
                    scipy=importlib.metadata.version("scipy"), pandas=pd.__version__,
                    platform=platform.platform(), machine=platform.machine(), cpu_count=os.cpu_count(),
                    commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                    inputs=[dict(path=str(p.relative_to(ROOT)), sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in paths])
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    try:
        summary = dict(solver=solver_benchmark(out, smoke), design=design_examples(out),
                       timestamps=timestamp_sensitivity(out))
        manifest["status"] = "completed"
    except Exception as exc:
        manifest["status"] = "failed"
        manifest["error"] = repr(exc)
        raise
    finally:
        manifest["elapsed_s"] = time.perf_counter() - started
        (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2), flush=True)
    return summary["solver"]["mismatches"] == 0 and summary["solver"]["unresolved"] == 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "results/isa_review_r7/controller")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    raise SystemExit(0 if run(args.output, args.smoke) else 1)
