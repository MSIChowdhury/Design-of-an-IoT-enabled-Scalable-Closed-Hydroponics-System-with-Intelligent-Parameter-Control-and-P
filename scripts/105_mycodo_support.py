"""Bounded independent verification of source validity at fixed opportunities."""
from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import platform
import random
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

from aasvr.fixed_opportunity import request_supports, realize_fixed_requests, singleton_sources

ROOT = Path(__file__).resolve().parents[1]


def scalar_requests(sources, arrivals, decisions, age, accepted):
    """Independent database-like last-timestamp execution, without support unions."""
    request_mask = 0
    for j, query in enumerate(decisions):
        visible = [s for i, s in enumerate(sources)
                   if accepted & (1 << i) and arrivals[i] <= query and s < query]
        if visible and query - max(visible) <= age:
            request_mask |= 1 << j
    return request_mask


def check_setting(sources, arrivals, decisions, age, target_count, counts, failures, context):
    allowed = (1 << target_count) - 1
    attainable = set()
    for accepted in range(1 << len(sources)):
        actual = scalar_requests(sources, arrivals, decisions, age, accepted)
        counts["acceptance_words"] += 1
        if not actual & ~allowed:
            attainable.add(actual)
    supports = request_supports(sources, decisions, age, available_times=arrivals)
    singleton_complete = all((j,) in supports for j in range(target_count))
    if target_count == len(decisions):
        assert singleton_complete == (singleton_sources(
            sources, decisions, age, available_times=arrivals) is not None)
    if singleton_complete != (len(attainable) == 1 << target_count):
        failures.append(dict(kind="universal", **context))
    counts["settings"] += 1
    counts["universal_settings"] += singleton_complete
    for target in range(1 << target_count):
        desired = tuple(i for i in range(target_count) if target & (1 << i))
        witness = realize_fixed_requests(sources, decisions, desired, age, available_times=arrivals)
        counts["desired_schedules"] += 1
        counts["feasible_schedules"] += target in attainable
        if (witness is not None) != (target in attainable):
            failures.append(dict(kind="feasibility", target=target, **context))
        elif witness is not None:
            actual = scalar_requests(sources, arrivals, decisions, age,
                                     sum(1 << i for i in witness))
            if actual != target:
                failures.append(dict(kind="witness", target=target, actual=actual, **context))


def empty_counts():
    return dict(settings=0, acceptance_words=0, desired_schedules=0,
                feasible_schedules=0, universal_settings=0)


def exhaustive_checks(size):
    grid = tuple(range(size))
    subsets = [tuple(t for i, t in enumerate(grid) if mask & (1 << i))
               for mask in range(1 << size)]
    totals = {contract: empty_counts() for contract in ("finite", "quiescent")}
    failures = []
    for sources, base_decisions, age in itertools.product(subsets, subsets, range(size + 1)):
        for contract, counts in totals.items():
            decisions = base_decisions
            if contract == "quiescent":
                decisions += tuple(range(size, 2 * size + 1))
            check_setting(sources, sources, decisions, age, len(base_decisions), counts, failures,
                          dict(family="exhaustive", contract=contract, sources=sources,
                               decisions=decisions, age=age))
    for counts in totals.values():
        assert counts["settings"] == (size + 1) * 4 ** size
        assert counts["acceptance_words"] == counts["desired_schedules"] == (size + 1) * 6 ** size
    return totals, failures


def irregular_checks(number):
    rng = random.Random(20261222)
    totals = {contract: empty_counts() for contract in ("finite", "quiescent")}
    failures = []
    for case in range(number):
        sources = tuple(sorted(rng.sample(range(40), rng.randrange(9))))
        sources = tuple(s / 4 for s in sources)
        base = tuple(sorted(rng.sample(range(48), rng.randrange(9))))
        base = tuple(d / 4 for d in base)
        arrivals = tuple(s + rng.randrange(17) / 4 for s in sources)
        age = rng.randrange(17) / 4
        horizon = max((*sources, *base), default=0)
        final = max((s + age for s in sources), default=horizon)
        tail = tuple((i + 1) / 4 for i in range(int(4 * horizon), int(4 * max(horizon, final)) + 1))
        for contract, counts in totals.items():
            decisions = base if contract == "finite" else base + tail
            check_setting(sources, arrivals, decisions, age, len(base), counts, failures,
                          dict(family="irregular", case=case, contract=contract,
                               sources=sources, arrivals=arrivals, decisions=decisions, age=age))
    return totals, failures


def phase_table():
    """Source availability and an explicitly imposed freshness budget, not deployment data."""
    rows = []
    decisions = tuple(range(300, 1801, 300))
    for interval in (15, 60, 300, 600):
        for phase in (0, 1, interval / 2, interval - 1):
            all_sources = tuple(phase + k * interval for k in range(1200 // interval)
                                if phase + k * interval < 1200)
            for age, freshness in itertools.product((299, 300, 360), (30, 60, 61, 75, 300, 360)):
                sources = tuple(s for s in all_sources if 0 < 600 - s <= freshness)
                witness = realize_fixed_requests(sources, decisions, [1], age)
                raw_sources = () if witness is None else tuple(sources[i] for i in witness)
                feasible = witness is not None
                if feasible:
                    assert scalar_requests(sources, sources, decisions, age,
                                           sum(1 << i for i in witness)) == 2
                expected = any(0 < 600 - s <= 300 and 600 - s <= age and 900 - s > age
                               for s in sources)
                assert feasible == expected
                rows.append(dict(interval_s=interval, phase_s=phase, age_s=age,
                                 imposed_freshness_s=freshness, feasible=feasible,
                                 accepted_sources=json.dumps(raw_sources),
                                 minimum_source_age_s=min((600 - s for s in raw_sources), default=None)))
    return rows


def write_csv(path, rows):
    with path.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "results/mycodo_study/support")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    paths = [Path(__file__).resolve(), ROOT / "src/aasvr/fixed_opportunity.py",
             ROOT / "docs/theory/MYCODO_FIXED_OPPORTUNITY.md"]
    manifest = dict(started_utc=datetime.now(timezone.utc).isoformat(),
                    commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                    python=platform.python_version(), profile="smoke" if args.smoke else "full",
                    domain=dict(integer_positions=3 if args.smoke else 6,
                                irregular_cases=10 if args.smoke else 200, seed=20261222),
                    source_sha256={str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                                   for p in paths})
    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    start = time.perf_counter()
    exhaustive, failures = exhaustive_checks(manifest["domain"]["integer_positions"])
    irregular, extra = irregular_checks(manifest["domain"]["irregular_cases"])
    failures += extra
    rows = phase_table()
    write_csv(args.out / "isolated_service.csv", rows)
    summary = dict(exhaustive=exhaustive, irregular=irregular, phase_cells=len(rows),
                   mismatches=len(failures), elapsed_s=time.perf_counter() - start,
                   scope="ideal source-preserving fixed opportunities; not Mycodo execution")
    (args.out / "failures.json").write_text(json.dumps(failures, indent=2) + "\n")
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    return bool(failures)


if __name__ == "__main__":
    raise SystemExit(main())
