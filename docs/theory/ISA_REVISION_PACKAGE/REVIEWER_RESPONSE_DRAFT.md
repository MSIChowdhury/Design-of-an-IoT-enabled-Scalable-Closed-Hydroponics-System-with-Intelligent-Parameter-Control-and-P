# Draft response to the supplied R9 review and the Mycodo follow-up

Prepared 2026-12-22. **This responds to the supplied simulated review, not a
decision letter from ISA Transactions.** It is a working author-review draft,
not a submitted response, a claim of completed human verification or permission
to edit the paper. The current manuscript is R11; the R10 computations were
already integrated there. Mycodo evidence is complete separately and has not
been inserted. No manuscript, figure, plot or numerical experiment was changed
while preparing this document.

The locations below use the unchanged `Paper Files/main_theory.tex` (**M**)
and `Paper Files/supplement_theory.tex` (**S**), with labels and line numbers.
The companion `CLAIM_EVIDENCE_AUDIT.md` provides the full claim/status ledger.
Statements marked **proposed** describe the next edit only; do not send them
as assertions that an edit or author review has already occurred.

## Proposed opening to the response

> The review identified an important interpretive problem in the irregular-clock
> comparison. The added predetermined gate, given the same lateness allowance,
> matches the elapsed-time gate at the primary setting. We therefore retain
> the exact regular-clock characterization, constructive window algorithm and
> finite-age guaranteed-count result, while narrowing the empirical claim about
> state tracking. The current R11 source also introduces assigned target service,
> finite sampling coverage, exact synthetic probabilities and the corrected
> algorithm-comparison descriptions. A subsequent software study of pinned
> Mycodo functions provides additional evidence about acquisition versus
> publication freshness. It does not establish a physical dosing benefit or
> transfer the regular-clock theorem unchanged to that controller.

This opening is a factual summary of completed work. Author approval of the
proofs and submission declarations remains outstanding and must not be implied.

## Reviewer 1: mathematical control and formal methods

### R1.1: overlapping target windows and uniqueness

**Current status: integrated in R11; human proof review pending.**

M `prop:elapsed`, lines 443–459 now defines service through the target owning
the demand episode and states that no target is assigned two requests. It does
not claim that two overlapping intervals cannot contain the same requests.
The review's requests at times 1 and 5 have different owners although both lie
in the first interval. The saved repair explicitly retains ownership even when
a late request arrives after a target has been dropped.

Evidence: `docs/theory/R10_ELAPSED_THEORY.md`, script
`100_isa_r10_elapsed_checks.py`, `tests/test_isa_r10_elapsed_checks.py`, and
`results/isa_review_r10/elapsed/precision_examples.json` / `summary.json`.
The 62,344 synthetic cases found no disagreement within their tested domains.
This is bounded computational support, not proof approval by a human author.

### R1.2: sampling continuation and empirical coverage

**Current status: theorem and coverage integrated; two wording refinements proposed.**

M 451 requires samples from the last at/before the previous target to the first
at/after the new deadline, with every intervening gap at most gamma. It also
requires previous assigned service and strict separation. M 464 explicitly
calls the condition sufficient and allows success outside it.

At allowance 64 s, the saved disjoint classification is:

| Transition category | Count | Current target served |
|---|---:|---:|
| Certified | 1,918 | 1,918 |
| Previous target not served | 654 | 105 |
| Previous served, sufficient inequalities fail | 217 | 112 |
| Total consecutive-target transitions | 2,789 | 2,135 |

The first target adds one service, giving 2,136. There are 217 services outside
certification. M 496 and S `tab:coverage` already report the primary result;
the detailed evidence is in `elapsed/recorded_coverage_categories.csv` and
`recorded_target_coverage.csv.gz`, under `results/isa_review_r10/`.

**Proposed correction:** S 812 should say that the observed maximum gap is
32,295 s, so a global choice of gamma gives `2gamma=64,590 s` and cannot
certify the tested lateness allowances. The current “no single gamma covers
the whole log” is literally too strong. The empirical maximum also predicts
nothing about future gaps.

**Proposed correction:** M 498 and design step 6 at M 511 should not turn
“two sampling intervals” into a universal prescription. A guaranteed lateness
claim requires the actual gap bound, separation, previous service, cooldown
term and sampling coverage of Proposition 5. Outside those assumptions the
recorded performance is empirical, even if a nominal two-interval allowance
works well.

### R1.3: output selection and arbitrary overlapping windows

**Current status: main correction integrated; one interpretation refinement proposed.**

M 482/509 now requires distinct increasing reference ticks. S 683 explicitly
gives the duplicate-window counterexample. The width-at-least-q argument is
restricted to the synthetic generator whose starts are at least q ticks apart.
Output selection cannot synthesize off-reference request times; M 437 and S
`tab:design` retain schedules separating the two interfaces.

