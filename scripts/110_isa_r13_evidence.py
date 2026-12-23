"""R13 saved-trace extraction and exact selector checks; no controller rerun."""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import itertools
import json
import math
import platform
import subprocess
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT / "results/mycodo_study/controller"
METHOD = ROOT / "docs/theory/R13_EVIDENCE.md"
MARKER = "<!-- RESULTS -->"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", newline="") as stream:
        yield from csv.DictReader(stream)


def write_csv(path, rows):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "wt", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def parameters(q, G, N, width):
    if any(type(x) is not int for x in (q, G, N, width)):
        raise ValueError("integer parameters required")
    if q < 1 or G < 0 or N < 0 or width < 1:
        raise ValueError("invalid selector parameters")


def selector_phase_count(q, G, N, width):
    """Integer residue DP, including the first random offset; no closed form used."""
    parameters(q, G, N, width)
    counts = [1] + [0] * (q - 1)
    layers = []
    for depth in range(1, N + 1):
        following = [0] * q
        for residue, count in enumerate(counts):
            for slack in range(G + 1):
                new = (residue + slack) % q
                if (-new) % q < width:
                    following[new] += count
        counts = following
        layers.append(dict(targets=depth, feasible_prefixes=sum(counts),
                           total_prefixes=(G + 1) ** depth,
                           residue_counts=json.dumps(counts)))
    return sum(counts), (G + 1) ** N, layers


def base_selector_probability(width, N=12):
    parameters(4, 8, N, width)
    return Fraction(min(9, 2 * width + 1), 9) ** N


def direct_selector(slacks, p, q, width):
    """Independent absolute-time oracle using increasing reference-tick matching."""
    parameters(q, max(slacks, default=0), len(slacks), width)
    if type(p) is not int or p < 0 or any(type(s) is not int or s < 0 for s in slacks):
        raise ValueError("nonnegative integer offsets and persistence required")
    starts, total = [], p
    for index, slack in enumerate(slacks):
        total += slack + (q if index else 0)
        starts.append(total)
    reference = range(p, (starts[-1] + width) if starts else p, q)
    last = p - 1
    for start in starts:
        selected = next((t for t in reference if t > last and start <= t < start + width), None)
        if selected is None:
            return False
        last = selected
    return True


def selector_checks(out, smoke=False):
    rows, layers, comparisons = [], [], []
    mc = list(read_csv(ROOT / "results/isa_eval_r9/feasible_share.csv"))
    for width in range(1, 9):
        numerator, denominator, trace = selector_phase_count(4, 8, 12, width)
        exact = Fraction(numerator, denominator)
        if exact != base_selector_probability(width):
            raise AssertionError("base formula disagrees with full phase DP")
        saved = [r for r in mc if r["family"] == "base" and int(r["width"]) == width]
        assert len(saved) == 13
        assert len({r["selector_feasible"] for r in saved}) == 1
        assert len({r["problems"] for r in saved}) == 1
        rows.append(dict(p=2, q=4, G=8, N=12, width=width, numerator=numerator,
                         denominator=denominator, exact_fraction=str(exact),
                         probability=float(exact), percent=100 * float(exact),
                         saved_mc_feasible=int(saved[0]["selector_feasible"]),
                         saved_mc_problems=int(saved[0]["problems"])))
        layers.extend(dict(width=width, **layer) for layer in trace)
    assert [r["saved_mc_feasible"] for r in rows[:4]] == [0, 0, 42, 1000]
    grids = [("base", [(4, 8, n, w) for n in range(1, 3 if smoke else 5)
                        for w in range(1, 9)])]
    grids.append(("generic", list(itertools.product(range(1, 3 if smoke else 6),
                                                   range(3 if smoke else 5),
                                                   range(1, 3 if smoke else 4),
                                                   range(1, 4 if smoke else 7)))))
    for family, cells in grids:
        for q, G, N, width in cells:
            expected = sum(direct_selector(slacks, 2, q, width)
                           for slacks in itertools.product(range(G + 1), repeat=N))
            actual, denominator, _ = selector_phase_count(q, G, N, width)
            if actual != expected:
                raise AssertionError(f"absolute-time enumeration mismatch: {(q, G, N, width)}")
            if family == "base" and Fraction(actual, denominator) != base_selector_probability(width, N):
                raise AssertionError("short base formula mismatch")
            comparisons.append(dict(family=family, p=2, q=q, G=G, N=N, width=width,
                                    direct_count=expected, phase_count=actual,
                                    enumerated_sequences=denominator, mismatch=False))
    write_csv(out / "selector_exact.csv", rows)
    write_csv(out / "selector_layers.csv", layers)
    write_csv(out / "selector_direct_checks.csv", comparisons)
    return dict(exact_cells=len(rows), phase_layers=len(layers),
                direct_cells=len(comparisons),
                direct_sequences=sum(r["enumerated_sequences"] for r in comparisons),
                by_family={f: dict(cells=sum(r["family"] == f for r in comparisons),
                                   sequences=sum(r["enumerated_sequences"] for r in comparisons
                                                 if r["family"] == f)) for f, _ in grids},
                mismatches=0)


