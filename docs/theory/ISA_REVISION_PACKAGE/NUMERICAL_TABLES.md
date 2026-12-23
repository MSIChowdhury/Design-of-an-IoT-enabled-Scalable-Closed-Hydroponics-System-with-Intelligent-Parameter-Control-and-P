# Proposed numerical tables for the ISA revision

**Results-only package; not inserted into the manuscript.** These tables extract
or reaggregate completed, frozen software results. No controller, database,
solver or experiment was rerun. CSVs preserve full numerical precision; ages
shown below are rounded to milliseconds. Original-file hashes, exact filters
and formulas are in [TABLES_PROVENANCE.json](TABLES_PROVENANCE.json).

The proposed labels **M1–M6** are package labels, not manuscript numbering.
Prefer M1 or a compact M2 in the main text if space permits; M3–M6 and the full
seven-policy tables can support the supplement. None changes the existing R11
theorem or its evaluation counts.

## Shared definitions and scope

The pinned Mycodo version is **v8.20.3**, commit
`f243e649c0a846fe83fe94907c7f2c23bdc2c473`. Complete unmodified dosing and
Verification modules ran with a mocked framework, clock, database boundary and
outputs. A separate fixture checked the actual query/read helper against real
InfluxDB 2. This is function-level software evidence, not a full-stack deployment
or a physical dosing trial. The fixed-opportunity support model differs from
the manuscript's persistence/request-relative-cooldown model.

“Request” below means an admitted function output call. The once-per-original
arm has additional output authority: its rejected attempts remain in the logs.
For admitted requests at `time <= horizon`, a repeated-use count is
`sum(max(count(identity) - 1, 0))`, using either original A acquisition identity
or stored-row identity. The request total in the same row is its denominator;
these are counts of repeated requests, not counts of faulty sensors. An age
above 360 s violates the imposed original-age comparison threshold; it is not
established chemical harm. Original age is measured from acquisition, not from
Verification publication. The non-averaging Verification configuration copies
A's value; B's provenance is also retained.

In-horizon age/reuse counts exclude the tail. Tail requests are admitted calls
strictly after the evaluation horizon, with no new raw acquisitions after that
horizon. Full-run attempts, admitted calls, blocks, publications and exceptions
include the tail. “Withhold after first” is a deliberately imposed exposure
probe, not a sensor-fault detector.

## M1. Acquisition identity, publication freshness and nominal controls

**Proposed caption.** Function-level comparison under sustained imposed pH 5,
a 300 s dosing period, a 60 s Verification period and a 360 s upstream age
limit. Dosing phase is 10 s, Verification phase is 0, and invocations occur
1 ms after their slots. The horizon is 1,800 s; slots continue through 3,000 s
without further acquisitions. Panel A stops both agreeing inputs after their
first acquisition; panel B acquires new equal values every 15 s. The 299 s
arms change downstream age only, or downstream age plus origin preservation.

**Panel A: stopped acquisition.**

| Arm | Requests | Raw repeats | Row repeats | Age >360 s | Maximum raw age (s) | Tail |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct, age 360 | 2 | 1 | 1 | 0 | 310.001 | 0 |
| Withhold after first | 2 | 1 | 1 | 0 | 310.001 | 0 |
| Verification, age 360 | 3 | 2 | 1 | 1 | 610.001 | 0 |
| Verification, age 299 | 2 | 1 | 0 | 0 | 310.001 | 0 |
| Origin preserved, age 360 | 2 | 1 | 1 | 0 | 310.001 | 0 |
| Origin preserved, age 299 | 1 | 0 | 0 | 0 | 10.001 | 0 |
| Once per original (output) | 1 | 0 | 0 | 0 | 10.001 | 0 |

**Panel B: new equal-valued acquisitions every 15 s.**

| Arm | Requests | Raw repeats | Row repeats | Age >360 s | Maximum raw age (s) | Tail |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct, age 360 | 6 | 0 | 0 | 0 | 10.001 | 2 |
| Withhold after first | 2 | 1 | 1 | 0 | 310.001 | 0 |
| Verification, age 360 | 6 | 0 | 0 | 0 | 10.001 | 3 |
| Verification, age 299 | 6 | 0 | 0 | 0 | 10.001 | 2 |
| Origin preserved, age 360 | 6 | 0 | 0 | 0 | 10.001 | 2 |
| Origin preserved, age 299 | 6 | 0 | 0 | 0 | 10.001 | 1 |
| Once per original (output) | 6 | 0 | 0 | 0 | 10.001 | 1 |

