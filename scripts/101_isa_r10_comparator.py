"""R10 matched-lateness recorded-clock comparison; numerical outputs only."""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import importlib
import importlib.metadata
import json
import platform
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from aasvr.elapsed_gate import elapsed_time_gate
from aasvr.finite_age_windows import schedule_certificate

r9 = importlib.import_module("scripts.98_isa_r9_evaluation")
ROOT = Path(__file__).resolve().parents[1]
P, L, A = 32, 600, 64


def predetermined_mask(times, targets, persistence, allowance):
    """Inclusive union of fixed per-target intervals; no supervisor feedback."""
    accepted = np.zeros(len(times), dtype=bool)
    for target in targets:
        first = np.searchsorted(times, target - persistence)
        last = np.searchsorted(times, target + allowance, side="right")
        accepted[first:last] = True
    return accepted


def matched_target_indices(targets, requests, allowance):
    """One-to-one chronological matching, exactly the frozen R9 metric."""
    matched, i = {}, 0
    for target_index, target in enumerate(targets):
        while i < len(requests) and requests[i] < target:
            i += 1
        if i < len(requests) and requests[i] <= target + allowance:
            matched[target_index] = i
            i += 1
    return matched


def target_plan(end):
    ticks = [tick for base in range(0, int(end // 16) + 1, 114)
             for tick in (base + 2, base + 40) if tick * 16 <= end]
    return ticks, 16 * np.array(ticks, dtype=float)


def compiled_policies(times, ticks):
    certificate = schedule_certificate(2, 38, ticks[-1], ticks, 4)
    if not certificate["feasible"]:
        raise AssertionError("The frozen nominal target plan must be feasible")
    by_index = r9.old.acceptance_mask(
        [iv for iv in certificate["intervals"] if iv[0] < len(times)], len(times))
    by_time = np.zeros(len(times), dtype=bool)
    for first, last in certificate["intervals"]:
        by_time[np.searchsorted(times, 16 * first):
                np.searchsorted(times, 16 * last, side="right")] = True
    return {name: (mask, r9.old.elapsed_requests(times, mask, P, L, A))
            for name, mask in (("index_compiled", by_index), ("time_compiled", by_time))}


def evaluate_arm(clock, name, times, targets, allowance, accepted, indices):
    requests = times[indices]
    matched = matched_target_indices(targets, requests, allowance)
    reverse = {request: target for target, request in matched.items()}
    first_sample = np.searchsorted(times, targets)
    covered = ((first_sample < len(times)) &
               (times[np.minimum(first_sample, len(times) - 1)] <= targets + allowance))
    if not all(covered[list(matched)]):
        raise AssertionError("A served target must contain an observed sample")
    lateness = [float(requests[j] - targets[i]) for i, j in matched.items()]
    context = dict(clock=clock, arm=name, allowance_s=allowance)
    row = dict(**context, targets=len(targets), reachable=int(covered.sum()),
               requests=len(indices), served=len(matched), missed=len(targets) - len(matched),
               extra=len(indices) - len(matched), share=len(matched) / len(targets),
               reachable_share=float(covered.mean()),
               median_lateness_s=float(np.median(lateness)) if lateness else None,
               p95_lateness_s=float(np.quantile(lateness, .95)) if lateness else None,
               without_sample=int((~covered).sum()),
               missed_despite_sample=int(covered.sum()) - len(matched),
               service_given_sample=len(matched) / int(covered.sum()) if covered.any() else None,
               windows_fully_observed=int(np.sum(targets + allowance <= times[-1])),
               accepted_samples=int(accepted.sum()),
               acceptance_sha256=hashlib.sha256(accepted.tobytes()).hexdigest())
    target_rows = []
    for i, target in enumerate(targets):
        request = matched.get(i)
        sample = None if request is None else int(indices[request])
        target_rows.append(dict(**context, target_id=i, target_s=float(target),
                                deadline_s=float(target + allowance),
                                sample_available=bool(covered[i]),
                                window_fully_observed=bool(target + allowance <= times[-1]),
                                served=request is not None, request_sample=sample,
                                request_s=None if sample is None else float(times[sample]),
                                lateness_s=None if sample is None else float(times[sample] - target)))
    request_rows = [dict(**context, request_id=j, request_sample=int(sample),
                         request_s=float(times[sample]), matched_target_id=reverse.get(j),
                         extra=j not in reverse) for j, sample in enumerate(indices)]
    return row, target_rows, request_rows, matched


def write_gzip_csv(path, rows):
    with gzip.open(path, "xt", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def run(out):
    raw = pd.read_csv(r9.old.RAW, usecols=["Timestamp"])
    stamps = pd.to_datetime(raw.Timestamp, utc=True, errors="raise").astype("int64")
    recorded = (stamps.to_numpy() - stamps.iloc[0]) / 1e9
    if len(recorded) != 121244 or np.any(np.diff(recorded) <= 0):
        raise ValueError("Expected original 121,244 strictly increasing timestamps without repair")
    frozen = pd.read_csv(ROOT / "results/isa_eval_r9/recorded_clock.csv")
    summaries, target_rows, request_rows, paired, failures = [], [], [], [], []
    reproduced = 0
    for clock, times in (("regular_16s", np.arange(len(recorded)) * 16.), ("recorded", recorded)):
        ticks, targets = target_plan(times[-1])
        fixed = compiled_policies(times, ticks)
        all_accepted = np.ones(len(times), dtype=bool)
        reference_indices = np.array(r9.old.elapsed_requests(times, all_accepted, P, L, A))
        reference = times[reference_indices]
        for allowance in r9.ALLOWANCES:
            arms = dict(fixed)
            accepted, own = elapsed_time_gate(times, targets, P, L, A, allowance)
            if own != r9.old.elapsed_requests(times, accepted, P, L, A):
                failures.append(dict(kind="elapsed_gate_replay", clock=clock, allowance=allowance))
            arms["elapsed_time_gate"] = accepted, own
            keep = np.zeros(len(reference), dtype=bool)
            for target in targets:
                j = np.searchsorted(reference, target)
                if j < len(reference) and reference[j] <= target + allowance:
                    keep[j] = True
            arms["output_selector"] = all_accepted, reference_indices[keep].tolist()
            accepted = predetermined_mask(times, targets, P, allowance)
            arms["predetermined_lateness_gate"] = accepted, r9.old.elapsed_requests(times, accepted, P, L, A)
            assignments, arm_rows = {}, {}
            for name, (mask, indices) in arms.items():
                row, targets_one, requests_one, assignment = evaluate_arm(
                    clock, name, times, targets, allowance, mask, indices)
                summaries.append(row)
                target_rows.extend(targets_one)
                request_rows.extend(requests_one)
                assignments[name], arm_rows[name] = assignment, row
                expected_lateness = r9.match(targets, times[indices], allowance)
                actual_lateness = [times[indices[j]] - targets[i] for i, j in assignment.items()]
                if actual_lateness != expected_lateness:
                    failures.append(dict(kind="matching_changed", clock=clock, arm=name, allowance=allowance))
                if clock == "regular_16s" and (row["served"] != len(targets) or row["extra"]):
                    failures.append(dict(kind="nominal_failure", **row))
                if name != "predetermined_lateness_gate":
                    saved = frozen[(frozen.clock == clock) & (frozen.arm == name) &
                                   (frozen.allowance_s == allowance)]
                    agreement = len(saved) == 1 and all(
                        np.isclose(row[field], saved.iloc[0][field], rtol=1e-12, atol=1e-12,
                                   equal_nan=True)
                        for field in frozen.columns if field not in ("clock", "arm"))
                    reproduced += agreement
                    if not agreement:
                        failures.append(dict(kind="r9_reproduction", **row))
            feedback = set(assignments["elapsed_time_gate"])
            predetermined = set(assignments["predetermined_lateness_gate"])
            f, d = arm_rows["elapsed_time_gate"], arm_rows["predetermined_lateness_gate"]
            paired.append(dict(clock=clock, allowance_s=allowance, targets=len(targets),
                               sample_covered=f["reachable"], both_served=len(feedback & predetermined),
                               only_feedback=len(feedback - predetermined),
                               only_predetermined=len(predetermined - feedback),
                               neither_served=len(targets) - len(feedback | predetermined),
                               service_difference_feedback_minus_fixed=f["served"] - d["served"],
                               extra_difference_feedback_minus_fixed=f["extra"] - d["extra"],
                               overall_difference_percentage_points=100 * (f["share"] - d["share"]),
                               only_feedback_target_ids=json.dumps(sorted(feedback - predetermined)),
                               only_fixed_target_ids=json.dumps(sorted(predetermined - feedback))))
    r9.old.csv_write(out / "arm_summary.csv", summaries)
    r9.old.csv_write(out / "feedback_fixed_pairs.csv", paired)
    write_gzip_csv(out / "target_records.csv.gz", target_rows)
    write_gzip_csv(out / "request_events.csv.gz", request_rows)
    (out / "failures.json").write_text(json.dumps(failures, indent=2) + "\n")
    return dict(arms=len(summaries), r9_rows_reproduced=int(reproduced),
                paired_rows=len(paired), samples=len(recorded), target_record_rows=len(target_rows),
                request_event_rows=len(request_rows), mismatches=len(failures))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "results/isa_review_r10/comparison")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    sources = [Path(__file__).resolve(), ROOT / "scripts/98_isa_r9_evaluation.py",
               ROOT / "scripts/92_isa_r7_controller_demo.py", ROOT / "src/aasvr/elapsed_gate.py",
               ROOT / "src/aasvr/finite_age_windows.py", r9.old.RAW,
               ROOT / "results/isa_eval_r9/recorded_clock.csv",
               ROOT / "docs/theory/R10_COMPARISON_METHODS.md", ROOT / "docs/theory/R10_RUN_PROTOCOL.md"]
    manifest = dict(started_utc=datetime.now(timezone.utc).isoformat(), command=sys.argv,
                    commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                    status="running", python=platform.python_version(), platform=platform.platform(),
                    packages={name: importlib.metadata.version(name) for name in ("numpy", "pandas")},
                    source_sha256={str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                                   for path in sources},
                    parameters=dict(P=P, L=L, A=A, allowances=list(r9.ALLOWANCES),
                                    clocks=["regular_16s", "recorded"], arms=5),
                    interpretation="Sample-only software comparison on declared sustained demand; no physical validation")
    manifest_path = args.out / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    begin = time.perf_counter()
    try:
        summary = run(args.out)
    except Exception as error:
        manifest.update(status="failed", error=repr(error), elapsed_s=time.perf_counter() - begin)
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
        raise
    manifest.update(status="completed", elapsed_s=time.perf_counter() - begin)
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2), flush=True)
    return int(bool(summary["mismatches"] or summary["r9_rows_reproduced"] != 48))


if __name__ == "__main__":
    raise SystemExit(main())
