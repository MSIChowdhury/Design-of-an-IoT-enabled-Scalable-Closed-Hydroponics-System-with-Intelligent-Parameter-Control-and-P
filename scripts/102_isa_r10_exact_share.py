"""Exact probabilities for the R9 synthetic window model; numerical outputs only."""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib
import itertools
import json
import platform
import subprocess
import sys
import time
from collections import defaultdict
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MISSING = -1


def next_states(state, gap, p, q, age):
    """Keep the least forced-validity remainder for each next-window offset."""
    result = [MISSING] * len(state)
    fresh = max(0, age - p)
    for last, remainder in enumerate(state):
        if remainder == MISSING:
            continue
        for tick in range(len(state)):
            separation = gap + tick - last
            if separation == q:
                new = max(0, remainder - q)
            elif separation > q and remainder < q and separation >= remainder + p + 2:
                new = fresh
            else:
                continue
            if result[tick] == MISSING or new < result[tick]:
                result[tick] = new
    return tuple(result)


def schedule_possible(p, q, age, width, gaps):
    state = (max(0, age - p),) * width
    for gap in gaps:
        state = next_states(state, gap, p, q, age)
    return any(0 <= value < q for value in state)


def exact_probability(p, q, age, width, N, G, *, seconds=120., state_limit=200000):
    """Count all (G+1)**(N-1) gap sequences by an exact finite-state quotient."""
    if any(isinstance(v, bool) or not isinstance(v, int) for v in (p, q, age, width, N, G)):
        raise ValueError("integer model parameters required")
    if min(p, age, G) < 0 or min(q, width, N) < 1 or seconds <= 0 or state_limit < 1:
        raise ValueError("invalid model parameters or resource bounds")
    start = time.perf_counter()
    counts = {(max(0, age - p),) * width: 1}
    layers = [dict(targets=1, grouped_states=1, represented_prefixes=1)]
    transitions = {}
    for depth in range(1, N):
        following = defaultdict(int)
        for state, weight in counts.items():
            for gap in range(q, q + G + 1):
                key = state, gap
                if key not in transitions:
                    transitions[key] = next_states(state, gap, p, q, age)
                following[transitions[key]] += weight
            if len(following) > state_limit or time.perf_counter() - start > seconds:
                return dict(status="unresolved_resource_limit", numerator=None,
                            denominator=(G + 1) ** (N - 1), probability=None,
                            percent=None, exact_fraction=None, layers=layers,
                            cached_transitions=len(transitions), elapsed_s=time.perf_counter() - start)
        counts = following
        assert sum(counts.values()) == (G + 1) ** depth
        layers.append(dict(targets=depth + 1, grouped_states=len(counts),
                           represented_prefixes=sum(counts.values())))
    numerator = sum(weight for state, weight in counts.items()
                    if any(0 <= value < q for value in state))
    denominator = (G + 1) ** (N - 1)
    fraction = Fraction(numerator, denominator)
    return dict(status="exact", numerator=numerator, denominator=denominator,
                probability=float(fraction), percent=100 * float(fraction),
                exact_fraction=str(fraction), layers=layers, cached_transitions=len(transitions),
                elapsed_s=time.perf_counter() - start)


