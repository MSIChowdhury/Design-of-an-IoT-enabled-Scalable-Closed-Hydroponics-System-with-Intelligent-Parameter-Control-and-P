"""R10 episode-assignment and sampling-coverage checks; numerical outputs only."""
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
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from aasvr.elapsed_gate import elapsed_time_gate

ROOT = Path(__file__).resolve().parents[1]
r9 = importlib.import_module("scripts.98_isa_r9_evaluation")
old = importlib.import_module("scripts.92_isa_r7_controller_demo")
SEED = 20261224


def assigned_gate_trace(times, targets, persistence, cooldown, age, allowance):
    """Instrument the frozen gate, assigning each request to its demand episode."""
    times, targets = np.asarray(times, dtype=float), np.asarray(targets, dtype=float)
    if times.ndim != 1 or targets.ndim != 1:
        raise ValueError("one-dimensional clocks and targets required")
    if not np.isfinite(times).all() or np.any(np.diff(times) <= 0):
        raise ValueError("finite strictly increasing sampling times required")
    if not np.isfinite(targets).all() or np.any(np.diff(targets) <= 0):
        raise ValueError("finite strictly increasing targets required")
    if not np.isfinite([persistence, cooldown, age, allowance]).all():
        raise ValueError("finite timers required")
    if persistence < 0 or allowance < 0 or not 0 <= age < cooldown:
        raise ValueError("need nonnegative timers and age < cooldown")
    accepted, requests, request_targets, episodes = np.zeros(len(times), dtype=bool), [], [], []
    source = next_allowed = -np.inf
    start = episode = None
    i = 0
    for k, now in enumerate(times):
        while i < len(targets) and targets[i] + allowance < now:
            i += 1
        accepted[k] = (i < len(targets) and now >= targets[i] - persistence
                       and (start is None or episode == i))
        if accepted[k]:
            source = now
        if now - source > age:
            start = None
            continue
        if start is None:
            start, episode = now, i
            episodes.append(dict(target_id=i, start_sample=k, start_s=float(now),
                                 last_acceptance_s=float(now), request_samples=[]))
        if accepted[k]:
            episodes[-1]["last_acceptance_s"] = float(now)
        if now - start >= persistence and now >= next_allowed:
            requests.append(k)
            request_targets.append(episode)
            episodes[-1]["request_samples"].append(k)
            next_allowed = now + cooldown
            if episode == i:
                i += 1
    return dict(accepted=accepted, requests=requests, request_targets=request_targets,
                episodes=episodes)


def transition_coverage(times, targets, trace, P, L, A, allowance):
    """A conservative finite-record certificate, chosen without current service."""
    times, targets = np.asarray(times), np.asarray(targets)
    assigned = dict(zip(trace["request_targets"], trace["requests"]))
    rows = []
    for i, target in enumerate(targets):
        request_time = float(times[assigned[i]]) if i in assigned else None
        served = request_time is not None and target <= request_time <= target + allowance
        row = dict(target_id=i, target_s=float(target), deadline_s=float(target + allowance),
                   assigned_request_s=request_time, served=bool(served),
                   previous_served=False, previous_lateness_s=None, gap_s=None,
                   bracketed=False, local_gamma_s=None, mu_s=None,
                   separation_ok=False, lateness_ok=False, certified=False,
                   category="first_target", failure_reasons="not_a_transition")
        if i:
            previous_request = float(times[assigned[i - 1]]) if i - 1 in assigned else None
            previous_served = (previous_request is not None and targets[i - 1] <= previous_request
                               <= targets[i - 1] + allowance)
            left = int(np.searchsorted(times, targets[i - 1], side="right")) - 1
            right = int(np.searchsorted(times, target + allowance, side="left"))
            bracketed = left >= 0 and right < len(times)
            gap = float(target - targets[i - 1])
            gamma = float(np.diff(times[left:right + 1]).max()) if bracketed else None
            e = previous_request - targets[i - 1] if previous_served else None
            mu = max(2 * gamma, e + L + gamma - gap) if bracketed and previous_served else None
            separation = bool(mu is not None and gap > P + A + gamma + e)
            lateness = bool(mu is not None and allowance >= mu)
            certified = bool(previous_served and bracketed and separation and lateness)
            reasons = []
            if not previous_served:
                reasons.append("previous_target_not_served_by_its_episode")
            if not bracketed:
                reasons.append("record_does_not_bracket_certificate_interval")
            if mu is not None:
                if not separation:
                    reasons.append("separation_inequality_fails")
                if not lateness:
                    reasons.append("lateness_inequality_fails")
            category = ("certified" if certified else "no_previous_service" if not previous_served
                        else "insufficient_record_coverage" if not bracketed
                        else "outside_sufficient_conditions")
            row.update(previous_served=bool(previous_served), previous_lateness_s=e,
                       gap_s=gap, bracketed=bool(bracketed), local_gamma_s=gamma, mu_s=mu,
                       separation_ok=separation, lateness_ok=lateness, certified=certified,
                       category=category, failure_reasons=";".join(reasons))
        rows.append(row)
    return rows


