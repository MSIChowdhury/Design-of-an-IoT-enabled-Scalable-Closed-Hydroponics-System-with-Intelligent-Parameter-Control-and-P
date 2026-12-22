# Mycodo: future figure and table instructions

2026-12-22. **Ideas and checked values only: no figure has been rendered and no
manuscript or existing image has been changed.** These instructions were checked
against the completed saved outputs, without rerunning an experiment. Use only
the full-run directories below, not either development smoke directory.

The strongest presentation is three figures: an explanatory provenance timeline,
the recorded-clock comparison, and the isolated-request design map. If space is
tight, retain the timeline and move the other two to the supplement. None should
be presented as a greenhouse trial, physical benefit, feedback advantage or an
installed Mycodo-stack evaluation. See `MYCODO_STUDY_METHODS.md` and
`MYCODO_TECHNICAL_AUDIT.md` for the execution boundaries.

## 1. Acquisition time and publication time lead to different request histories

**Question:** Can a newly timestamped Verification row still refer to the same
old acquisition, and what does that change at the dosing interface?

Use a two-panel timeline/count figure. Panel A shows the stopped-source example;
Panel B is the healthy 15-second-acquisition control. Plot acquisition markers,
Verification publication markers and request markers with different shapes.
Connect each request to its original acquisition, not merely its stored row.
Use a separate thin connector or label for the row's timestamp. Mark the 360 s
original-age boundary and the last permitted stored-row age. Do not merge the
two meanings of age in one unlabeled color scale.

Data:

- `results/mycodo_study/controller/cases.csv`: filter `phase=10`,
  `verification_phase=0`, `invocation_pattern=nominal`; use `scenario=stopped`
  and `scenario=healthy15` separately.
- `results/mycodo_study/controller/requests.csv.gz`: join those `case_id`s;
  use `time`, `allowed`, `raw_id`, `raw_time`, `timestamp`, `source_age`,
  `stored_age`. A rejected output-adapter attempt is not an admitted request.
- `results/mycodo_study/controller/publications.csv.gz`: same join; use
  `publication_time`, `timestamp`, `raw_id`, `raw_time`.

The stopped example has one A/B acquisition at time 0. For ordinary Verification
(`grid_0674`), six publications occur at 0.001, 60.001, 120.001, 180.001,
240.001 and 300.001 s. All refer to `A:0`; their row timestamps equal publication
time. Origin preservation (`grid_0676`) makes the same six publications but
keeps row timestamp 0, yielding one stored row through upserts.

Checked request times, all within the 1,800 s evaluation horizon:

| Arm | Stopped case | Admitted request times (s) | Maximum original age (s) |
|---|---|---|---:|
| Direct | `grid_0672` | 10.001, 310.001 | 310.001 |
| Withhold after first acquisition | `grid_0673` | 10.001, 310.001 | 310.001 |
| Verification, age 360 | `grid_0674` | 10.001, 310.001, 610.001 | 610.001 |
| Verification, age 299 | `grid_0675` | 10.001, 310.001 | 310.001 |
| Origin preservation, age 360 | `grid_0676` | 10.001, 310.001 | 310.001 |
| Origin preservation, age 299 | `grid_0677` | 10.001 | 10.001 |
| Once per original identity | `grid_0678` | 10.001 | 10.001 |

At 610.001 s, the ordinary Verification request uses the row timestamped
300.001 s: its stored age is 310 s, but its acquisition age is 610.001 s.
At 310.001 s the shorter-age Verification arm uses that new row with stored
age 10 s, so a 299 s row-age setting still permits a second request from `A:0`.
The once-per-identity arm also attempts requests at 310.001 and 610.001 s but
blocks both at the output adapter; show these as crossed/open markers and label
its additional output authority.

