"""Extended-age and endpoint conformance checks; no manuscript or graphic output.

The released independent scalar oracle enumerates acceptance words, without
using the block theorem. Candidate counts include infeasible schedules and
reuse schedules across ages; they are not independent physical experiments.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import importlib
import importlib.metadata
import itertools
import json
import platform
import subprocess
import sys
import time
from math import inf
from pathlib import Path

from aasvr.finite_age_windows import realize_requests, schedule_certificate

verification = importlib.import_module("scripts.85_isa_panel_verification")
ROOT = Path(__file__).resolve().parents[1]


def gap_feasible(p, q, requests):
    """Adjacent-gap criterion, applicable for every age from zero through p."""
    return not requests or (requests[0] >= p and all(
        right - left == q or right - left >= max(q + 1, p + 2)
        for left, right in zip(requests, requests[1:])))


def age_kind(maximum):
    if maximum is None:
        return "impossible"
    return "unbounded" if maximum == inf else "finite"


def run_checks(record, out, smoke=False):
    p_values = range(3 if smoke else 5)
    q_values = range(1, 4 if smoke else 6)
    horizons = range(6 if smoke else 12)
    ages = range(10 if smoke else 17)
    grids, endpoints, classifications = [], [], []
    for p, q, T in itertools.product(p_values, q_values, horizons):
        candidates = [verification.ticks(word) for word in range(1 << (T + 1))]
        certificates = [{word: schedule_certificate(p, q, T, requests, permanent=terminal)
                         for word, requests in enumerate(candidates)} for terminal in (False, True)]
        attainable = {age: verification.oracle_schedules(p, q, age, T) for age in ages}
        for age in ages:
            before = sum(row["mismatches"] for row in record.counts.values())
            for terminal_index, terminal in enumerate((False, True)):
                name = "permanent" if terminal else "finite"
                possible = attainable[age][terminal_index]
                for word, requests in enumerate(candidates):
                    context = dict(p=p, q=q, T=T, age=age, requests=requests, permanent=terminal)
                    result = realize_requests(p, q, T, requests, age, permanent=terminal)
                    record.check(name + "_extended_feasibility", result is not None,
                                 word in possible, context)
                    maximum = certificates[terminal_index][word]["max_age"]
                    record.check(name + "_extended_age_certificate",
                                 maximum is not None and age <= maximum, word in possible, context)
                    if age <= p:
                        record.check(name + "_positive_age_gap_corollary",
                                     gap_feasible(p, q, requests), word in possible, context)
            grids.append(dict(p=p, q=q, T=T, age=age, candidates_per_contract=len(candidates),
                              feasible_finite=len(attainable[age][0]),
                              feasible_permanent=len(attainable[age][1]),
                              mismatches=sum(r["mismatches"] for r in record.counts.values()) - before))
        for terminal_index, terminal in enumerate((False, True)):
            name = "permanent" if terminal else "finite"
            counts = dict(p=p, q=q, T=T, contract=name, total=len(candidates), finite=0,
                          impossible=0, unbounded=0, finite_above_seven=0)
            for word, certificate in certificates[terminal_index].items():
                requests = candidates[word]
                maximum = certificate["max_age"]
                kind = age_kind(maximum)
                counts[kind] += 1
                context = dict(p=p, q=q, T=T, requests=requests, permanent=terminal)
                if kind == "finite":
                    counts["finite_above_seven"] += maximum > 7
                    record.check(name + "_finite_ceiling_bound", 0 <= maximum <= T + q - 1,
                                 True, context)
                    if maximum + 1 not in attainable:
                        raise RuntimeError("declared sweep does not reach every endpoint")
                    at_max = word in attainable[maximum][terminal_index]
                    after_max = word in attainable[maximum + 1][terminal_index]
                    record.check(name + "_endpoint_attainable", at_max, True, context)
                    record.check(name + "_endpoint_successor_unattainable", after_max, False, context)
                    intervals = realize_requests(p, q, T, requests, maximum, permanent=terminal)
                    record.check(name + "_endpoint_witness_exists", intervals is not None, True,
                                 context)
                    if intervals is not None:
                        verification.verify_witness(record, name + "_endpoint", p, q, maximum,
                                                    T, requests, intervals, terminal)
                    endpoints.append(dict(p=p, q=q, T=T, contract=name, request_mask=word,
                                          max_age=maximum, attainable_at_max=at_max,
                                          attainable_at_successor=after_max))
                else:
                    for age in (0, ages.stop - 1):
                        record.check(name + "_" + kind + "_sampled_boundary",
                                     word in attainable[age][terminal_index], kind == "unbounded",
                                     dict(**context, age=age))
            classifications.append(counts)
        if T == horizons.stop - 1:
            print(f"p={p} q={q}: extended ages and endpoints complete", flush=True)
            verification.oracle_schedules.cache_clear()
    verification.write_csv(out / "age_grid.csv", grids)
    verification.write_csv(out / "finite_endpoints.csv", endpoints)
    verification.write_csv(out / "age_classification.csv", classifications)
    return {contract: {field: sum(row[field] for row in classifications
                                 if row["contract"] == contract)
                       for field in ("total", "finite", "impossible", "unbounded",
                                     "finite_above_seven")}
            for contract in ("finite", "permanent")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "results/isa_review_r7/endpoints")
    parser.add_argument("--smoke", action="store_true", help="Reduced development grid")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    paths = [Path(__file__).resolve(), ROOT / "scripts/85_isa_panel_verification.py",
             ROOT / "src/aasvr/finite_age_windows.py", ROOT / "src/aasvr/window_gate.py",
             ROOT / "src/aasvr/reanalysis.py"]
    metadata = dict(profile="smoke" if args.smoke else "full",
                    started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                    command=[sys.executable, *sys.argv], python=platform.python_version(),
                    platform=platform.platform(),
                    package_versions={name: importlib.metadata.version(name)
                                      for name in ("numpy", "aasvr-hydroponics")},
                    domain=("p=0..2,q=1..3,T=0..5,a=0..9" if args.smoke else
                            "p=0..4,q=1..5,T=0..11,a=0..16"),
                    endpoint_scope="each unique schedule per p,q,T,contract; finite max and max+1",
                    git_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                                       text=True).strip(),
                    source_sha256={str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                                   for p in paths},
                    evidence="bounded software conformance, not physical validation or an unbounded proof")
    (args.out / "run_metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")
    started = time.monotonic()
    record = verification.Record(args.out / "mismatches.jsonl")
    classified = run_checks(record, args.out, args.smoke)
    summary = dict(classifications=classified, categories=dict(record.counts),
                   mismatches=sum(row["mismatches"] for row in record.counts.values()),
                   elapsed_seconds=time.monotonic() - started, completed=True)
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    verification.write_csv(args.out / "verification_summary.csv",
                           [dict(category=name, **row) for name, row in sorted(record.counts.items())])
    print(json.dumps(summary, indent=2), flush=True)
    raise SystemExit(1 if summary["mismatches"] else 0)


if __name__ == "__main__":
    main()