The stopped Verification arm requests at 10.001, 310.001 and 610.001 s from
the same original acquisition. Shortening downstream age gives **zero row
repeats but one raw repeat**. Origin preservation plus age 299 gives one
request in this nominal case; M5 retains its delayed-loop counterexample.
The output-rule arm admits one of three attempts in the stopped case.

Source: [primary_controls.csv](tables/primary_controls.csv), `scenario=stopped`
or `healthy15`. The CSV also retains full-run attempts, blocks, publications,
exceptions, raw-sample counts and individual case IDs for all 35 primary rows.

## M2. Existing recorded-clock stress, with all denominators visible

**Proposed caption.** All seven arms use the same **121,244 existing NFT
timestamps**, spanning **2,544,419 s**, with imposed equal pH 5 readings;
measured chemistry is not replayed. Dosing and Verification phases match M1.
Invocation slots continue through horizon + 1,200 s without new acquisitions.
No desired request plan is specified, so request totals are not target-service
rates. The two panels describe the same seven runs.

**Panel A: requests through the horizon and acquisition-age outcomes.**

| Arm | Requests | Raw repeats | Row repeats | Age >360 s | Maximum raw age (s) | Tail |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct, age 360 | 6,721 | 30 | 30 | 0 | 354.001 | 1 |
| Withhold after first | 2 | 1 | 1 | 0 | 310.001 | 0 |
| Verification, age 360 | 6,835 | 141 | 22 | 121 | 665.001 | 2 |
| Verification, age 299 | 6,813 | 119 | 0 | 99 | 609.001 | 2 |
| Origin preserved, age 360 | 6,714 | 20 | 20 | 0 | 354.001 | 1 |
| Origin preserved, age 299 | 6,684 | 0 | 0 | 0 | 296.001 | 1 |
| Once per original (output) | 6,694 | 0 | 0 | 0 | 309.001 | 1 |

**Panel B: full-run output accounting and exceptions, including the tail.**

| Arm | Attempts | Admitted | Blocked | Logged source exceptions |
| --- | ---: | ---: | ---: | ---: |
| Direct, age 360 | 6,722 | 6,722 | 0 | 1,764 |
| Withhold after first | 2 | 2 | 0 | 8,484 |
| Verification, age 360 | 6,837 | 6,837 | 0 | 1,649 |
| Verification, age 299 | 6,815 | 6,815 | 0 | 1,671 |
| Origin preserved, age 360 | 6,715 | 6,715 | 0 | 1,771 |
| Origin preserved, age 299 | 6,685 | 6,685 | 0 | 1,801 |
| Once per original (output) | 6,837 | 6,695 | 142 | 1,649 |

For shorter-age Verification, **119 repeated uses of original acquisitions
remain despite zero repeated stored rows**; 99 admitted requests use sources
older than 360 s. The origin-preserving 299 s arm has no repeated acquisition
in this trace, but this is not a universal guarantee (M5). More requests under
Verification do not establish better physical control.

Source: [recorded_clock.csv](tables/recorded_clock.csv). Exception counts refer
to the pinned missing-row path: `[None, None]` reaches a threshold comparison
and raises a `TypeError`; the original framework catches and logs loop errors.
Expiry must not be described as graceful rejection with no implementation issue.

## M3. Predetermined schedule realization with a common information budget

**Proposed caption.** Seventy-two distinct timing instances compare an
interval-support compiler with a predetermined latest-source policy. Both know
the complete target plan and source times. The instances vary acquisition
period (15, 300, 600 s), phase (0, 10, 75 s), age (299, 300, 360, 361 s) and
request pattern (`110` or alternating isolated opportunities). Both account
for actual decision times through the expiry tail. Exact execution requires
zero missed targets, extra requests and post-horizon requests.

