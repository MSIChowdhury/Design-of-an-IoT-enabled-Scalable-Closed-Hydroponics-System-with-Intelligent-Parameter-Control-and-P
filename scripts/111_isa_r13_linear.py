"""R13 threshold compiler checks and paired timings; no paper or graphics output."""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib
import itertools
import json
import platform
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

from aasvr.finite_age_windows import window_gate as quadratic
from aasvr.linear_window_gate import window_gate as linear

panel = importlib.import_module("scripts.85_isa_panel_verification")
solver = importlib.import_module("scripts.92_isa_r7_controller_demo")
restricted = importlib.import_module("scripts.95_isa_r8_controller")
r9 = importlib.import_module("scripts.98_isa_r9_evaluation")
ROOT = Path(__file__).resolve().parents[1]
SEED = 20261223


def check_case(record, p, q, age, T, windows, family, permanent, oracle=None):
    context = dict(p=p, q=q, age=age, T=T, windows=windows, permanent=permanent)
    answer = linear(p, q, T, windows, age, permanent=permanent)
    old = quadratic(p, q, T, windows, age, permanent=permanent)
    category = family + ("_permanent" if permanent else "_finite")
    record.check(category + "_quadratic", answer, old, context)
    if oracle is not None:
        expected = panel.window_expected(oracle, windows)
        record.check(category + "_acceptance_oracle", None if answer is None else answer[0],
                     expected, context)
    if answer is not None:
        requests, intervals = answer
        word = panel.word_from_intervals(intervals, T)
        actual = panel.scalar_requests(p, q, age, T, word)
        if not permanent:
            actual &= (1 << (T + 1)) - 1
        record.check(category + "_scalar_witness", actual, sum(1 << t for t in requests), context)
    return answer


def small_checks(record, smoke):
    counts = {"exhaustive_per_contract": 0, "seeded_per_contract": 0}
    for p, q, age, T in itertools.product(range(2 if smoke else 3),
                                         range(1, 3 if smoke else 4),
                                         range(2 if smoke else 4),
                                         range(3 if smoke else 4)):
        subsets = [panel.ticks(word) for word in range(1 << (T + 1))]
        for N in range(3 if smoke else 4):
            for windows in itertools.product(subsets, repeat=N):
                counts["exhaustive_per_contract"] += 1
                for permanent, oracle in zip((False, True), panel.oracle_schedules(p, q, age, T)):
                    check_case(record, p, q, age, T, windows, "exhaustive", permanent, oracle)
    print("exhaustive windows complete", counts["exhaustive_per_contract"], flush=True)
    rng = random.Random(panel.SEED)
    for i in range(200 if smoke else 20000):
        p, q, age, T = rng.randrange(5), rng.randrange(1, 6), rng.randrange(8), rng.randrange(12)
        possible = panel.oracle_schedules(p, q, age, T)[0]
        if i % 2 == 0:
            candidates = [panel.ticks(w) for w in sorted(possible) if 0 < w.bit_count() <= 5]
            chosen = rng.choice(candidates) if candidates else ()
            windows = [tuple(sorted({t, *rng.sample(range(T + 1), rng.randrange(
                min(4, T + 1) + 1))})) for t in chosen]
        else:
            windows = [tuple(sorted(rng.sample(range(T + 1), rng.randrange(
                min(5, T + 1) + 1)))) for _ in range(rng.randrange(6))]
        counts["seeded_per_contract"] += 1
        for permanent, oracle in zip((False, True), panel.oracle_schedules(p, q, age, T)):
            check_case(record, p, q, age, T, windows, "seeded", permanent, oracle)
    print("seeded windows complete", counts["seeded_per_contract"], flush=True)
    return counts


def larger_checks(record, out, smoke):
    rng = random.Random(SEED)
    rows = []
    for i in range(80 if smoke else 4000):
        p, q, age = restricted.CONFIGS[i % 4] if i % 5 else (
            rng.randrange(9), rng.randrange(1, 10), rng.randrange(20))
        T = rng.randrange(20, 151)
        if i % 2 == 0:
            word = sum((rng.randrange(4) == 0) << t for t in range(T + 1))
            requests = panel.ticks(panel.scalar_requests(p, q, age, T, word)
                                   & ((1 << (T + 1)) - 1))
            windows = [list({t, *rng.sample(range(T + 1), rng.randrange(9))})
                       for t in requests]
        else:
            windows = [rng.sample(range(T + 1), rng.randrange(13))
                       for _ in range(rng.randrange(1, 17))]
        for permanent in (False, True):
            answer = check_case(record, p, q, age, T, windows, "larger", permanent)
            rows.append(dict(case=i, p=p, q=q, age=age, T=T, N=len(windows),
                             K=sum(map(len, windows)), permanent=permanent,
                             feasible=answer is not None))
    panel.write_csv(out / "larger_cases.csv", rows)
    print("larger windows complete", len(rows), flush=True)
    return len(rows) // 2


