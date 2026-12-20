"""Finite-age minimax retention verification; numeric outputs only, no plots.

The independent oracle enumerates binary acceptance histories via the scalar
supervisor recurrence, without schedule/block conditions or retention formulas.
Full profile: 682,500 p/q/age/T/D/B cells specified before execution.
"""
from __future__ import annotations

import argparse
import csv
import datetime
import gzip
import hashlib
import importlib
import importlib.metadata
import itertools
import json
import platform
import subprocess
import sys
import time
from pathlib import Path

from aasvr.finite_age_retention import retention_count, retention_schedule

ROOT = Path(__file__).resolve().parents[1]
verification = importlib.import_module("scripts.85_isa_panel_verification")


def acceptance_oracle(p, q, age, max_horizon):
    """Enumerate every acceptance word, sharing only identical input prefixes."""
    outputs = [set() for _ in range(max_horizon + 1)]

    def visit(tick, source, start, ready, requests):
        for accept in (False, True):
            last = tick if accept else source
            active = last is not None and tick - last <= age
            beginning = (tick if start is None else start) if active else None
            emitted = requests
            next_ready = ready
            if active and tick - beginning >= p and tick >= ready:
                emitted |= 1 << tick
                next_ready = tick + q
            outputs[tick].add(emitted)
            if tick < max_horizon:
                visit(tick + 1, last, beginning, next_ready, emitted)

    visit(0, None, None, 0, 0)
    return outputs


def budget_optima(possible, T, D, max_budget):
    """Compute the exact feasible-mask optimum for every budget in one pass."""
    best = [0] * (max_budget + 1)
    for mask in possible:
        required = verification.exposure(mask, T, D)
        if required <= max_budget:
            best[required] = max(best[required], mask.bit_count())
    for budget in range(1, len(best)):
        best[budget] = max(best[budget], best[budget - 1])
    return best


