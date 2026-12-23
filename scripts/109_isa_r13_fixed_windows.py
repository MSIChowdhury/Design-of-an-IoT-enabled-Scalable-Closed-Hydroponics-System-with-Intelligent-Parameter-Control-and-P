"""R13 fixed-window safeguards: proofs checked in bounded software domains."""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import importlib
import itertools
import json
import platform
import subprocess
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from aasvr.elapsed_gate import elapsed_time_gate

ROOT = Path(__file__).resolve().parents[1]
comparison = importlib.import_module("scripts.101_isa_r10_comparator")
assigned = importlib.import_module("scripts.100_isa_r10_elapsed_checks")
old = importlib.import_module("scripts.92_isa_r7_controller_demo")
SEED = 20261223
ALLOWANCES = (16, 32, 48, 64, 96, 128)


def supervisor_trace(times, accepted, P, L, A, owners):
    """Independent scalar execution: cooldown is elapsed since the last request."""
    source, start, owner, last = -np.inf, np.nan, -1, -np.inf
    sources, starts, lasts, requests, request_owners = [], [], [], [], []
    for k, now in enumerate(times):
        if accepted[k]:
            source = now
        if now - source > A:
            start, owner = np.nan, -1
        else:
            if np.isnan(start):
                start, owner = now, int(owners[k])
            if now - start >= P and now - last >= L:
                last = now
                requests.append(k)
                request_owners.append(owner)
        sources.append(source)
        starts.append(start)
        lasts.append(last)
    return dict(requests=requests, owners=request_owners, source=np.asarray(sources),
                start=np.asarray(starts), last=np.asarray(lasts))


def execute(times, targets, P, L, A, W):
    """Retain the frozen policies; instrument their independent downstream states."""
    times, targets = np.asarray(times, dtype=float), np.asarray(targets, dtype=float)
    elapsed = assigned.assigned_gate_trace(times, targets, P, L, A, W)
    mask = comparison.predetermined_mask(times, targets, P, W)
    fixed_owners = np.searchsorted(targets + W, times, side="left")
    fixed = supervisor_trace(times, mask, P, L, A, fixed_owners)
    elapsed_owners = np.full(len(times), -1)
    for episode in elapsed["episodes"]:
        elapsed_owners[episode["start_sample"]] = episode["target_id"]
    mirrored = supervisor_trace(times, elapsed["accepted"], P, L, A, elapsed_owners)
    original_mask, original_requests = elapsed_time_gate(times, targets, P, L, A, W)
    checks = dict(
        elapsed_trace_matches=np.array_equal(original_mask, elapsed["accepted"])
        and original_requests == elapsed["requests"],
        elapsed_independent_matches=mirrored["requests"] == elapsed["requests"]
        and mirrored["owners"] == elapsed["request_targets"],
        fixed_old_supervisor_matches=fixed["requests"] == old.elapsed_requests(times, mask, P, L, A),
        elapsed_old_supervisor_matches=mirrored["requests"]
        == old.elapsed_requests(times, elapsed["accepted"], P, L, A),
    )
    fixed["accepted"], mirrored["accepted"] = mask, elapsed["accepted"]
    return times, targets, fixed, mirrored, checks


def finite_or_none(value):
    return float(value) if np.isfinite(value) else None