def check_case(times, targets, P, L, A, W, counts, failures, context):
    trace = assigned_gate_trace(times, targets, P, L, A, W)
    accepted, requests = elapsed_time_gate(times, targets, P, L, A, W)
    checks = dict(frozen_gate_equal=np.array_equal(accepted, trace["accepted"])
                  and requests == trace["requests"],
                  independent_supervisor_equal=requests == old.elapsed_requests(times, accepted, P, L, A),
                  assignment_unique=len(set(trace["request_targets"])) == len(requests),
                  episode_unique=len({e["target_id"] for e in trace["episodes"]}) == len(trace["episodes"]),
                  assigned_request_envelope=all(targets[i] <= times[k] <= targets[i] + W + A
                                               for k, i in zip(requests, trace["request_targets"])))
    coverage = transition_coverage(times, targets, trace, P, L, A, W)
    certified = [row for row in coverage if row["certified"]]
    checks["certified_service"] = all(row["served"] and row["assigned_request_s"]
                                     <= row["target_s"] + row["mu_s"] for row in certified)
    counts["cases"] += 1
    counts["certified_transitions"] += len(certified)
    counts["assigned_requests"] += len(requests)
    for name, passed in checks.items():
        counts[name + "_checks"] += 1
        if not passed:
            counts["mismatches"] += 1
            failures.append(dict(context=context, check=name, P=P, L=L, A=A, allowance=W,
                                 times=list(map(float, times)), targets=list(map(float, targets))))
    return trace, coverage


def synthetic_checks(out, smoke=False):
    counts, failures = Counter(), []
    prefix_patterns = list(itertools.product((1, 3), repeat=2 if smoke else 4))
    for P, A, increment, W, offset, gap, intervals in itertools.product(
            range(2 if smoke else 4), range(2 if smoke else 4), (1, 3),
            range(3 if smoke else 7), (0, 1), range(1, 4 if smoke else 9), prefix_patterns):
        L = A + increment
        targets = [P + offset, P + offset + gap]
        times = list(itertools.accumulate(intervals, initial=0))
        times.extend(range(times[-1] + 1, max(times[-1], targets[-1] + W + A + L + 3) + 1))
        check_case(times, targets, P, L, A, W, counts, failures, "exhaustive_two_target")
    exhaustive = dict(counts)
    rng = np.random.default_rng(SEED)
    for case in range(50 if smoke else 5000):
        P, A, W = map(int, (rng.integers(0, 11), rng.integers(0, 11), rng.integers(0, 21)))
        L = A + int(rng.integers(1, 21))
        targets = P + np.cumsum(rng.integers(1, 31, int(rng.integers(2, 9))))
        times = list(itertools.accumulate(map(int, rng.integers(1, 11, 20)), initial=0))
        times.extend(range(times[-1] + 1, max(times[-1], int(targets[-1]) + W + A + L + 3) + 1))
        check_case(times, targets, P, L, A, W, counts, failures, f"seeded_{case}")
    (out / "synthetic_failures.json").write_text(json.dumps(failures, indent=2) + "\n")
    return dict(exhaustive=exhaustive, total=dict(counts), seeded_cases=50 if smoke else 5000)


