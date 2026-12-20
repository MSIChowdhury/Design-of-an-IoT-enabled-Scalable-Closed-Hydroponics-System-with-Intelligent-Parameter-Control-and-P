# Exploratory follow-up of the controller-output replay

Added after a second review of the manuscript. Nothing here was fixed in
advance. `scripts/83_gate_replay_followup.py` (committed in d5b92ed before it was
run on the measured logs) reuses the series, policies, seed and onsets of
`scripts/80_gate_replay.py` and asserts that it reproduces the frozen counts
(16,359 / 116,901 / 114,250 cases; commands in windows and matched commands of
every policy). `scripts/84_gate_replay_followup_report.py` writes the tables.
Outputs: `results/theory_v2_followup/`.

## What the 97.7 % measures

| Source | Deadline before onset + P: cases / with request | Other cases | With request | New repeat only | Held only | Both |
|---|---|---|---|---|---|---|
| Our system | 1,971 / 0 | 8,907 | 6,574 (73.8 %) | 4,992 | 1,576 | 6 |
| Chamber EC | 12,204 / 0 | 98,244 | 97,968 (99.7 %) | 35,502 | 19,575 | 42,891 |
| Chamber pH (simulated rule) | 2,184 / 0 | 9,750 | 9,708 (99.6 %) | 3,127 | 2,475 | 4,106 |
| Total | 16,359 / 0 | 116,901 | 114,250 (97.7 %) | 43,621 | 23,626 | 47,003 |

A held reading authorized a request in 70,629 cases (60.4 % of the other cases;
17.8 % on our system, 63.6 % for chamber EC). Checks: with A = 0 all 22,856
cases with a request used new repeats only; with c = 1 all 9,111 of 9,759 used
the held reading.

## Freeze, recovery and each policy's own clean trace (30-min demand freezes)

- Requests during the freeze per segment under timers only: 3.0 on our system,
  179.4 for chamber EC. Cap 2 with A = 0: at most 0.08 and 0.12.
- Our EC, cap 2 with A = 0: 0 requests in the 150 freezes and 150 in the
  recoveries. The earlier "one extra request per freeze" was the first request
  after the readings resume.
- Chamber EC, cap 2 with A = 0: 26.94 of 49.17 reference requests per segment
  unmatched on the clean segments, 48.31 on the frozen ones; difference 21.37,
  paired cluster-bootstrap interval 1.87 to 48.41 over 16 units.

## Mismatch against count (outside the flagged windows)

Interpretation correction (2026-12-20): `match_commands` greedily pairs the
oldest eligible reference request. Its stored delays are matching offsets, not
physical latency or delays of identified requests; even a subset of the
reference times can have nonzero paired offsets. Counts and stored outputs are
unchanged. The displayed table labels now say "offset".


- Our pH, cap 2 with A = 0: 398 reference requests, 370 policy requests (-7.0 %),
  unmatched reference 75.4 / 73.4 / 66.3 % at one / two / four intervals,
  unmatched policy requests 63.8 %.
- Our water temperature: 88 % unmatched, count -51 %.
- Chamber EC: the policy's requests are a subset of the reference requests; the
  unmatched share equals the fall of the count (55.5 %) at every tolerance.

## Simple rules against the cap (requests in windows / unmatched reference outside)

| Policy | Chamber T2 EC | Chamber T3 EC |
|---|---|---|
| Timers only | 413 / 0 % | 5,131 / 0 % |
| Bound rejection | 124 / 0 % | 259 / 0 % |
| Bound rejection, A = 0 | 76 / 0 % | 242 / 0 % |
| Low-EC lockout, half setpoint | 54 / 6 % | 242 / 0 % |
| Low-EC lockout, 0.2 mS/cm (documented level) | 58 / 6 % | 242 / 0 % |
| Cap 2, A = 0 | 50 / 22 % | 242 / 68 % |
| Interlock 15, any change | 143 / 3 % | 419 / 29 % |
| Interlock 15, demanded direction | 142 / 4 % | 411 / 32 % |

In T3 the cap adds nothing to bound rejection with a zero age and suppresses
two thirds of the reference requests. The interlock variant counts any movement
in the demanded direction; the vendor's rule requires 0.1 mS/cm, which was not
replayed.

## CO2 lower limit

With the rated 400 ppm in place of 250 ppm: 4,852 flagged readings (4,521),
447 timers commands (456), 54 in windows (53).

## Theory

`gate_theory.freeze_requests` gives the exact number of requests of a freeze
under a regular clock; a test compares it with the supervisor in 1,296
parameter combinations.
