# ISA panel revision: computations and saved evidence, r6

## Authorization and boundary

The author's current instruction authorizes all needed computational experiments
and runs, with results and future actions saved, but **no manuscript changes and
no diagrams or plots**. This supersedes the earlier no-new-computation constraint
in the panel tracker for this work package. It authorizes work on existing local
research data and mathematical/software experiments, not a new physical trial,
new measurement collection, invented ground truth, or journal submission.

Baseline: commit `18533af`, manuscript revision `isa-source-expiry-r5`.
The existing numerical results have already been inspected in earlier work;
this is a prospective specification of a post-review follow-up, not an
independent preregistration or a claim of untouched validation data.

All new outputs go under `results/isa_panel_r6/`. All methods and interpretation
notes go under `docs/theory/R6_*.md`. No file in `Paper Files/` or `manuscript/`
may change. No old result, raw file, protocol, figure, or legacy compiler is to
be overwritten. The untracked `data/Actual/`, `Au25Contingency.pdf`, and private
`Raw Files/` archive are outside this work package.

## Questions and planned runs

1. **Exact prescribed-schedule verification.** Enumerate every binary acceptance
   word and every candidate request subset for `p=0..4`, `q=1..5`, `a=0..7`,
   `T=0..11`. An independent tick-state oracle supplies the attainable sets.
   Compare the new finite-age compiler, the existing compiler where `p>=1`,
   and the block criterion. Check both finite-horizon and permanent-quiescence
   contracts, and execute every returned witness. Save counts by parameter,
   category and mismatch type, plus counterexamples if any. The small finite
   grid checks software conformance, not the theorem at every integer.
2. **Timer boundary.** Check all compatible schedules on the stated finite grid.
   Separately verify the constructive counterexample at `T=p+q+1` for triples
   outside the universal boundary. A short horizon with no counterexample is
   not evidence of an all-horizon equality.
3. **Finite-age window synthesis.** Develop a separate compiler whose state
   includes the current request block. Prove soundness, completeness, terminal
   semantics and lexicographically earliest selection. Exhaust every window
   family for `T=0..3`, `N=0..3`, `p=0..2`, `q=1..3`, `a=0..3`; add 20,000
   broader small-domain cases with seed `20261220`, half constructed from
   attainable schedules with distractor ticks, checked against exhaustive
   candidate request tuples. Check both terminal contracts, empty and overlapping windows, and
   `p=0`. The runner must record the exact tested grid, case count and seed.
   Report algorithmic operation counts and wall times as reproducibility
   metadata, not a speed superiority claim over general synthesis tools.
4. **Exact-time count formula.** At age zero and `p>=1`, compare the guaranteed
   retention formula and output-selector comparator with exhaustive feasible
   subsets on a bounded grid covering `p=1..4`, `q=1..3`, `T=0..12`,
   `D=1..8`, `B=0..5`. Preserve the onset-scoring convention. Save discrepancies
   and the exact number of independently evaluated instances.
5. **Source-age repair and worked examples.** Save numerical block certificates,
   request/acceptance timelines, maximum admissible source age, finite-horizon
   versus permanent termination, and the existing zero-age and finite-age
   window examples. Compare repair bounds with enumerated ages on the small
   verification grid. Demonstrate the already identified changing-demand
   counterexample to the panel's proposed pointwise window monotonicity; do not
   infer an arbitrary-history safety guarantee.
6. **Numerical values for future figures.** Export formula-only integer design
   regions, burst counts (distinguishing a single isolated source from a
   completed request block), gap sets and retained-count staircases as CSV/JSON.
   No rendering libraries or graphical outputs. Specify axes, panels, units,
   captions, conditions and provenance in a separate figure-instructions file.
   The design-value grid is `p=0..8,q=1..50,a=0..80`; the age-zero gap table uses
   `p in {0,1,2,4,8}`, `q in {1,2,4,8,38}`, gaps `0..50`. Count staircases use
   `n=0..120` for `(p,q,D,B)=(2,1,5,3),(2,1,5,2),(2,38,190,3)`. These are
   evaluations of proved formulas, not sampled proportions of feasible plans.
7. **Existing-data assumption coverage.** Describe the sampling intervals of
   the existing NFT/chamber records and available greenhouse timestamps. Audit
   original order, duplicates and gaps separately from sorted analysis. Report
   exact nominal interval, a +/-1-second band, and gaps above twice nominal
   interval with explicit denominators. For channels with a supported rule,
   describe same-direction demand runs against persistence and persistence plus
   cooldown, breaking runs at missing data, direction changes and clock/gap
   violations. Report both finite-value and existing-unflagged subsets without
   calling either healthy ground truth. Greenhouse unknown-rule channels get
   timing statistics only. Exact-clock and bounded-gap descriptions are
   distinct; neither validates a closed-loop model.
8. **Evidence and provenance ledger.** Extract relevant counts and failed
   criteria from frozen existing result tables without rerunning the original
   pipelines. Record installed/replay/hypothetical status for timer settings,
   source file anchors and hashes. Report missing actuator/reference evidence
   as absent. Inspect relevant existing/public documentation for a genuinely
   matching binding application, without presuming one exists.

## Rules for implementation, verification and interpretation

- Preserve the r5 API and outputs; put the extended compiler in a separate
  module. The future manuscript must explicitly adopt the extended version.
- Write and commit source and methods before the full numerical runs. Unit
  checks during development are allowed and recorded as development checks.
- Use Docker with the workspace user's UID/GID. Keep long commands attached
  to persistent exec sessions. Do not invoke old aggregate make targets that
  create figures, rebuild papers or overwrite frozen research outputs.
- Each runner refuses accidental overwrites, emits a machine-readable summary,
  and records input/code hashes, package versions, commands, elapsed time,
  grids/seeds and errors. A failed check is retained and reported; no threshold
  or example is changed merely to produce a pass.
- Correctness requires zero oracle/criterion/witness mismatches. Record all
  failures. Numerical agreement is bounded software evidence, not a proof.
- Cross-check the independent scalar oracle against the existing
  `hold_estimate`/`authorize` routines on every acceptance word for `T<=6`, and
  check returned witnesses against that existing supervisor as well.
- Keep physical dosing, yield, safety and causal benefit outside the claims.
  Requests are not measured delivered doses. No validated plant model is
  available; no invented closed-loop simulation is permitted.
- Reuse existing observations only. This is a post hoc descriptive analysis,
  not new independent external validation. Preserve all prior failed results.
- Full paper/figure tasks remain pending even if their supporting evidence is
  complete. Panel rows may become partly done, never manuscript-done here.

## Deliverables

Committed source, proof note, focused tests, bounded full verification reports,
existing-data coverage tables, analytical CSV/JSON values, source/evidence ledger,
a concise result report, and a row-by-row manuscript/figure action guide. Save
the executed commands and integrity check showing manuscripts/frozen outputs
unchanged. Commit and push the completed package under project rules.
