"""Matched cooldown sensitivity and restricted-region solver checks; no graphics."""
from __future__ import annotations

import argparse
import hashlib
import importlib
import importlib.metadata
import json
import platform
import random
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from aasvr.finite_age_windows import schedule_certificate, window_gate

old = importlib.import_module("scripts.92_isa_r7_controller_demo")
ROOT = Path(__file__).resolve().parents[1]
CONFIGS = ((2, 4, 3), (2, 4, 6), (5, 2, 3), (2, 1, 4))
COUNTS = (6, 12, 24, 48)
WIDTHS = (2, 4, 8)
SEED = 20261222


def targets(length, p=2, q=38):
    return [tick for base in range(0, length, 3 * q)
            for tick in (base + p, base + p + q) if tick < length]


def clock_arms(times, cooldown):
    """Only cooldown varies; acceptance decisions and index targets are fixed."""
    length = len(times)
    desired = targets(length)
    policies = {}
    for label, compile_age in (("fixed_age_zero_gate", 0), ("age_specific_compiled_gate", 4)):
        cert = schedule_certificate(2, 38, length - 1, desired, compile_age)
        if not cert["feasible"]:
            raise AssertionError("declared nominal target schedule is infeasible")
        accepted = old.acceptance_mask(cert["intervals"], length)
        policies[label] = dict(
            requests=old.elapsed_requests(times, accepted, 32, cooldown, 64),
            acceptance_sha256=hashlib.sha256(accepted.tobytes()).hexdigest())
    reference = old.elapsed_requests(times, np.ones(length), 32, cooldown, 64)
    policies["output_selector"] = dict(requests=sorted(set(reference).intersection(desired)),
                                       acceptance_sha256="accept_all_reference")
    return desired, policies


def cooldown_comparison(out):
    raw = pd.read_csv(old.RAW, usecols=["Timestamp"])
    stamps = pd.to_datetime(raw.Timestamp, utc=True, errors="raise").astype("int64")
    actual = (stamps.to_numpy() - stamps.iloc[0]) / 1e9
    if np.any(np.diff(actual) <= 0):
        raise ValueError("recorded timestamps must be strictly increasing without repair")
    previous = pd.read_csv(ROOT / "results/isa_review_r7/controller/timestamp_sensitivity.csv")
    previous = previous[(previous.scenario == "nft_nominal_timers") & (previous.age == 4)]
    rows, events, comparisons, failures = [], [], [], []
    for clock, times in (("nominal_16s", np.arange(len(actual)) * 16.0), ("recorded", actual)):
        results = {}
        for cooldown in (600, 608):
            desired, policies = clock_arms(times, cooldown)
            desired_set = set(desired)
            for label, policy in policies.items():
                emitted = set(policy["requests"])
                row = dict(clock=clock, interface=label, persistence_s=32, cooldown_s=cooldown,
                           max_age_s=64, p=2, q=38, age=4, samples=len(actual),
                           requested_targets=len(desired), total_requests=len(emitted),
                           exact_row_matches=len(emitted & desired_set),
                           missing_targets=len(desired_set - emitted),
                           extra_requests=len(emitted - desired_set),
                           exact_target_agreement=len(emitted & desired_set) / len(desired),
                           acceptance_sha256=policy["acceptance_sha256"])
                rows.append(row)
                results[cooldown, label] = (emitted, row)
                events.extend(dict(clock=clock, interface=label, cooldown_s=cooldown,
                                   sample=k, elapsed_s=float(times[k]), target=k in desired_set)
                              for k in policy["requests"])
                if clock == "nominal_16s" and policy["requests"] != desired:
                    failures.append(dict(kind="nominal_target_failure", **row))
                if cooldown == 608:
                    saved = previous[(previous.clock == clock) & (previous.interface == label)]
                    fields = ("total_requests", "exact_row_matches", "missing_targets", "extra_requests")
                    if len(saved) != 1 or any(int(saved.iloc[0][field]) != row[field] for field in fields):
                        failures.append(dict(kind="r7_reproduction_failure", **row))
        for label in policies:
            first, row600 = results[600, label]
            second, row608 = results[608, label]
            if row600["acceptance_sha256"] != row608["acceptance_sha256"]:
                raise AssertionError("cooldown comparison changed gate decisions")
            comparisons.append(dict(
                clock=clock, interface=label, requests_only_600=len(first - second),
                requests_only_608=len(second - first),
                targets_gained_600=len((first - second) & desired_set),
                targets_lost_600=len((second - first) & desired_set),
                total_request_delta_600_minus_608=len(first) - len(second),
                match_delta_600_minus_608=row600["exact_row_matches"] - row608["exact_row_matches"],
                extra_delta_600_minus_608=row600["extra_requests"] - row608["extra_requests"],
                agreement_delta_percentage_points=100 * (
                    row600["exact_target_agreement"] - row608["exact_target_agreement"]),
                gained_target_indices=json.dumps(sorted((first - second) & desired_set)),
                lost_target_indices=json.dumps(sorted((second - first) & desired_set))))
    old.csv_write(out / "cooldown_arms.csv", rows)
    old.csv_write(out / "cooldown_pairs.csv", comparisons)
    old.csv_write(out / "cooldown_request_events.csv", events)
    (out / "cooldown_failures.json").write_text(json.dumps(failures, indent=2) + "\n")
    return dict(arms=len(rows), paired_comparisons=len(comparisons), samples=len(actual),
                r7_reproduction_rows=6, mismatches=len(failures),
                interpretation="Fixed observation-index contract and declared demand; not physical deadlines.")


