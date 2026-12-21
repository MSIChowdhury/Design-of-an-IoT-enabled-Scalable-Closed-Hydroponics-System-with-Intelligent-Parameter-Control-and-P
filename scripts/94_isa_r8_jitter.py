"""Exact bounded-jitter certificate and sample-index conformance checks; no plots."""
from __future__ import annotations

import argparse
import datetime
import hashlib
import importlib
import itertools
import json
import math
import platform
import subprocess
import sys
import time
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
verification = importlib.import_module("scripts.85_isa_panel_verification")


def timers(delta, persistence, cooldown, age):
    values = (delta, persistence, cooldown, age)
    if any(isinstance(value, bool) for value in values):
        raise ValueError("timer values must be numbers, not booleans")
    delta, persistence, cooldown, age = (Fraction(str(value)) for value in values)
    if delta <= 0 or min(persistence, cooldown, age) < 0:
        raise ValueError("positive nominal interval and nonnegative timers required")
    return delta, persistence, cooldown, age


def certificate(delta, epsilon, persistence, cooldown, age):
    """Sufficient equality of sample-index behavior for a common acceptance word."""
    delta, persistence, cooldown, age = timers(delta, persistence, cooldown, age)
    if isinstance(epsilon, bool):
        raise ValueError("epsilon must be numeric")
    epsilon = Fraction(str(epsilon))
    if not 0 <= epsilon < delta:
        raise ValueError("require 0 <= epsilon < delta")
    p, q, a = math.ceil(persistence / delta), max(1, math.ceil(cooldown / delta)), age // delta
    conditions = {
        "persistence": persistence == 0 or
        (p - 1) * (delta + epsilon) < persistence <= p * (delta - epsilon),
        "cooldown": cooldown == 0 or
        (q - 1) * (delta + epsilon) < cooldown <= q * (delta - epsilon),
        "source_age": a * (delta + epsilon) <= age < (a + 1) * (delta - epsilon),
    }
    return dict(p=p, q=q, a=a, certified=all(conditions.values()), **conditions)


def uniform_margin(delta, persistence, cooldown, age):
    """Exact supremum of this sufficient certificate's epsilon, with endpoint type."""
    delta, persistence, cooldown, age = timers(delta, persistence, cooldown, age)
    p, q, a = math.ceil(persistence / delta), max(1, math.ceil(cooldown / delta)), age // delta
    bounds = [(delta, False, "positive_intervals")]
    for name, threshold, count in (("persistence", persistence, p),
                                   ("cooldown", cooldown, q)):
        if threshold:
            bounds.append((delta - threshold / count, True, name + "_maturity"))
            if count > 1:
                bounds.append((threshold / (count - 1) - delta, False, name + "_earliness"))
    if a:
        bounds.append((age / a - delta, True, "source_valid_through_a"))
    bounds.append((delta - age / (a + 1), False, "source_expired_at_a_plus_one"))
    limit = min(value for value, _, _ in bounds)
    active = [(inclusive, reason) for value, inclusive, reason in bounds if value == limit]
    return dict(epsilon_supremum=str(limit), epsilon_supremum_s=float(limit),
                endpoint_included=all(inclusive for inclusive, _ in active),
                active_bounds=";".join(reason for _, reason in active), p=p, q=q, a=a)


def tick_state(p, q, a, length, acceptance):
    """Independent Boolean predicates, without elapsed clocks or episode timers."""
    valid, mature, ready, requests = 0, 0, 0, 0
    for k in range(length):
        recent = ((1 << (k + 1)) - 1) ^ ((1 << max(0, k - a)) - 1)
        if acceptance & recent:
            valid |= 1 << k
        required = ((1 << (p + 1)) - 1) << max(0, k - p)
        matured = k >= p and valid & required == required
        previous = ((1 << k) - 1) ^ ((1 << max(0, k - q + 1)) - 1)
        permitted = not requests & previous
        mature |= int(matured) << k
        ready |= int(permitted) << k
        requests |= int(matured and permitted) << k
    return valid, mature, ready, requests


