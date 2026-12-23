# Proposed text for a focused revision

Prepared 2026-12-22 from repository revision `89433c9`. **None of the text below
has been inserted into a manuscript.** Locations refer to the current R11 TeX
source, with section labels and opening phrases as stable anchors. Line numbers
will change after future editing. Table and figure aliases belong only to this
package. All proposed research statements describe already completed work.

Use the compact main-text route: E1, E3–E8 and the precision corrections E9–E11.
E2 is an optional contribution-list replacement. E12 supplies supplementary
methods. Keep the current title, abstract and central propositions. The new
case supports the engineering motivation without making Mycodo the subject
of the paper or adding a new main-paper theorem.

## E1. Introduction: concrete mechanism and conditional application

Location: `Paper Files/main_theory.tex`, `sec:intro`, paragraph beginning
“This difficulty cannot be avoided”, currently line 73. Replace that paragraph
with the following, using the immutable software citation described below:

> This restriction arises when an upstream gateway can withhold measurements
> but cannot change the downstream controller or cancel its requests. We treat
> this gateway as a proposed application. A related mechanism exists in Mycodo:
> its pH/EC dosing function queries stored measurements, and its Verification
> function can publish a value again while the original acquisition remains
> unchanged. We execute these functions in a separate software case to examine
> how acquisition time, publication time and request timing interact. Mycodo
> uses a phase-anchored loop rather than the request-reset cooldown of our
> model, so this case motivates the interface question without constituting
> an installation of the complete architecture studied here.

Evidence: `MYCODO_STUDY_METHODS.md`, `MYCODO_CONTROLLER_RESULTS.md` and
`MYCODO_DATABASE_RESULTS.md` in the parent directory. Cite Mycodo v8.20.3,
commit `f243e649c0a846fe83fe94907c7f2c23bdc2c473`, plus the study release
`isa-mycodo-software-study`. The source URLs are in E13. Do not describe its
firmware as inaccessible or its configurable defaults as widespread practice.

## E2. Optional fourth contribution bullet

Location: `sec:intro`, fourth contribution beginning “Our experiments show”.
The first three bullets remain the mathematical/algorithmic contributions.

> We evaluate the exact restrictions on synthetic plans and test acceptance
> policies on recorded timestamps. A separate study of pinned Mycodo functions
> demonstrates why the age of a published database row can differ from the
> age of the original acquisition, and identifies the limits of simple expiry
> and timestamp-preserving remedies.

This avoids a universal “one more tick” claim without removing the exact
generator-specific result from the results section. No claim of feedback
superiority or new timestamp semantics is introduced.

## E3. Compact main-text software case

Location: end of `sec:experiments`, after `fig:clock` and before `sec:discussion`.
Proposed run-in heading: **A source-based controller case.** If the later paper
has insufficient space, place this block in the supplement and cite its table
from the discussion. Table M2 is defined in `NUMERICAL_TABLES.md`.

> We also examined the measurement interface of Mycodo v8.20.3. We executed
> its unmodified pH dosing and Verification function modules with simulated
> clocks and output calls. A separate fixture ran its query/read helper
> against InfluxDB 2.7.12 and agreed with the query model in all 20 declared
> cases. The function study used 1,050 constructed history, phase and policy
> cases, followed by seven policies on the 121,244 recorded arrival times.
> The pH demand was imposed and sustained. These executions neither replay
> measured Mycodo operation nor measure delivered doses.
>
> Table M2 distinguishes the original acquisition from the stored row. On the
> recorded clock, ordinary Verification generated 6,835 requests through the
> horizon, including 121 using an acquisition older than 360 s. Reducing the
> permitted row age to 299 s removed repeated use of each stored row but left
> 119 repeated requests from original acquisitions and 99 requests above the
> 360 s acquisition-age limit. Preserving the acquisition timestamp removed
> those age-limit exceedances in both tested expiry configurations. Both
> origin-preserving policies retained all six in-horizon requests in the
> healthy 15 s control at the primary phase.
> Thus, the meaning of the timestamp is part of the interface specification.
>
> The source also limits a simple period-based remedy. Its phase-anchored loop
> can make successive decisions closer than the nominal 300 s period, and a
> missing query result can raise a recorded TypeError in the dosing function.
> Shorter expiry is therefore not a universal one-use or graceful-failure
> guarantee. The supplement gives the policy authority, retained error traces,
> healthy and stopped controls, and a separate fixed-opportunity criterion.

E3 deliberately reports request totals alongside age exceedances. Do not call
the 121→99→0 contrast a reduction in unsafe doses, a physical improvement or
a target service rate. The observation tail and exceptions are reported in
Table M2 and the supplementary text.

