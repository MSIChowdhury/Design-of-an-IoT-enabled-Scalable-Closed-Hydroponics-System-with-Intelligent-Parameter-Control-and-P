"""R9 evaluation: ablation, feasible share and elapsed-time gate; no graphics.

Protocol: docs/theory/R9_EVALUATION_PROTOCOL.md.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import platform
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

from aasvr.elapsed_gate import elapsed_time_gate
from aasvr.finite_age_windows import _successor, schedule_certificate, window_gate

old = importlib.import_module("scripts.92_isa_r7_controller_demo")
ROOT = Path(__file__).resolve().parents[1]
SEED = 20261223
AGES, WIDTHS = range(13), range(1, 9)
BASE = dict(p=2, q=4, N=12, G=8)
FAMILIES = {"base": {}, "p5_q2": dict(p=5, q=2), "p2_q1": dict(p=2, q=1), "N6": dict(N=6),
            "N24": dict(N=24), "G4": dict(G=4), "G16": dict(G=16)}
TIMES = dict(p=2, q=4, age=6, G=8, width=4)
COUNTS = (4, 8, 16, 32, 64)
ALLOWANCES = (16, 32, 48, 64, 96, 128)


def nominal(rng, p, q, N, G):
    slack = rng.integers(0, G + 1, N)
    return [int(x) for x in p + np.cumsum(slack) + q * np.arange(N)]


def windows_of(requests, width):
    return [range(u, u + width) for u in requests]


def final_ok(state, p, q, age):
    first, last = state
    return max(last, first - p + age) < last + q


def forward_only(p, q, age, windows):
    """Earliest extending tick, never revised (permanent quiescence)."""
    first = next((t for t in windows[0] if t >= p), None)
    if first is None:
        return None
    state, requests = (first, first), [first]
    for window in windows[1:]:
        for tick in window:
            new = _successor(*state, tick, p, q, age)
            if new is not None:
                break
        else:
            return None
        state = new
        requests.append(tick)
    return requests if final_ok(state, p, q, age) else None


def depth_first(p, q, age, windows, limit):
    """Complete earliest-first search without stored states; (status, requests)."""
    deadline, nodes = time.perf_counter() + limit, 0
    stack = [(1, (t, t), (t, None)) for t in reversed(windows[0]) if t >= p]
    while stack:
        nodes += 1
        if nodes % 1024 == 0 and time.perf_counter() > deadline:
            return "limit", None
        depth, state, path = stack.pop()
        if depth == len(windows):
            if final_ok(state, p, q, age):
                out = []
                while path:
                    out.append(path[0])
                    path = path[1]
                return "optimal", out[::-1]
            continue
        for tick in reversed(windows[depth]):
            new = _successor(*state, tick, p, q, age)
            if new is not None:
                stack.append((depth + 1, new, (tick, path)))
    return "infeasible", None


def selector_feasible(p, q, windows):
    """Subset of the accept-all requests p+jq, one increasing tick per window."""
    last = -1
    for window in windows:
        tick = next((t for t in window if t > last and t >= p and (t - p) % q == 0), None)
        if tick is None:
            return False
        last = tick
    return True


def wilson(k, n, z=1.959963984540054):
    mid, half = (k + z * z / 2) / (n + z * z), z * np.sqrt(k * (n - k) / n + z * z / 4) / (n + z * z)
    return max(0.0, mid - half), min(1.0, mid + half)


def share_family(job):
    name, count = job
    cfg = BASE | FAMILIES[name]
    p, q = cfg["p"], cfg["q"]
    rng = np.random.default_rng([SEED, list(FAMILIES).index(name)])
    gate = np.zeros((count, len(AGES), len(WIDTHS)), dtype=bool)
    greedy, chosen = gate.copy(), np.zeros((count, len(WIDTHS)), dtype=bool)
    errors = 0
    for m in range(count):
        requests = nominal(rng, p, q, cfg["N"], cfg["G"])
        for j, width in enumerate(WIDTHS):
            windows = windows_of(requests, width)
            chosen[m, j] = selector_feasible(p, q, windows)
            for a in AGES:
                T = requests[-1] + width - 1
                answer = window_gate(p, q, T, windows, a, permanent=True)
                quick = forward_only(p, q, a, windows)
                gate[m, a, j], greedy[m, a, j] = answer is not None, quick is not None
                # A completed forward-only answer is a schedule the criterion accepts.
                if quick is not None and not schedule_certificate(p, q, T, quick, a, permanent=True)["feasible"]:
                    errors += 1
    errors += int((greedy & ~gate).sum())
    errors += int((gate[:, 1:] & ~gate[:, :-1]).sum() + (gate[:, :, :-1] & ~gate[:, :, 1:]).sum())
    errors += int((~gate[:, [a for a in AGES if q >= max(p, a) + 1]]).sum())
    errors += int((~chosen[:, q - 1:]).sum()) if q <= len(WIDTHS) else 0
    rows = []
    for a in AGES:
        for j, width in enumerate(WIDTHS):
            k, s, f = (int(x.sum()) for x in (gate[:, a, j], chosen[:, j], greedy[:, a, j]))
            rows.append(dict(family=name, **cfg, age=a, width=width, problems=count, feasible=k,
                             share=k / count, low=wilson(k, count)[0], high=wilson(k, count)[1],
                             selector_feasible=s, selector_share=s / count,
                             selector_low=wilson(s, count)[0], selector_high=wilson(s, count)[1],
                             forward_only=f, missed_by_forward_only=k - f))
    return rows, errors


def feasible_share(out, count, processes):
    with Pool(processes) as pool:
        parts = pool.map(share_family, [(name, count) for name in FAMILIES], chunksize=1)
    old.csv_write(out / "feasible_share.csv", [r for rows, _ in parts for r in rows])
    return dict(families=len(parts), problems_per_family=count, failed_checks=sum(e for _, e in parts))


def running_time(out, per_class, counts, limit):
    p, q, a = TIMES["p"], TIMES["q"], TIMES["age"]
    rng = np.random.default_rng([SEED, 100])
    rows, stopped, mismatches, draws_by_n = [], set(), 0, {}
    for N in counts:
        found, draws = {True: [], False: []}, 0
        while min(map(len, found.values())) < per_class and draws < 20000:
            draws += 1
            windows = windows_of(nominal(rng, p, q, N, TIMES["G"]), TIMES["width"])
            group = found[window_gate(p, q, windows[-1][-1], windows, a, permanent=True) is not None]
            if len(group) < per_class:
                group.append(windows)
        draws_by_n[N] = dict(draws=draws, feasible=len(found[True]), infeasible=len(found[False]))
        timeouts = dict.fromkeys(("windowgate", "depth_first", "integer_program"), 0)
        for feasible, group in found.items():
            for case, windows in enumerate(group):
                T, answers = windows[-1][-1], {}
                for method in timeouts:
                    if method in stopped:
                        continue
                    begin = time.perf_counter()
                    if method == "windowgate":
                        result = window_gate(p, q, T, windows, a, permanent=True)
                        status, answer = ("infeasible", None) if result is None else ("optimal", result[0])
                    elif method == "depth_first":
                        status, answer = depth_first(p, q, a, windows, limit)
                    else:
                        result = old.solver_windows(p, q, a, T, windows, True, limit=limit)
                        status, answer = result["status"], result["requests"]
                    elapsed = time.perf_counter() - begin
                    done = status in ("optimal", "infeasible")
                    timeouts[method] += not done
                    if done:
                        answers[method] = answer
                    rows.append(dict(N=N, case=case, feasible=feasible, method=method, status=status,
                                     completed=done, seconds=elapsed))
                    print(N, feasible, case, method, status, round(elapsed, 4), flush=True)
                mismatches += any(x != answers["windowgate"] for x in answers.values())
        cases = sum(map(len, found.values()))
        stopped |= {m for m, k in timeouts.items() if 2 * k > cases}
    old.csv_write(out / "running_time.csv", rows)
    return dict(rows=len(rows), mismatches=mismatches, draws=draws_by_n, not_run_at_larger_N=sorted(stopped))


def match(targets, requests, allowance):
    """One-to-one matching in time order; returns the lateness of the served targets."""
    late, i = [], 0
    for x in targets:
        while i < len(requests) and requests[i] < x:
            i += 1
        if i < len(requests) and requests[i] <= x + allowance:
            late.append(requests[i] - x)
            i += 1
    return late


def recorded_clock(out):
    raw = pd.read_csv(old.RAW, usecols=["Timestamp"])
    stamps = pd.to_datetime(raw.Timestamp, utc=True, errors="raise").astype("int64")
    recorded = (stamps.to_numpy() - stamps.iloc[0]) / 1e9
    P, L, A, p, q, a, step = 32, 600, 64, 2, 38, 4, 16
    rows, late_rows, errors = [], [], 0
    for clock, times in (("regular_16s", np.arange(len(recorded)) * 16.0), ("recorded", recorded)):
        length, end = len(times), times[-1]
        ticks = [t for b in range(0, int(end // step) + 1, 3 * q) for t in (b + p, b + p + q)
                 if t * step <= end]
        targets = step * np.array(ticks, dtype=float)
        cert = schedule_certificate(p, q, ticks[-1], ticks, a)
        assert cert["feasible"]
        by_index = old.acceptance_mask([iv for iv in cert["intervals"] if iv[0] < length], length)
        by_time = np.zeros(length, dtype=bool)
        for first, last in cert["intervals"]:
            lo, hi = np.searchsorted(times, step * first), np.searchsorted(times, step * last, "right")
            by_time[lo:hi] = True
        fixed = {name: times[old.elapsed_requests(times, mask, P, L, A)]
                 for name, mask in (("index_compiled", by_index), ("time_compiled", by_time))}
        reference = times[old.elapsed_requests(times, np.ones(length), P, L, A)]
        for W in ALLOWANCES:
            arms = dict(fixed)
            accepted, own = elapsed_time_gate(times, targets, P, L, A, W)
            errors += own != old.elapsed_requests(times, accepted, P, L, A)
            arms["elapsed_time_gate"] = times[own]
            # Guarantee (i): each request within [x, x+W+A], no target served twice.
            errors += len(match(targets, times[own], W + A)) != len(own)
            keep = np.zeros(len(reference), dtype=bool)
            for x in targets:
                i = np.searchsorted(reference, x)
                if i < len(reference) and reference[i] <= x + W:
                    keep[i] = True
            arms["output_selector"] = reference[keep]
            i = np.searchsorted(times, targets)
            reachable = int(np.sum((i < length) & (times[np.minimum(i, length - 1)] <= targets + W)))
            for name, requests in arms.items():
                late = match(targets, requests, W)
                rows.append(dict(clock=clock, arm=name, allowance_s=W, targets=len(targets),
                                 reachable=reachable, requests=len(requests), served=len(late),
                                 missed=len(targets) - len(late), extra=len(requests) - len(late),
                                 share=len(late) / len(targets), reachable_share=reachable / len(targets),
                                 median_lateness_s=float(np.median(late)) if late else None,
                                 p95_lateness_s=float(np.quantile(late, .95)) if late else None))
                if clock == "regular_16s" and name != "output_selector":
                    errors += len(late) != len(targets) or len(requests) != len(late)
                if name == "elapsed_time_gate" and W == A:
                    late_rows += [dict(clock=clock, lateness_s=x) for x in late]
    old.csv_write(out / "recorded_clock.csv", rows)
    old.csv_write(out / "elapsed_gate_lateness.csv", late_rows)
    return dict(rows=len(rows), samples=len(recorded), failed_checks=errors)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "results/isa_eval_r9")
    parser.add_argument("--smoke", action="store_true", help="reduced sizes; not for reported results")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    sources = [Path(__file__), ROOT / "src/aasvr/elapsed_gate.py", ROOT / "src/aasvr/finite_age_windows.py",
               ROOT / "scripts/92_isa_r7_controller_demo.py", ROOT / "docs/theory/R9_EVALUATION_PROTOCOL.md", old.RAW]
    summary = dict(seed=SEED, smoke=args.smoke, python=platform.python_version(), command=sys.argv,
                   commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                   sha256={str(x.relative_to(ROOT)): hashlib.sha256(x.read_bytes()).hexdigest() for x in sources})
    begin = time.perf_counter()
    # Timing first, before the parallel part, so that it has the machine to itself.
    summary["running_time"] = running_time(args.out, *((2, (4, 8), 2.0) if args.smoke else (10, COUNTS, 30.0)))
    summary["feasible_share"] = feasible_share(args.out, 20 if args.smoke else 1000, 7)
    summary["recorded_clock"] = recorded_clock(args.out)
    summary["elapsed_s"] = time.perf_counter() - begin
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    return int(bool(summary["running_time"]["mismatches"] or summary["feasible_share"]["failed_checks"]
                    or summary["recorded_clock"]["failed_checks"]))


if __name__ == "__main__":
    raise SystemExit(main())