**Proposed refinement:** M 482 should not imply that sharing any reference tick
automatically makes a selector fail. Overlap alone neither guarantees nor
prevents an assignment of distinct increasing reference ticks; the assignment
must be checked explicitly.

### R1.4: retention, zero timers and sufficient conditions

**Current status: integrated, with one checklist refinement proposed.**

M `prop:service` line 409 restricts the simplified `a<=p` expression to
`0<B<d`; M 423 qualifies the terminal-burst discussion by `n>0`. M 387 permits
trailing zeros only after a sufficiently long final run. M 430–433 gives the
complete zero-cost condition including `B>=r_min`. M 441 restricts the
zero-positive-jitter-margin assertion to positive multiples; S 603–607 handles
zero timers and states that the certificate is sufficient only.

**Proposed correction:** repeat the finite-horizon, exact-reference-time and
`p>=1` restrictions in design step 5 at M 510. They are present in the definition
but are easy to miss in the checklist. No permanent-quiescence or recurring
service claim should be inferred from the terminal-only retention branch.

## Reviewer 2: algorithms and computational verification

### R2.1: support for the core results

**Current status: existing evidence retained; no new rerun for this package.**

The source retains the exact block criterion, both terminal contracts, maximum
age condition, compact WindowGate witnesses and finite-age maximin result.
M `tab:verification` is supplied by `Paper Files/tables/tab-verification.tex`.
The checks are model-specific, bounded and partly overlapping. We do not sum
them into independent experimental evidence or treat the simulated reviewer's
reported computations as a substitute for repository artifacts.

The expected `O(N+K^2)` bound at M 341 is conditional on unit-cost arithmetic,
expected constant-time hashing and interval output. Its proof is at S 673–675.
Human verification of that proof and the other AI-assisted arguments is pending.

### R2.2: exact synthetic feasibility probabilities

**Current status: integrated in R11; fuller exact files already available.**

M 472 and S `tab:exact` distinguish exact probabilities from the earlier 1,000
draws. For the base generator each cell counts over 31,381,059,609 equally
weighted gap sequences by state aggregation, not by individually executing
31 billion experiments. Selected exact percentages are 31.8965084% at
`w=1,a=4`; 100% at `w=4,a=5`; 1.4527065% at `w=4,a=6`; 62.3613812% at
`w=8,a=6`; and 0.0003632541% at `w=1,a=6`.

Evidence: script 102, `tests/test_isa_r10_exact_share.py`,
`results/isa_review_r10/exact_share/exact_probabilities.csv`,
`docs/theory/R10_EXACT_FEASIBILITY.md`. The latter includes the saved
generator-specific rounding proof. These results establish a sharp change
within the declared generator; they are not probabilities for an unspecified
population of industrial plans.

### R2.3: attribution of the search comparison

**Current status: integrated.**

M 470 describes depth-first search that stores no states; M 488 preserves that
it is faster on easy cases and fails to finish six designed obstructions
within 30 s. The comparison does not isolate the backward pass: traversal,
state storage and merging differ together. The irreversible forward-only
rule is a distinct comparator. No new memoized search experiment is needed
to support this narrower description.

**Proposed refinement:** make the final sentence at M 488 refer explicitly to
the proved expected quadratic bound under its arithmetic/hashing assumptions,
rather than suggest the measurements establish a universal execution-time bound.

### R2.4: case instances versus repeated calls

**Current status: integrated and reconciled.**

There are 312 R7 instances, 192 restricted-region instances and 81 R9 random
instances, totaling 585. Repeating the 192 restricted cases three times gives
576 timing calls and 969 solver calls overall. Table 1 now reports 192 rather
than 576 distinct restricted cases. `results/isa_review_r10/solver_count_reconciliation.csv`
and `evidence_reconciliation.json` preserve the count audit. This cross-package
sum is not asserted to be a globally deduplicated set of inputs.

## Reviewer 3: instrumentation and engineering interpretation

### R3.1: an equally late predetermined comparator

**Current status: experiment complete and integrated; causal wording refinement proposed.**

The added fixed policy accepts in the union of `[x_i-P,x_i+lambda]`, using
the same timestamps, targets, timers and allowed lateness. At 64 s it serves
the same 2,136 targets with 13 extras as the elapsed gate. At 16/32/48/96/128 s
the fixed policy serves 940/2,067/2,134/2,152/2,159 targets, versus
939/2,066/2,133/2,150/2,154, with no more extras. These results do not support
an empirical tracking advantage for this sparse plan and recorded clock.

