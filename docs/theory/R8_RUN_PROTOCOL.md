# R8 results-only response to the third-round (R7) review

Date: 2026-12-21. Starting revision: `440a5d9`, the current local R7 manuscript.

## Scope and preservation

The author authorized the needed software experiments, mathematical checks and
documentation, with no manuscript, plot or figure changes. Existing observations
are the only measured data. No physical trial, crop model, new measurements,
submission or remote manuscript edit is included. Author-only declarations stay
blank. Untracked `Au25Contingency.pdf`, `data/Actual/` and the private archive are
outside scope.

All new numerical outputs belong under `results/isa_review_r8/`; all future
paper/figure instructions are Markdown under `docs/theory/R8_*.md`. Script 97
snapshots the current paper, graphics, raw inputs, older results and relevant
implementations, including the local compressed R7 retention grid. The previous
R7 protection baseline predates authorized paper integration and is not reused.
No LaTeX build or figure generator is run. New runners refuse existing output
directories. Failures and inconclusive solver outcomes remain in the record.

This is a post-review computational follow-up informed by existing results and
the supplied review, not independent preregistration or held-out validation.
The review's external verification counts are attributed to the review unless
reproduced here. Internal agent checks are AI-assisted checks, not human peer
review. Protocol and runnable sources are committed before their full runs;
development tests are recorded separately.

## Fixed questions and computations

1. **Paired physical cooldowns.** Reuse the 121,244 NFT timestamps in original
   order and the frozen R7 sample-evaluated supervisor. Hold `P=32`, `A=64`,
   `p=2`, `q=38`, `a=4` and the exact target set fixed. Compare `L=600` and
   `L=608` seconds on nominal 16-second and recorded clocks with the three R7
   policies: fixed immediate-expiry witness, age-specific compiled witness,
   and output selection from the corresponding accept-all reference. This is
   12 arms. Gate acceptance vectors do not change between cooldowns. Targets
   are `union_j {p+3*j*q,p+(3*j+1)*q} intersect [0,T]`, the reference pattern
   `110`. Require reproduction of the prior 608-second rows and identical
   nominal-clock results at both cooldowns. Save matched/missed/extra counts,
   paired request and target set differences, and agreement differences in
   percentage points. No post hoc materiality threshold or physical-deadline
   claim. The output selector recomputes its reference for its own cooldown.

2. **Sampling uncertainty.** Establish and check the review's sufficient
   inequalities for equivalence of observation-index supervisor behavior on
   every common acceptance word, under bounded sampling intervals. Include
   strict and inclusive endpoint semantics, zero persistence/cooldown,
   terminal tails and counterexamples to stronger interpretations. Exact
   arithmetic avoids floating-point boundary artifacts. NFT timers have zero
   certified uniform margin; a separately labelled interior timer example
   demonstrates a positive margin. This is a sample-only timing result, not
   an asynchronous-controller theorem or a claim of exact physical timing.
   Exact grid, proof and assumptions are frozen in `R8_JITTER_PROOF.md` and
   script 94 before the full verification.

3. **Restricted-region optimization comparisons.** Four `(p,q,a)` settings:
   `(2,4,3)`, `(2,4,6)`, `(5,2,3)`, `(2,1,4)`. Use target counts
   `{6,12,24,48}`, widths `{2,4,8}`, feasible/infeasible families and both
   terminal contracts: 192 unique instances, three repetitions each (576
   paired comparisons). The minimum six targets permits two three-request
   blocks under strong retention; this replaces the review's illustrative
   smaller size to make restart constraints observable. Feasible instances
   use multiple blocks and executed witnesses; infeasible cases contain
   designed internal obstructions, not empty windows or startup violations.
   Windows widen by inclusion with horizon held fixed. Reuse the direct
   Boolean MILP from script 92 and compare the same lexicographic objective
   with WindowGate. Record exact schedules, execution checks, input sizes,
   separate build/solve time, method order, and median/range across repeats.
   Limit each MILP call to 30 seconds and the benchmark to 900 seconds;
   after three unresolved calls for a configuration, record remaining calls
   as not run. Timeout is never infeasibility or a pass. Generator details
   are frozen in `R8_CONTROLLER_METHODS.md` and script 95. Performance claims
   are restricted to this encoding, machine and instance family.

4. **Precision and interface checks.** Reclassify the saved R7 retention grid,
   rather than rerun its 682,500 acceptance-oracle comparisons. Count terminal
   inequalities separately from empty horizons and nonempty terminal service.
   Independently execute the nonunique acceptance-interval counterexample;
   test final-run/trailing-zero exceptions and each part of the all-horizons
   zero-placement-cost condition. Check both/gate-only/selector-only/neither
   interface cases using scalar execution. Exhaustive focused checks stop at
   horizon 11 (4,096 acceptance words per setting). Details are in
   `R8_PRECISION_AND_INTERFACES.md` and script 96. Numerical agreement supports
   model conformance; it is not a substitute for the analytical arguments.

5. **Review closure records.** Save replacement wording, exact values and
   plot specifications without changing the manuscript or drawing plots.
   Distinguish the proposed legacy measurement proxy from the authors' actual
   deployment; distinguish known, fixed and configurable timers and expiry.
   Output inhibition applies only to reference subsets. Proposition 4 applies
   only to finite-horizon exact-reference retention with positive persistence.
   Reconcile current local reference metadata and review version mismatch.
   Save truthful research-AI and writing-disclosure templates with unresolved
   author checks explicit. Update navigation/history documentation, retaining
   failed predictions and the absence of demonstrated physical benefit.

## Execution and acceptance

Use the existing Docker image and workspace UID/GID; add no dependencies.
Run focused development tests and lint before source freezing. Execute each
full stream once, saving source revision, input/source hashes, versions,
parameters and elapsed time. Run timing comparisons without other research
workers. Use attached sessions and `pipefail`; preserve raw logs. Report every
failure, unresolved case and protocol deviation. Audit the proof and outputs,
run the relevant regression tests, check protected hashes and absence of new
graphics, then commit and push the completed package. `R8_RUN_LOG.md` records
the actual commands and revisions; `R8_RESULTS.md` is the entry point.
