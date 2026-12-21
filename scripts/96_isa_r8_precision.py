"""R8 precision checks and existing-grid reclassification; no paper or plots."""
from __future__ import annotations

import argparse
import csv
import datetime
import gzip
import hashlib
import importlib
import json
import platform
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

from aasvr.finite_age_retention import retention_count
from aasvr.finite_age_windows import realize_requests

ROOT = Path(__file__).resolve().parents[1]
GRID = ROOT / "results/isa_review_r7/retention/count_grid.csv.gz"
oracle = importlib.import_module("scripts.85_isa_panel_verification")


def write_csv(path, rows):
    with path.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def terminal_classification(rows, record):
    """Read saved rows; the raw predicate is a>=p+Bq and D>Bq with B>0."""
    counts = defaultdict(lambda: dict(cells=0, raw_terminal=0, empty_terminal=0,
                                      nonempty_terminal=0, nonempty_pending=0))
    for row in rows:
        p, q, age, T, D, B = (int(row[name]) for name in ("p", "q", "age", "T", "D", "B"))
        count = counts[p]
        count["cells"] += 1
        raw_terminal = B > 0 and age >= p + B * q and D > B * q
        nonempty = T >= p
        expected_branch = ("empty" if not nonempty or B == 0 else
                           "budget_nonbinding" if D <= B * q else
                           "terminal_suffix" if raw_terminal else "periodic")
        context = dict(p=p, q=q, age=age, T=T, D=D, B=B)
        record.check("saved_branch_label", row["branch"], expected_branch, context)
        if raw_terminal:
            count["raw_terminal"] += 1
            count["empty_terminal"] += not nonempty
            count["nonempty_terminal"] += nonempty
            count["nonempty_pending"] += nonempty and int(row["pending_after_T"]) > 0
            if nonempty:
                record.check("nonempty_terminal_saved_pending", int(row["pending_after_T"]) > 0,
                             True, context)
    return [dict(p=p, **count) for p, count in sorted(counts.items())]


def interval_examples(record):
    rows = []
    for end, expected in ((1, [2]), (2, [2]), (4, [2]), (5, [2, 6])):
        accepted = oracle.word_from_intervals([(0, end)], 8)
        actual = list(oracle.ticks(oracle.scalar_requests(2, 4, 1, 8, accepted)))
        record.check("acceptance_endpoint", actual, expected, dict(accepted_end=end))
        rows.append(dict(case="nonunique_endpoint", p=2, q=4, age=1, T=8,
                         accepted_start=0, accepted_end=end, requests=json.dumps(actual),
                         canonical=end == 1, requested_schedule_met=actual == [2]))
    return rows


def trailing_examples(record):
    rows = []
    p, q, age, T = 1, 1, 2, 3
    finite, permanent = oracle.oracle_schedules(p, q, age, T)
    for desired, expected_finite, expected_permanent in (([1, 2], True, True),
                                                         ([2], False, False),
                                                         ([3], True, False)):
        word = sum(1 << tick for tick in desired)
        for contract, possible, expected in (("finite", finite, expected_finite),
                                             ("permanent", permanent, expected_permanent)):
            record.check("trailing_zeros_" + contract, word in possible, expected,
                         dict(requests=desired))
            intervals = realize_requests(p, q, T, desired, age, permanent=contract == "permanent")
            record.check("trailing_compiler_" + contract, intervals is not None, expected,
                         dict(requests=desired))
            rows.append(dict(p=p, q=q, age=age, T=T, requests=json.dumps(desired),
                             contract=contract, feasible=word in possible,
                             final_run_length=len(desired), trailing_zeros=T - desired[-1]))
    return rows


def interface_examples(record):
    rows = []
    for name, p, q, age, T, desired, gate_expected, selector_expected in (
        ("both", 2, 4, 1, 8, [2, 6], True, True),
        ("gate_only", 2, 4, 4, 20, [2, 8, 12, 16], True, False),
        ("selector_only", 2, 1, 0, 10, [2, 4, 8], False, True),
        ("neither", 5, 2, 0, 8, [5, 8], False, False),
    ):
        reference = [tick for tick in oracle.ticks(oracle.scalar_requests(
            p, q, age, T, (1 << (T + 1)) - 1)) if tick <= T]
        selected = [tick for tick in reference if tick in desired]
        record.check("selector_capability", selected == desired, selector_expected, dict(case=name))
        intervals = realize_requests(p, q, T, desired, age)
        record.check("gate_capability", intervals is not None, gate_expected, dict(case=name))
        actual = None
        if intervals is not None:
            accepted = oracle.word_from_intervals(intervals, T)
            actual = [tick for tick in oracle.ticks(oracle.scalar_requests(p, q, age, T, accepted))
                      if tick <= T]
            record.check("gate_witness_execution", actual, desired, dict(case=name))
        else:
            desired_mask = sum(1 << tick for tick in desired)
            possible = oracle.oracle_schedules(p, q, age, T)[0]
            record.check("gate_infeasibility_enumerated", desired_mask in possible, False,
                         dict(case=name))
        rows.append(dict(case=name, p=p, q=q, age=age, T=T,
                         desired=json.dumps(desired), reference=json.dumps(reference),
                         gate_feasible=intervals is not None, gate_requests=json.dumps(actual),
                         selector_feasible=selected == desired, selector_requests=json.dumps(selected),
                         acceptance_intervals=json.dumps(intervals)))
    return rows


