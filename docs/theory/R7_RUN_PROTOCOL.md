# R7 computational response to the updated manuscript evaluation

Date: 2026-12-20. Baseline manuscript/repository commit: `009f9fa`, tag
`isa-finite-age-r6`. This is a results-only follow-up, not a manuscript revision.

## Authorization and preservation

The author requested all needed follow-up work, while explicitly prohibiting
manuscript and graphical changes. This authorizes mathematical/software
experiments using existing project material. No physical experiment, new
measurement collection, plant identification, invented ground truth, journal
submission or external message is part of this task. Author-only declarations
remain blank as previously instructed.

No file in `Paper Files/` or `manuscript/` is to change. Do not run figure
generators or LaTeX builds. Existing data and frozen results, including the r6
package, remain unchanged. New outputs go in `results/isa_review_r7/`, with
methods, results and future-edit instructions in `docs/theory/R7_*.md`.
Untracked `Au25Contingency.pdf`, `data/Actual/` and the private archive are
outside this work package. Script 93 records and checks protected-file hashes.

The pasted review proposes the new formula and reports numerical checks. Its
linked PDF and independent Python script were not accessible at the supplied
sandbox paths. We do not claim to have inspected or rerun that implementation.
This is an independently implemented post-review follow-up; it is not an
independent preregistration or untouched empirical validation.

## Questions and fixed computational domains

1. **Finite-age guaranteed retention.** State the objective as maximum minimum
   retained service over the sustained-demand histories, subject to universal
   reference-subset and freeze-exposure constraints. For `p>=1`, finite horizon
   only, independently establish the proposed formula with
   `r=max(1,1+floor((a-p)/q))`, `h=ceil((a+2)/q)`, and
   `m=max(ceil(D/q),B+rho,h)`. For `0<B<ceil(D/q)`, the
   candidate is `min(n,B)` when `B<r`, otherwise
   `B*floor(n/m)+min(n mod m,B)`. Handle zero budget, empty horizon and vacuous
   budget separately. Establish an explicit witness; report post-horizon
   requests and the failure of permanent-quiescence extrapolation.
   Full grid: `p=1..5,q=1..5,a=0..9,T=0..14,D=1..13,B=0..13`, 682,500 cells.
   Independently enumerate acceptance decisions through a scalar supervisor,
   reuse achievable masks across budgets, and compare exact optima and
   witnesses. This is finite-domain software evidence, not proof by enumeration.

2. **Maximum-age endpoints and wider verification.** Use the existing independent
   scalar oracle, without calling the theorem to determine achievable sets.
   Domain: `p=0..4,q=1..5,T=0..11,a=0..16`, both terminal contracts, giving
   3,480,750 candidate schedule comparisons per contract. Separately enumerate
   unique schedules for each `p,q,T`, distinguish impossible, finite-ceiling and
   unbounded cases, and test every finite ceiling at `a_max` and `a_max+1`.
   Save the number of ceilings above seven without assuming the review's counts.
   Check returned endpoint witnesses using scalar and released elapsed-time
   routines. The finite ceiling is at most `T+q-1<=15` on this grid.

3. **Algorithm analysis and gap corollary.** Prove expected `O(N+K^2)` time
   using the block-start target to bound each layer's states. Retain expected
   constant hash lookup, unit-cost integer arithmetic, sorted/normalized
   windows and compact interval output as explicit assumptions. Document the
   terminal-contract argument and output-size issue. Establish the unchanged
   adjacent-gap criterion for `0<=a<=p`, with shortened acceptance intervals
   `[b-p,v-a]`. Correct only implementation documentation; preserve its behavior.

4. **Independent controller/constraint-solver demonstration.** Encode the
   supervisor's Boolean recurrence in the installed SciPy/HiGHS MILP solver,
   independently of the block inequalities. Source validity is an OR of recent
   acceptances, persistence an AND of consecutive valid samples, and a request
   requires maturity and no request during the cooldown. Impose ordered window
   assignments and both terminal contracts. Compare feasibility and the
   lexicographically earliest schedule with WindowGate. Planned correctness
   set: 120 seeded small plus 12 fixed cases per contract. Planned scaling set:
   `N in {4,8,16,32}`, widths `{2,4,8}`, feasible/infeasible families and both
   contracts, 48 cases. Record solver statuses, problem sizes and separate build/
   solution times. A 60-second per-call limit and stopping after three scaling
   timeouts prevent uncontrolled runs; unresolved cases never count as passes.
   The detailed, source-frozen generation rules live in
   `R7_CONTROLLER_METHODS.md` and script 92. Scope any speed comparison to these
   instances, this encoding, solver and machine.

5. **Recorded-clock sensitivity and interface decisions.** Use the existing NFT
   timestamps in their documented order. Compare regular nominal ticks with
   actual elapsed timestamps for declared sustained-demand software inputs.
   Do not imply the declared demand is measured sensor truth. Preserve NFT
   nominal `p=2,q=38,a<=4` as an unrestricted reference; separately label
   designed boundary cases such as `p=2,q=4,a=3` versus `a=4`, forced bursts,
   source-age repair and a structurally impossible schedule. Compare measurement
   gating and output inhibition with cooldown advancing on generated reference
   requests. Before execution, choose repeating target periods `3*q` (114 NFT
   indices and 12 fast-scenario indices), so targets are subsets of the same
   nominal reference schedule and the comparison has no phase confound.
   No interpolation or claim of requests executed between logged
   samples. Irregular-clock results are sensitivity outside the theorem, not
   field validation of the regular-clock characterization. Save exact request
   counts, missing/extra requests, selected traces and relevant timing shifts.

6. **Correction and novelty records.** Preserve and reconcile the frozen T3
   policy counts and held-source denominators. Save every editorial correction,
   the minimax definition, integer/inclusive-age conventions, rounded 640-second
   threshold and conditional age repair as future instructions. Check relevant
   recent and foundational literature for the proposed extension, stating
   actual reading depth and limitations; no unconditional priority claim.
   Save proposed plot/figure changes and their numerical input paths only.

## Execution and decision rules

- Commit this protocol and the completed methods/runners before full runs.
  Focused development tests are permitted beforehand and recorded separately.
- Use Docker with workspace UID/GID. Keep long runs attached to exec sessions.
  No dependency additions are expected; SciPy 1.13.1 includes `optimize.milp`.
- New runners refuse accidental output overwrites and record code/input hashes,
  source revision, grids, seeds, software versions, elapsed time and failures.
  Compact aggregates are tracked; large full grids may be compressed or kept
  local with hashes and reproducible commands.
- Report every failed formula, witness, oracle agreement or solver comparison.
  Correctness requires zero disagreements; an unresolved solver is not a
  verified agreement. Preserve failed attempts when correcting implementation.
- Preserve previous failed empirical predictions (67/84; EC 0/8). Do not tune
  settings to rescue them or turn requests into measured delivered doses.
- Complete focused regression tests and lint, inspect numerical summaries,
  conduct a separate technical audit, check protected-file integrity, then
  commit and push the result package under repository instructions.
- Manuscript changes, graphics, author declarations and physical relevance
  remain separate from completion of this computational package.