Healthy control: cases `grid_0042` through `grid_0048` in the same policy order
admit **6, 2, 6, 6, 6, 6, 6** requests through 1,800 s. Every arm except
withholding uses distinct raw identities for these requests, with maximum
original age 10.001 s. Thus equal numerical readings acquired anew are not
counted as repeated use of one acquisition. Do not hide this control or imply
that repeated requests are inevitable under healthy acquisition.

For compactness the timeline may show 0–700 s, with the full-horizon counts
printed beside each row. State that no later requests occur in these stopped
examples through 3,000 s. Healthy inputs stop at 1,800 s and do have tail requests;
do not imply healthy quiescence from the six-request counts.

Suggested message: “Publication freshness and acquisition freshness are different
contracts.” This is an explanatory source-informed example, not a randomly
selected performance trial or evidence that any request caused chemical harm.

## 2. Recorded-clock comparison: distinguish raw reuse from row reuse

**Question:** Does shortening the permitted row age remove repeated use of an
original acquisition when Verification republishes it?

Use aligned horizontal bars for (A) repeated admitted requests by original
identity versus stored-row identity and (B) admitted requests whose original
source age exceeds 360 s. Print the total admitted count separately; fewer
requests are not automatically better. A third small panel or adjacent table
can show maximum original age. Avoid a single “safety improvement” score.

Data: `results/mycodo_study/controller/recorded_clock.csv`, all seven rows.
The clock has 121,244 existing NFT timestamps, horizon 2,544,419 s; imposed
constant equal-valued pH demand replaces the measured values. Dosing phase is
10 s and Verification phase is 0, with the declared 1 ms invocation offsets.

| Arm | Admitted through horizon | Repeats by raw identity | Repeats by row identity | Original age >360 s | Maximum original age (s) | Tail requests |
|---|---:|---:|---:|---:|---:|---:|
| Direct | 6,721 | 30 | 30 | 0 | 354.001 | 1 |
| Withhold | 2 | 1 | 1 | 0 | 310.001 | 0 |
| Verification | 6,835 | 141 | 22 | 121 | 665.001 | 2 |
| Verification, age 299 | 6,813 | 119 | 0 | 99 | 609.001 | 2 |
| Origin preservation | 6,714 | 20 | 20 | 0 | 354.001 | 1 |
| Origin preservation, age 299 | 6,684 | 0 | 0 | 0 | 296.001 | 1 |
| Once per original identity | 6,694 | 0 | 0 | 0 | 309.001 | 1 |

Columns map to `requests_in_horizon`, `repeated_raw_requests`,
`repeated_stored_requests`, `source_age_over_360`, `max_source_age` and
`pending_after_horizon`. Values shown to milliseconds are rounded from saved
floating-point fields. Repeats mean sum of `count(identity)-1` over identities
used more than once, restricted to admitted requests through the horizon. They
are not numbers of faulty sensors or duplicated database records. The tail
column is separate and must not be added to the in-horizon age/reuse numerator.

The decisive contrast is **0 row repeats but 119 raw repeats** for shorter-age
Verification. Origin preservation plus age 299 removes both in this nominal
recorded-clock scenario. Preserve the accompanying request totals and the
stronger-authority label on once-per-identity output inhibition. No target
schedule is specified in this stress test, so these totals are not service
rates or missed-target rates.

## 3. An isolated-request design map with the endpoint convention visible

**Question:** When can source withholding produce one requested opportunity
without also activating its neighbors, while respecting a freshness ceiling?

Use a categorical feasibility heatmap, not an interpolated surface. Data:
`results/mycodo_study/support/isolated_service.csv`. Primary panel filters
`age_s=360`, giving 96 cells. Rows are the 16 `(interval_s, phase_s)` pairs;
columns are `imposed_freshness_s={30,60,61,75,300,360}`. Fill by `feasible` and
annotate feasible cells with `minimum_source_age_s`. Show separate row groups
for acquisition intervals 15, 60, 300 and 600 s. Optional supplementary facets
for ages 299 and 300 display all 288 saved cells. Do not extrapolate between
the sampled phases or claim the cell fraction is a deployment probability.

