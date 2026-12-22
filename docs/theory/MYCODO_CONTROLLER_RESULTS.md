# Pinned Mycodo controller study: completed software results

The software experiment establishes a concrete composition effect: **newly
timestamped verification outputs can extend the influence of one original
measurement, and reducing downstream expiry alone need not remove that
extension**. Preserving origin time and applying a shorter positive expiry
removes reuse in the primary nominal example, but not every delayed-loop case.
The results support precise interface/design statements, not measured chemical
harm or a feedback-superiority claim.

The full runner executed once from source freeze
`664d78f0da02c98da7dba2153e4e43bb207687c8`, completing in **9.813534 seconds**.
It produced **1,050 matrix cases, seven recorded-clock arms, 144 schedule-policy
rows and seven precision cases**. All 48 feasible compiler witnesses agree
exactly with the real function's requests. The database fixture separately
passed all20 checks. See `MYCODO_STUDY_METHODS.md` and the study run log for
the frozen scope and commands.

## Primary stopped-source example

This is the specified nominal case: pH source values5, one acquisition at0,
dosing phase10s/period300s, Verification phase0/period60s, loop invocation1ms
after each slot, horizon1800s and observation-free tail through3000s. Values
and timing are imposed in software. Raw acquisition A and B agree initially;
neither updates afterward.

| Policy | Requests through horizon | Repeats of original A acquisition | Repeats of one stored row | Requests using source older than360s | Last request (s) |
|---|---:|---:|---:|---:|---:|
| Direct, age360 | 2 | 1 | 1 | 0 | 310.001 |
| Withhold after first | 2 | 1 | 1 | 0 | 310.001 |
| Verification, age360 | **3** | **2** | 1 | **1** | **610.001** |
| Verification, age299 | 2 | 1 | **0** | 0 | 310.001 |
| Origin-preserving Verification, age360 | 2 | 1 | 1 | 0 | 310.001 |
| Origin-preserving Verification, age299 | **1** | **0** | **0** | 0 | 10.001 |
| Once-per-original output rule | 1 admitted from3 attempts | 0 | 0 | 0 | 10.001 |

All seven arms have zero requests after1800s in this stopped-source case.
The last arm acts at the output and therefore has stronger intervention
authority. Its blocked calls must not be described as requests that the
unchanged controller never generated.

The default Verification arm requests at10.001,310.001 and610.001s using the
same original acquisition. The short-age arm uses distinct derived rows for
its two requests: zero repeated stored rows does **not** mean zero repeated
use of an original measurement. Origin preservation alone still allows the
direct controller's two requests at age360. Combining it with age299 gives
one request under this nominal spacing. The request at610.001s is an observed
function-test outcome; the earlier approximate720s argument was only an
idealized possible-influence bound, not a predicted exact last request time.

## Healthy, sparse and disagreement controls

Counts below use the same primary phases and horizon. Every numeric entry is
an admitted request count; the diagnostic output arm may have more attempts.
“Withhold” deliberately suppresses all acquisitions after the first and is
not a fault detector.

| Input history | Direct | Withhold | Verification | Verification age299 | Origin age360 | Origin age299 | Once per original |
|---|---:|---:|---:|---:|---:|---:|---:|
| New equal-valued readings every15s | 6 | 2 | 6 | 6 | 6 | 6 | 6 |
| New readings every300s | 6 | 2 | 6 | 6 | 6 | 6 | 6 |
| New readings every600s | 6 | 2 | 6 | 6 | 6 | 3 | 3 |
| Stop after first reading | 2 | 2 | 3 | 2 | 2 | 1 | 1 |
| B disagrees after first reading | 6 | 2 | 2 | 1 | 2 | 1 | 1 |

Healthy new readings retain distinct identities even with equal values. The
stronger restrictions do not reduce primary healthy service, but they halve
the count in the600s sparse example. That is a timing/service trade-off, not
proof that either count is agronomically preferable. Disagreement implements
the declared agreement threshold; it does not identify which sensor is faulty.

After acquisitions stop at1800s, even healthy histories retain requests in
the tail. In the primary healthy15s case the tail counts are respectively
2,0,3,2,2,1,1 across the table's policies. Do not combine in-horizon and
post-horizon counts silently or claim that finite-horizon agreement establishes
quiescence.

## Phase and delayed-loop findings

The matrix gives150 cases per policy. It includes normal and delayed first
invocations, five dosing phases and three Verification phases. Some phase
pairs have simultaneous publication/query events: a newly timestamped row at
the query's exclusive upper endpoint is unavailable, while a preserved older
timestamp can be available. The primary phase10/phase0 case avoids that tie.

Two cautions survive the full matrix:

- Origin preservation plus age299 is **not** a universal single-use rule.
  It reaches two requests per original acquisition and18 repeated requests
  across the matrix. Delayed loop execution can make successive actual
  decisions closer than the configured300s period.
- Once-per-original output inhibition eliminates repeated identities, but
 12 of its admitted in-horizon requests still use an original source older
  than360s in other phases. Source identity and source freshness are different
  contracts; enforcing one does not automatically enforce the other.