def branch(p, q, T, D, B, age):
    if T < p or B == 0:
        return "empty"
    if B >= (D + q - 1) // q:
        return "budget_nonbinding"
    if B < max(1, 1 + (age - p) // q):
        return "terminal_suffix"
    return "periodic"


def plot_values(out):
    """Formula values for later figure construction; no graphical artifacts."""
    rows = []
    for p, q, D, B in ((2, 1, 5, 3), (2, 2, 6, 2), (2, 4, 20, 2),
                       (2, 38, 190, 3)):
        for age in sorted({0, p, p + q, p + B * q - 1, p + B * q}):
            for n in range(121):
                T = p + (n - 1) * q if n else 0
                rows.append(dict(p=p, q=q, age=age, T=T, D=D, B=B, n=n,
                                 service=retention_count(p, q, T, D, B, age),
                                 output_service=verification.count_formula(p, q, T, D, B,
                                                                           output=True),
                                 branch=branch(p, q, T, D, B, age)))
    verification.write_csv(out / "retention_plot_values.csv", rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "results/isa_review_r7/retention")
    parser.add_argument("--smoke", action="store_true", help="Development checks only")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    domain = dict(p=list(range(1, 3 if args.smoke else 6)),
                  q=list(range(1, 3 if args.smoke else 6)),
                  age=list(range(4 if args.smoke else 10)),
                  T=list(range(7 if args.smoke else 15)),
                  D=list(range(1, 5 if args.smoke else 14)),
                  B=list(range(4 if args.smoke else 14)))
    paths = [Path(__file__).resolve(), ROOT / "src/aasvr/finite_age_retention.py",
             ROOT / "src/aasvr/finite_age_windows.py", ROOT / "src/aasvr/window_gate.py",
             ROOT / "scripts/85_isa_panel_verification.py",
             ROOT / "docs/theory/R7_RETENTION_THEORY.md",
             ROOT / "docs/theory/R7_RUN_PROTOCOL.md"]
    metadata = dict(profile="smoke" if args.smoke else "full", domain=domain,
                    started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                    command=[sys.executable, *sys.argv], python=platform.python_version(),
                    platform=platform.platform(),
                    package_versions={name: importlib.metadata.version(name)
                                      for name in ("numpy", "aasvr-hydroponics")},
                    git_commit=subprocess.check_output(["git", "rev-parse", "HEAD"],
                                                       cwd=ROOT, text=True).strip(),
                    source_sha256={str(path.relative_to(ROOT)):
                                   hashlib.sha256(path.read_bytes()).hexdigest() for path in paths},
                    evidence="bounded software verification of a finite-horizon minimax theorem; "
                             "not a pointwise adaptive-history bound or physical validation")
    (args.out / "run_metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")
    started = time.monotonic()
    record = verification.Record(args.out / "mismatches.jsonl")
    rows = []
    cells = 0
    branch_counts = {name: 0 for name in
                     ("empty", "budget_nonbinding", "terminal_suffix", "periodic")}
    suffix_pending = 0
    enumerated_histories = 0
    with gzip.open(args.out / "count_grid.csv.gz", "wt", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=[
            "p", "q", "age", "T", "D", "B", "n", "formula", "oracle",
            "witness_count", "pending_after_T", "branch"])
        writer.writeheader()
        for p, q, age in itertools.product(domain["p"], domain["q"], domain["age"]):
            possible_by_T = acceptance_oracle(p, q, age, max(domain["T"]))
            enumerated_histories += sum(1 << (T + 1) for T in domain["T"])
            for T in domain["T"]:
                reference = tuple(range(p, T + 1, q))
                reference_mask = sum(1 << tick for tick in reference)
                horizon_mask = (1 << (T + 1)) - 1
                possible = [mask for mask in possible_by_T[T] if not mask & ~reference_mask]
                before = sum(item["mismatches"] for item in record.counts.values())
                # Different scalar implementation; no theorem in either oracle.
                if T <= 5:
                    record.check("oracle_scalar_crosscheck", sorted(possible_by_T[T]),
                                 sorted(verification.oracle_schedules(p, q, age, T)[0]),
                                 dict(p=p, q=q, age=age, T=T))
                for D in domain["D"]:
                    best = budget_optima(possible, T, D, max(domain["B"]))
                    for B in domain["B"]:
                        context = dict(p=p, q=q, age=age, T=T, D=D, B=B)
                        count = retention_count(p, q, T, D, B, age)
                        requests, intervals = retention_schedule(p, q, T, D, B, age)
                        accepted = verification.word_from_intervals(intervals, T)
                        actual = verification.scalar_requests(p, q, age, T, accepted)
                        requested = sum(1 << tick for tick in requests)
                        observed = actual & horizon_mask
                        record.check("retention_formula", count, best[B], context)
                        record.check("constructed_count", len(requests), count, context)
                        record.check("witness_scalar_requests", observed, requested, context)
                        record.check("witness_reference_subset", observed & ~reference_mask, 0,
                                     context)
                        record.check("witness_freeze_budget",
                                     verification.exposure(observed, T, D) <= B, True, context)
                        name = branch(p, q, T, D, B, age)
                        branch_counts[name] += 1
                        pending = (actual & ~horizon_mask).bit_count()
                        suffix_pending += int(name == "terminal_suffix" and pending > 0)
                        writer.writerow(dict(**context, n=len(reference), formula=count,
                                             oracle=best[B], witness_count=len(requests),
                                             pending_after_T=pending, branch=name))
                        cells += 1
                rows.append(dict(p=p, q=q, age=age, T=T,
                                 acceptance_words=1 << (T + 1),
                                 distinct_outputs=len(possible_by_T[T]),
                                 reference_subset_outputs=len(possible),
                                 cells=len(domain["D"]) * len(domain["B"]),
                                 mismatches=sum(item["mismatches"]
                                                for item in record.counts.values()) - before))
            print(f"retention p={p} q={q} age={age}: {cells} cells complete", flush=True)
    verification.write_csv(args.out / "parameter_summary.csv", rows)
    plot_values(args.out)
    summary = dict(cells=cells, categories=dict(record.counts),
                   mismatches=sum(item["mismatches"] for item in record.counts.values()),
                   branch_counts=branch_counts, terminal_suffix_cases_with_pending_requests=suffix_pending,
                   enumerated_acceptance_words_across_horizons=enumerated_histories,
                   elapsed_seconds=time.monotonic() - started,
                   completed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    verification.write_csv(args.out / "verification_summary.csv",
                           [dict(category=name, **item) for name, item in record.counts.items()])
    print(json.dumps(summary, indent=2), flush=True)
    raise SystemExit(1 if summary["mismatches"] else 0)


if __name__ == "__main__":
    main()
