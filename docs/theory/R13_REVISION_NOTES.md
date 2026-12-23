# R13 proposed manuscript corrections and figure instructions

These are saved proposals, not edits to the R12 manuscript or graphics.
The numerical streams are recorded separately in their method/result notes;
this document will link their completed outputs before the task closes.
Human verification and author-only declarations remain outstanding.

## Text that can use existing evidence

### Abstract and title

Proposed opening:

> A dosing controller that retains its last accepted measurement can continue
> requesting doses after subsequent readings are withheld. Simulated execution
> of pinned Mycodo dosing functions under imposed demand demonstrates this
> retained-measurement behavior.

Keep the remaining abstract within the journal's required length during a
later authorized integration. Do not turn a software request into a measured
dose or claim that every refusal produces another request. The suggested
title **Which Dosing Request Schedules Can a Measurement Gate Realize?** adds
precision; the current author-selected title remains unchanged.

### Mycodo schedule comparison in Section 9

> Of 72 prescribed schedules, the separate fixed-opportunity criterion
> identified 48 as feasible. All 48 were reproduced exactly by the pinned
> Mycodo dosing function. A baseline accepting the latest available reading
> before each requested operation reproduced 36 of these 48 schedules and
> generated 26 additional requests across the remaining 12. Both policies
> knew the prescribed schedule and measurement arrival times in advance.
> This experiment concerns Mycodo's fixed execution opportunities and does
> not directly validate the persistence/cooldown model of Proposition 1.

Use the trace-checked R13 schedule extract when preparing a table. Keep the
24 compiler-infeasible cases separate from failed executions; the compiler
was not executed for them. Retain the simulated framework/output boundary and
the lack of physical dosing validation.

### Interface comparison in Section 7.4

> Within the exact-reference retention problem, every gated request schedule
> is a subset of the reference requests and can therefore be reproduced by
> an unrestricted output selector. For unrestricted request schedules,
> neither interface uniformly dominates across parameter regimes: gating
> can shift request times, whereas selection can suppress reference requests
> without changing the upstream timers. Equality of optimal retained counts
> does not imply equality of the two feasible schedule sets.

Avoid saying the two sets are incomparable for every parameter setting.
For example, in the universal realizability region every timer-compatible
reference subset is gate-realizable. Zero placement cost by itself concerns
optimal counts, not set equality.

### Backward-pass interpretation

Replace “the backward pass is needed” with:

> Greedy forward selection can fail even when a feasible schedule exists.
> The backward pass identifies the partial schedules that admit a feasible
> continuation.

This describes the existing algorithm without excluding other complete
search procedures. The separate linear candidate is not substituted into
the paper or its complexity claim in this task.

### Fixed-window design recommendation

> A fixed gate can accept readings from P before each target through its
> allowed lateness, but wide acceptance windows may generate additional
> requests. Sufficient timer and sampled-reset safeguards must be checked
> before asserting one request per target episode. Preventing repeated
> requests does not itself ensure service before the deadline. Invoke the
> elapsed-time service bound only when its sampling, separation and cooldown
> assumptions are established.

Use the precise result and scope from `R13_FIXED_WINDOWS.md` after author
review. The fixed and elapsed policies have equal primary service/extras,
not identical observed request times. A sequence-equivalence result requires
its full conditions, including the incoming cooldown state; do not attach it
to all recorded targets just because `64+64<600`.

### Freshness terminology

Define three concepts explicitly: the identity of a stored row, the identity
of the sensor acquisition represented by that row, and the age of each at a
request. Verification can publish a new row carrying an older acquisition.
Compare original age with a common 360 s requirement and, separately, with
the arm-specific 299/360 s value. The latter is an acquisition-age sensitivity
contract, not necessarily the controller's configured row-age contract.
Report actual stored-row threshold conformance in a distinct column.

Timestamp preservation prevented excessively old acquisitions in the tested
recorded-clock arms, while repeated acquisitions remained possible for some
timings. Do not describe freshness and single use as interchangeable.

## Bibliography and publication material

The local R12 bibliography source, generated bibliography and PDF already
contain the correct 2019 issue year for Renard et al., EuroGNC 2024 for Stark
et al., and a rendered ampersand for Kondaveeti et al. See the checked primary
links in [the R12 assessment](R12_REVIEW_ASSESSMENT.md). Preserve these entries
and check the final exported manuscript rather than applying the review's
stale corrections again.

For the long repository link, a later edit can use a compact software citation
with the actual tagged release. An archival DOI may be used only after it
exists; none is invented here. The current local PDF has 29 pages and the
recorded Literati preview had 30. Remote export and final visual pagination
are not checked in this task.

Use [R13_AUTHOR_VERIFICATION.md](R13_AUTHOR_VERIFICATION.md) for the new proof,
code and disclosure checkpoints. Leave competing interests, funding, CRediT,
human signatures and all-author approval blank until the authors supply them.

## Figure and table ideas — no graphics produced

1. **Exact feasibility panel:** keep the acceptance-gate curves from the
   saved exact calculation; replace only the base selector series with exact
   rational probabilities from the new selector table. Label width as a
   number of consecutive ticks. A logarithmic inset or a numerical annotation
   can show the nonzero rare event at width 1; never label it zero. Explain
   why selector and gate use different initial-offset reductions.
2. **Fixed versus elapsed comparison:** keep existing service/extras curves.
   Add a compact numerical table distinguishing reset coverage, local
   sequence certificates and Proposition 5 service certificates. Different
   certificate types must have separate denominators. If illustrating the
   multiple-request counterexample, use the saved request times with a clear
   label that it is a constructed software example.
3. **Mycodo freshness panel:** distinguish counts above the common original-age
   threshold from counts above the arm-specific original-age threshold. Show
   configured row-age violations separately; label acquisition reuse and
   row reuse explicitly. No physical-risk weighting or dose-volume inference.
4. **Mycodo schedule table:** show 72 total, 48 feasible, 48/48 versus 36/48
   exact outcomes and 26 extras. Both policies have advance plan/arrival
   knowledge. The 24 infeasible cases belong in a separate row, not in a
   denominator that suggests failed compiler execution.
5. **Optional algorithm panel:** if the candidate passes, plot repeated
   matched-input runtime summaries for both algorithms, identifying parameter
   regime, contract, total supplied ticks and any timeouts. Preserve cases
   where the older compiler is faster; use the proof, not the plot, to justify
   asymptotic complexity. Add only if the authors elect to include the result.

All future captions must cite the frozen numerical paths and state whether
the evidence is analytical, synthetic software verification or retrospective
execution on recorded timestamps. No crop or delivered-volume outcome was
measured by these follow-ups.