def safeguards(times, targets, fixed, elapsed, P, L, A, W):
    """Separate reset coverage, global assumptions and conservative local equality."""
    rows, prefix_resets = [], True
    fixed_times = times[fixed["requests"]]
    elapsed_times = times[elapsed["requests"]]
    for i, target in enumerate(targets):
        opening, end = float(target-P), float(target+W+A)
        lower = float(targets[i-1]+W+A) if i else None
        first = int(np.searchsorted(times, lower, side="right")) if i else -1
        stop = int(np.searchsorted(times, opening, side="left")) if i else -1
        count = max(0, stop-first) if i else 0
        reset = first if count else None
        cleared = (bool(np.isnan(fixed["start"][reset]) and np.isnan(elapsed["start"][reset]))
                   if reset is not None else i == 0)
        last_f = fixed["last"][reset] if reset is not None else -np.inf
        last_e = elapsed["last"][reset] if reset is not None else -np.inf
        equal_cooldown = bool(last_f == last_e) if reset is not None else i == 0
        inactive = bool(last_f+L <= opening and last_e+L <= opening) if reset is not None else i == 0
        if i:
            prefix_resets = prefix_resets and count > 0
        right_separated = i+1 == len(targets) or targets[i+1]-P > end
        tail_covered = bool(len(times) and times[-1] >= end)
        local = bool(W+A < L and cleared and (equal_cooldown or inactive)
                     and right_separated and tail_covered)
        f = fixed_times[np.searchsorted(fixed_times, opening):
                        np.searchsorted(fixed_times, end, side="right")].tolist()
        e = elapsed_times[np.searchsorted(elapsed_times, opening):
                            np.searchsorted(elapsed_times, end, side="right")].tolist()
        rows.append(dict(target_id=i, target_s=float(target), opening_s=opening,
                         deadline_s=float(target+W), envelope_end_s=end,
                         reset_lower_open_s=lower, reset_upper_open_s=opening if i else None,
                         reset_samples=count, first_reset_sample=reset,
                         first_reset_s=float(times[reset]) if reset is not None else None,
                         reset_interval_bracketed=bool(i and len(times) and times[0] <= lower
                                                       and times[-1] >= opening),
                         both_demands_cleared=cleared,
                         fixed_previous_request_s=finite_or_none(last_f) if reset is not None else None,
                         elapsed_previous_request_s=finite_or_none(last_e) if reset is not None else None,
                         incoming_cooldowns_equal=equal_cooldown,
                         both_cooldowns_inactive_by_opening=inactive,
                         prefix_reset_coverage=bool(prefix_resets),
                         strict_timer_condition=bool(W+A < L),
                         next_window_after_envelope=bool(right_separated),
                         envelope_fully_observed=tail_covered, local_certificate=local,
                         fixed_segment_requests=json.dumps(f), elapsed_segment_requests=json.dumps(e),
                         segment_sequences_equal=f == e,
                         local_conclusion_holds=f == e and len(f) <= 1
                         and all(target <= value <= end for value in f)))
    global_ok = bool(W+A < L and all(r["reset_samples"] for r in rows[1:]))
    return rows, global_ok


def check_case(times, targets, P, L, A, W):
    times, targets, fixed, elapsed, checks = execute(times, targets, P, L, A, W)
    rows, global_ok = safeguards(times, targets, fixed, elapsed, P, L, A, W)
    direct_mask = [any(target-P <= now <= target+W for target in targets) for now in times]
    checks["independent_fixed_mask"] = np.array_equal(fixed["accepted"], direct_mask)
    unique = len(fixed["owners"]) == len(set(fixed["owners"]))
    envelope = all(0 <= owner < len(targets) and targets[owner] <= times[k] <= targets[owner]+W+A
                   for k, owner in zip(fixed["requests"], fixed["owners"]))
    equal = fixed["requests"] == elapsed["requests"]
    checks["global_conclusion"] = not global_ok or (unique and envelope and equal)
    checks["local_conclusion"] = all(not r["local_certificate"] or r["local_conclusion_holds"]
                                     for r in rows)
    return dict(times=times, targets=targets, fixed=fixed, elapsed=elapsed, checks=checks,
                rows=rows, global_hypotheses=global_ok, sequences_equal=equal,
                fixed_unique=unique, fixed_envelope=envelope)


def case_record(case, P, L, A, W, name):
    return dict(name=name, P=P, L=L, A=A, allowance=W,
                times=case["times"].tolist(), targets=case["targets"].tolist(),
                fixed_requests=case["times"][case["fixed"]["requests"]].tolist(),
                elapsed_requests=case["times"][case["elapsed"]["requests"]].tolist(),
                global_hypotheses=case["global_hypotheses"], sequences_equal=case["sequences_equal"],
                rows=case["rows"], checks=case["checks"])


def counterexamples():
    examples = [
        ("review_multiple", [0, 4, 5, 6.5, 7, 8, 9], [5], 1, 2, 1, 3, [5, 7, 9], [5]),
        ("strict_timer_equality", [0, 1, 2, 3], [1], 1, 2, 1, 1, [1, 3], [1]),
        ("reset_endpoints_not_interior", [0, 1, 2, 4, 5, 6], [1, 5], 1, 3, 1, 0, [1, 4], [1, 6]),
        ("reset_interior", [0, 1, 2, 2.5, 4, 5, 6], [1, 5], 1, 3, 1, 0, [1, 5], [1, 5]),
        ("safe_but_late", [0, 2, 4], [1], 1, 5, 2, 0, [2], [2]),
        ("safe_but_unserved", [0, 5], [2], 1, 5, 1, 0, [], []),
        ("reset_does_not_clear_cooldown", [0, 1, 2, 4, 5, 6, 6.5, 7, 8, 9, 10],
         [1, 5, 8], 1, 3, 1, 0, [1, 4, 8], [1, 6, 9]),
        ("outside_condition_still_equal", [0, 1, 5], [1], 1, 2, 1, 1, [1], [1]),
        ("finite_tail_unobserved", [0, 1], [1], 1, 5, 2, 0, [1], [1]),
    ]
    records = []
    for name, times, targets, P, L, A, W, wanted_f, wanted_e in examples:
        result = check_case(times, targets, P, L, A, W)
        record = case_record(result, P, L, A, W, name)
        record["expected_fixed"], record["expected_elapsed"] = wanted_f, wanted_e
        record["example_agrees"] = (record["fixed_requests"] == wanted_f
                                    and record["elapsed_requests"] == wanted_e)
        records.append(record)
    return records