def archived_solver_checks(record, out, smoke):
    rows = []
    r7 = json.loads((ROOT / "results/isa_review_r7/controller/solver_cases.json").read_text())
    r8_cases = {c["case"]: c for c in json.loads((ROOT /
                "results/isa_review_r8/controller/restricted_cases.json").read_text())}
    r8_solutions = json.loads((ROOT /
        "results/isa_review_r8/controller/restricted_solver_solutions.json").read_text())
    cases = [("r7", c, c["milp"]) for c in r7]
    cases += [("r8", r8_cases[c["case"]], c["milp"])
              for c in r8_solutions if c["repeat"] == 0]
    if smoke:
        cases = cases[:24] + cases[-8:]
    for family, c, saved in cases:
        args = [c[k] for k in ("p", "q", "age", "T", "windows")]
        answer = check_case(record, *args, "archived_" + family, c["permanent"])
        record.check("archived_solver_status", saved["status"] in ("optimal", "infeasible"),
                     True, dict(family=family, case=c["case"]))
        record.check("archived_solver_lexicographic", None if answer is None else answer[0],
                     saved["requests"], dict(family=family, case=c["case"]))
        rows.append(dict(family=family, case=c["case"], permanent=c["permanent"],
                         feasible=answer is not None, status=saved["status"]))
    panel.write_csv(out / "archived_solver_checks.csv", rows)
    return len(rows)


def r9_cases():
    """Reconstruct the original 81 accepted case instances using its frozen RNG."""
    rng = np.random.default_rng([r9.SEED, 100])
    for N in r9.COUNTS:
        found, draws = {True: [], False: []}, 0
        while min(map(len, found.values())) < 10 and draws < 20000:
            draws += 1
            windows = r9.windows_of(r9.nominal(rng, 2, 4, N, 8), 4)
            answer = quadratic(2, 4, windows[-1][-1], windows, 6, permanent=True)
            if len(found[answer is not None]) < 10:
                found[answer is not None].append(windows)
        for feasible, windows_list in found.items():
            for i, windows in enumerate(windows_list):
                yield dict(case=f"r9_{N}_{int(feasible)}_{i}", N=N, index=i, feasible=feasible,
                           p=2, q=4, age=6, T=windows[-1][-1], permanent=True,
                           windows=[list(w) for w in windows], draws=draws)


def r9_solver_checks(record, out, smoke):
    with (ROOT / "results/isa_eval_r9/running_time.csv").open() as stream:
        saved_rows = [r for r in csv.DictReader(stream) if r["method"] == "integer_program"]
    saved = {(int(r["N"]), r["feasible"] == "True", int(r["case"])): r for r in saved_rows}
    cases = list(itertools.islice(r9_cases(), 4)) if smoke else list(r9_cases())
    rows = []
    begin = time.perf_counter()
    for case in cases:
        record.check("r9_reconstructed_case", (case["N"], case["feasible"], case["index"]) in saved,
                     True, case)
        answer = check_case(record, 2, 4, 6, case["T"], case["windows"], "r9_rebuilt", True)
        remaining = 180 - (time.perf_counter() - begin)
        result = (solver.solver_windows(2, 4, 6, case["T"], case["windows"], True,
                                       limit=min(30., remaining)) if remaining > 0 else
                  dict(status="not_run_total_budget", requests=None, elapsed_s=0.))
        resolved = result["status"] in ("optimal", "infeasible")
        if resolved:
            record.check("r9_fresh_solver_lexicographic", None if answer is None else answer[0],
                         result["requests"], case)
        rows.append({**case, "status": result["status"], "resolved": resolved,
                     "linear_requests": None if answer is None else answer[0], "milp": result})
    (out / "r9_solver_cases.json").write_text(json.dumps(rows, indent=2) + "\n")
    return dict(cases=len(rows), resolved=sum(r["resolved"] for r in rows),
                unresolved=sum(not r["resolved"] for r in rows),
                elapsed_s=time.perf_counter() - begin)


def timing_cases(smoke):
    yield from itertools.islice(restricted.restricted_cases(), 8 if smoke else None)
    for p, q, age in restricted.CONFIGS:
        for N, width in itertools.product((12,) if smoke else (12, 48, 192), (4, 16)):
            for family in ("continuous_feasible", "late_obstruction"):
                windows = [list(range(p + i * q, p + i * q + width)) for i in range(N)]
                T = windows[-1][-1] + age + q + p
                if family == "late_obstruction":
                    windows[-1] = [0]
                for permanent in (False, True):
                    yield dict(case=f"{family}_{p}_{q}_{age}_{N}_{width}_{int(permanent)}",
                               p=p, q=q, age=age, T=T, N=N, width=width,
                               K=sum(map(len, windows)), family=family, permanent=permanent,
                               windows=windows)


