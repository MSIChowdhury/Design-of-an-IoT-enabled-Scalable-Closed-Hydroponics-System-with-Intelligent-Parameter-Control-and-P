# Gate-limit theory: frozen protocol for the measured-data checks

Declared 2026-12-19, committed with `scripts/77_gate_theory.py` and its tests
before that script has been run on any measured log. The statements are in
`THEORY.md`. The Monte Carlo script (`scripts/78_gate_theory_mc.py`) reads no
measured data and was run during development.

## What has already been seen

All four logs were analysed before (`docs/multisite/`, `docs/livegate/`,
`scripts/68_deployment_audit.py`). Aggregate command counts, flag fractions,
gating-replay counts, benchmark coverages and the EC identification outputs
are known. Not yet computed on any log: run-length distributions, per-episode
durations, per-episode bounds, budget retention, and the quantities of E5 and
E6. This is retrospective evidence, not an untouched holdout.

## Data and definitions (unchanged from earlier protocols)

- **S0**, our experiment-2 log: EC, pH, CO2, Water_Temp, Air_Temp. Setpoints,
  executable directions, physical ranges, 600 s cooldown, 120 s gap and 64 s
  hold age as in `scripts/68`.
- **S1**, Pompeo chamber: EC and pH, four trials, four lines. Rule, flags,
  parser and site timing as in `scripts/74` (no cooldown, persistence two
  samples).
- **S2**, greenhouse challenge: CO2air in six compartments. E3 only, because
  the dosing rule is undocumented.
- S3 (aquaponic logger) is excluded. Its minute-resolution timestamps make
  gaps not estimable and it has no control rule.
- Flags: `flags()` of `scripts/74`. Healthy readings are in range and
  unflagged. A gap longer than the site's `max_gap` ends a run.
- Arms: naive, range + persistence, range + persistence + bound rejection.

## Analyses

**E1, Proposition 1.** For every unit, channel and arm, list the fault
episodes (flagged source reading during demand), compute the bound from the
episode times alone, and count the replayed commands inside each episode.
Report violations, total commands, total bound, duration quantiles and the
share of fault-initiated episodes.
*Prediction:* zero violations. With no cooldown (S1) the bound equals the
count in every episode.

**E2, Corollary 1.** From the naive-arm episodes, report the share of flagged
demand time in episodes at least as long as the site persistence.
*Prediction:* in the S1 EC cells where range + persistence failed the earlier
criterion (T1 to T3), more than half of the flagged demand samples lie in
episodes longer than the persistence.

**E3, Proposition 3.** Per cell (S0: channel; S1: trial x channel, lines
pooled; S2: compartments pooled) compute the run-cap frontier for caps
1, 2, 4, ..., 4096 samples, for permanent faults and for D = 30 samples, and
the exact Neyman-Pearson frontier for D = 30.
*Out-of-sample prediction:* run lengths from the first 40 % of each series
predict the healthy loss in the remaining 60 %. Criterion: absolute error at
most 0.05 for caps 2, 4, 8, 16, 32 and 64 in at least 80 % of the 84
cell-cap pairs. Failure means healthy run lengths are not stationary enough
for a cap learned early to hold later, and is reported as such.
*Descriptive:* the healthy loss at caps of 1, 5 and 30 minutes per cell, and
the largest gap between the cap frontier and the exact frontier at D = 30.

**E4, dose budget (S1 EC, logged requests).** Tumbling one-hour windows per
line, budgets 1, 2, 5, 10, 20, 50, 100 and 200 requests. Report the retained
share of unflagged logged requests and the flagged requests that pass.
Descriptive, no criterion.

**E5, Proposition 4 and Corollary 4 (S1 EC).** Using the fitted gains and
Hold errors already in `results/multisite/identification_*`, report the burst
size and concentrate volume (1.5 mL per request) for alpha = beta = 0.05.
Lines whose gain interval includes zero are "not estimable". Compute u/h at
the 30 min horizon on the eight held-out cells.
*Prediction:* no cell has 0.6 <= u/h <= 1. Each failed cell is then either
below the identifiability ratio or has a gain inconsistent with the data. A
cell inside [0.6, 1] means the signal-to-noise argument does not explain that
failure.
These gains failed validation. The volumes illustrate the formula and are not
estimates of what a probe test would need at that site.

**E6, context gates against the frontier.** On the last 60 % of each S0
channel and each S1 line (healthy readings only, concatenated), inject 2000
stuck-at-last-value faults of 30 samples at seeded uniform onsets. Evaluate
window-range gates (windows 4 to 128, tolerance 0, 1 or 2 resolution steps)
and change-count gates (windows 8 to 256, minimum 2, 3 or 5 changes).
Compare accepted fault samples with the exact frontier at the same healthy
loss.
*Prediction:* no gate setting lies more than one sample below the frontier in
more than 5 % of series-setting pairs. A larger share means context carries
information the run length does not, and the frontier is not a practical
limit on that data.

## Rules

One run of `scripts/77_gate_theory.py` after this commit. Outputs go to
`results/theory/` and `docs/theory/RESULTS.md`. A crash is fixed in the
launcher and disclosed. Any change to a definition after the run is labelled
post-hoc and both versions are reported.