def synthetic(out, smoke):
    counts, failures, outside = Counter(), [], {}

    def visit(times, targets, P, L, A, W, name):
        case = check_case(times, targets, P, L, A, W)
        counts["cases"] += 1
        counts["global_hypotheses"] += case["global_hypotheses"]
        counts["equal_sequences"] += case["sequences_equal"]
        counts["local_certificates"] += sum(r["local_certificate"] for r in case["rows"])
        counts["outside_global_equal"] += not case["global_hypotheses"] and case["sequences_equal"]
        counts["outside_global_different"] += not case["global_hypotheses"] and not case["sequences_equal"]
        for check, passed in case["checks"].items():
            counts[check+"_checks"] += 1
            if not passed:
                failures.append(dict(failed_check=check, **case_record(case, P, L, A, W, name)))
        if not case["global_hypotheses"]:
            key = "equal" if case["sequences_equal"] else "different"
            if key not in outside:
                outside[key] = case_record(case, P, L, A, W, name)

    for P, A, inc, W, offset, gap, prefix in itertools.product(
            range(2 if smoke else 3), range(2 if smoke else 3), (1, 4) if smoke else (1, 2, 4, 8),
            range(3 if smoke else 5), (0, 1), range(1, 5 if smoke else 11),
            itertools.product((1, 3), repeat=2 if smoke else 4)):
        targets, L = [P+offset, P+offset+gap], A+inc
        times = list(itertools.accumulate(prefix, initial=0))
        end = max(times[-1], targets[-1]+W+A+L+3)
        times.extend(range(times[-1]+1, end+1))
        visit(times, targets, P, L, A, W, "exhaustive")
    exhaustive = dict(counts)
    rng = np.random.default_rng(SEED)
    for i in range(50 if smoke else 3000):
        P, A = map(int, rng.integers(0, 7, 2))
        L, W = A+int(rng.integers(1, 13)), int(rng.integers(0, 11))
        targets = [P+int(rng.integers(0, 5))]
        for _ in range(int(rng.integers(2, 7))-1):
            targets.append(targets[-1]+int(rng.integers(1, 21)))
        times = list(itertools.accumulate(map(int, rng.integers(1, 7, 12)), initial=0))
        times.extend(range(times[-1]+1, max(times[-1], targets[-1]+W+A+L+3)+1))
        visit(times, targets, P, L, A, W, f"seeded_{i}")
    write_json(out/"synthetic_failures.json", failures)
    write_json(out/"outside_condition_examples.json", outside)
    return dict(exhaustive=exhaustive, total=dict(counts), mismatches=len(failures))