def recorded_checks(out):
    stamps = pd.to_datetime(pd.read_csv(old.RAW, usecols=["Timestamp"]).Timestamp, utc=True)
    recorded = (stamps - stamps.iloc[0]).dt.total_seconds().to_numpy()
    previous = pd.read_csv(ROOT / "results/isa_eval_r9/recorded_clock.csv")
    rows, summaries, categories, counts, failures = [], [], [], Counter(), []
    for clock, times in (("regular_16s", np.arange(len(recorded)) * 16.), ("recorded", recorded)):
        ticks = [t for b in range(0, int(times[-1] // 16) + 1, 114)
                 for t in (b + 2, b + 40) if t * 16 <= times[-1]]
        targets = 16 * np.asarray(ticks, dtype=float)
        global_gamma = float(np.diff(times).max())
        for W in r9.ALLOWANCES:
            trace, coverage = check_case(times, targets, 32, 600, 64, W, counts, failures,
                                         dict(clock=clock, allowance=W))
            actual_served = sum(row["served"] for row in coverage)
            frozen = previous[(previous.clock == clock) & (previous.arm == "elapsed_time_gate")
                              & (previous.allowance_s == W)].iloc[0]
            if actual_served != frozen.served or len(trace["requests"]) != frozen.requests:
                failures.append(dict(context=dict(clock=clock, allowance=W),
                                     check="r9_assignment_count_reproduction"))
                counts["mismatches"] += 1
            transitions = coverage[1:]
            summary = dict(clock=clock, allowance_s=W, targets=len(targets),
                           transitions=len(transitions), served=actual_served,
                           requests=len(trace["requests"]), extras=len(trace["requests"]) - actual_served,
                           certified=sum(row["certified"] for row in transitions),
                           certified_served=sum(row["certified"] and row["served"] for row in transitions),
                           uncertified=sum(not row["certified"] for row in transitions),
                           uncertified_served=sum(not row["certified"] and row["served"] for row in transitions),
                           previous_service_missing=sum(not row["previous_served"] for row in transitions),
                           record_coverage_missing=sum(not row["bracketed"] for row in transitions),
                           global_gamma_s=global_gamma, global_two_gamma_condition=W >= 2 * global_gamma)
            summaries.append(summary)
            for category in sorted({row["category"] for row in coverage}):
                selected = [row for row in coverage if row["category"] == category]
                categories.append(dict(clock=clock, allowance_s=W, category=category,
                                       targets=len(selected), served=sum(r["served"] for r in selected)))
            rows.extend(dict(clock=clock, allowance_s=W, **row) for row in coverage)
    with gzip.open(out / "recorded_target_coverage.csv.gz", "xt", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    old.csv_write(out / "recorded_coverage_summary.csv", summaries)
    old.csv_write(out / "recorded_coverage_categories.csv", categories)
    (out / "recorded_failures.json").write_text(json.dumps(failures, indent=2) + "\n")
    return dict(arms=len(summaries), samples=len(recorded), checks=dict(counts),
                interpretation="Conservative local finite-record sufficient certificate; not necessary feasibility.")


def saved_examples(out):
    trace = assigned_gate_trace(np.arange(7), [1, 4], 1, 3, 1, 5)
    result = dict(overlapping_windows=dict(targets=[1, 4], allowance=5,
                  requests=trace["requests"], request_target_ids=trace["request_targets"],
                  first_window_contains_both=True),
                  truncated_sampling=dict(times=[0, 1, 2, 3], targets=[1, 10],
                  P=1, L=3, A=1, allowance=2,
                  statement="Prefix gaps bounded by1 do not guarantee a request after the record ends."),
                  selector_overlap=dict(p=2, q=4, windows=[[2, 3, 4, 5], [2, 3, 4, 5]],
                  feasible=r9.selector_feasible(2, 4, [[2, 3, 4, 5], [2, 3, 4, 5]])))
    (out / "precision_examples.json").write_text(json.dumps(result, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "results/isa_review_r10/elapsed")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    paths = [Path(__file__).resolve(), ROOT / "src/aasvr/elapsed_gate.py",
             ROOT / "scripts/98_isa_r9_evaluation.py", ROOT / "scripts/92_isa_r7_controller_demo.py",
             ROOT / "docs/theory/R10_ELAPSED_THEORY.md", old.RAW,
             ROOT / "results/isa_eval_r9/recorded_clock.csv"]
    protocol = ROOT / "docs/theory/R10_RUN_PROTOCOL.md"
    if protocol.exists():
        paths.append(protocol)
    manifest = dict(started_utc=datetime.now(timezone.utc).isoformat(), command=sys.argv,
                    python=platform.python_version(), seed=SEED, smoke=args.smoke,
                    commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                    sha256={str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    start = time.perf_counter()
    result = dict(synthetic=synthetic_checks(args.out, args.smoke))
    if not args.smoke:
        result["recorded"] = recorded_checks(args.out)
    saved_examples(args.out)
    result["elapsed_s"] = time.perf_counter() - start
    result["mismatches"] = (result["synthetic"]["total"].get("mismatches", 0)
                             + result.get("recorded", {}).get("checks", {}).get("mismatches", 0))
    (args.out / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2), flush=True)
    return int(bool(result["mismatches"]))


if __name__ == "__main__":
    raise SystemExit(main())
