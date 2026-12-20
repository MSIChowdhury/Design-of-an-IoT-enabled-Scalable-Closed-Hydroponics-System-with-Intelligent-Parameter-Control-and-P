# Gate-limit theory: results

> Historical stage-1 record. Later corrections and restrictions are stated in
> `Paper Files/main_theory.tex` and its supplement. The new request-service
> result and scope audit are in [COMMAND_FRONTIER.md](COMMAND_FRONTIER.md).
> Do not use this earlier account as the final statement of current claims or
> rerun its analysis under the present no-new-experiments constraint.

Statements: [THEORY.md](THEORY.md). Protocol: [PROTOCOL.md](PROTOCOL.md),
frozen with the code at commit `e7aab11` before the measured-data run.
`scripts/77_gate_theory.py` ran once (92 s in Docker) and needed no fix.
Tables: `results/theory/`. Figures: `Paper Files/figure/theory/`. LaTeX table
fragments: `Paper Files/tables_theory/`. Rebuild with `make gate-theory`.

All logs had been analysed before, so this is retrospective evidence.

## Verdicts against the frozen predictions

| Check | Prediction | Result |
| --- | --- | --- |
| E1 command bound | no episode exceeds the bound; equality without cooldown | **met**: 0 violations in 2,874 episodes; bound equals count in every chamber cell |
| E2 persistence | > 50 % of flagged demand samples in long episodes for chamber EC T1 to T3 | **met**: 64 %, 88 %, 99 % |
| E3 run-cap loss, out of sample | error <= 0.05 in >= 80 % of 84 cell-cap pairs | **failed**: 67 of 84 (79.8 %) |
| E5 identifiability | no held-out cell with 0.6 <= u/h <= 1 | **failed**: 1 of 8 cells in that band |
| E6 context gates | <= 5 % of settings more than one sample below the frontier | **met**: 0 of 1,332; lowest excess -0.14 sample |

Monte Carlo (`scripts/78`, no measured data): 0 bound violations in 36
supervisor settings, formula and simulated loss within 0.032, 0 of 648
context-gate settings more than 0.15 sample below the frontier, and the burst
size gave 95.0 % power at 5.0 % false alarms in all five gain ratios.

## E1 and E2: the command bound, and what persistence removes

The bound uses only episode start and end times, the persistence and the
cooldown. It was never exceeded. In the chamber, which has no cooldown, it
reproduces every count, so the earlier gating-replay table follows from
episode lengths alone.

| Unit | Arm | Episodes | Commands | Bound | Longest episode |
| --- | --- | ---: | ---: | ---: | ---: |
| Ours pH | naive | 422 | 125 | 422 | 144 s |
| Ours pH | range + persistence | 71 | 0 | 12 | 31 s |
| Ours CO2 | naive | 744 | 219 | 752 | 3,683 s |
| Ours CO2 | range + persistence | 542 | 9 | 43 | 79 s |
| Chamber T2 EC | naive | 37 | 346 | 346 | 2,841 s |
| Chamber T2 EC | range + persistence | 37 | 327 | 327 | 2,841 s |
| Chamber T3 EC | naive | 66 | 5,003 | 5,003 | 12,156 s |
| Chamber T3 EC | range + persistence | 66 | 4,953 | 4,953 | 12,156 s |
| Chamber T3 EC | + bound rejection | 54 | 70 | 70 | 30 s |

With our 600 s cooldown the bound is loose (422 against 125 for pH), because
most episodes begin while an earlier command's cooldown is still running.

Corollary 1 explains the multi-site failure. In our system 96 % of pH fault
episodes are shorter than the persistence, and only 19 % of flagged demand
samples lie in longer ones. In chamber trial 3, 99 % of flagged EC demand
samples lie in episodes longer than the persistence, the longest lasting
3.4 h. Persistence can remove only the first two samples of each. Also, 39 %
to 65 % of the chamber EC episodes were fault-initiated; the rest began
during an existing demand, where persistence removes nothing.

Figure: `episode_lengths`. Table: `command_bound.tex`.

## E3: the price of liveness

Share of healthy readings a run cap refuses, by cap length:

| Unit | Step | 99th pct. run (samples) | 1 min | 5 min | 30 min |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ours CO2 | 16 s | 1 | 0.000 | 0.000 | 0.000 |
| Ours EC | 16 s | 4 | 0.003 | 0.000 | 0.000 |
| Ours pH | 16 s | 12 | 0.171 | 0.014 | 0.000 |
| Ours air temperature | 16 s | 55 | 0.559 | 0.237 | 0.011 |
| Ours water temperature | 16 s | 73 | 0.714 | 0.340 | 0.025 |
| Chamber EC (4 trials) | 10 s | 24 to 45 | 0.25 to 0.40 | 0.05 to 0.13 | 0.000 to 0.009 |
| Chamber pH (4 trials) | 10 s | 23 to 47 | 0.25 to 0.45 | 0.04 to 0.13 | 0.001 to 0.010 |
| Greenhouse CO2 | 300 s | 2 | 0.025 | 0.025 | 0.000 |

