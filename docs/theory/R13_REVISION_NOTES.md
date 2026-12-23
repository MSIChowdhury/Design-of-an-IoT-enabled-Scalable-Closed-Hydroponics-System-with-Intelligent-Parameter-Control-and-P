# R13 proposed manuscript corrections and figure instructions

**Status 2026-12-23: integrated as manuscript revision `isa-finite-age-r13` (panel tracker, Section 29). The text below describes the state before that step.**

These are saved proposals, not edits to the R12 manuscript or graphics.
The numerical streams are complete and linked in [R13_RESULTS.md](R13_RESULTS.md).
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

Proposed short corollary, with proof retained in the supporting note:

> Under empty initialization, sustained demand and the stated sample-evaluated
> update order, suppose lambda+A<L and every open interval
> (x_i+lambda+A, x_(i+1)-P) contains a sample. Then the fixed and elapsed gates
> produce the same request sequence and at most one request per target
> episode, within [x_i,x_i+lambda+A]. This does not guarantee a request in the
> service window [x_i,x_i+lambda].

For the recorded 64 s arm, report 2,259/2,789 reset-covered transitions and
2,259 locally certified targets including the first. Of those certificates,
2,129 have a timely request, 10 a late request and 120 none. Report the local
incoming-cooldown condition if using that count. It is not the count of
Proposition 5 service certificates. The two primary request lists share
2,148 samples and differ at one request by 51 s.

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

The extracted shorter-age Verification result is **129 original ages above
299 s**, including the existing **99 above 360 s**, with **zero stored-row
age violations**. Its maximum original age is 609.001 s and maximum stored
age 250 s. State the timestamp and threshold next to every number.

### Optional algorithm integration

The separate threshold compiler has a proved expected O(N+K) operation-count
bound under the stated arithmetic/hash assumptions and passed its bounded
checks. If selected for the paper, replace the algorithm, complexity statement
and proof together; do not attach the new bound to the existing quadratic
pseudocode. Preserve zero persistence, both terminal contracts, arbitrary
finite windows, lexicographic reconstruction and compact interval output.
The old compiler remains the frozen reference in this repository.

Suggested results sentence:

> The threshold implementation agreed with the reference compiler and
> independent finite-domain checks and with 585 optimization case instances.
> In five paired repetitions over 288 cases, its median runtime was lower
> on 264 cases; the other 24 were small pinned infeasibility cases.

Use the full domain/count table in R13_RESULTS.md when expanding this sentence.
Finite timings do not establish the asymptotic bound or universal superiority.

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

Concrete author-version link proposal, after the results release is available:

```latex
\href{https://github.com/MSIChowdhury/Design-of-an-IoT-enabled-Scalable-Closed-Hydroponics-System-with-Intelligent-Parameter-Control-and-P/tree/isa-review-r13-results}{Software and data: release isa-review-r13-results}
```

This keeps the visible text short without inventing a DOI. Retain the
repository's anonymized wording/link policy in a blinded submission. This
snippet has not been inserted or compiled.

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
5. **Optional algorithm panel:** plot repeated
   matched-input runtime summaries for both algorithms, identifying parameter
   regime, contract, total supplied ticks and any timeouts. Preserve cases
   where the older compiler is faster; use the proof, not the plot, to justify
   asymptotic complexity. Add only if the authors elect to include the result.

The candidate did pass the full checks. For any later drawing, these are the
exact data sources; none has been rendered in this task:

| Proposed element | Saved numerical source | Required qualifier |
|---|---|---|
| Exact base selector curve | `results/isa_review_r13/evidence/selector_exact.csv` | 9^12 vectors, generator-specific; nonzero rare probabilities |
| Reset/equality coverage table | `results/isa_review_r13/fixed_windows/sequence_summary.csv`, `certificate_outcomes.csv` | Reset transitions, local target certificates and service have different denominators |
| 51 s timing example | `results/isa_review_r13/fixed_windows/primary_sequence_difference.json` | Actual saved-clock software example; index 1918 is zero-based |
| Common versus policy age bars/table | `results/isa_review_r13/evidence/recorded_age_comparison.csv` | Original age versus stored age; thresholds 299/360 s; admitted in-horizon requests |
| 48/48 versus 36/48 schedule table | `results/isa_review_r13/evidence/schedule_comparison.csv` | Both policies know plan/arrivals; 24 infeasible cases separate |
| Algorithm runtime panel | `results/isa_review_r13/linear/timing_repeats.csv`, `timing_summary.csv`, `timing_family_summary.csv` | Five paired repeats; all 288 cases; retain 24 slower cases; machine-specific |

Suggested concise caption additions:

- **Exact selector:** “Exact feasibility for the specified random-window model;
  all initial phases are included. The original Monte Carlo observations are
  shown only if explicitly labelled as such.”
- **Freshness:** “Age is measured from either the original acquisition or the
  stored-row timestamp, as labelled. All stored rows satisfy their configured
  query-age limits; original-age exceedances measure a separate contract.”
- **Schedule comparison:** “Exact reproduction on the common 48 feasible
  instances: 48 for the criterion and 36 for the latest-reading comparator;
  the latter produces 26 additional requests. Simulated function execution
  with advance plan and arrival knowledge; no delivered volumes measured.”

All future captions must cite the frozen numerical paths and state whether
the evidence is analytical, synthetic software verification or retrospective
execution on recorded timestamps. No crop or delivered-volume outcome was
measured by these follow-ups.
