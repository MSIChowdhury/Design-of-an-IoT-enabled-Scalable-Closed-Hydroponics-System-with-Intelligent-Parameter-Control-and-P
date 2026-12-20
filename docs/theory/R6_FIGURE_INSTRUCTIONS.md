# Future figures: saved values and drawing instructions

**No figure or diagram has been created.** This file tells a later author or
designer what to draw from `results/isa_panel_r6/`. The manuscript is unchanged.
Read `R6_FINITE_AGE_THEORY.md` and `R6_RESULTS.md` before reusing the numbers.
All new timing/design figures below are analytical illustrations, not measured
control improvements. The local CSV/JSON sources are the plotting inputs.

## Recommended coherent figure sequence

### 1. Interface and exact timer semantics (F-E, T05/T08/T15)

Refine the existing interface schematic into acceptance, retained source/expiry,
demand/persistence, cooldown, and request. Distinguish the optional output-side
selector. Label p as elapsed persistence intervals, q as minimum request spacing,
and a as inclusive source age. A request does not reset persistence; refusal
does not reset cooldown; persistence accumulates during cooldown. An expired
source clears demand. Show the tick update order from Section 1 of
`R6_FINITE_AGE_THEORY.md` rather than inventing another state model.

Merge the old hold-timeline idea as a small timing strip. Use the
`chamber_replay_forced_burst` rows of `analytical/worked_timing_values.csv`:
one acceptance at 0, valid source through 4, requests at 2,3,4. The annotation
must say **analytical substitution of replay parameters**, not deployed expiry
or observed triple dosing. This strip needs no synthetic pH/EC curve.

### 2. Equal gap multisets, different feasibility, and a repair (F-A)

Use p=2,q=4,a=6,T=20. Two aligned panels have desired requests, accepted ticks,
source validity, persistence maturity and requests on the same integer axis.

- `same_gaps_feasible`: desired (2,6,12,16); accept at 0 and 10; demand spans
  [0,6] and [10,16]. Both terminal contracts are satisfied.
- `same_gaps_infeasible`: desired (2,8,12,16); the first request at 2 requires
  first acceptance at 0. That source forces an unlisted request at 6. The CSV
  trace is labelled `forced_prefix_only`; it is not an attempted optimal full
  schedule. Explain why every witness must have this first acceptance.

Add a repair panel/inset. The certificate's first block has minimum end 6,
latest allowed end 4, conflict 2 ticks. With the **same target schedule**, age
4 is feasible, using acceptance intervals [0,0] and [6,12]. Universal schedule
freedom instead requires age at most 3. Sources:

- `analytical/schedule_certificates.json`: inequalities and intervals.
- `analytical/worked_timing_values.csv`: row-by-row timing values.
- `analytical/source_age_repair.csv`: specific-contract and universal feasibility
  for a=0..12. Use a discrete strip, not an empirical success-rate graph.

The caption should state the same gap multiset {4,4,6} and the distinction between
the schedule-specific age limit 4 and the universal age limit 3. A secondary
seconds axis requires an explicitly stated illustrative sampling interval.

### 3. Exact design-region chart and forced-burst inset (F-B/F-F)

Source: `analytical/design_regions.csv` (36,450 formula rows).
For the principal panel select p=2; x=a, y=q, on integer axes. Draw the boundary
q=max(p,a)+1. Label its regions:

- **All startup/cooldown-compatible schedules realizable**.
- **Additional timing restrictions can occur; check the specified schedule**.

Never label these regions safe/unsafe or feasible/infeasible for every schedule.
Use an inset for q=38 if needed, rather than a log axis that obscures a=0.
The exact normalized boundary is max(p/q,a/q)<=1-1/q, not a universal line at 1.

Site annotations come from `evidence_v2/parameter_provenance.csv`:
NFT replay p=2,q=38,a=0..4 and chamber replay p=2,q=1,a=4. The chamber age
is an analyst replay setting; q=1 represents no cooldown. NFT persistence was
not installed. Mark parameter ranges as ranges, not independently measured points.