A stuck probe can be caught within a minute at no cost on our CO2 and EC
channels. The same cap on the temperature channels refuses 56 % to 71 % of
healthy readings. This is the mechanism behind the earlier benchmark result
that learned liveness cut stuck coverage from 0.982 to 0.273. The two numbers
use different definitions and were not reconciled here.

**Out-of-sample prediction failed, narrowly.** Run lengths from the first
40 % of each series predicted the later loss within 0.05 in 67 of 84 pairs.
The median error was 0.018 and the largest 0.225. All 17 misses come from
five cells: our pH and water temperature, and chamber T1 EC, T3 EC and T3 pH.
In those cells the healthy run-length distribution changed over the
deployment. A cap tuned early does not keep its false-refusal rate there.

**Post-hoc: a cap is not optimal against faults of known length.** For the
30-sample faults of the benchmark, the exact frontier lies up to 8.9 accepted
samples (of 30) below the cap frontier on the chamber data and up to 5.3 on
our pH. Healthy runs are heavy-tailed, so a run far longer than 30 samples is
evidence of a healthy flat signal, and the best gate for a known 30-sample
fault refuses a band of run lengths and accepts longer ones. This only works
when the fault length is known. For faults of unknown length the cap is
optimal (Proposition 3a). E6 was compared against the exact frontier, so its
verdict is unaffected. The frozen summary field `e3_max_cap_minus_exact_d30`
(28.0) included caps longer than any observed run and is superseded by
`posthoc.json`.

Figures: `run_cap_frontier`, `loss_prediction`, `mc_liveness_map`.
Table: `price_of_liveness.tex`.

## E6: nothing simple beats the frontier

Across 37 series and 36 gate settings each, no window-range or change-count
gate accepted fewer stuck samples than the exact run-length frontier at the
same healthy loss, beyond 0.14 sample of sampling noise. Most were far worse.
Conditioning on recent variability therefore added nothing to the run length
on these logs. Figure: `context_gates`.

## E4: a dose budget bounds, but does not discriminate

| Trial | Budget per hour | Unflagged requests retained | Flagged requests passed |
| --- | ---: | ---: | ---: |
| T2 | 10 | 9.5 % | 30 of 346 |
| T2 | 200 | 63.7 % | 225 of 346 |
| T3 | 10 | 4.9 % | 228 of 5,003 |
| T3 | 200 | 57.1 % | 3,075 of 5,003 |
| T4 | 10 | 77.8 % | 26 of 26 |

A budget caps fault-driven requests at B per window whatever the sensor
reads, as Proposition 1 states. It removes flagged and unflagged requests in
nearly equal proportion. The chamber firmware requests a dose on every 10 s
sample below the threshold, up to 360 per hour, so any budget that limits a
3.4 h fault also removes most ordinary requests. Whether those ordinary
requests were needed cannot be judged without delivered volume. The budget is
a worst-case limiter, not a fault filter. Figure: `dose_budget`.

## E5: excitation

At the 30 min horizon, six of the eight held-out cells lie below the
identifiability ratio (u/h from 0.004 to 0.19), so no model could have met
the earlier criterion there. One cell (line 4, T3) has u/h = 7.2: the fitted
gain predicts changes seven times larger than any observed, so the gain does
not transfer. One cell (line 3, T3) has u/h = 0.64, inside the identifiable
band, yet the model was 19 % worse than Hold. Signal-to-noise explains six of
eight failures, not all. The remaining two are model error.

Burst sizes from the fitted gains, for a 5 % false-alarm and 5 % miss rate
over 30 min: 26 to 27 requests (about 40 mL of concentrate) on line 4, 283 to
286 requests (about 430 mL) on line 3, and 843 to 925 requests (about 1.3 L)
on line 2. Line 1 is not estimable. These gains failed validation, so the
volumes illustrate Proposition 4 and are not site estimates. Table:
`excitation.tex`.

## What the manuscript can and cannot claim

Supported:
1. The command bound is exact without cooldown and never exceeded with it
   (2,874 measured episodes, 36 simulated settings).
2. Persistence removes fault-initiated episodes shorter than itself and
   nothing else. Episode lengths explain why it worked on our pH and failed
   on chamber EC.
3. Among single-channel gates, stuck readings can be traded against healthy
   readings only along the run-length frontier. Tested context gates did not
   beat it on 37 measured series.
4. The price of liveness differs by orders of magnitude between channels and
   is set by resolution relative to signal movement.
5. Bound rejection is the zero-cost case of the same rule.

Not supported:
1. A run cap learned early keeps its false-refusal rate (failed, five cells).
2. Signal-to-noise alone explains the identification failure (six of eight).
3. A dose budget is an efficient fault filter.
4. Anything about delivered volume, crop effect, drift or in-range bias.

Not done: comparison with the eleven benchmark validators on a common
definition, demand-weighted loss, and the aquaponic site.