| Outcome / common denominator | Support compiler | Fixed latest source |
| --- | ---: | ---: |
| Exact executions / all 72 timing instances | 48/72 | 36/72 |
| Exact executions / 48 feasible instances | 48/48 | 36/48 |
| Targets served / 168 targets in feasible instances | 168/168 | 168/168 |
| Extra requests in the 48 feasible instances | 0 | 26 |
| Tail requests in the 48 feasible instances | 0 | 0 |
| Infeasible instances | 24; no witness executed | 24 executed |
| Missed targets in the 24 infeasible instances | Not executed | 16 |
| Extra requests in the 24 infeasible instances | Not executed | 52 |

| Acquisition period (s) | Instances | Compiler exact | Fixed latest exact |
| --- | ---: | ---: | ---: |
| 15 | 24 | 20 | 12 |
| 300 | 24 | 20 | 16 |
| 600 | 24 | 8 | 8 |

The compiler's 24 infeasible rows are **not failed executions or achieved
empty schedules**. Among the same 48 feasible instances, the fixed policy
misses no target but adds 26 requests across 12 instances. Its performance does
not establish optimality of that simple policy. Both policies are predetermined;
this comparison does not establish feedback superiority.

Sources: [schedule_comparison.csv](tables/schedule_comparison.csv) and
[schedule_by_period.csv](tables/schedule_by_period.csv). At the 15 s acquisition
period, four isolated-startup cases remain infeasible (phases 0 or 10 s, ages
360 or 361 s). Frequent acquisition does not supply a missing prehistory.

## M4. Verification domains and evidence boundaries

**Proposed caption.** Bounded checks of the ideal source-preserving,
fixed-opportunity support criterion. Counts for the two terminal contracts
overlap. The full support run reports **zero mismatches**; counts must not be
summed into a number of independent experiments.

| Domain / terminal contract | Settings | Acceptance subsets executed | Desired schedules checked | Feasible schedules |
| --- | ---: | ---: | ---: | ---: |
| exhaustive / finite | 28,672 | 326,592 | 326,592 | 75,240 |
| exhaustive / quiescent | 28,672 | 326,592 | 326,592 | 56,812 |
| irregular / finite | 200 | 11,273 | 9,404 | 414 |
| irregular / quiescent | 200 | 11,273 | 9,404 | 365 |

The exhaustive domain independently selects source and decision subsets of
`{0,1,2,3,4,5}` with age 0–6. The irregular domain has 200 seeded cases with
quarter-second timestamps and availability delays. The abstract age-zero
support is empty; it is not the actual Mycodo configuration-zero behavior.
The quiescent contract adds decisions through all possible source expiries.

**Separate software checks and artifact accounting.** These are different
units, not additional desired schedules.

| Evidence | Count | Unit / result |
| --- | ---: | ---: |
| Controller matrix | 1,050 | constructed cases; Source-function execution; exceptions retained |
| Recorded clock | 7 | arms on the same 121244 timestamps; Existing clock only; imposed sustained demand |
| Schedule comparison | 72 | distinct timing instances; 144 policy rows; 48 feasible compiler witnesses; 0 execution mismatches |
| Precision | 7 | boundary cases; Saved outcomes in precision_cases.csv |
| Phase/freshness map | 288 | constructed cells; 159 feasible; support summary reports 0 mismatches |
| Actual InfluxDB | 20 | synthetic query fixtures; 20 passed; 0 mismatches |
| Saved-artifact controller audit | 15,855 | scalar summary values checked; Passed; no experiment rerun |
| Expected source errors, all runs | 25,456 | logged TypeError events across full controller study; All expected; no unexpected exception suppressed |

Sources: [support_verification_domains.csv](tables/support_verification_domains.csv)
and [evidence_inventory.csv](tables/evidence_inventory.csv). The query fixture
uses **InfluxDB 2.7.12** and the pinned original query/read helper; it does not
validate the complete Mycodo application, concurrent production writes or
hardware. The controller audit checked 45,655 request events, 183,185 publication
events and 570,381 query events against saved summaries. Its 25,456 expected
source errors include deliberately empty/expired startup and tail conditions.
Numerical checks and AI-assisted artifact audits do not replace human proof
approval.

