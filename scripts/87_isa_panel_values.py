"""Export analytical values and worked examples for r6; never render figures."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import platform
import subprocess
import time
from pathlib import Path

import numpy as np

from aasvr.finite_age_windows import realize_requests, schedule_certificate, window_gate
from aasvr.reanalysis import Timing, authorize, directions, hold_estimate

ROOT = Path(__file__).resolve().parents[1]


def serializable(value):
    if isinstance(value, float) and not math.isfinite(value):
        return "unbounded" if value == math.inf else None
    if isinstance(value, dict):
        return {str(k): serializable(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [serializable(v) for v in value]
    return value


def write_csv(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def capacity(p, q, D, B, n):
    """Age-zero guaranteed count, with the manuscript's request-clock comparator."""
    d = (D + q - 1) // q
    rho = max(1, (p + 2 + q - 1) // q - 1)
    m = max(d, B + rho)
    if B == 0:
        upstream = output = 0
    elif B >= d:
        upstream = output = n
    else:
        upstream = B * (n // m) + min(n % m, B)
        output = B * (n // d) + min(n % d, B)
    return dict(d=d, rho=rho, m=m, upstream=upstream, output=output,
                placement_cost=output - upstream)


def timeline(name, p, q, age, T, intervals, wanted, *, values=None, trace_kind="witness"):
    """Use the existing hold/timer routines, including an all-refuse terminal tail."""
    stop = T + age + q + p + 2
    times = np.arange(stop + 1)
    accepted = np.zeros(stop + 1, dtype=bool)
    for first, last in intervals:
        accepted[first:last + 1] = True
    signal = np.zeros(stop + 1) if values is None else np.asarray(values, dtype=float)
    estimate, source_age = hold_estimate(times, signal, accepted, max_gap=np.inf)
    eligible = source_age <= age
    action = authorize(times, estimate, eligible, 1.0, 2.0,
                       Timing(persistence=p, cooldown=q, max_gap=np.inf, max_age=age),
                       allowed_directions=(1,))
    demand = np.where(eligible, directions(estimate, 1.0, 2.0), 0)
    demand = np.where(demand == 1, 1, 0)
    since, previous, next_allowed, source = None, 0, 0, None
    rows = []
    for k in range(stop + 1):
        if accepted[k]:
            source = k
        if not demand[k]:
            since = None
        elif not previous:
            since = k
        rows.append(dict(example=name, trace_kind=trace_kind, p=p, q=q, a=age,
                         horizon=T, tick=k, inside_contract=k <= T,
                         desired_request=k in wanted, accepted=bool(accepted[k]),
                         source_tick=source, source_age=None if source is None else k - source,
                         source_valid=bool(eligible[k]), demand=int(demand[k]),
                         run_start=since, persistence_elapsed=None if since is None else k - since,
                         next_allowed_before_tick=next_allowed, request=bool(action[k])))
        if action[k]:
            next_allowed = k + q
        previous = demand[k]
    return rows


def export(output):
    if output.exists() and any(output.iterdir()):
        raise FileExistsError(f"Refusing to overwrite existing results: {output}")
    output.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    region = []
    for p in range(9):
        for q in range(1, 51):
            for age in range(81):
                region.append(dict(p=p, q=q, a=age,
                                   all_compatible_schedules_realizable=q >= max(p, age) + 1,
                                   minimum_completed_request_block=max(1, 1 + (age - p) // q),
                                   isolated_source_forced_requests=(
                                       0 if age < p else 1 + (age - p) // q)))
    write_csv(output / "design_regions.csv", region)

    gaps = [dict(p=p, q=q, gap=gap, minimum_reset_gap=max(q + 1, p + 2),
                 allowed=gap == q or gap >= max(q + 1, p + 2))
            for p in (0, 1, 2, 4, 8) for q in (1, 2, 4, 8, 38) for gap in range(51)]
    write_csv(output / "zero_age_gap_values.csv", gaps)
    counts = []
    for name, p, q, D, B in (("binding", 2, 1, 5, 3),
                             ("equal_capacity", 2, 1, 5, 2),
                             ("long_cooldown", 2, 38, 190, 3)):
        for n in range(121):
            counts.append(dict(example=name, p=p, q=q, a=0, D=D, B=B, n=n,
                               **capacity(p, q, D, B, n)))
    write_csv(output / "count_staircases.csv", counts)

    cases = [
        ("same_gaps_feasible", 2, 4, 6, 20, [2, 6, 12, 16], False),
        ("same_gaps_infeasible", 2, 4, 6, 20, [2, 8, 12, 16], False),
        ("specific_repair", 2, 4, 4, 20, [2, 8, 12, 16], True),
        ("universal_age_setting", 2, 4, 3, 20, [2, 8, 12, 16], True),
        ("finite_horizon_hides_request", 2, 1, 4, 2, [2], False),
        ("permanent_contract_rejects", 2, 1, 4, 2, [2], True),
        ("longer_horizon_rejects", 2, 1, 4, 3, [2], False),
        ("zero_persistence", 0, 4, 2, 10, [0, 4, 10], True),
        ("nft_nominal_substitution", 2, 38, 4, 45, [2, 40], True),
        ("chamber_replay_forced_burst", 2, 1, 4, 8, [2, 3, 4], True),
    ]
    certificates, traces = [], []
    for name, p, q, age, T, requests, permanent in cases:
        cert = schedule_certificate(p, q, T, requests, age=age, permanent=permanent)
        certificates.append(dict(example=name, p=p, q=q, a=age, T=T,
                                 requests=requests, permanent=permanent, certificate=cert))
        intervals = realize_requests(p, q, T, requests, age=age, permanent=permanent)
        if intervals is not None:
            traces.extend(timeline(name, p, q, age, T, intervals, requests))
        elif name in {"same_gaps_infeasible", "permanent_contract_rejects",
                      "longer_horizon_rejects"}:
            traces.extend(timeline(name, p, q, age, T, [(0, 0)], requests,
                                   trace_kind="forced_prefix_only"))
    (output / "schedule_certificates.json").write_text(
        json.dumps(serializable(certificates), indent=2, allow_nan=False) + "\n")
    write_csv(output / "worked_timing_values.csv", traces)

    repair = []
    for age in range(13):
        intervals = realize_requests(2, 4, 20, [2, 8, 12, 16], age=age, permanent=True)
        repair.append(dict(p=2, q=4, a=age, T=20, permanent=True,
                           specific_schedule_feasible=intervals is not None,
                           all_compatible_schedules_realizable=4 >= max(2, age) + 1))
    write_csv(output / "source_age_repair.csv", repair)

    windows = [
        (f"zero_age_lateness_{late}", 2, 1, 0, 11,
         [{2}, {3}, {7}, set(range(9, 10 + late))]) for late in (0, 1, 2)
    ]
    windows.append(("finite_age_choice", 2, 4, 6, 20, [{2}, {6, 8}, {12}, {16}]))
    window_rows, window_solutions = [], []
    for name, p, q, age, T, allowed in windows:
        result = window_gate(p, q, T, allowed, age=age, permanent=True)
        window_solutions.append(dict(example=name, p=p, q=q, a=age, T=T, permanent=True,
                                     windows=[sorted(w) for w in allowed], solution=result))
        for i, window in enumerate(allowed):
            for tick in sorted(window):
                restricted = [set(w) for w in allowed]
                restricted[i] = {tick}
                supported = window_gate(p, q, T, restricted, age=age, permanent=True)
                window_rows.append(dict(example=name, target=i + 1, tick=tick,
                                        globally_supported=supported is not None,
                                        selected=result is not None and result[0][i] == tick))
    write_csv(output / "window_candidates.csv", window_rows)
    (output / "window_solutions.json").write_text(
        json.dumps(serializable(window_solutions), indent=2, allow_nan=False) + "\n")

    # The panel's proposed per-window dominance fails when demand shifts phase.
    p, q, age, T = 2, 4, 0, 12
    stop = T + age + q + p + 2
    varying = np.zeros(stop + 1)
    varying[:3] = 1.5
    counter = timeline("sustained_demand", p, q, age, T, [(0, T)], [])
    counter += timeline("delayed_demand", p, q, age, T, [(0, T)], [], values=varying)
    write_csv(output / "changing_demand_counterexample.csv", counter)
    request5 = {name: sum(r["request"] for r in counter if r["example"] == name
                         and r["tick"] == 5) for name in ("sustained_demand", "delayed_demand")}
    assert request5 == {"sustained_demand": 0, "delayed_demand": 1}
    assert [r["a"] for r in repair if r["specific_schedule_feasible"]] == list(range(5))
    assert capacity(2, 1, 5, 3, 12)["upstream"] == 6
    assert capacity(2, 1, 5, 3, 12)["output"] == 8
    sources = [Path(__file__), ROOT / "src/aasvr/finite_age_windows.py",
               ROOT / "src/aasvr/reanalysis.py", ROOT / "docs/theory/R6_RUN_PROTOCOL.md"]
    summary = dict(kind="analytical_formula_values_and_worked_examples",
                   empirical_validation=False, plot_files_created=0,
                   design_region_rows=len(region), gap_rows=len(gaps), count_rows=len(counts),
                   timing_rows=len(traces), window_candidate_rows=len(window_rows),
                   repair_maximum_age=4, universal_maximum_age=3,
                   counterexample_window=[5, 5], counterexample_counts=request5,
                   python=platform.python_version(), numpy=np.__version__,
                   git_revision=subprocess.check_output(
                       ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                   source_sha256={str(f.relative_to(ROOT)): hashlib.sha256(f.read_bytes()).hexdigest()
                                  for f in sources}, elapsed_seconds=time.perf_counter() - started)
    (output / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "results/isa_panel_r6/analytical")
    export(parser.parse_args().output)
