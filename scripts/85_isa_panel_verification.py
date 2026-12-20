"""Reproducible finite-domain checks for the ISA panel revision; no plots.

The oracle enumerates acceptance words and executes a scalar timer recurrence.
It never calls a schedule theorem. Results are software conformance evidence,
not physical validation, a proof for unbounded domains, or a performance study.
"""
from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import importlib.metadata
import itertools
import json
import platform
import random
import subprocess
import sys
import time
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = 20261220


def scalar_requests(p, q, age, T, accepted_word):
    """Execute through T+age, refusing everything after T; return an event mask."""
    last_source = None
    run_start = None
    next_allowed = 0
    requests = 0
    for tick in range(T + age + 1):
        if tick <= T and accepted_word & (1 << tick):
            last_source = tick
        valid = last_source is not None and tick - last_source <= age
        if not valid:
            run_start = None
            continue
        if run_start is None:
            run_start = tick
        if tick - run_start >= p and tick >= next_allowed:
            requests |= 1 << tick
            next_allowed = tick + q
    return requests


@lru_cache(maxsize=4096)
def oracle_schedules(p, q, age, T):
    """All achievable masks, finite horizon and permanent quiescence separately."""
    finite, permanent = set(), set()
    horizon_mask = (1 << (T + 1)) - 1
    for word in range(1 << (T + 1)):
        requests = scalar_requests(p, q, age, T, word)
        finite.add(requests & horizon_mask)
        if requests <= horizon_mask:
            permanent.add(requests)
    return frozenset(finite), frozenset(permanent)


def ticks(word):
    return tuple(i for i in range(word.bit_length()) if word & (1 << i))


def word_from_intervals(intervals, T):
    word = 0
    for first, last in intervals:
        if not (0 <= first <= last <= T):
            raise ValueError("witness interval lies outside the acceptance horizon")
        word |= ((1 << (last - first + 1)) - 1) << first
    return word


def existing_requests(p, q, age, T, word):
    """Independent crosscheck against the already released elapsed-time routines."""
    import numpy as np
    from aasvr.reanalysis import Timing, authorize, hold_estimate

    times = np.arange(T + age + 1, dtype=float)
    accepted = np.array([bool(word & (1 << t)) if t <= T else False
                         for t in range(len(times))])
    estimate, ages = hold_estimate(times, np.zeros(len(times)), accepted, max_gap=np.inf)
    actions = authorize(times, estimate, ages <= age, 1.0, 2.0,
                        Timing(persistence=p, cooldown=q, max_gap=np.inf, max_age=age),
                        allowed_directions=(1,))
    return sum(1 << int(t) for t in np.flatnonzero(actions))