## M5. Negative controls and limits on configuration claims

**Proposed caption.** Primary controls use M1's phases and horizon. Counts are
admitted requests through 1,800 s. Equal readings acquired anew have distinct
identities; sensor disagreement enforces a declared agreement condition without
identifying which sensor is wrong.

| History | Direct | Withhold | Verification 360 | Verification 299 | Origin 360 | Origin 299 | Once/original |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| New equal values every 300 s | 6 | 2 | 6 | 6 | 6 | 6 | 6 |
| New equal values every 600 s | 6 | 2 | 6 | 6 | 6 | 3 | 3 |
| B disagrees after first acquisition | 6 | 2 | 2 | 1 | 2 | 1 | 1 |

The stricter origin-age or identity rules halve the count from six to three
in the 600 s sparse control. This is an observed request trade-off, not evidence
that either count is physically preferable.

**Phase and delayed-loop matrix.** Each arm covers 150 overlapping constructed
cases; totals below are not field rates. Original-age and repeated-use counts
exclude tails. Maximum uses per acquisition is a maximum over cases.

| Arm | Cases | Maximum uses / acquisition | Raw repeats | Requests at age >360 s |
| --- | ---: | ---: | ---: | ---: |
| Direct, age 360 | 150 | 2 | 72 | 0 |
| Withhold after first | 150 | 2 | 60 | 0 |
| Verification, age 360 | 150 | 3 | 164 | 128 |
| Verification, age 299 | 150 | 3 | 141 | 108 |
| Origin preserved, age 360 | 150 | 2 | 53 | 0 |
| Origin preserved, age 299 | 150 | 2 | 18 | 0 |
| Once per original (output) | 150 | 1 | 0 | 12 |

Origin preservation plus age 299 still permits two uses when actual decisions
are closer together than their nominal period. Conversely, the output rule
prevents repeated identities but permits 12 old first uses elsewhere in the
grid. Identity uniqueness and acquisition freshness are separate conditions.

Sources: [primary_controls.csv](tables/primary_controls.csv) and
[matrix_cautions.csv](tables/matrix_cautions.csv). Simultaneous
publication/query phases retain the actual exclusive query endpoint; M1's
phase pair avoids that coincidence.

## M6. Exact timing and query boundary examples

**Proposed caption.** Seven saved source-function cases. Source times,
invocation times and output calls are in seconds. Empty output means no
request call in that case. These are output-call records, not measured doses.

| Case | Configured age | Source times | Invocation times | Output calls |
| --- | ---: | ---: | ---: | ---: |
| age359999 | 360 | 0 | 359.999 | 359.999 |
| age360 | 360 | 0 | 360 | 360 |
| age360001 | 360 | 0 | 360.001 | — |
| same_timestamp | 360 | 300 | 300 | — |
| zero_age_fallback | 0 | 0 | 10000 | 10000 |
| timer_equality | 360 | 299 | 300, 300.001 | 300, 300.001 |
| late_short_spacing | 299 | 598 | 599, 600 | 599, 600 |

The 360 s lower age boundary is inclusive; the query-time upper boundary is
exclusive. Configured age zero invokes the long-history fallback rather than
immediate expiry. Equality at the scheduled timer can leave that timer
unadvanced, allowing calls at 300 and 300.001 s. A delayed call at 599 s followed
by 600 s likewise permits reuse at age 299 despite a nominal 300 s period.
These are reasons to use actual query times and positive expiry semantics in
configuration advice.

Source: [precision_cases.csv](tables/precision_cases.csv).

## Extraction checks and remaining limits

The package re-read source summaries and checked their row counts, paired
schedule-instance keys, primary arm counts, request accounting, schedule
subsets and reported counterexamples. Every source file was hashed before
and after extraction. No source artifact changed. The CSVs retain individual
case IDs or aggregate definitions, and the provenance file records source
freeze commits separately for support and controller/database runs.

This package supports a concrete software example of timestamp/provenance
composition and a conditional fixed-opportunity scheduling result. It does
not establish mandatory acceptance-only deployment, chemical or agronomic
benefit, field prevalence, feedback superiority, globally optimal control or
human author signoff. The author-only declarations remain outside this package.