def request_flags(request, query, horizon):
    """Separate admitted/blocked and horizon/tail before comparing either age clock."""
    if (request["case_id"], request["time"], request["row_id"]) != (
            query["case_id"], query["time"], query["row_id"]) or query["caller"] != "dose" or not query["row_id"]:
        raise ValueError("request does not match its dosing query")
    limit = float(query["max_age"])
    if not math.isfinite(limit) or limit <= 0 or limit != int(limit):
        raise ValueError("this extraction requires a positive integer query age")
    now = float(request["time"])
    original = now - float(request["raw_time"])
    stored = now - float(request["timestamp"])
    oldest = now - min(float(request["raw_time"]), float(request["validation_raw_time"]))
    for expected, field in [(original, "source_age"), (stored, "stored_age"),
                            (oldest, "max_input_age")]:
        if not math.isfinite(expected) or not math.isclose(expected, float(request[field]),
                                                         rel_tol=0, abs_tol=1e-9):
            raise ValueError(f"inconsistent request age: {field}")
    if not (0 < stored <= limit) or float(request["available_at"]) > now:
        raise ValueError("request used an ineligible stored row")
    if request["allowed"] not in ("True", "False"):
        raise ValueError("invalid admitted-call flag")
    return dict(case_id=request["case_id"], time=now, allowed=request["allowed"] == "True",
                region="horizon" if now <= horizon else "tail", raw_id=request["raw_id"],
                row_id=request["row_id"], policy_age_s=int(limit), original_age_s=original,
                stored_age_s=stored, oldest_input_age_s=oldest,
                original_over_360=original > 360, stored_over_360=stored > 360,
                original_over_policy=original > limit, stored_over_policy=stored > limit)


def dosing_query_index(rows):
    indexed = {}
    for row in rows:
        if row["caller"] == "dose" and row["case_id"].startswith("recorded_") and row["row_id"]:
            key = row["case_id"], row["time"], row["row_id"]
            if key in indexed:
                raise ValueError("ambiguous dosing-query join")
            indexed[key] = row
    return indexed


def recorded_flags(requests, queries, horizon):
    seen, flags = set(), []
    for request in requests:
        key = request["case_id"], request["time"], request["row_id"]
        if key in seen or key not in queries:
            raise ValueError("request has a duplicate key or no nonempty dosing query")
        seen.add(key)
        flags.append(request_flags(request, queries[key], horizon))
    return flags


def summarize_flags(flags):
    """Counts for one explicitly specified admission/region stratum."""
    raw = Counter(r["raw_id"] for r in flags)
    stored = Counter(r["row_id"] for r in flags)
    return dict(calls=len(flags), repeated_original=sum(n - 1 for n in raw.values()),
                repeated_row=sum(n - 1 for n in stored.values()),
                max_calls_per_original=max(raw.values(), default=0),
                max_calls_per_row=max(stored.values(), default=0),
                **{field: sum(r[field] for r in flags) for field in
                   ("original_over_360", "stored_over_360", "original_over_policy",
                    "stored_over_policy")},
                max_original_age_s=max((r["original_age_s"] for r in flags), default=0),
                max_stored_age_s=max((r["stored_age_s"] for r in flags), default=0))