## E4. Recorded-clock comparison: narrow the interpretation

Location: `sec:experiments`, line 496, paragraph beginning “Accepting readings
through the allowed lateness”. Replace the paragraph with:

> Accepting readings through the allowed lateness recovers many targets missed
> by the exact-time intervals. The fixed window gate and the elapsed-time gate
> serve the same 2,136 of 2,790 targets, with 13 extra requests each. This is
> 76.6% overall and 99.1% among the 2,155 targets with a sample in time. Sample
> availability is an upper bound and does not establish joint schedulability.
> The median lateness is 18 s for both gates. This comparison does not establish
> a benefit from tracking the supervisor state. At the other five tested
> lateness values, the fixed gate serves one to five more targets and produces
> no more extras. Proposition 5 supplies a sufficient guarantee for the
> elapsed-time gate: its local conditions hold for 1,918 of the 2,789 consecutive
> target transitions, and every certified target is served.

No causal decomposition between duration and state is claimed. Do not infer
equivalence outside the tested plan and clock or describe the fixed policy as
optimal. The displayed percentages are rounded, with denominators explicit.

## E5. Lateness recommendation: restore all conditions

Location: `sec:experiments`, line 498, final sentence beginning “Therefore,
a designer should allow”. Keep the preceding unfavorable 16 s result and
replace that final sentence with:

> These results favor a larger lateness allowance on this recorded trace.
> A guarantee requires the actual maximum sampling gap over the interval in
> Proposition 5, together with its target-separation, cooldown and sampling-
> continuation conditions. Twice a nominal or median sampling interval is
> not a substitute for those conditions, and failure of the sufficient bound
> does not prove that a target is infeasible.

This is a substantive correction to R11, not a new experiment. The longest
observed gap is 32,295 s, so the recorded 16 s median cannot act as a uniform
gap bound. Keep the empirical comparison between 16 and 32 s as an observation.

## E6. Replacement engineering procedure

Location: `sec:discussion`, lines 504–512, existing six-step list. Replace the
lead-in and list with the following. The expanded evidence-to-decision mapping
is in `ENGINEERING_DECISIONS.md`.

> The results support the following procedure when intervention is restricted
> to measurement acceptance:
>
> 1. Identify the controller update order, the timestamp used for expiry and
>    the available intervention. For the regular-clock model, confirm sustained
>    executable demand, empty initialization and the absence of additional
>    resets or inhibitors before computing the integer parameters p, q and a.
> 2. If q ≥ max{p,a}+1, every timer-compatible schedule is realizable at every
>    horizon under the specified terminal contract. If q ≥ p+1 and the source
>    age is configurable, a ≤ q−1 is sufficient within this model. A smaller
>    source age is useful only if the measurement stream can supply the plan.
> 3. Otherwise, test a specified schedule with Proposition 1 or use WindowGate
>    for its request windows. State whether the requirement ends at T or
>    includes permanent quiescence. Retain the returned feasibility result
>    and acceptance intervals as the schedule certificate.
> 4. If the plan is infeasible, use the admissible-age characterization when
>    it supplies an age, or revise the windows or timers. Output selection is
>    sufficient only when distinct increasing reference requests can be
>    assigned to the target windows. Additional timing authority is needed
>    when neither interface can realize the required requests.
> 5. Apply Proposition 4 to the finite-horizon exact-reference retention
>    problem with p ≥ 1 and the stated maximin objective. For a separately
>    constructed window schedule, the span test in Equation 12 checks its
>    request budget but does not solve joint window-and-budget optimization.
> 6. Under irregular sampling, a fixed gate that accepts from P before a
>    target through its allowed lateness is a simple candidate for sparse
>    plans. Use the elapsed-time gate's guarantee only when A < L and the
>    separation, cooldown and continuing-sample conditions of Proposition 5
>    hold with a justified gap bound. The gate cannot create a sample during
>    an outage, and neither method is certified by choosing twice the median
>    sampling interval alone.

For integration, use TeX cross-references `prop:held`, `prop:service`,
`prop:elapsed` and `eq:windowbudget` rather than the provisional numbers above.
Mycodo does not satisfy this procedure's regular-clock supervisor definition
merely because its nominal period has a numerical value.

## E7. Engineering significance and limitations

Location: `sec:discussion`, line 514, paragraph beginning “The significance
of the results”. Replace that paragraph with:

> The Mycodo software case establishes the retained-reading mechanism in a
> concrete open-source controller and exposes the difference between row age
> and acquisition age. It does not establish an installed acceptance-only
> gateway or the complete persistence-and-cooldown architecture of our theorem.
> Mycodo remains configurable, and its timing rule differs from our supervisor.
> Timestamp preservation is sufficient for the source-age limit in the tested
> cases, while healthy frequent acquisitions avoid repeated use in the primary
> control. The practical role of the analysis is therefore conditional: it
> identifies which schedules an explicitly restricted interface can realize.
> The logs contain neither a required dosing plan with deadlines nor measured
> delivered volumes, so physical control and crop benefits remain untested.

Keep the following paragraph's changing-demand, exact-state knowledge and
non-fault-detector limitations. Keep both failed predefined criteria in the
next paragraph: 67/84 loss predictions and 0/8 EC identification units. They
are not repaired or superseded by the Mycodo study.

## E8. Conclusion and data availability additions

Location: `sec:summary`, line 524, replace the second paragraph with:

> The expiry of a held reading is a design parameter alongside persistence
> and cooldown. In the specified synthetic generator, increasing the source
> age from five to six ticks reduced the realizable share from 100% to 1.5%
> for four-tick windows. On the recorded clock, the fixed and elapsed-time
> gates served the same 2,136 of 2,790 targets with 13 extras each at 64 s
> allowed lateness. The separate Mycodo case shows that an age check must also
> identify which timestamp it constrains. These results support checking the
> schedule and measurement interface before selecting a gate. Extensions to
> changing demand and requests inside one elapsed-time block remain open,
> and physical dosing has not been validated.

The first conclusion paragraph should retain the regular-clock, sustained-
demand and empty-initialization qualification and “at every horizon” when
restating the universal condition. The current abstract already states those
assumptions and need not absorb this additional software case.

Location: data availability, after the existing repository statement. Proposed
addition, with an anonymized repository reference in the blinded version:

> The additional controller study is archived at the tagged revision
> `isa-mycodo-software-study`. It provides pinned source hashes, prospective
> methods, function and database fixtures, numerical traces and source audits.
> The upstream Mycodo source is fetched separately at its recorded immutable
> revision. The current work does not redistribute third-party raw datasets.

Keep the manuscript revision tag distinct from the software-study tag. Assign
the eventual integrated manuscript its own revision only after editing and
verification. No integrated revision exists as a result of this package.

## E9. Supplement: a global observed gap bound exists

Location: `Paper Files/supplement_theory.tex`, line 812, paragraph
“Coverage of the lateness bound”, replace only the sentence beginning
“The longest interval of the log”.

> The longest observed interval is 32,295 s, which is a valid bound on the
> gaps in this finite record. Using it as γ would require λ ≥ 64,590 s through
> the sufficient 2γ condition, before the other conditions are checked.
> It therefore cannot certify the tested 16–128 s lateness allowances
> uniformly across the record, and it makes no claim about future samples.

The arithmetic uses a saved maximum, not a new sampling experiment. Preserve
the local retrospective coverage counts and the sufficient-only qualification.

## E10. Supplement: clarify the nominal-clock denominator

Location: `supplement_theory.tex`, line 773, final sentence beginning
“On a regular 16-s clock”. Proposed replacement:

> On the separate nominal arm, the same number of samples is spaced regularly
> at 16 s, giving a shorter elapsed horizon and 2,128 targets. Every interface
> serves these targets without an extra request. The recorded-clock arm spans
> 2,544,419 s and contains 2,790 planned targets, so the two absolute target
> counts should not be compared as if they represented equal-duration runs.

Check the arm metadata in the existing R10 comparator outputs during future
integration. This clarification does not replace the current numerical table.

## E11. Scope the selector and complexity interpretations

Location: `main_theory.tex`, line 482, sentence beginning “Windows that start
closer together”. Proposed replacement:

> Windows that start closer together require an explicit assignment of distinct
> increasing reference ticks. Overlap alone neither guarantees nor excludes
> such an assignment.

Location: line 488, final sentence. Proposed replacement:

> Storing and merging states gives WindowGate its proved expected quadratic
> bound under the stated arithmetic and hashing assumptions. The simpler
> depth-first search was faster on the easy random plans in this comparison.

This preserves the measured negative result and avoids presenting a comparison
that changes state storage and search order as an isolated backward-pass test.

## E12. Supplementary methods and fixed-opportunity bridge

Proposed heading: **Pinned controller functions and measurement provenance.**
Use the following text with Tables M1–M4 and the optional captions in this
package. This material is supplementary; it is not a replacement proof for
any current proposition.