The primary results are already at M 496 and S `tab:wall`; script 101 and its
paired detailed records preserve the comparison. **Proposed refinement:**
replace “the improvement therefore comes from ... and not from tracking”
with the narrower statement that equivalent-lateness acceptance matches the
observed improvement and the comparison does not establish an empirical
benefit from tracking. The conditional theorem remains useful, but is a
different claim from empirical superiority.

### R3.2: overall versus sample-conditional service

**Current status: integrated.**

The abstract now gives 77% of all targets. M 496 states 2,136/2,790 overall
(76.6%) and 2,136/2,155 among sample-covered targets (99.1%), with 13 extras.
There are 635 uncovered targets and 19 covered misses. The supplement states
that individual coverage does not prove simultaneous service feasibility.
Future summaries should retain the overall denominator before giving the
conditional one.

### R3.3: the 16-second failure regime

**Current status: integrated.**

M 498 and S `tab:wall` retain 939 elapsed-gate services and 1,201 extras at 16 s;
the fixed gate gives 940 and 1,201. A held source can outlast its target deadline.
This unfavorable result is not removed by a larger-lateness success and does
not by itself prove a necessary two-gap lower bound.

### R3.4: why an acceptance-only interface can matter

**Current status: proposed gateway already integrated; Mycodo evidence complete but insertion pending.**

M 73 introduces a gateway upstream of closed firmware/outputs and explicitly
says it was proposed, not found installed. M 105 states that the NFT deployment
did not install the proposed gate, persistence or source age. Those limitations
must remain truthful.

The new Mycodo study makes the software motivation more concrete. Whole pinned
v8.20.3 pH dosing and Verification functions execute through explicit adapters;
an isolated InfluxDB fixture executes the actual query/read helper. In the
primary stopped-input case, direct input generates 2 requests from one
acquisition, while Verification republishes it and permits 3, the last at
original age 610.001 s. On the 121,244 recorded arrival timestamps, shortening
the row age to 299 s yields 0 repeated stored rows but 119 repeated original
acquisitions and 99 requests using sources older than 360 s. Preserving the
acquisition timestamp removes that tested age-budget exceedance.

**Proposed insertion, not yet applied:** use this as a short provenance/expiry
composition example, with its healthy equal-valued-new-acquisition control.
State that the values/demand and controller clock are imposed, framework and
outputs are adapted, and no physical pump or complete installed stack ran.
Mycodo uses phase-anchored fixed opportunities, not the paper's persistence/
request-relative cooldown cascade. Its interval-support criterion is a small
separate bridge, not a claim that Corollary 1 transfers unchanged.

Important contrary cases stay attached: age below nominal period is not
universally single-use under delayed invocation; once-per-identity output
inhibition has stronger authority and can still admit an old first use;
zero age in this API means a long query fallback, not immediate expiry;
missing reads can trigger the recorded TypeError path. The study documents
software relevance without establishing a mandatory installed acceptance-only
architecture, physical benefit or the necessity of sophisticated feedback.

Evidence: `MYCODO_RESULTS.md`, `MYCODO_CONTROLLER_RESULTS.md`,
`MYCODO_DATABASE_RESULTS.md`, `MYCODO_FIXED_OPPORTUNITY.md`,
`MYCODO_TECHNICAL_AUDIT.md`, scripts 104–108 and
`results/mycodo_study/`. Figure ideas and exact filters are in
`MYCODO_FIGURE_INSTRUCTIONS.md`; none has been rendered in this revision package.

## Author review, declarations and editorial items

**Human verification is not closed.** The public historical “awaiting author
checking” statements should remain as records. The repaired statements,
counterexamples, saved verification and source audits are ready for author
review; they are not author approval. `R10_AUTHOR_REVIEW.md` supplies the
inventory and blank review fields. The current generic AI declaration at
M 536–538 needs factual tools/purposes/version availability and actual oversight,
including separate methodological and preparation details as applicable.
No exact historical model version or completed human procedure should be invented.

Competing interests and other author-only facts remain blank by the author's
instruction. This draft cannot responsibly say “all declarations completed.”
The local bibliography already records EuroGNC 2024 and uses LaTeX `\&`, so
those stale review corrections do not require another blind source edit.
The eventual authorized PDF/submission mirror still needs its own check.

Earlier negative criteria remain at M 518/S 547: 67 of 84 loss predictions pass
where 68 were required; 0 of 8 EC identification units satisfy the predefined
criterion. The new analyses do not cure either failure or provide a validated
dosing simulator. The defensible contribution remains exact reasoning about
specified measurement-intervention contracts, with carefully scoped software
evidence. Journal acceptance, unique priority and physical benefit remain
outside what these results establish.

Before using this response externally, the authors should approve the
mathematics and factual disclosures, authorize/apply the marked text changes,
confirm the final version/locations and replace this document's simulated-review
framing only if an actual journal review subsequently exists.