def restricted_cases():
    """Nested windows around multiple three-request blocks; independent witnesses."""
    for p, q, age in CONFIGS:
        # Keep blocks separate even at the largest window width.
        period = 2 * q + max(q + 1, p + 2, age + 2) + max(WIDTHS)
        for N in COUNTS:
            starts = [p + j * period for j in range(N // 3)]
            requests = [start + k * q for start in starts for k in range(3)]
            T = requests[-1] + max(WIDTHS) + age + q
            intervals = [(start - p, max(start + 2 * q - age, start - p)) for start in starts]
            for width in WIDTHS:
                for family in ("multiblock_feasible", "pinned_obstruction"):
                    windows = [set(range(tick, tick + width)) for tick in requests]
                    if family == "pinned_obstruction":
                        index = 3 * (len(starts) // 2)
                        first = requests[index]
                        gap = q - 1 if (p, q, age) == CONFIGS[0] else q + 1
                        windows[index] = {first}
                        windows[index + 1] = {first + gap}
                        if q == 1:
                            windows[index + 2] = set(range(first + 3, first + 3 + width))
                    for permanent in (False, True):
                        yield dict(case=f"p{p}_q{q}_a{age}_n{N}_w{width}_{family}_{int(permanent)}",
                                   p=p, q=q, age=age, T=T, N=N, width=width,
                                   K=sum(map(len, windows)), family=family, permanent=permanent,
                                   windows=[sorted(window) for window in windows],
                                   expected_feasible=family == "multiblock_feasible",
                                   feasible_control_requests=requests,
                                   feasible_control_intervals=intervals)


def execute_gate(case):
    start = time.perf_counter()
    answer = window_gate(case["p"], case["q"], case["T"], case["windows"], case["age"],
                         permanent=case["permanent"])
    return answer, time.perf_counter() - start


def execute_gate_witness(case, gate):
    if gate is None:
        return None
    H = case["T"] + (case["age"] if case["permanent"] else 0)
    accepted = old.acceptance_mask(gate[1], H + 1)
    return old.elapsed_requests(np.arange(H + 1), accepted, case["p"], case["q"],
                                case["age"]) == gate[0]


def scaling_comparison(out):
    cases = list(restricted_cases())
    (out / "restricted_cases.json").write_text(json.dumps(cases, indent=2) + "\n")
    rows, details, failures = [], [], []
    unresolved_by_config = {config: 0 for config in CONFIGS}
    started = time.perf_counter()
    for repeat in range(3):
        ordered = list(enumerate(cases))
        random.Random(SEED + repeat).shuffle(ordered)
        for case_index, case in ordered:
            config = tuple(case[key] for key in ("p", "q", "age"))
            remaining = 900 - (time.perf_counter() - started)
            skip = ("not_run_total_budget" if remaining <= 0 else
                    "not_run_config_cap" if unresolved_by_config[config] >= 3 else None)
            gate_first = (case_index + repeat) % 2 == 0
            if gate_first or skip:
                gate, gate_s = execute_gate(case)
            if skip:
                result = dict(status=skip, requests=None, accepted=None, elapsed_s=0., build_s=0.,
                              solves=0, variables=None, constraints=None, nonzeros=None,
                              matrix_storage_bytes=None)
            else:
                try:
                    result = old.solver_windows(case["p"], case["q"], case["age"], case["T"],
                                                case["windows"], case["permanent"],
                                                limit=min(30., remaining))
                except Exception as error:
                    result = dict(status="error", message=repr(error), requests=None, accepted=None,
                                  elapsed_s=None, build_s=None, solves=None, variables=None,
                                  constraints=None, nonzeros=None, matrix_storage_bytes=None)
                if result["status"] not in ("optimal", "infeasible"):
                    unresolved_by_config[config] += 1
            if not gate_first and not skip:
                gate, gate_s = execute_gate(case)
            requested = None if gate is None else gate[0]
            gate_witness_agrees = execute_gate_witness(case, gate)
            resolved = result["status"] in ("optimal", "infeasible")
            witness_agrees = None
            if result["status"] == "optimal":
                H = case["T"] + (case["age"] if case["permanent"] else 0)
                accepted = np.zeros(H + 1, dtype=bool)
                accepted[result["accepted"]] = True
                witness_agrees = old.elapsed_requests(np.arange(H + 1), accepted,
                                                      *config[:2], config[2]) == result["requests"]
            agreement = resolved and requested == result["requests"]
            family_agrees = (gate is not None) == case["expected_feasible"]
            row = {key: case[key] for key in ("case", "p", "q", "age", "T", "N", "width", "K",
                                               "family", "permanent", "expected_feasible")}
            row.update(repeat=repeat, method_order="gate_first" if gate_first else "milp_first",
                       status=result["status"], resolved=resolved, agreement=agreement,
                       witness_agreement=witness_agrees, family_agreement=family_agrees,
                       windowgate_witness_agreement=gate_witness_agrees,
                       windowgate_s=gate_s, milp_s=result["elapsed_s"], milp_build_s=result["build_s"],
                       milp_solve_s=(result["elapsed_s"] - result["build_s"]
                                     if result["elapsed_s"] is not None else None),
                       milp_solves=result["solves"], variables=result["variables"],
                       constraints=result["constraints"], nonzeros=result["nonzeros"],
                       matrix_storage_bytes=result["matrix_storage_bytes"])
            rows.append(row)
            details.append(dict(case=case["case"], repeat=repeat, windowgate_requests=requested,
                                windowgate_intervals=None if gate is None else gate[1],
                                milp=result))
            if (not family_agrees or gate_witness_agrees is False
                    or (resolved and (not agreement or witness_agrees is False))):
                failures.append(row)
            print(f"repeat={repeat} {case['case']} {result['status']} agree={agreement}", flush=True)
    old.csv_write(out / "restricted_solver_repeats.csv", rows)
    (out / "restricted_solver_solutions.json").write_text(json.dumps(details, indent=2) + "\n")
    (out / "restricted_solver_failures.json").write_text(json.dumps(failures, indent=2) + "\n")
    frame = pd.DataFrame(rows)
    aggregates = []
    for name, group in frame.groupby("case", sort=False):
        successful = group[group.resolved]
        base = {key: group.iloc[0][key] for key in
                ("case", "p", "q", "age", "T", "N", "width", "K", "family", "permanent")}
        base.update(resolved_repeats=len(successful), planned_repeats=3)
        for field in ("windowgate_s", "milp_s", "milp_build_s", "milp_solve_s"):
            values = successful[field]
            base.update({field + "_median": values.median(), field + "_min": values.min(),
                         field + "_max": values.max()})
        aggregates.append(base)
    old.csv_write(out / "restricted_solver_summary.csv", aggregates)
    return dict(unique_cases=len(cases), planned_calls=3 * len(cases), rows=len(rows),
                resolved=int(frame.resolved.sum()), unresolved=int((~frame.resolved).sum()),
                feasible_calls=int((frame.status == "optimal").sum()),
                infeasible_calls=int((frame.status == "infeasible").sum()),
                mismatches=len(failures), elapsed_s=time.perf_counter() - started)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "results/isa_review_r8/controller")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    paths = [Path(__file__), ROOT / "scripts/92_isa_r7_controller_demo.py",
             ROOT / "src/aasvr/finite_age_windows.py", ROOT / "src/aasvr/window_gate.py", old.RAW,
             ROOT / "results/isa_review_r7/controller/timestamp_sensitivity.csv",
             ROOT / "docs/theory/R8_CONTROLLER_METHODS.md", ROOT / "docs/theory/R8_RUN_PROTOCOL.md"]
    metadata = dict(started_utc=datetime.now(timezone.utc).isoformat(), command=sys.argv,
                    seed=SEED, status="running", python=platform.python_version(),
                    platform=platform.platform(), packages={name: importlib.metadata.version(name)
                                                           for name in ("numpy", "pandas", "scipy")},
                    commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                                   text=True).strip(),
                    source_sha256={str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                                   for path in paths})
    manifest = args.out / "manifest.json"
    manifest.write_text(json.dumps(metadata, indent=2) + "\n")
    started = time.perf_counter()
    try:
        summary = dict(cooldown=cooldown_comparison(args.out), scaling=scaling_comparison(args.out))
    except Exception as error:
        metadata.update(status="failed", error=repr(error), elapsed_s=time.perf_counter() - started)
        manifest.write_text(json.dumps(metadata, indent=2) + "\n")
        raise
    metadata.update(status="completed", elapsed_s=time.perf_counter() - started)
    manifest.write_text(json.dumps(metadata, indent=2) + "\n")
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2), flush=True)
    return 1 if (summary["cooldown"]["mismatches"] or summary["scaling"]["mismatches"]
                 or summary["scaling"]["unresolved"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