The default Verification arm has128 in-horizon requests above the360s source
age threshold across its150 cases; reducing its downstream age to299 leaves
108. Both origin-preserving arms have zero such requests. These totals are
overlapping constructed scenarios, not independent observations or field
failure rates.

## Existing recorded timestamp stress

All121,244 NFT timestamps were reused in their original order, spanning
2,544,419s. Only their arrival times were used: pH5 and agreeing new sources
were imposed. This is a transplanted clock, not a reconstruction of Mycodo
operation or physical dosing in the NFT experiment.

| Policy | In-horizon requests | Requests above360s original age | Repeated original-source requests | Repeated stored-row requests | Tail requests |
|---|---:|---:|---:|---:|---:|
| Direct | 6,721 | 0 | 30 | 30 | 1 |
| Withhold | 2 | 0 | 1 | 1 | 0 |
| Verification | **6,835** | **121** | **141** | 22 | 2 |
| Verification age299 | 6,813 | **99** | **119** | **0** | 2 |
| Origin age360 | 6,714 | 0 | 20 | 20 | 1 |
| Origin age299 | 6,684 | 0 | 0 | 0 | 1 |
| Once per original | 6,694 admitted | 0 | 0 | 0 | 1 |

Default Verification reaches an original-source age of665.001s at a request.
The shorter downstream expiry still permits609.001s. Origin age360 caps the
observed maximum at354.001s; origin age299 at296.001s. These are maxima for
this trace, not general bounds.

The once-per-original arm produces6,837 controller attempts over the full
horizon plus tail, admits6,695 and blocks142. The recorded result has no
age-budget violation in that diagnostic arm, whereas other phase-grid cases
do; retain both outcomes. More requests under Verification must not be labelled
better service without a required schedule or physical-control objective.

## Predetermined schedule comparison

There are72 timing instances, each evaluated with the interval-support
compiler and a simple predetermined policy accepting the latest available
source before each target. Both have the same full target plan and observations.

| Outcome | Interval-support compiler | Fixed latest-source policy |
|---|---:|---:|
| Feasible instances | 48 | Same48-instance subset |
| Exact schedules among those48 | **48** | **36** |
| Missed desired requests among those48 | 0 | 0 |
| Extra requests among those48 | **0** | **26** |
| Proven infeasible instances | 24, reported without execution | Executed for comparison;16 misses and52 extras |

Compiler-infeasible rows have no witness; their placeholder empty trace must
not be interpreted as an achieved schedule. All executed compiler witnesses
have zero post-horizon requests. The fixed-policy extras also occur before
the horizon in this family, rather than being hidden beyond evaluation.

Feasible counts by source period are20/24 at15s,20/24 at300s and8/24 at600s.
The four failures in the15s group concern isolated startup targets at phases0
or10 with ages360 or361 under empty initialization. Frequent sampling supplies
interior singleton supports but does not create an older prehistory before
the first target. This qualifies any blanket statement that frequent readings
make every schedule possible.

This comparison supports the usefulness of accounting for each measurement's
future request support in this fixed-opportunity model. It does not establish
an advantage for adaptive feedback, test the original WindowGate timer cascade
unchanged, or show that the simple fixed policy is optimal.

## Precision behavior and source exceptions

The seven saved cases confirm inclusive age360, exclusion at360.001, exclusion
of a record exactly at query time, and the query helper's age0 long-history
fallback (a10,000s-old record remains usable). Do not translate the paper's
immediate-expiry convention into a zero Mycodo age setting.

At exact scheduler equality, calls at300 and300.001 both request from source299.
A delayed decision at599 followed by600 also requests twice from source598
with age299. These are captured output calls; no claim is made that a physical
pump completes two separately measured doses at such close spacing.

The real missing-result sentinel is `[None,None]`. Dosing's threshold comparison
then raises TypeError; the actual framework catches loop exceptions and
continues. Every such exception is retained. Across matrix, recorded, schedule
and precision traces there are **25,456 expected controller exceptions**;
all recorded errors are the expected TypeError class, with no unexpected
exception suppressed. These include deliberately expired tails and empty
startup conditions and are not an empirical field incident count. The initial
development smoke used an incorrect missing sentinel; it is preserved and
superseded by the corrected development check before the full source freeze.

## Saved-artifact audit

`results/mycodo_study/controller/postrun_audit.json` records an independent
reaggregation of the saved outputs, without rerunning the experiment:

- 1,050 matrix summaries and seven recorded summaries: all15,855 scalar summary
  values agree with detailed traces.
- All144 schedule rows and seven precision cases agree with their request logs.
- All45,655 request events,183,185 publication events and570,381 query events
  were read; request times/identities match available dosing query rows.
- Original and validation-input ages agree with timestamps; recorded raw IDs
  map back to the actual NFT timestamps.
- All11 source/input hashes match the frozen manifest.

Numerical records remain unchanged. No manuscript, plot or figure was updated.
The harness mocks the framework, database boundary and outputs; the separate
database fixture checks query semantics but does not make this a complete-stack
or hardware validation. Human mathematical review, installed acceptance-only
necessity, chemical benefit and field prevalence remain unestablished.
