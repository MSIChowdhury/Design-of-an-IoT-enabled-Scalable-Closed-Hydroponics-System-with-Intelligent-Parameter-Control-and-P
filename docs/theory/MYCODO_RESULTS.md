# Mycodo software study: results and implications for the ISA paper

Completed 2026-12-22 against the unchanged `isa-finite-age-r11` manuscript.
This report executes the authorized [study plan](MYCODO_ASSESSMENT_AND_PLAN.md).
The paper, its figures, old results and raw observations were not edited.

**The finding strengthens the engineering motivation, with a narrower claim
than a deployed dosing benefit.** Actual Mycodo function code reproduces held
measurement reuse and shows that repeatedly publishing a derived value can
extend the influence of an old acquisition. A real InfluxDB fixture confirms
the tested query semantics. Simple timestamp preservation can fix the tested
age-budget problem; the results do not establish that feedback or WindowGate
is necessary. The original paper's regular-clock theorem remains a different
controller model and is not applied to Mycodo by substituting its timer values.

## What was executed

The pinned upstream release is Mycodo v8.20.3, commit
`f243e649c0a846fe83fe94907c7f2c23bdc2c473`. Its unmodified
[pH/EC function](https://github.com/kizniche/Mycodo/blob/f243e649c0a846fe83fe94907c7f2c23bdc2c473/mycodo/functions/regulate_ph_ec.py)
and [Verification function](https://github.com/kizniche/Mycodo/blob/f243e649c0a846fe83fe94907c7f2c23bdc2c473/mycodo/functions/verification.py)
ran through their constructors, initialization and loops. The exercised channel
was pH with imposed sustained demand. Framework services, timestamps, storage
and output calls were explicit adapters; no pump or installed controller ran.
The separate real-database fixture executed the actual pinned query/read helper
against an isolated, disposable InfluxDB 2.7.12 server.

| Stream | Completed domain | Outcome |
|---|---:|---|
| Controller history/phase/policy grid | 1,050 cases | Requests, identities, ages and expected source exceptions saved |
| Existing NFT timestamps transplanted as arrivals | 121,244 timestamps, 7 policies | All arms complete; measured pH values not used |
| Required-schedule comparison | 72 instances, 2 policies, 144 rows | 48 compiler-feasible; all 48 actual executions exact |
| Source/query/timer precision cases | 7 | Boundaries, zero fallback and short actual spacing recorded |
| Real InfluxDB fixtures | 20 | 20 passed, 0 mismatches |
| Ideal support criterion, each of two terminal contracts | 28,672 settings; 326,592 desired schedules | 0 mismatches |
| Irregular support criterion, each contract | 200 settings; 9,404 desired schedules | 0 mismatches |
| Imposed freshness/phase sensitivity | 288 cells | 159 feasible, 0 mismatches |
| Repository regression suite | 541 tests | Passed; 14 existing dependency deprecation warnings |

These are software domains, some overlapping, not independent plant trials.
Numerical agreement does not replace mathematical proof or human author review.
Protocol and source freezes precede each full run. See the
[execution record](MYCODO_RUN_LOG.md), [controller methods](MYCODO_STUDY_METHODS.md),
[database methods](MYCODO_DATABASE_METHODS.md), and
[internal source audit](MYCODO_TECHNICAL_AUDIT.md).

## 1. Withholding does not clear a stored reading

The primary stopped-input case admits one acquisition at time 0, uses dosing
phase 10 s, Verification phase 0, and invokes loops 1 ms after nominal slots.
The dosing period is 300 s, downstream age 360 s unless stated, and Verification
uses its default 60 s period and 360 s input ages. No further acquisitions arrive.

| Policy | Requests through 1,800 s | Last request / original-source age (s) | Maximum requests per stored row | Maximum requests per original acquisition |
|---|---:|---:|---:|---:|
| Direct input | 2 | 310.001 | 2 | 2 |
| Withhold all later updates | 2 | 310.001 | 2 | 2 |
| Original Verification | 3 | 610.001 | 2 | 3 |
| Verification, downstream age 299 s | 2 | 310.001 | 1 | 2 |
| Preserve acquisition timestamp, age 360 s | 2 | 310.001 | 2 | 2 |
| Preserve acquisition timestamp, age 299 s | 1 | 10.001 | 1 | 1 |
| At most one output per acquisition | 1 admitted of 3 attempts | 10.001 | 1 | 1 |

Source: `controller/cases.csv`, cases `grid_0672`–`grid_0678`, relative to
`results/mycodo_study/`; request/publication traces give every event.
Verification publishes six rows from the same acquisition. Shortening the
age of those rows prevents repeated use of each row in this nominal example,
but still permits two requests from the same original acquisition. Origin
preservation is a storage-interface adaptation; the last arm has additional
output authority. Neither should be called an unchanged acceptance-only gate.

The healthy control matters: with new, equal-valued acquisitions every 15 s,
all six non-withholding policies produce six in-horizon requests and none
reuses an acquisition at this primary phase. A flat value alone therefore does
not establish a frozen sensor, and the default configuration does not create
a universal scheduling obstruction. Acquisitions cease at 1,800 s; the saved
1,200 s observation tail reveals further requests and must be kept separate
from these in-horizon counts.

## 2. The recorded-clock result separates publication freshness from source freshness

All rows below use exactly the same 121,244 recorded arrival times and imposed
pH value 5 for both verification inputs. The horizon is 2,544,419 s. The dosing
clock is independently generated, with the primary phases above. These are
not measured Mycodo requests or a replay of the NFT firmware.

“Repeat” means an admitted request after the first admitted request from that
identity within the horizon. The 360 s budget refers to original acquisition
age, not chemical harm. Exception counts include the observation tail.

| Policy | In-horizon requests | Repeats per original acquisition, summed | Repeats per stored row, summed | Requests at original age >360 s | Largest original age (s) | Requests after horizon |
|---|---:|---:|---:|---:|---:|---:|
| Direct | 6,721 | 30 | 30 | 0 | 354.001 | 1 |
| Withhold after first acquisition | 2 | 1 | 1 | 0 | 310.001 | 0 |
| Verification | 6,835 | 141 | 22 | 121 | 665.001 | 2 |
| Verification + age 299 s | 6,813 | 119 | 0 | 99 | 609.001 | 2 |
| Preserve origin + age 360 s | 6,714 | 20 | 20 | 0 | 354.001 | 1 |
| Preserve origin + age 299 s | 6,684 | 0 | 0 | 0 | 296.001 | 1 |
| Once per original acquisition | 6,694 | 0 | 0 | 0 | 309.001 | 1 |

Source: `controller/recorded_clock.csv`. Withholding is an exposure probe,
not a useful fault detector. There is no required target schedule in this
experiment, so these counts are not service rates or evidence of improvement
in dose delivery. Timestamp-preserving verification can miss opportunities
relative to direct input because it samples/publishes on its own clock.

The practical lesson is to specify **which timestamp the age limit constrains**.
A downstream database-age limit does not necessarily constrain the age of the
original information. Agreement between two cached values does not make them
new acquisitions. Origin preservation with a positive age is sufficient for
the tested source-age contract; it is not evidence that every application
needs a more elaborate controller.

## 3. Important counterexamples and negative findings

- **Nominal period is not minimum request spacing.** The actual phase-anchored
  loop requests at 599 and 600 s from source 598 with age 299 s. Exact timer
  equality can also produce calls at 300 and 300.001 s. Therefore age below
  the nominal 300 s period is not a universal one-use guarantee. The wider
  grid contains repeated acquisitions even with origin preservation plus
  age 299 s when the first invocation is delayed.
- **Identity suppression is not a freshness check.** The once-per-acquisition
  comparator prevents repeats, but can first admit an already old acquisition
  in other phases. Its clean primary/recorded outcome is not a universal
  source-age guarantee.
- **Zero is not immediate expiry in this API.** The real helper interprets a
  zero or None range as its long fallback range. The precision case requests
  from a 10,000 s-old source with the zero setting. Use a positive, explicitly
  checked age; do not translate the paper's mathematical age zero into this
  configuration value.
- **Missing measurements can raise an exception.** The real reader returns
  `[None,None]`; the dosing function can compare None with a threshold and
  raise TypeError. Its outer controller catches exceptions and later continues.
  The harness preserves and counts this behavior. Recorded-clock counts are
  1,764 / 8,484 / 1,649 / 1,671 / 1,771 / 1,801 / 1,649 for the seven policies
  in table order, including the tail. They are not zero-error executions or
  proof of a graceful expiry path. An earlier incorrect development mock was
  corrected before the frozen full run and its superseded smoke is retained.
- **Coincident events have a visibility convention.** A new publication exactly
  at query time is excluded by the Flux stop boundary, whereas an older
  origin timestamp can be eligible. The primary phase avoids this tie; the
  phase sweep retains it and its interpretation limit.

The real database fixtures independently reproduce inclusive expiry, exclusive
query time, integer-duration conversion, duplicate-point replacement and the
empty sentinel. They do not test full daemon concurrency or asynchronous writes.

## 4. What the additional mathematics contributes

The [fixed-opportunity proof](MYCODO_FIXED_OPPORTUNITY.md) uses the actual
query opportunities, a common source age, empty initialization and sustained
same-direction demand. A source supports precisely the decisions where it is
available and its stored timestamp lies in the query range. A desired schedule
is achievable exactly when the union of supports contained in that schedule
covers it. Every subset is achievable exactly when every opportunity has a
singleton-support source. This is an elementary interval-coverage bridge,
not a standalone claim of theoretical novelty.

For an isolated interior opportunity on a perfect 300 s query clock with
age 360 s, the eligible source must be older than 60 s and no older than
300 s at use, subject to actual availability and the stated endpoint convention.
An imposed freshness budget of at most 60 s therefore conflicts with isolation
in this model. No such freshness requirement is asserted to be deployed.

The compiler finds 48 of 72 schedule instances feasible and all 48 execute
exactly through the pinned dosing function, including the supplied no-request
tail. The simpler latest-source policy executes exactly in 36 of those 48;
the remaining 12 introduce 26 extra requests while missing no required request.
Both policies know the full plan and arrival clock in advance. This establishes
a value for source selection under a specified schedule, not for feedback.
The other 24 instances are reported infeasible rather than counted as empty
successful executions. Even the healthy 15 s family has four startup failures
among 24 instances; empty initialization must not be dropped from the claim.

## 5. Recommended later use in the paper

1. Add one compact real-software case in the engineering discussion or
   supplement: withholding leaves a held row, and derived-row timestamp refresh
   can extend original-source influence. Cite the immutable upstream release
   and this reproducibility package.
2. Explain the operating constraint conditionally: an upstream measurement
   gateway may control updates while a fixed downstream controller retains
   rows. Mycodo is configurable open-source software; this study does not
   establish an inaccessible-firmware installation or prevalence of defaults.
3. Retain the paper's central persistence/cooldown framework. Place this
   different fixed-opportunity criterion in a short supplement or engineering
   note; do not present Mycodo as executing Proposition 1 unchanged.
4. Show the healthy control, simple timestamp remedy and short-spacing
   counterexample alongside the stopped-source example. Preserve the R10
   finding that a fixed gate matched the elapsed gate; this study does not
   reverse it.
5. Use the saved [figure/table instructions](MYCODO_FIGURE_INSTRUCTIONS.md)
   only when paper/graphics editing is separately authorized. No figure was
   rendered during this work. Keep author declarations blank as instructed.

This substantially narrows the “only a hypothetical retained-reading mechanism”
objection. It leaves mandatory acceptance-only deployment, physical dosing
benefit, and human verification open. Do not claim unquestionable novelty,
complete real-system validation or guaranteed journal acceptance.

## Evidence navigation

All numerical artifacts are in `results/mycodo_study/`: full controller traces
and CSVs, database fixtures/generated queries, support counts/witnesses,
source manifests, development history, test/lint output and integrity checks.
The source cache is ignored and reproducible with script107; no upstream code
or external raw dataset is redistributed in this package.

- [Detailed controller results and aggregation audit](MYCODO_CONTROLLER_RESULTS.md)
- [Real-database results and audit](MYCODO_DATABASE_RESULTS.md)
- [Fixed-opportunity proof and bounded-check domains](MYCODO_FIXED_OPPORTUNITY.md)
- [Execution and preservation record](MYCODO_RUN_LOG.md)
- [Future figure and table instructions](MYCODO_FIGURE_INSTRUCTIONS.md)

Remaining limits: simulated hardware and imposed sensor demand; pH path only;
no full installed Mycodo stack, EC arbitration, physical volumes, new crop data
or human proof sign-off. The isolated database was removed after its run.