The inset must choose one of two **different** columns and name it correctly:

- `isolated_source_forced_requests`: one accepted source, no active cooldown,
  no truncating horizon. This is zero when a<p.
- `minimum_completed_request_block`: conditional on a nonfinal block containing
  requests (or a final block with permanent quiescence). This is at least one.

Both are request counts, not delivered volumes. Do not overlay earlier replay
counts or test-pass counts on this chart.

### 4. Finite-age window synthesis (extended F-C)

Use `analytical/window_candidates.csv` and `analytical/window_solutions.json`,
example `finite_age_choice`: p=2,q=4,a=6,T=20, permanent quiescence,
windows {2},{6,8},{12},{16}. Rows are targets; columns are tick positions.
Show allowed candidates as outlined cells, unsupported 8 crossed/hatched,
selected 2,6,12,16 filled, and the acceptance intervals [0,0],[10,10] underneath.

The saved `globally_supported` column means that some full feasible schedule
contains that candidate. It is **not** an exported internal backward-reachability
state. Use that exact term in the legend. Explain the eliminated branch with
the failed block inequality, not just the colour of a cell.

The zero-age lateness examples are also saved as `zero_age_lateness_0/1/2`.
The first two are infeasible; the third yields (2,3,7,11), accepting
[0,3],[5,7],[9,11]. They may become a supplementary panel. All windows are
illustrative timing requirements, not inferred crop deadlines.

### 5. Retained-request count staircases (F-D, secondary)

Source: `analytical/count_staircases.csv` (363 formula rows). Select `binding`:
p=2,q=1,a=0,D=5,B=3. Plot `upstream` and `output` against n, the number of
reference request opportunities, and show `placement_cost` as their difference.
At n=12 the counts are 6 and 8. Draw staircases, not method-performance bars.
Explain the comparator: suppressed reference requests still advance its nominal
clock. This is not a delivered-action-reset controller.

The `equal_capacity` example uses B=2: at n=8 both maxima are 4. Equal maxima
do not imply equal schedule sets. The `long_cooldown` example has p=2,q=38,
D=190,B=3 and no count penalty. Keep the age-zero restriction in the caption.
Move this figure to the supplement if it disrupts the finite-age narrative.

## Useful supplementary illustrations, not required main figures

- **Terminal obligation:** `finite_horizon_hides_request` versus
  `permanent_contract_rejects`, p=2,q=1,a=4,T=2. The source creates requests
  at 2,3,4; only 2 is inside the finite contract. Shade beyond T without
  implying those later requests vanished.
- **Changing-demand scope counterexample:**
  `analytical/changing_demand_counterexample.csv`, p=2,q=4,a=0. Continuous
  demand requests at 2,6,10; demand beginning at tick 3 requests at 5,9.
  The one-tick window {5} has counts 0 and 1. This refutes only the panel's
  proposed pointwise dominance; it is not a new arbitrary-history bound.
- **Immediate-expiry allowed gaps:** `analytical/zero_age_gap_values.csv`;
  allowed gap q or gaps >=max(q+1,p+2), labelled age zero.
- **Sampling context:** `evidence_v2/sampling.csv` and
  `evidence_v2/interval_bins.csv` may support a descriptive timing table
  or later plot. Exact nominal intervals, +/-1s intervals and long gaps have
  different meanings. Do not present any as validating the theorem on a full
  irregular log. Greenhouse decimal timestamps need their quantization caveat.

## Existing figures and tables

Keep the apparatus photograph, `trace_t3`, `freeze_tradeoff`, earlier frontiers
and identification plots in the supplement by default. If the T3 trace is used
in the main text, label it motivation and clearly distinguish logged requests
from replayed policies. No old plot has been copied or redrawn in this package.

Recommended future tables: (1) symbols, engineering vocabulary and assumptions;
(2) related-work capability/semantics comparison; (3) parameter provenance and
application scope; (4) compact software verification domains/counts, without
presenting millions of checks as independent physical experiments. All figures
must use readable labels, distinguish cases without colour alone, and retain
the explicit conditions of the underlying result.