def saved_clock_analysis(out):
    stamps = pd.to_datetime(pd.read_csv(old.RAW, usecols=["Timestamp"]).Timestamp, utc=True)
    recorded = (stamps-stamps.iloc[0]).dt.total_seconds().to_numpy()
    if len(recorded) != 121244 or np.any(np.diff(recorded) <= 0):
        raise ValueError("original strictly increasing 121244-sample clock required")
    frozen = defaultdict(list)
    with gzip.open(ROOT/"results/isa_review_r10/comparison/request_events.csv.gz", "rt") as stream:
        for row in csv.DictReader(stream):
            if row["arm"] in ("elapsed_time_gate", "predetermined_lateness_gate"):
                frozen[row["clock"], int(row["allowance_s"]), row["arm"]].append(int(row["request_sample"]))
    summaries, target_rows, event_rows, failures = [], [], [], []
    for clock, times in (("regular_16s", np.arange(len(recorded))*16.), ("recorded", recorded)):
        _, targets = comparison.target_plan(times[-1])
        for W in ALLOWANCES:
            times, targets, fixed, elapsed, checks = execute(times, targets, 32, 600, 64, W)
            rows, global_ok = safeguards(times, targets, fixed, elapsed, 32, 600, 64, W)
            pairs = (("fixed", "predetermined_lateness_gate", fixed), ("elapsed", "elapsed_time_gate", elapsed))
            metrics, matched = {}, {}
            for short, name, trace in pairs:
                checks[short+"_r10_full_sequence"] = trace["requests"] == frozen[clock, W, name]
                metrics[short], _, requests, matched[short] = comparison.evaluate_arm(
                    clock, name, times, targets, W, trace["accepted"], trace["requests"])
                event_rows.extend(requests)
            equal = fixed["requests"] == elapsed["requests"]
            checks["global_conclusion"] = not global_ok or equal
            checks["local_conclusion"] = all(not r["local_certificate"] or r["local_conclusion_holds"] for r in rows)
            for check, passed in checks.items():
                if not passed:
                    failures.append(dict(clock=clock, allowance=W, check=check))
            fset, eset = set(fixed["requests"]), set(elapsed["requests"])
            summaries.append(dict(clock=clock, allowance_s=W, samples=len(times), horizon_s=float(times[-1]),
                                  targets=len(targets), transitions=len(rows)-1,
                                  reset_covered=sum(r["reset_samples"] > 0 for r in rows[1:]),
                                  reset_uncovered=sum(r["reset_samples"] == 0 for r in rows[1:]),
                                  strict_timer_condition=W+64 < 600, global_hypotheses=global_ok,
                                  local_certified_targets=sum(r["local_certificate"] for r in rows),
                                  local_certified_transitions=sum(r["local_certificate"] for r in rows[1:]),
                                  envelopes_not_fully_observed=sum(not r["envelope_fully_observed"] for r in rows),
                                  exact_request_sequences_equal=equal, common_request_samples=len(fset & eset),
                                  only_fixed_request_samples=len(fset-eset), only_elapsed_request_samples=len(eset-fset),
                                  fixed_requests=len(fset), elapsed_requests=len(eset),
                                  fixed_served=metrics["fixed"]["served"], elapsed_served=metrics["elapsed"]["served"],
                                  fixed_extras=metrics["fixed"]["extra"], elapsed_extras=metrics["elapsed"]["extra"],
                                  matched_target_sets_equal=set(matched["fixed"]) == set(matched["elapsed"]),
                                  r10_fixed_sequence_reproduced=checks["fixed_r10_full_sequence"],
                                  r10_elapsed_sequence_reproduced=checks["elapsed_r10_full_sequence"]))
            target_rows.extend(dict(clock=clock, allowance_s=W, **row) for row in rows)
    write_csv(out/"sequence_summary.csv", summaries)
    write_gzip(out/"target_reset_coverage.csv.gz", target_rows)
    write_gzip(out/"request_events.csv.gz", event_rows)
    write_json(out/"recorded_failures.json", failures)
    return dict(arms=len(summaries), target_rows=len(target_rows), request_event_rows=len(event_rows),
                reproduced_full_sequences=sum(r["r10_fixed_sequence_reproduced"]
                                              + r["r10_elapsed_sequence_reproduced"] for r in summaries),
                mismatches=len(failures))


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2)+"\n")


def write_csv(path, rows):
    with path.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def write_gzip(path, rows):
    with gzip.open(path, "xt", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT/"results/isa_review_r13/fixed_windows")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    sources = [Path(__file__).resolve(), ROOT/"docs/theory/R13_FIXED_WINDOWS.md",
               ROOT/"tests/test_isa_r13_fixed_windows.py", ROOT/"scripts/100_isa_r10_elapsed_checks.py",
               ROOT/"scripts/101_isa_r10_comparator.py", ROOT/"scripts/92_isa_r7_controller_demo.py",
               ROOT/"src/aasvr/elapsed_gate.py", old.RAW,
               ROOT/"results/isa_review_r10/comparison/request_events.csv.gz"]
    manifest = dict(started_utc=datetime.now(timezone.utc).isoformat(), command=sys.argv,
                    commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                    python=platform.python_version(), profile="smoke" if args.smoke else "full",
                    seed=SEED, status="running", source_sha256={str(p.relative_to(ROOT)):
                    hashlib.sha256(p.read_bytes()).hexdigest() for p in sources})
    write_json(args.out/"manifest.json", manifest)
    begin = time.perf_counter()
    try:
        examples = counterexamples()
        write_json(args.out/"counterexamples.json", examples)
        summary = dict(counterexamples=len(examples),
                       counterexample_mismatches=sum(not r["example_agrees"] or not all(r["checks"].values())
                                                    for r in examples), synthetic=synthetic(args.out, args.smoke))
        if not args.smoke:
            summary["recorded"] = saved_clock_analysis(args.out)
        summary["mismatches"] = (summary["counterexample_mismatches"] + summary["synthetic"]["mismatches"]
                                 + summary.get("recorded", {}).get("mismatches", 0))
        summary["elapsed_s"] = time.perf_counter()-begin
        write_json(args.out/"summary.json", summary)
        manifest.update(status="completed", elapsed_s=summary["elapsed_s"])
    except Exception as error:
        manifest.update(status="failed", error=repr(error), elapsed_s=time.perf_counter()-begin)
        write_json(args.out/"manifest.json", manifest)
        raise
    write_json(args.out/"manifest.json", manifest)
    print(json.dumps(summary, indent=2), flush=True)
    return int(bool(summary["mismatches"]))


if __name__ == "__main__":
    raise SystemExit(main())