> We imported the complete pinned dosing and Verification modules after
> verifying their source hashes. Their constructors, initialization and loop
> methods executed with adapters for framework options, queries, storage,
> clocks and output calls. The pH channel had sustained executable demand,
> EC was disconnected and no physical device was contacted. Each acquisition
> had a distinct identity even when its value equalled previous readings.
> The study recorded both verification-input identities, the original A
> acquisition time, the stored timestamp and the publication and request times.
> Origin-preserving storage retained A's acquisition timestamp under the
> unchanged non-averaging Verification setting. The two inputs had aligned
> acquisition times, so this does not certify asynchronous two-source fusion.
>
> The matrix crossed five histories, five dosing phases, three Verification
> phases, two invocation patterns and seven policies, producing 1,050 cases.
> The policies were direct input, withholding after the first acquisition,
> ordinary Verification, shorter downstream age, origin preservation with
> each age, and an output adapter admitting at most one request per original
> acquisition. The last policy has additional output authority. We used
> 360 s and 299 s downstream ages, a nominal 300 s dosing period and a 60 s
> Verification period. A 1,200 s tail followed the 1,800 s synthetic horizon.
> The recorded-clock arms reused only the NFT arrival times, imposed the same
> demand and continued for 1,200 s after the last acquisition.
>
> A separate fixture executed the pinned query/read helper against a disposable
> InfluxDB 2.7.12 server. Its 20 cases cover inclusive lower age boundaries,
> exclusive query-time boundaries, latest timestamp selection, visibility,
> point replacement and the zero-age fallback. Empty results are `[None,None]`.
> The dosing function can raise TypeError on that result, and the framework
> logs exceptions and continues later calls. We retained this behavior rather
> than substituting a graceful refusal. Across all function-study traces,
> 25,456 expected missing-reading TypeErrors were recorded. No unexpected
> exception was suppressed. These totals include deliberately empty and
> expired test conditions and are not field incident rates.
>
> For the source-preserving fixed-opportunity model, let d_j be the known
> decision times, s_i the original source timestamps, b_i their availability
> times and A a common finite age. The support of source i consists of the indices j
> for which s_i < d_j ≤ s_i+A and b_i ≤ d_j. With empty initialization and
> sustained executable demand, an acceptance set produces the union of its
> source supports. A desired set U is realizable exactly when the union of
> all supports contained in U equals U. Accepting those sources constructs a
> witness. This is an interval-coverage observation for fixed query times,
> without persistence or a request-reset cooldown. It is distinct from the
> main supervisor theorem and is not presented as a novel general synthesis
> method. Quiescence requires including future decision opportunities through
> source expiry and refusing subsequent arrivals.
>
> The bounded scalar checks and all 48 feasible function-level schedule
> witnesses agree with this criterion. The latest-source comparator realizes
> 36 of the same 48 feasible instances, with 26 extra requests over the other
> 12 and no missed targets in that subset. The other 24 of the 72 instances
> have no compiler witness. Both policies have the complete timing plan in
> advance. The comparison concerns source selection and does not establish
> an online or feedback advantage.

The full proof and domains already exist in `MYCODO_FIXED_OPPORTUNITY.md`.
Human verification remains pending. Keep its A=0 mathematical convention
separate from the upstream zero-setting fallback, and keep the delayed-loop
counterexample next to any proposed one-use configuration guidance.

## E13. Citation and naming instructions

Use **Mycodo**, **Verification** for its named built-in function, and
**WindowGate** for the existing paper algorithm. The Mycodo source-selection
helper is the **fixed-opportunity compiler**, not another implementation of
WindowGate. Timestamp preservation and interval union are established ideas,
so none of these additions should claim to be their first use or discovery.

Immutable sources for a later software citation, already recorded in the
study manifests:

- [Pinned Mycodo release tree](https://github.com/kizniche/Mycodo/tree/f243e649c0a846fe83fe94907c7f2c23bdc2c473)
- [Dosing function](https://github.com/kizniche/Mycodo/blob/f243e649c0a846fe83fe94907c7f2c23bdc2c473/mycodo/functions/regulate_ph_ec.py)
- [Verification function](https://github.com/kizniche/Mycodo/blob/f243e649c0a846fe83fe94907c7f2c23bdc2c473/mycodo/functions/verification.py)
- [Query/read helper](https://github.com/kizniche/Mycodo/blob/f243e649c0a846fe83fe94907c7f2c23bdc2c473/mycodo/utils/influx.py)

No bibliography, figure, declaration or submission file is changed by this
document. Author declarations and approval statements are handled as blank
fields in `AUTHOR_VERIFICATION.md`, not fabricated submission-ready assertions.