Decision opportunities are 300, 600, 900, 1,200, 1,500 and 1,800 s; only the
600 s opportunity is desired. With H=300 and A=360, the ideal singleton source
age must satisfy **60 < delta <= 300**, as well as the imposed freshness
ceiling and actual source availability. The right equality is allowed because
a source timestamped exactly at the preceding decision is excluded from that
preceding query. Display open/closed endpoints accurately.

Selected exact cells that should be annotated:

| Acquisition interval / phase (s) | Freshness ceiling (s) | Feasible? | Minimum eligible source age (s) |
|---|---:|---|---:|
| 15 / 0 | 60 | No | — |
| 15 / 0 | 61 | No | — |
| 15 / 0 | 75 | Yes | 75 |
| 15 / 14 | 61 | Yes | 61 |
| 60 / 0 | 75 | No | — |
| 60 / 0 | 300 | Yes | 120 |
| 300 / 0 | 300 | Yes | 300 |
| 300 / 299 | 360 | No | — |
| 600 / 300 | 300 | Yes | 300 |

All age-360 cells with freshness at most 60 s are infeasible. A ceiling just
above 60 s is not enough by itself: a source must exist in the eligible phase
interval. Thus the figure conveys a concrete timing/freshness trade-off, not
the recommendation that older measurements are generally desirable. The map
belongs to the ideal source-preserving, fixed-opportunity model; it is not a
phase diagram of the full Mycodo stack or the manuscript's different timer model.

## Tables worth retaining instead of additional figures

1. **Evidence and scope.** Use the saved `controller/summary.json`,
   `support/summary.json`, `support/postrun_audit.json` and `database/summary.json`.
   The controller study has 1,050 grid cases, 7 precision cases, 7 recorded-clock
   arms and 72 schedule instances compared in 144 rows. The database fixture
   passes 20/20 checks against real local InfluxDB 2, not a full Mycodo deployment.
   For each terminal contract the regular support grid has 28,672 settings,
   326,592 acceptance-word executions and 326,592 desired-schedule checks; the
   irregular grid has 200 settings, 11,273 word executions and 9,404 desired
   schedules. All support checks report zero mismatches. Do not add these
   heterogeneous counts into a claimed number of independent experiments.

2. **Constructive schedule comparison.** Use
   `controller/schedule_cases.csv`, one row per policy/instance. Compiler
   feasible witnesses: **48/72**, all executed exactly; fixed latest-source
   policy exact successes: **36/72**. By acquisition period 15/300/600 s, the
   corresponding counts are **20/20/8** versus **12/16/8**, each out of 24
   instances. The other 24 compiler instances are infeasible, not failed
   executions. Exact means `executed=True`, `missed=extras=pending_after_horizon=0`.
   Both policies are predetermined and share full plan knowledge. This supports
   the value of support-aware acceptance selection, not feedback superiority.

3. **Boundary counterexamples and implementation caveats.** Use
   `controller/precision.json` and `database/boundary_checks.csv`. Age 360 is
   eligible at 360 s but not 360.001 s; a row timestamped at query time is
   excluded. Actual Mycodo setting zero admits the 10,000 s old test row via
   its long-range fallback, unlike mathematical immediate expiry. An age-299
   source at 598 s produces requests at 599 and 600 s under late invocation:
   age shorter than the nominal 300 s period is not a universal single-use
   guarantee. Exact timer equality can similarly yield requests at 300 and
   300.001 s. Keep these limitations next to configuration recommendations.

No figure should conceal the recorded missing-row `TypeError` path: request
suppression after expiry in the pinned release can occur through a logged
exception. An implementation note/table can report `controller_exceptions` and
link `controller/controller_errors.csv.gz`. Exact publication/query coincidences
also have a visibility convention; keep the primary noncoincident phase separate
from aggregate phase summaries. These outputs strengthen a conditional software
engineering argument while leaving human proof approval, mandatory deployed
interface restrictions and physical dosing benefits unestablished.