def elapsed_state(times, acceptance, persistence, cooldown, age):
    """Sample-only timer recurrence using integer or rational elapsed times."""
    if not times or min(persistence, cooldown, age) < 0:
        raise ValueError("nonempty clock and nonnegative timers required")
    if any(right <= left for left, right in zip(times, times[1:])):
        raise ValueError("strictly increasing clock required")
    source = start = last_request = None
    valid_mask = mature_mask = ready_mask = request_mask = 0
    for k, now in enumerate(times):
        if acceptance & (1 << k):
            source = now
        valid = source is not None and now - source <= age
        if not valid:
            start = None
        elif start is None:
            start = now
        mature = valid and now - start >= persistence
        ready = last_request is None or now - last_request >= cooldown
        valid_mask |= int(valid) << k
        mature_mask |= int(mature) << k
        ready_mask |= int(ready) << k
        if mature and ready:
            request_mask |= 1 << k
            last_request = now
    return valid_mask, mature_mask, ready_mask, request_mask


def configurations(smoke=False):
    for p, q, a in itertools.product(range(2 if smoke else 4),
                                      range(1, 3 if smoke else 5),
                                      range(2 if smoke else 4)):
        P = 0 if p == 0 else 16 * p - 8
        for L in ((16 * q - 8, 0) if q == 1 else (16 * q - 8,)):
            yield p, q, a, P, L, 16 * a + 8


def elapsed_clock(intervals):
    return list(itertools.accumulate(intervals, initial=0))


def boundary_cases():
    # All parameters are exact decimal/rational values; delta=4 and epsilon=1/2.
    return [
        ("persistence_upper_included", 7, 6, 6, True),
        ("persistence_lower_excluded", Fraction(9, 2), 6, 6, False),
        ("persistence_upper_exceeded", Fraction(29, 4), 6, 6, False),
        ("cooldown_upper_included", 6, 7, 6, True),
        ("cooldown_lower_excluded", 6, Fraction(9, 2), 6, False),
        ("cooldown_upper_exceeded", 6, Fraction(29, 4), 6, False),
        ("age_lower_included", 6, 6, Fraction(9, 2), True),
        ("age_lower_undercut", 6, 6, Fraction(17, 4), False),
        ("age_upper_excluded", 6, 6, 7, False),
        ("zero_persistence", 0, 6, 6, True),
        ("zero_cooldown", 6, 0, 6, True),
        ("zero_age", 6, 6, 0, True),
    ]