def timings(record, out, smoke):
    cases = list(timing_cases(smoke))
    repeats = 2 if smoke else 5
    rows, summary = [], []
    begin = time.perf_counter()
    for index, c in enumerate(cases):
        kwargs = dict(p=c["p"], q=c["q"], T=c["T"], windows=c["windows"],
                      age=c["age"], permanent=c["permanent"])
        measured = {"linear": [], "quadratic": []}
        # Warm both APIs and check identical complete outputs before timing.
        warmed = time.perf_counter() - begin <= 180
        expected = quadratic(**kwargs) if warmed else None
        if warmed:
            record.check("timing_warmup_exact", linear(**kwargs), expected, c)
        for repeat in range(repeats if warmed else 0):
            if time.perf_counter() - begin > 180:
                break
            methods = (("linear", linear), ("quadratic", quadratic))
            if (index + repeat) % 2:
                methods = methods[::-1]
            for name, method in methods:
                start = time.perf_counter()
                answer = method(**kwargs)
                elapsed = time.perf_counter() - start
                measured[name].append(elapsed)
                record.check("timing_exact_output", answer, expected,
                             dict(case=c["case"], method=name, repeat=repeat))
                rows.append(dict(case=c["case"], method=name, repeat=repeat, seconds=elapsed))
        row = {k: c[k] for k in ("case", "p", "q", "age", "T", "N", "K", "width",
                                  "family", "permanent")}
        row.update(feasible=expected is not None if warmed else None, planned_repeats=repeats,
                   completed_repeats=len(measured["linear"]),
                   status="complete" if len(measured["linear"]) == repeats else "total_budget")
        for name, values in measured.items():
            for label, operation in (("median", statistics.median), ("min", min), ("max", max)):
                row[f"{name}_{label}_s"] = operation(values) if values else None
        row["median_speedup"] = (row["quadratic_median_s"] / row["linear_median_s"]
                                 if measured["linear"] else None)
        summary.append(row)
    panel.write_csv(out / "timing_repeats.csv", rows)
    panel.write_csv(out / "timing_summary.csv", summary)
    print("timing stage complete", len(rows), "calls", flush=True)
    return dict(cases=len(cases), timed_calls=len(rows), planned_calls=2 * repeats * len(cases),
                elapsed_s=time.perf_counter() - begin,
                note="Both public APIs include validation, normalization and compact witness output.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "results/isa_review_r13/linear")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    inputs = ["src/aasvr/linear_window_gate.py", "src/aasvr/finite_age_windows.py",
              "src/aasvr/window_gate.py", "scripts/111_isa_r13_linear.py",
              "scripts/85_isa_panel_verification.py", "scripts/92_isa_r7_controller_demo.py",
              "scripts/95_isa_r8_controller.py", "scripts/98_isa_r9_evaluation.py",
              "results/isa_review_r7/controller/solver_cases.json",
              "results/isa_review_r8/controller/restricted_cases.json",
              "results/isa_review_r8/controller/restricted_solver_solutions.json",
              "results/isa_eval_r9/running_time.csv", "docs/theory/R13_LINEAR_WINDOW_GATE.md"]
    metadata = dict(profile="development_smoke" if args.smoke else "full", seed=SEED,
                    python=platform.python_version(), platform=platform.platform(), command=sys.argv,
                    commit=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
                    sha256={p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in inputs})
    (args.out / "run_metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")
    record = panel.Record(args.out / "mismatches.jsonl")
    start = time.perf_counter()
    result = dict(profile=metadata["profile"])
    # Timings precede the large verification loops; parent coordinates an otherwise idle host.
    result["timings"] = timings(record, args.out, args.smoke)
    result["small"] = small_checks(record, args.smoke)
    result["larger_per_contract"] = larger_checks(record, args.out, args.smoke)
    result["archived_solver_cases"] = archived_solver_checks(record, args.out, args.smoke)
    result["r9_fresh_solver"] = r9_solver_checks(record, args.out, args.smoke)
    result.update(categories=dict(record.counts),
                  mismatches=sum(row["mismatches"] for row in record.counts.values()),
                  elapsed_s=time.perf_counter() - start)
    (args.out / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2), flush=True)
    return int(bool(result["mismatches"] or result["r9_fresh_solver"]["unresolved"]))


if __name__ == "__main__":
    raise SystemExit(main())
