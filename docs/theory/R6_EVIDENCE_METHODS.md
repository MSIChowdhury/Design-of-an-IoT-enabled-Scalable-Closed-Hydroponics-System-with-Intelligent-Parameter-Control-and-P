# R6 descriptive evidence protocol

Prepared 2026-12-20 before executing `scripts/86_isa_panel_evidence.py`. The user's
latest instruction authorizes the computations needed for the revision and
requests saved values without manuscript edits or plots. This stage reuses the
existing measured records; it collects no new measurements, replays no controller,
fits no model and changes no frozen output. It is a descriptive, post hoc analysis,
not a preregistered confirmatory test or an independent holdout.

## Inputs and scope

- NFT: the same prepared parquet used by scripts 68 and 77; raw CSV timestamps are
  separately audited in their original order. Five controlled channels use the
  frozen `livegate.yaml` thresholds, physical ranges and executable directions.
  Humidity has no actuator; uncalibrated water level remains excluded.
- Chamber: all locally available trial folders and all four pH/EC channels, parsed
  by the frozen `read_s1_trial` routine. Its malformed-row exclusion log is copied
  into the new results. Original valid-width rows' timestamp order is audited
  separately, including invalid timestamps. The pH threshold is an unverified
  replay rule, not established firmware truth.
- Greenhouse: all locally available greenhouse climate timestamps; no demand-run
  inference because the controller rule is unknown. The declared nominal clock
  is 300 seconds; Excel-day decimal encoding introduces quantization.
- Missing sources are recorded rather than replaced. No `data/Actual/`, archive,
  new external dataset, stand-in or synthetic plant record is used.

## Sampling and sustained-demand summaries

Nominal sample intervals are fixed at NFT 16 s, chamber 10 s and greenhouse 300 s.
For raw-file order and sorted analysis order, record input rows, invalid timestamps,
finite adjacent pairs, duplicate/backward intervals, exact nominal fraction, within
one second fraction, intervals above twice nominal, their share of positive elapsed
interval time, and interval quantiles. Invalid timestamp rows break adjacency;
there is no bridging over them in the raw-order audit. Floating timestamp equality
uses absolute tolerance 0.00001 s only to absorb numerical representation error.
This is not a physical jitter tolerance or a theorem extension.

Compute raw-reading demand directions from the frozen thresholds and executable
actuator directions, with **no hold, gating, persistence replay or cooldown replay**.
Report both all-finite values and in-range/unflagged values; unflagged is not healthy
truth. Missing/ineligible values and demand-direction changes split runs. Also split
at duplicate/backward timestamps and at one of three prespecified clock breaks:

1. Any interval not equal to nominal (strict regular-clock fragments).
2. Any interval more than one second from nominal (descriptive jitter sensitivity).
3. Any interval longer than twice nominal (descriptive gap sensitivity).

For each site/unit/channel/filter/clock rule, summarize run lengths in rows and
observed elapsed span. Thresholds are `p+1` samples with span at least `p*Delta`, and
`p+q+1` samples with span at least `(p+q)*Delta`, using NFT `(p,q)=(2,38)` and chamber
`(2,1)`. Record criteria separately and their intersection, with denominators for
all input rows and eligible executable-demand rows. Row shares count all rows in a
qualifying run, including its priming samples; they are **not matured-demand or
request shares**. Duration sums use only the span from each run's first to last
observed sample, never extrapolating an interval after its last sample. These are
observed same-direction fragments, not evidence that physical demand remained
continuous between measurements, nor proof of empty initial supervisor state.

A complete irregular log does not satisfy the exact regular-clock theorem merely
because many intervals are nominal. The two relaxed clock summaries cannot be used
as theorem validation or as guarantees under jitter. These descriptive counts do
not demonstrate that any deployment required the proposed request schedules.

## Frozen-evidence ledger

Aggregate only the already saved `x1_split.csv` and `e3_frontier.csv` and read the
saved EC identification validation cells at their primary 30-minute horizon:

- Any request during an injected freeze, held-source involvement, and newly accepted
  repeats only remain distinct endpoints with the same outside-rule denominator.
- The transfer criterion remains absolute loss error <=0.05 in at least 80% of the
  84 declared cap/channel pairs; no retuning or changed criterion.
- EC identification retains the >=20-start, >=20% RMSE improvement versus Hold,
  and below-drift criterion. Any strictly smaller RMSE than Hold is also counted
  separately to prevent conflating these endpoints. It is not a new success rule.

Stored CSV rounding is retained. No bootstrap, recomputation of fits, policy replay
or modification of earlier outputs occurs. The source hashes and software versions
are saved with the new tables. A manual provenance table distinguishes installed,
author-confirmed, assumed and replay-selected timers. Optional evidence files are
reported by presence only; existence does not certify their contents.

## Outputs and checks

`results/isa_panel_r6/evidence/`: sampling, fixed interval bins, demand-run summaries,
source availability, parser exclusions, frozen-evidence ledger, parameter provenance,
optional evidence status and a source/version manifest. The command refuses a
nonempty output directory. Focused tests check splitting at missing values, demand
changes, nonpositive/gap timestamps and exact-clock versus jitter definitions.

No main text, supplement, table fragment, diagram, image or plot is generated.