def validation_checks():
    """Bounded independent acceptance enumeration, then a separate compiler check."""
    oracle = importlib.import_module("scripts.85_isa_panel_verification")
    from aasvr.finite_age_windows import window_gate

    failures, scalar_cases, compiler_cases = [], 0, 0
    for p, q, age, width, gap, offset in itertools.product(
            range(3), range(1, 4), range(5), range(1, 4), range(3), range(3)):
        starts = [p + offset, p + offset + q + gap]
        windows = [range(t, t + width) for t in starts]
        T = windows[-1][-1]
        attainable = oracle.oracle_schedules(p, q, age, T)[1]
        exists = any((1 << first) | (1 << second) in attainable
                     for first in windows[0] for second in windows[1] if first < second)
        actual = schedule_possible(p, q, age, width, [q + gap])
        scalar_cases += 1
        if actual != exists:
            failures.append(dict(kind="scalar", p=p, q=q, age=age, width=width,
                                 gap=q + gap, offset=offset, actual=actual, expected=exists))
    oracle.oracle_schedules.cache_clear()
    for p, q, age, width in itertools.product(range(3), range(1, 4), range(7), range(1, 4)):
        for gaps in itertools.product(range(q, q + 3), repeat=2):
            starts = [p, p + gaps[0], p + sum(gaps)]
            windows = [range(t, t + width) for t in starts]
            expected = window_gate(p, q, windows[-1][-1], windows, age, permanent=True) is not None
            actual = schedule_possible(p, q, age, width, gaps)
            compiler_cases += 1
            if actual != expected:
                failures.append(dict(kind="compiler", p=p, q=q, age=age, width=width,
                                     gaps=gaps, actual=actual, expected=expected))
    return dict(scalar_cases=scalar_cases, compiler_cases=compiler_cases,
                mismatches=len(failures), failures=failures)


def write_csv(path, rows):
    with path.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "results/isa_review_r10/exact_share")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    sources = [Path(__file__).resolve(), ROOT / "scripts/85_isa_panel_verification.py",
               ROOT / "scripts/98_isa_r9_evaluation.py", ROOT / "src/aasvr/finite_age_windows.py",
               ROOT / "docs/theory/R10_EXACT_FEASIBILITY.md"]
    protocol = ROOT / "docs/theory/R10_RUN_PROTOCOL.md"
    if protocol.is_file():
        sources.append(protocol)
    metadata = dict(started_utc=datetime.now(timezone.utc).isoformat(), command=sys.argv,
                    python=platform.python_version(), profile="smoke" if args.smoke else "full",
                    commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                                   text=True).strip(),
                    source_sha256={str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                                   for path in sources},
                    model=dict(p=2, q=4, N=6 if args.smoke else 12, G=8,
                               ages=list(range(13)), widths=list(range(1, 9))),
                    limits=dict(seconds_per_cell=120, total_seconds=900, live_states=200000))
    (args.out / "manifest.json").write_text(json.dumps(metadata, indent=2) + "\n")
    start = time.perf_counter()
    checks = validation_checks()
    (args.out / "validation.json").write_text(json.dumps(checks, indent=2) + "\n")
    cells = [(4, 1), (5, 4), (6, 4), (6, 8), (6, 1)]
    cells += [(age, width) for age in range(13) for width in range(1, 9)
              if (age, width) not in cells]
    if args.smoke:
        cells = cells[:5]
    rows, layers = [], []
    for age, width in cells:
        remaining = 900 - (time.perf_counter() - start)
        if remaining <= 0:
            result = dict(status="not_run_total_budget", numerator=None,
                          denominator=9 ** (5 if args.smoke else 11), probability=None,
                          percent=None, exact_fraction=None, layers=[], cached_transitions=0,
                          elapsed_s=0.)
        else:
            result = exact_probability(2, 4, age, width, 6 if args.smoke else 12, 8,
                                       seconds=min(120., remaining))
        layer_rows = result.pop("layers")
        layers.extend(dict(age=age, width=width, **row) for row in layer_rows)
        rows.append(dict(p=2, q=4, age=age, width=width, N=6 if args.smoke else 12, G=8,
                         max_grouped_states=max((r["grouped_states"] for r in layer_rows), default=0),
                         **result))
        print(json.dumps(rows[-1]), flush=True)
    write_csv(args.out / "exact_probabilities.csv", rows)
    write_csv(args.out / "state_layers.csv", layers)
    summary = dict(cells=len(rows), exact=sum(row["status"] == "exact" for row in rows),
                   unresolved=sum(row["status"] != "exact" for row in rows),
                   validation={key: value for key, value in checks.items() if key != "failures"},
                   elapsed_s=time.perf_counter() - start)
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2), flush=True)
    return int(bool(summary["unresolved"] or checks["mismatches"]))


if __name__ == "__main__":
    raise SystemExit(main())