def extract_recorded(out, queries, requests, errors):
    original = list(read_csv(OLD / "recorded_clock.csv"))
    classified, rows, strata = [], [], []
    for old in original:
        case = old["case_id"]
        flags = recorded_flags(requests[case], queries, float(old["horizon"]))
        limits = {r["policy_age_s"] for r in flags}
        assert len(limits) == 1
        limit = limits.pop()
        expected_limit = 299 if old["arm"] in ("verification_short", "origin_short") else 360
        assert limit == expected_limit
        for allowed, region in itertools.product((True, False), ("horizon", "tail")):
            selected = [r for r in flags if r["allowed"] == allowed and r["region"] == region]
            strata.append(dict(case_id=case, arm=old["arm"], allowed=allowed, region=region,
                               policy_age_s=limit, **summarize_flags(selected)))
        admitted = [r for r in flags if r["allowed"] and r["region"] == "horizon"]
        summary = summarize_flags(admitted)
        aliases = dict(calls="requests_in_horizon", repeated_original="repeated_raw_requests",
                       repeated_row="repeated_stored_requests", max_calls_per_original="max_requests_per_raw",
                       max_calls_per_row="max_requests_per_stored_row", original_over_360="source_age_over_360",
                       max_original_age_s="max_source_age")
        for new, prior in aliases.items():
            assert math.isclose(summary[new], float(old[prior]), rel_tol=0, abs_tol=1e-9)
        tail = sum(r["allowed"] and r["region"] == "tail" for r in flags)
        blocked = sum(not r["allowed"] for r in flags)
        assert len(flags) == int(old["attempts"])
        assert tail == int(old["pending_after_horizon"])
        assert blocked == int(old["blocked"])
        assert len(flags) - blocked == int(old["allowed"])
        assert errors[case] == int(old["controller_exceptions"])
        rows.append(dict(case_id=case, arm=old["arm"], raw_samples=int(old["raw_samples"]),
                         horizon_s=float(old["horizon"]), policy_age_s=limit, **summary,
                         attempts_full=len(flags), admitted_tail=tail, blocked_full=blocked,
                         expected_source_errors_full=errors[case]))
        classified.extend(flags)
    assert len(rows) == 7
    write_csv(out / "recorded_age_comparison.csv", rows)
    write_csv(out / "recorded_strata.csv", strata)
    write_csv(out / "recorded_age_flags.csv.gz", classified)
    return dict(arms=len(rows), request_calls=len(classified), strata=len(strata),
                original_summaries_reproduced=True, mismatches=0)


def extract_schedules(out, requests):
    original = list(read_csv(OLD / "schedule_cases.csv"))
    pairs, checked = defaultdict(list), []
    for old in original:
        key = tuple(old[k] for k in ("period", "phase", "age", "pattern"))
        pairs[key].append(old)
        trace = requests[old["case_id"]]
        actual = []
        for r in trace:
            assert r["allowed"] == "True"
            opportunity = round((float(r["time"]) - float(old["phase"]) - .001) / 300)
            assert math.isclose(float(r["time"]), float(old["phase"]) + 300 * opportunity + .001,
                                rel_tol=0, abs_tol=1e-9)
            actual.append(opportunity)
        assert actual == json.loads(old["requests"])
        desired = set(json.loads(old["targets"]))
        served, missed, extras = len(desired & set(actual)), len(desired - set(actual)), len(set(actual) - desired)
        assert [served, missed, extras] == [int(old[k]) for k in ("served", "missed", "extras")]
        tail = sum(float(r["time"]) > 1800 for r in trace)
        assert tail == int(old["pending_after_horizon"])
        executed = old["executed"] == "True"
        if not executed:
            assert old["policy"] == "compiler" and old["feasible"] == "False" and not trace
        checked.append(dict(case_id=old["case_id"], policy=old["policy"], feasible=old["feasible"],
                            executed=executed, exact=executed and missed == extras == tail == 0,
                            served=served, missed=missed, extras=extras, tail=tail))
    assert len(original) == 144 and len(pairs) == 72
    assert all({r["policy"] for r in pair} == {"compiler", "fixed_latest"} and
               len({r["feasible"] for r in pair}) == 1 for pair in pairs.values())
    rows = []
    for feasible, policy in itertools.product(("True", "False"), ("compiler", "fixed_latest")):
        group = [r for r in checked if r["feasible"] == feasible and r["policy"] == policy]
        executed = [r for r in group if r["executed"]]
        rows.append(dict(feasible=feasible, policy=policy, instances=len(group), executed=len(executed),
                         exact=sum(r["exact"] for r in group),
                         **{k: sum(r[k] for r in executed) if executed else "" for k in
                            ("served", "missed", "extras", "tail")}))
    assert [r["exact"] for r in rows] == [48, 36, 0, 0]
    assert rows[1]["extras"] == 26 and rows[3]["missed"] == 16 and rows[3]["extras"] == 52
    write_csv(out / "schedule_comparison.csv", rows)
    write_csv(out / "schedule_trace_checks.csv", checked)
    return dict(instances=72, policy_rows=144, compiler_exact=48, fixed_exact=36,
                fixed_extras_on_48_feasible=26, mismatches=0)