def count_formula(p, q, T, D, B, *, output=False):
    n = 0 if T < p else 1 + (T - p) // q
    d = (D + q - 1) // q
    if B == 0:
        return 0
    if B >= d:
        return n
    rho = max(1, (p + 2 + q - 1) // q - 1)
    period = d if output else max(d, B + rho)
    return B * (n // period) + min(n % period, B)


def exposure(word, T, D):
    """Largest count in a D-tick window after an onset >=0, truncated at T."""
    mask = (1 << D) - 1
    return max(((word >> start) & mask).bit_count() for start in range(1, T + 2))


class Record:
    def __init__(self, failure_path=None):
        self.counts = defaultdict(lambda: {"checks": 0, "mismatches": 0})
        self.failures = []
        self.failure_path = failure_path
        if failure_path is not None:
            failure_path.touch(exist_ok=False)

    def check(self, category, actual, expected, context):
        row = self.counts[category]
        row["checks"] += 1
        if actual != expected:
            row["mismatches"] += 1
            failure = dict(category=category, actual=actual, expected=expected, context=context)
            if self.failure_path is not None:
                with self.failure_path.open("a") as handle:
                    handle.write(json.dumps(failure) + "\n")
            if len(self.failures) < 100:
                self.failures.append(failure)


def write_csv(path, rows):
    if not rows:
        return
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def verify_witness(record, name, p, q, age, T, requests, intervals, permanent):
    context = dict(p=p, q=q, age=age, T=T, requests=requests, permanent=permanent)
    try:
        word = word_from_intervals(intervals, T)
    except (TypeError, ValueError) as exc:
        record.check(name + "_intervals", str(exc), "valid intervals", context)
        return
    actual = scalar_requests(p, q, age, T, word)
    expected = sum(1 << tick for tick in requests)
    tested = actual if permanent else actual & ((1 << (T + 1)) - 1)
    record.check(name + "_witness_scalar", tested, expected, context)
    released = existing_requests(p, q, age, T, word)
    record.check(name + "_witness_existing", released, actual, context)


def schedule_checks(record, out, smoke):
    from aasvr.finite_age_windows import realize_requests, schedule_certificate
    from aasvr.window_gate import realize_requests as legacy_realize

    p_values = range(3 if smoke else 5)
    q_values = range(1, 4 if smoke else 6)
    ages = range(4 if smoke else 8)
    horizons = range(5 if smoke else 12)
    rows = []
    for p, q, age in itertools.product(p_values, q_values, ages):
        for T in horizons:
            finite, permanent_set = oracle_schedules(p, q, age, T)
            row = dict(p=p, q=q, age=age, T=T, acceptance_words=1 << (T + 1),
                       candidate_schedules=1 << (T + 1),
                       realizable_finite=len(finite), realizable_permanent=len(permanent_set))
            before = sum(c["mismatches"] for c in record.counts.values())
            for candidate in range(1 << (T + 1)):
                requests = ticks(candidate)
                context = dict(p=p, q=q, age=age, T=T, requests=requests)
                for terminal, possible in ((False, finite), (True, permanent_set)):
                    name = "new_permanent" if terminal else "new_finite"
                    result = realize_requests(p, q, T, requests, age, permanent=terminal)
                    record.check(name + "_feasibility", result is not None,
                                 candidate in possible, context)
                    certificate = schedule_certificate(p, q, T, requests, age,
                                                       permanent=terminal)
                    max_age = certificate["max_age"]
                    age_prediction = max_age is not None and age <= max_age
                    record.check(name + "_age_certificate", age_prediction,
                                 candidate in possible, context)
                    if result is not None:
                        verify_witness(record, name, p, q, age, T, requests, result, terminal)
                if p >= 1:
                    result = legacy_realize(p, q, T, requests, age)
                    record.check("legacy_finite_feasibility", result is not None,
                                 candidate in finite, context)
                    if result is not None:
                        verify_witness(record, "legacy", p, q, age, T,
                                       requests, result, False)
                if T <= (3 if smoke else 6):
                    record.check("scalar_vs_existing_all_acceptance_words",
                                 existing_requests(p, q, age, T, candidate),
                                 scalar_requests(p, q, age, T, candidate), context)
            row["mismatches"] = sum(c["mismatches"] for c in record.counts.values()) - before
            rows.append(row)
        print(f"schedules p={p} q={q} age={age} complete", flush=True)
    write_csv(out / "schedule_grid.csv", rows)

    boundary = []
    for p, q, age in itertools.product(p_values, q_values, ages):
        unrestricted = q >= max(p, age) + 1
        all_compatible = True
        for T in horizons:
            finite, _ = oracle_schedules(p, q, age, T)
            for candidate in range(1 << (T + 1)):
                request = ticks(candidate)
                compatible = not request or (request[0] >= p and all(
                    y - x >= q for x, y in zip(request, request[1:])))
                if compatible and candidate not in finite:
                    all_compatible = False
                    break
        # Necessity uses the theorem's explicit sufficient counterexample horizon,
        # even if a smoke grid or future reduced grid stops before that horizon.
        T_counter = p + q + 1
        U = (p, T_counter)
        feasible_counter = sum(1 << t for t in U) in oracle_schedules(p, q, age, T_counter)[0]
        record.check("boundary_constructive_counterexample", feasible_counter,
                     unrestricted, dict(p=p, q=q, age=age, T=T_counter))
        if unrestricted:
            record.check("boundary_sufficiency_checked_grid", all_compatible, True,
                         dict(p=p, q=q, age=age))
        elif max(horizons) >= T_counter:
            record.check("boundary_necessity_checked_grid", all_compatible, False,
                         dict(p=p, q=q, age=age))
        boundary.append(dict(p=p, q=q, age=age, unrestricted_formula=unrestricted,
                             all_compatible_on_checked_horizons=all_compatible,
                             counterexample_horizon=T_counter,
                             counterexample_schedule_feasible=feasible_counter))
    write_csv(out / "boundary_grid.csv", boundary)


def window_expected(possible, windows):
    return next((list(u) for u in sorted(ticks(word) for word in possible)
                 if len(u) == len(windows) and all(t in w for t, w in zip(u, windows))), None)


def one_window_check(record, p, q, age, T, windows, family, row):
    from aasvr.finite_age_windows import window_gate
    from aasvr.window_gate import window_gate as legacy_window

    for terminal, possible in zip((False, True), oracle_schedules(p, q, age, T)):
        expected = window_expected(possible, windows)
        result = window_gate(p, q, T, windows, age, permanent=terminal)
        actual = None if result is None else result[0]
        name = family + ("_permanent" if terminal else "_finite")
        context = dict(p=p, q=q, age=age, T=T, windows=windows)
        record.check(name + "_lexicographic_schedule", actual, expected, context)
        row["checks"] += 1
        row["feasible"] += expected is not None
        if result is not None:
            requests, intervals = result
            word = word_from_intervals(intervals, T)
            actual_word = scalar_requests(p, q, age, T, word)
            if not terminal:
                actual_word &= (1 << (T + 1)) - 1
            record.check(name + "_witness", actual_word,
                         sum(1 << t for t in requests), context)
        if not terminal and p > 0 and age == 0:
            old = legacy_window(p, q, T, windows)
            record.check(family + "_legacy_feasibility", old is not None,
                         expected is not None, context)


def window_checks(record, out, smoke):
    rng = random.Random(SEED)
    rows = []
    for p, q, age, T in itertools.product(range(2 if smoke else 3),
                                         range(1, 3 if smoke else 4),
                                         range(2 if smoke else 4),
                                         range(3 if smoke else 4)):
        row = dict(family="exhaustive", p=p, q=q, age=age, T=T, checks=0, feasible=0)
        subsets = [ticks(word) for word in range(1 << (T + 1))]
        for N in range(3 if smoke else 4):
            for windows in itertools.product(subsets, repeat=N):
                one_window_check(record, p, q, age, T, windows, "window_exhaustive", row)
        rows.append(row)
    print("exhaustive windows complete", flush=True)
    row = dict(family="seeded", p="0..4", q="1..5", age="0..7", T="0..11",
               checks=0, feasible=0)
    for i in range(200 if smoke else 20000):
        p, q, age, T = rng.randrange(5), rng.randrange(1, 6), rng.randrange(8), rng.randrange(12)
        possible = oracle_schedules(p, q, age, T)[0]
        if i % 2 == 0:
            candidates = [ticks(w) for w in sorted(possible) if 0 < w.bit_count() <= 5]
            chosen = rng.choice(candidates) if candidates else ()
            windows = [tuple(sorted({t, *rng.sample(range(T + 1), rng.randrange(
                min(4, T + 1) + 1))})) for t in chosen]
        else:
            windows = [tuple(sorted(rng.sample(range(T + 1), rng.randrange(
                min(5, T + 1) + 1)))) for _ in range(rng.randrange(6))]
        one_window_check(record, p, q, age, T, windows, "window_seeded", row)
    rows.append(row)
    write_csv(out / "window_grid.csv", rows)
    print("seeded windows complete", flush=True)


def count_checks(record, out, smoke):
    rows = []
    for p, q, T in itertools.product(range(1, 3 if smoke else 5),
                                     range(1, 3 if smoke else 4),
                                     range(7 if smoke else 13)):
        reference = tuple(range(p, T + 1, q))
        reference_mask = sum(1 << t for t in reference)
        possible = [w for w in oracle_schedules(p, q, 0, T)[0] if not w & ~reference_mask]
        selections = [sum(1 << reference[i] for i in range(len(reference)) if word & (1 << i))
                      for word in range(1 << len(reference))]
        for D in range(1, 5 if smoke else 9):
            exposure_gated = [(w.bit_count(), exposure(w, T, D)) for w in possible]
            exposure_selected = [(w.bit_count(), exposure(w, T, D)) for w in selections]
            for B in range(4 if smoke else 6):
                gated = max(n for n, e in exposure_gated if e <= B)
                selected = max(n for n, e in exposure_selected if e <= B)
                formula_gate = count_formula(p, q, T, D, B)
                formula_select = count_formula(p, q, T, D, B, output=True)
                context = dict(p=p, q=q, T=T, D=D, B=B)
                record.check("capacity_acceptance_gate", formula_gate, gated, context)
                record.check("capacity_output_selector", formula_select, selected, context)
                rows.append(dict(**context, enumerated_gate=gated, formula_gate=formula_gate,
                                 enumerated_output=selected, formula_output=formula_select))
    write_csv(out / "count_grid.csv", rows)
    print("exact count checks complete", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "results/isa_panel_r6/verification")
    parser.add_argument("--smoke", action="store_true", help="Reduced development grid, not full results")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    paths = [Path(__file__).resolve(), ROOT / "src/aasvr/finite_age_windows.py",
             ROOT / "src/aasvr/window_gate.py", ROOT / "src/aasvr/reanalysis.py"]
    metadata = dict(seed=SEED, profile="smoke" if args.smoke else "full",
                    started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                    command=[sys.executable, *sys.argv],
                    python=platform.python_version(), platform=platform.platform(),
                    package_versions={name: importlib.metadata.version(name)
                                      for name in ("numpy", "aasvr-hydroponics")},
                    full_domains=dict(schedules="p=0..4,q=1..5,a=0..7,T=0..11",
                                      windows="p=0..2,q=1..3,a=0..3,T=0..3,N=0..3",
                                      seeded_windows="20000 cases;p=0..4,q=1..5,a=0..7,T=0..11,N<=5",
                                      counts="p=1..4,q=1..3,T=0..12,D=1..8,B=0..5"),
                    git_commit=subprocess.check_output(["git", "rev-parse", "HEAD"],
                                                       cwd=ROOT, text=True).strip(),
                    source_sha256={str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                                   for p in paths},
                    evidence="finite-domain deterministic software conformance; no plant validation")
    (args.out / "run_metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")
    started = time.monotonic()
    record = Record(args.out / "mismatches.jsonl")
    for stage in (schedule_checks, window_checks, count_checks):
        stage(record, args.out, args.smoke)
        summary = dict(categories=dict(record.counts),
                       mismatches=sum(r["mismatches"] for r in record.counts.values()),
                       elapsed_seconds=time.monotonic() - started,
                       completed_stage=stage.__name__)
        (args.out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
        (args.out / "mismatches.json").write_text(json.dumps(record.failures, indent=2) + "\n")
    write_csv(args.out / "verification_summary.csv",
              [dict(category=name, **counts) for name, counts in sorted(record.counts.items())])
    print(json.dumps(summary, indent=2), flush=True)
    raise SystemExit(1 if summary["mismatches"] else 0)


if __name__ == "__main__":
    main()