def run_checks(record, out, smoke):
    aggregates = []
    seen = set()
    for p, q, a, P, L, A in configurations(smoke):
        for epsilon in (Fraction(0), Fraction(1, 4)):
            certified = certificate(16, epsilon, P, L, A)
            record.check("interior_configuration_certificate", certified["certified"], True,
                         dict(p=p, q=q, a=a, P=P, L=L, A=A, epsilon=str(epsilon)))
            steps = sorted({64 - int(epsilon * 4), 64 + int(epsilon * 4)})
            for T in range(4 if smoke else 7):
                count = failures = 0
                expected = {word: tick_state(p, q, a, T + a + 2, word)
                            for word in range(1 << (T + 1))}
                for word, state in expected.items():
                    key = (p, q, a, T, word)
                    if key not in seen:
                        seen.add(key)
                        record.check("boolean_vs_released_scalar", state[3],
                                     verification.scalar_requests(p, q, a, T, word),
                                     dict(p=p, q=q, a=a, T=T, word=word))
                for intervals in itertools.product(steps, repeat=T):
                    for phase in range(len(steps)):
                        tail = [steps[(phase + k) % len(steps)] for k in range(a + 1)]
                        times = elapsed_clock((*intervals, *tail))
                        for word, state in expected.items():
                            actual = elapsed_state(times, word, P * 4, L * 4, A * 4)
                            context = dict(p=p, q=q, a=a, T=T, P=P, L=L, A=A,
                                           epsilon=str(epsilon), word=word, times_quarter_s=times)
                            record.check("clock_state_equivalence", actual, state, context)
                            count += 1
                            failures += actual != state
                aggregates.append(dict(p=p, q=q, a=a, P=P, L=L, A=A, epsilon=str(epsilon),
                                       T=T, clock_acceptance_tail_pairs=count, mismatches=failures))
        print(f"jitter p={p} q={q} a={a} L={L} complete", flush=True)
    verification.write_csv(out / "conformance_grid.csv", aggregates)
    rows = []
    for name, P, L, A, expected in boundary_cases():
        result = certificate(4, Fraction(1, 2), P, L, A)
        record.check("strict_endpoint_certificate", result["certified"], expected, dict(case=name))
        rows.append(dict(case=name, delta=4, epsilon="1/2", P=str(P), L=str(L), A=str(A),
                         expected=expected, **result))
    verification.write_csv(out / "boundary_cases.csv", rows)
    margins = []
    for name, P, L, A in (("nft_original_cooldown", 32, 600, 64),
                           ("nft_quantized_cooldown", 32, 608, 64),
                           ("hypothetical_interior_timers", 24, 600, 72)):
        margins.append(dict(case=name, delta=16, P=P, L=L, A=A,
                            **uniform_margin(16, P, L, A)))
    verification.write_csv(out / "margin_examples.csv", margins)
    record.check("nft_zero_margin", margins[0]["epsilon_supremum"], "0", {})
    record.check("quantized_zero_margin", margins[1]["epsilon_supremum"], "0", {})
    record.check("interior_margin", margins[2]["epsilon_supremum"], "4/19", {})
    # Any positive epsilon can defeat NFT's nominal startup index 2. This fixed
    # rational example is a numerical witness; the proof covers every epsilon.
    times = [0, 63, 126]
    expected = tick_state(2, 38, 4, 3, 7)
    actual = elapsed_state(times, 7, 128, 2400, 256)
    record.check("nft_positive_jitter_counterexample", actual[3] != expected[3], True, {})
    record.check("failed_certificate_can_still_match", elapsed_state([0, 64, 128], 7,
                 128, 2400, 256), expected, {})
    (out / "counterexamples.json").write_text(json.dumps(dict(
        nft_startup=dict(epsilon_s="1/4", actual_times_s=[0, 15.75, 31.5],
                         acceptance=[True, True, True], nominal_requests=[2],
                         elapsed_requests=[], P=32, L=600, A=64),
        failed_certificate_success=dict(epsilon_bound_s="1/4", actual_times_s=[0, 16, 32],
                                        requests=[2], certificate=False,
                                        explanation="The regular clock is inside the wider band; failure is not infeasibility.")),
        indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "results/isa_review_r8/jitter")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    paths = [Path(__file__).resolve(), ROOT / "scripts/85_isa_panel_verification.py",
             ROOT / "docs/theory/R8_JITTER_PROOF.md"]
    protocol = ROOT / "docs/theory/R8_RUN_PROTOCOL.md"
    if protocol.exists():
        paths.append(protocol)
    metadata = dict(started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                    command=[sys.executable, *sys.argv], profile="smoke" if args.smoke else "full",
                    python=platform.python_version(), platform=platform.platform(),
                    git_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                                       text=True).strip(),
                    source_sha256={str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                                   for p in paths},
                    domain=dict(delta=16, epsilon=["0", "1/4"],
                                p=list(range(2 if args.smoke else 4)),
                                q=list(range(1, 3 if args.smoke else 5)),
                                a=list(range(2 if args.smoke else 4)),
                                T=list(range(4 if args.smoke else 7)),
                                timer_rule="P=0 if p=0 else16p-8; L=16q-8, plusL=0 forq=1; A=16a+8",
                                tail="a+1 refused observations; two alternating extreme phases, one at epsilon0"),
                    arithmetic="exact rational certificate and quarter-second integer execution",
                    planned_full_pairs=1767840, status="running")
    manifest = args.out / "run_metadata.json"
    manifest.write_text(json.dumps(metadata, indent=2) + "\n")
    start = time.perf_counter()
    record = verification.Record(args.out / "mismatches.jsonl")
    try:
        run_checks(record, args.out, args.smoke)
    except Exception as exc:
        metadata.update(status="failed", error=repr(exc), elapsed_seconds=time.perf_counter() - start)
        manifest.write_text(json.dumps(metadata, indent=2) + "\n")
        raise
    summary = dict(categories=dict(record.counts),
                   mismatches=sum(item["mismatches"] for item in record.counts.values()),
                   elapsed_seconds=time.perf_counter() - start)
    metadata.update(status="completed", elapsed_seconds=summary["elapsed_seconds"])
    manifest.write_text(json.dumps(metadata, indent=2) + "\n")
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    verification.write_csv(args.out / "verification_summary.csv",
                           [dict(category=name, **item) for name, item in record.counts.items()])
    print(json.dumps(summary, indent=2), flush=True)
    return 1 if summary["mismatches"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