def zero_cost_examples(record):
    rows = []
    for name, p, q, age, D, B, expected_all_horizons in (
        ("all_conditions", 2, 1, 0, 5, 2, True),
        ("burst_condition_only_fails", 1, 1, 2, 10, 1, False),
        ("reset_condition_only_fails", 2, 1, 0, 3, 2, False),
        ("age_separation_only_fails", 2, 2, 5, 6, 2, False),
    ):
        d = (D + q - 1) // q
        rho = max(1, (p + 2 + q - 1) // q - 1)
        r = max(1, 1 + (age - p) // q)
        h = (age + 2 + q - 1) // q
        condition = B >= r and rho <= d - B and h <= d
        record.check("all_horizon_condition", condition, expected_all_horizons, dict(case=name))
        for n in (1, d + 1):
            T = p + (n - 1) * q
            reference = tuple(range(p, T + 1, q))
            reference_mask = sum(1 << tick for tick in reference)
            possible = oracle.oracle_schedules(p, q, age, T)[0]
            feasible = [mask for mask in possible if not mask & ~reference_mask
                        and oracle.exposure(mask, T, D) <= B]
            gate_count = max(mask.bit_count() for mask in feasible)
            selector_count = max(sum(bool(subset & (1 << j)) for j in range(n))
                                 for subset in range(1 << n)
                                 if oracle.exposure(sum(1 << tick for j, tick in enumerate(reference)
                                                        if subset & (1 << j)), T, D) <= B)
            record.check("retention_count_focused", retention_count(p, q, T, D, B, age),
                         gate_count, dict(case=name, n=n))
            expected_equal = n == 1 or condition
            record.check("placement_cost_focused", gate_count == selector_count, expected_equal,
                         dict(case=name, n=n))
            rows.append(dict(case=name, p=p, q=q, age=age, T=T, D=D, B=B,
                             n=n, d=d, rho=rho, r_min=r, h=h,
                             all_horizon_zero_cost_condition=condition,
                             gate_count=gate_count, selector_count=selector_count,
                             finite_horizon_equal=gate_count == selector_count))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "results/isa_review_r8/precision")
    args = parser.parse_args()
    if not GRID.is_file():
        raise FileNotFoundError(f"Existing R7 grid required; no rerun is automatic: {GRID}")
    args.out.mkdir(parents=True, exist_ok=False)
    paths = [Path(__file__).resolve(), GRID, ROOT / "scripts/85_isa_panel_verification.py",
             ROOT / "src/aasvr/finite_age_retention.py", ROOT / "src/aasvr/finite_age_windows.py",
             ROOT / "src/aasvr/window_gate.py", ROOT / "docs/theory/R8_PRECISION_AND_INTERFACES.md",
             ROOT / "docs/theory/R8_RUN_PROTOCOL.md"]
    metadata = dict(started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                    command=[sys.executable, *sys.argv], python=platform.python_version(),
                    git_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                                       text=True).strip(),
                    purpose="Existing-grid reclassification and focused software checks; no paper/graphics",
                    source_sha256={str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                                   for path in paths})
    (args.out / "run_metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")
    started = time.monotonic()
    record = oracle.Record(args.out / "mismatches.jsonl")
    with gzip.open(GRID, "rt", newline="") as stream:
        classification = terminal_classification(csv.DictReader(stream), record)
    totals = {key: sum(row[key] for row in classification) for key in classification[0] if key != "p"}
    for key, expected in dict(cells=682500, raw_terminal=30510, empty_terminal=4904,
                              nonempty_terminal=25606, nonempty_pending=25606).items():
        record.check("terminal_total_" + key, totals[key], expected, {})
    write_csv(args.out / "terminal_classification.csv", classification)
    for name, checks in (("acceptance_endpoints", interval_examples),
                         ("trailing_zeros", trailing_examples),
                         ("interface_capabilities", interface_examples),
                         ("zero_placement_cost", zero_cost_examples)):
        write_csv(args.out / (name + ".csv"), checks(record))
    summary = dict(terminal_totals=totals, categories=dict(record.counts),
                   mismatches=sum(row["mismatches"] for row in record.counts.values()),
                   elapsed_seconds=time.monotonic() - started, completed=True)
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2), flush=True)
    raise SystemExit(1 if summary["mismatches"] else 0)


if __name__ == "__main__":
    main()