def extraction(out):
    queries = dosing_query_index(read_csv(OLD / "queries.csv.gz"))
    requests, errors = defaultdict(list), Counter()
    for row in read_csv(OLD / "requests.csv.gz"):
        if row["case_id"].startswith(("recorded_", "schedule_")):
            requests[row["case_id"]].append(row)
    for row in read_csv(OLD / "controller_errors.csv.gz"):
        if row["case_id"].startswith("recorded_"):
            assert row["type"] == "TypeError" and row["expected"] == "True"
            errors[row["case_id"]] += 1
    return dict(recorded=extract_recorded(out, queries, requests, errors),
                schedules=extract_schedules(out, requests))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "results/isa_review_r13/evidence")
    parser.add_argument("--smoke", action="store_true", help="labelled selector development grid only")
    args = parser.parse_args()
    if args.smoke and args.out == ROOT / "results/isa_review_r13/evidence":
        parser.error("smoke requires an explicit separate development output directory")
    args.out.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    try:
        sources = [Path(__file__), ROOT / "tests/test_isa_r13_evidence.py",
                   ROOT / "scripts/98_isa_r9_evaluation.py", ROOT / "scripts/104_mycodo_study.py",
                   ROOT / "src/aasvr/mycodo_harness.py"]
        inputs = [ROOT / "results/isa_eval_r9/feasible_share.csv"]
        if not args.smoke:
            inputs += [OLD / name for name in ("recorded_clock.csv", "schedule_cases.csv",
                       "requests.csv.gz", "queries.csv.gz", "controller_errors.csv.gz", "manifest.json")]
        hashes = {str(p.relative_to(ROOT)): sha256(p) for p in sources + inputs}
        method = METHOD.read_text().split(MARKER)[0]
        (args.out / "methods_at_run.md").write_text(method)
        manifest = dict(started_utc=datetime.now(timezone.utc).isoformat(),
                        commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                                       text=True).strip(),
                        python=platform.python_version(), smoke=args.smoke,
                        source_and_input_sha256=hashes,
                        method_prefix_sha256=hashlib.sha256(method.encode()).hexdigest(),
                        scope="Saved-trace extraction and exact finite probability calculation; no controller rerun")
        (args.out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        result = dict(selector=selector_checks(args.out, args.smoke))
        if not args.smoke:
            result.update(extraction(args.out))
        for name, expected in hashes.items():
            assert sha256(ROOT / name) == expected, f"source changed during run: {name}"
        result.update(elapsed_s=time.monotonic() - start, mismatches=0, input_hashes_unchanged=True,
                      controller_or_database_reruns=0)
        (args.out / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps(result, indent=2))
    except Exception as error:
        (args.out / "failure.json").write_text(json.dumps(dict(type=type(error).__name__,
                                                        message=str(error)), indent=2) + "\n")
        raise


if __name__ == "__main__":
    main()
