# Results of the controller-output replay (protocol V2)

Protocol: `docs/theory/PROTOCOL_V2.md`, frozen in commit 0a8710e. Script
`scripts/80_gate_replay.py` was run once (commit 901d40e). Outputs are in
`results/theory_v2/`. Tables and figures come from
`scripts/81_gate_replay_report.py`, which also writes the derived numbers to
`results/theory_v2/posthoc.json`. No new data were collected.

| Hypothesis | Criterion | Outcome |
|---|---|---|
| H1 deadline | no command after the deadline of the hold-time proposition | **met**: 0 commands |
| H2 timing rule | no dose in a freeze that starts a demand when the deadline is before onset + P, in at least 100 cases | **met**: 0 of 16,359 cases |
| H3 value cap | value-dependent cap (q = 0.99) beats run caps on at least 7 of 13 channels | **met at the limit**: 7 of 13 (1 of 5 on our system) |

Other findings:

- Where the timing rule does not apply, a held reading dosed in 114,250 of
  116,901 cases (98 %): 74 % on our system, 99.7 % at the chamber.
- Chamber T3 EC, fixed windows: 5,131 requests under timers only, 259 with
  bound rejection (70 flagged source, 17 held unflagged source); all 102,806
  requests outside the windows are kept.
- A hold time below the persistence is cheap for our CO2 (7 % of commands lost
  without a fault) and costly on coarse channels (pH 66 %, water temperature
  88 %, chamber EC 56 %). During a freeze such a policy misses almost every
  command the clean record needed.
- The best deterministic gate is within 0.42 reading of the randomized
  frontier for faults of 30 samples; a run cap is up to 8.9 readings above it.
- Exploratory: block-to-block prediction of the run-cap loss is within 0.05
  in 309 of 336 pairs.
- The naive replay equals the logged chamber EC request in over 99.99 % of
  rows, but the pH rule in only 57 % to 99 %, so chamber command results rest
  on EC.

Limits: open-loop replay (the plant does not respond), no reference
measurement, injected faults are freezes only, and the protocol was fixed
after the first-stage results were known. No bench test was run.
