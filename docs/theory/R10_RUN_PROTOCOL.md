# R10 results-only follow-up to the review of isa-finite-age-r9

Date: 2026-12-21. Starting local revision: `dba806c`, following the R9
manuscript integration. The supplied review is the source of the questions;
its scores are simulated editorial judgments, not journal decisions.

## Authorization and preservation

The author requests the needed analyses, values, results and future revision
ideas while prohibiting manuscript and image changes. Use only existing data.
Do not alter `Paper Files/`, `manuscript/`, existing graphics, raw observations,
older results, the frozen R9 gate or its experimental runners. No LaTeX build,
figure generator, new physical trial, submission or remote manuscript update
is included. Author-only declarations remain blank. Human verification cannot
be certified by agent checks and remains an explicit author responsibility.

New numerical outputs go to `results/isa_review_r10/`, with Markdown methods,
proofs, results and future-edit instructions in `docs/theory/R10_*.md`.
Script 103 establishes a fresh protection baseline for the current paper and
prior evidence. Pre-existing untracked `Au25Contingency.pdf`, `data/Actual/`
and private archives are outside this task. Existing protocols remain intact;
all corrections are subsequent records rather than rewritten research history.

Commit this protocol and each completed runner before full execution. Focused
development tests/smoke checks are labelled separately. This is a post-review
follow-up informed by known results, not preregistration or independent field
confirmation. Preserve failed runs, timeouts and unfavorable results. No
output directory may be overwritten to conceal a run.

## 1. Equivalent-lateness fixed comparator (critical)

Reuse exactly the R9 clocks, target construction, P=32 s, L=600 s, A=64 s,
empty state, declared sustained demand and allowances {16,32,48,64,96,128} s.
Targets remain in wall time, separately through each clock's last sample;
the recorded arm therefore has 2,790 targets and the regular control 2,128.
Do not compare these different horizons as matched target populations.

Run all four original policies and add the predetermined policy accepting
exactly the samples in the inclusive union of `[x_i-P,x_i+lambda]`. It has no
supervisor-state feedback and has the same allowed lateness as the elapsed
gate. Total: 2 clocks × 6 allowances × 5 policies = **60 arms**. Reproduce all
48 original rows before interpreting the new comparison. Use the same
one-to-one chronological matching for every policy, saving its assignments.

Save requests, target-level covered/served/missed outcomes, unmatched extras,
overall and sample-conditional service rates, lateness, acceptance hashes and
fixed-versus-feedback gained/lost targets. Sampling availability is only an
upper bound, not proof of joint schedulability. Report all allowances, including
the unfavorable 16-second setting. No tuning, favorable-arm selection,
post hoc significance/materiality threshold or physical-benefit claim.
Exact methods and tests are frozen in `R10_COMPARISON_METHODS.md` / script 101.

## 2. Repair and verify Proposition 5; connect it to measured-clock coverage

Define every demand episode's target index and assign each resulting request
to that target. Define service by this assignment, not merely membership in
possibly overlapping intervals. Instrument the frozen gate without changing
its acceptance or request behavior; compare it against the old function and
the separately written elapsed supervisor. Save the overlapping-window
counterexample, finite-record truncation example and any additional failures.

The sufficient lateness statement must require unbounded continuing sampling
or enough bounded-gap sampling through its guaranteed service time. For a
finite recorded trace use a deliberately conservative retrospective certificate:
require bracketing observations over `[x_(i-1),x_i+lambda]`, use the largest
intersecting sampling interval as local gamma, and require the previous target's
assigned service with lateness e. Check the strict separation condition and
`lambda >= max(2*gamma,e+L+gamma-(x_i-x_(i-1)))`. This certificate is not a
runtime prediction and its failure does not establish infeasibility.

For every R9 allowance and both clocks, save target/transition-level reasons:
certified and served, certified but not served (a violation), previous target
not served, insufficient finite-record coverage, or failed inequalities.
Report successful service outside the certified region and global maximum-gap
coverage separately. Treat the first target as a base case, not a transition.

Declared synthetic grid: P,A in {0,1,2,3}; L=A+{1,3}; allowance 0..6;
first target P+offset, offset 0/1; target gap 1..8; first four sampling
intervals independently 1 or 3, then unit samples through the complete
post-target tail. **57,344 two-target cases**. Add **5,000 seeded cases**
(seed 20261224), with the exact ranges/tail rules in
`R10_ELAPSED_THEORY.md` / script 100. Test assignment uniqueness, range,
conformance and sufficient-condition implications, including zero timers
where valid and terminal coverage. Bounded checks support, not replace, proof.

Also save the output-selector overlap counterexample and the correct test for
distinct increasing reference ticks; restrict the short-age count formula to
0<B<d, terminal-burst wording to n>0, and the zero-age jitter statement to
exclude A=a=0. Do not infer universal compiled-gate failure from a failed
sufficient jitter certificate.

## 3. Exact synthetic feasibility probabilities

For the R9 base generator p=2,q=4,N=12,G=8, compute all **104** age/width
cells (a=0..12, w=1..8). Count the 9^11=31,381,059,609 equally weighted
inter-target gap sequences exactly, exploiting translation invariance of the
initial offset. Group identical normalized reachable-state sets; justify any
dominance reduction mathematically. Use integer multiplicities, not sampling
or approximate probability arithmetic. Save numerators, denominator, fractions,
percentages, state/transition counts, timing and status for every cell.

Validate reduced generators against exhaustive schedule/acceptance checks and
the released WindowGate. Save an analytical rounding explanation for the base
generator's 100% feasibility at w>=4,a<=5, with distinct increasing reference
ticks and permanent termination explicitly justified. Do not generalize the
generator-specific output-selector statement to arbitrary overlapping windows.

Bound execution to 120 seconds per cell, 900 seconds total and 200,000 live
state vectors. Mark unresolved cells explicitly; do not report approximate or
partial counts as exact. The five probabilities highlighted in the review are
comparison targets, not assumed answers. The exact quotient, processing order,
reduced development grid and resource accounting are frozen in
`R10_EXACT_FEASIBILITY.md` / script 102 before the full run.

## 4. Interpretation, architecture and editorial handoff

Rename the existing comparator in future text as **depth-first search without
memoization**. Its comparison with WindowGate jointly changes state merging
and traversal/backward search; it does not isolate a single backward pass.
Preserve its favorable random/feasible-plan results and post hoc obstruction
timeouts. A new memoized comparator is not required to correct this attribution.

Reconcile 312 prior case instances + 192 restricted instances + 81 random
integer-program comparisons = 585, while distinguishing 576 repeated timing
calls from 192 instances. Audit actual saved statuses rather than reusing only
the review's arithmetic. Do not repeat the older exhaustive proof grids.

Save a proposed measurement-proxy architecture, interface rights and software
conformance demonstration based on the existing gate and a separately executed
controller. No installed immutable commercial interface is inferred. Save all
paper corrections, figure specifications and exact input files without editing
the paper/figures. Check local reference/version facts, retaining already-correct
entries. Record truthful AI-tool/method assistance and human-review gaps; do not
fill author declarations or mark human proof verification complete.

## Execution and completion

Use the existing Docker image, workspace UID/GID and installed dependencies.
Keep full jobs attached; save commands, commits, input/source hashes, versions,
elapsed times and all outcomes. Do not run competing numerical jobs while
reporting runtime comparisons. After independent internal source/proof audits,
run relevant tests/lint, verify protected hashes and absence of new graphics,
then commit and push the completed results-only package. No publication or
unquestionable-novelty claim is an acceptance criterion.
