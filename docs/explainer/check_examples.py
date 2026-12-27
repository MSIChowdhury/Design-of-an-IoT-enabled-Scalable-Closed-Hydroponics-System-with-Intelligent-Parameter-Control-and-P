"""Checks every hand-worked example of the explainer with a small simulator and the paper's own code.

Run in the project shell:  PYTHONPATH=src python docs/explainer/check_examples.py
"""
import csv
import math
from pathlib import Path

from aasvr.finite_age_retention import retention_count
from aasvr.finite_age_windows import schedule_certificate
from aasvr.linear_window_gate import window_gate

ROOT = Path(__file__).resolve().parents[2]


def run(accept, times, P, L, A):
    """Request times of the supervisor (Definition 2) for a sustained demand."""
    out, last, start, ready = [], None, None, -math.inf
    for t in times:
        if accept(t):
            last = t
        if last is None or t - last > A:
            start = None
            continue
        start = t if start is None else start
        if t - start >= P and t >= ready:
            out.append(t)
            ready = t + L
    return out


def ticks(spans, p, q, a, T):
    return run(lambda k: any(lo <= k <= hi for lo, hi in spans), range(T + 1), p, q, a)


# Fig. 1(b): one accepted reading, three requests
assert ticks([(0, 0)], 2, 1, 4, 20) == [2, 3, 4]
# Soup story: p=2, q=4, a=6; one taste at minute 0, then no more
assert ticks([(0, 0)], 2, 4, 6, 30) == [2, 6]
assert ticks([(0, 0)], 2, 4, 5, 30) == [2] and ticks([(0, 0)], 2, 4, 10, 30) == [2, 6, 10]
assert ticks([(0, 0)], 2, 4, 1, 30) == []  # forgotten before the cook is sure
# one accepted taste too early, one refused: the demand restarts
assert ticks([(0, 30)], 2, 4, 6, 14) == [2, 6, 10, 14]
# Fig. 3
assert ticks([(0, 0), (10, 10)], 2, 4, 6, 40) == [2, 6, 12, 16]
assert ticks([(0, 0), (6, 12)], 2, 4, 4, 40) == [2, 8, 12, 16]
for U, a, ok, amax in (([2, 6, 12, 16], 6, True, 8), ([2, 8, 12, 16], 6, False, 4), ([2, 8, 12, 16], 4, True, 4)):
    c = schedule_certificate(2, 4, 20, U, a, permanent=True)
    assert c["feasible"] is ok and c["max_age"] == amax
# timer rule: q=4 allows ages up to 3; the counterexample p, p+q+1 fails at a=4
for a in range(8):
    ok = schedule_certificate(2, 4, 7, [2, 7], a)["feasible"]
    assert ok is (a <= 3), a
# windows, Fig. 5 and the greedy trap

assert window_gate(2, 4, 20, [[2], [6, 8], [12], [16]], 6, permanent=True) == ([2, 6, 12, 16], [(0, 0), (10, 10)])
assert not schedule_certificate(2, 1, 4, [2, 4], 0)["feasible"] and schedule_certificate(2, 1, 4, [3, 4], 0)["feasible"]
# guaranteed counts, Fig. 6 at n=8 (T=16)
assert [retention_count(2, 2, 16, 6, 2, a) for a in (4, 5, 6)] == [6, 4, 2]
assert ticks([(12, 12)], 2, 2, 6, 30) == [14, 16, 18]
assert ticks([(0, 0), (6, 6)], 2, 2, 4, 12) == [2, 4, 8, 10] and ticks([(0, 0), (8, 8)], 2, 2, 5, 13) == [2, 4, 10, 12]
# one reading forces 1 + floor((a - p) / q) requests
for a in range(2, 40):
    assert len(ticks([(0, 0)], 2, 4, a, 60)) == 1 + (a - 2) // 4
assert ticks([(0, 0)], 2, 1, 12, 30) == list(range(2, 13))  # 11 requests, corner of Fig. 4
# the hardest plan: 2 then 7
assert ticks([(0, 0), (5, 5)], 2, 4, 3, 8) == [2, 7] and ticks([(0, 0), (6, 6)], 2, 4, 4, 9) == [2, 8]
# our NFT numbers: 584 s and the 608 s limit
assert math.ceil(600 / 16) == 38 and 600 - 16 == 584 and 38 * 16 == 608
# irregular clock example: samples every 16 s but shifted by 3 s; targets 32 s and 640 s
late = [3 + 16 * k for k in range(60)]
compiled = run(lambda t: t <= 576, late, 32, 600, 64)
fixed = run(lambda t: t <= 96 or 608 <= t <= 704, late, 32, 600, 64)
assert compiled == [35] and fixed == [35, 643]
exact = [16 * k for k in range(60)]
for gate in (lambda t: t <= 576, lambda t: t <= 96 or 608 <= t <= 704):
    assert run(gate, exact, 32, 600, 64) == [32, 640]
# S11: a window that is too wide
s = [0, 4, 5, 6.5, 7, 8, 9]
assert run(lambda t: 4 <= t <= 8, s, 1, 2, 1) == [5, 7, 9]
# S7: the pause example (cap 3 accepts the first three equal readings after each pause)
assert run(lambda t: True, [0, 16, 32], 32, 600, 0) + run(lambda t: True, [700, 716, 732], 32, 600, 0) == [32, 732]
# S9: two ticks of lateness
assert window_gate(2, 1, 11, [[2], [3], [7], [9, 10, 11]], 0) == ([2, 3, 7, 11], [(0, 3), (5, 7), (9, 11)])
# shares and percentages quoted
assert round(100 * 2136 / 2790, 1) == 76.6 and round(100 * 1074 / 2790, 1) == 38.5
assert round(100 * 2136 / 2155, 1) == 99.1 and 2790 - 2155 == 635 and round(100 * 128 / 2790, 1) == 4.6
assert round(100 * 5003 / 110276, 1) == 4.5 and 3 ** 12 == 531441 and 9 ** 11 == 31381059609
assert round(100 * 4953 / 107937, 1) == 4.6 and round(100 * 96 / 1895, 1) == 5.1
assert round(100 * 67 / 84, 1) == 79.8 and round(100 * 70629 / 116901) == 60
assert round(100 * 121 / 6835, 1) == 1.8 and round(100 * 251 / 2790) == 9
seen = {}
with open(ROOT / "results/isa_review_r10/comparison/arm_summary.csv", newline="") as f:
    for r in csv.DictReader(f):
        if r["clock"] == "recorded" and r["allowance_s"] == "64":
            seen[r["arm"]] = int(r["served"]), int(r["extra"])
assert seen == {"index_compiled": (128, 1524), "time_compiled": (1074, 83), "output_selector": (251, 0),
                "elapsed_time_gate": (2136, 13), "predetermined_lateness_gate": (2136, 13)}
print("all examples hold")
