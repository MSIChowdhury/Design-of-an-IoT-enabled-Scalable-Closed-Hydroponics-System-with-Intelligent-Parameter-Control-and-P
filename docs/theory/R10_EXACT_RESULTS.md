# R10 exact synthetic feasibility results

All **104 base-model cells** were evaluated exactly, with no resource limit or
unresolved cell. Each cell counts all **31,381,059,609** equally weighted
inter-target gap sequences, using the state quotient proved in
[R10_EXACT_FEASIBILITY.md](R10_EXACT_FEASIBILITY.md). These are exact results
for the declared synthetic generator, not probabilities of industrial plans.
No manuscript, image, prior result or Monte Carlo run was changed.

## Main values

The denominator is `9^11=31,381,059,609` in every row: `p=2,q=4,N=12,G=8`,
uniform independent gaps in `{4,...,12}`, integer windows of width w, and
permanent quiescence. The initial offset translates the problem and does not
change feasibility. The table reproduces the supplied review's rounded exact
percentages using the separately implemented integer-counting recursion.

| Width w | Age a | Feasible sequences | Exact feasible percentage | Existing R9 Monte Carlo |
|---:|---:|---:|---:|---:|
| 1 | 4 | 10,009,462,320 | 31.8965084185% | 316/1,000 = 31.6% |
| 4 | 5 | 31,381,059,609 | 100% | 1,000/1,000 = 100% |
| 4 | 6 | 455,874,704 | 1.4527065360% | 16/1,000 = 1.6% |
| 8 | 6 | 19,569,662,208 | 62.3613812020% | 607/1,000 = 60.7% |
| 1 | 6 | 113,993 | 0.0003632541% | 0/1,000 |

The width-four drop from age five to six is therefore present in the entire
specified finite probability model, not merely in the original sample of
1,000 plans. Wider windows substantially alter feasibility at age six.
Conversely, zero observed feasible plans does not prove zero probability:
the last row has positive probability `113993/31381059609`, approximately
`3.63254e-6`, despite the observed `0/1,000`. Probability and percentage differ
by a factor of 100; preserve their labels in later figures and prose.

The exact result is **100% for every width at least four and age at most
five**. This agrees with the rounding proof: each target can be rounded to a
distinct next reference tick within three ticks; any non-cooldown gap is then
at least eight, which permits a reset at these ages. This proof depends on
the generator's separated window starts. It does not justify the paper's
unqualified selector claim for arbitrary overlapping width-q windows.

## Coverage and saved-artifact audit

The full run used frozen source revision
`6696945809a3b6b156199b9db04aa5df0693dd40` and completed in **0.443438 seconds**,
including bounded validation. The largest saved DP group count was **215**;
the largest transition cache held **1,935** transitions. No analytic shortcut
replaced a DP cell. Computation groups equivalent prefixes rather than
enumerating 31 billion sequences individually.

The validation checked 1,215 small problems against independent exhaustive
acceptance-word execution and another 1,701 against the existing compiler,
with zero mismatches. The focused suite passed 15 tests, including actual
scalar execution of 4,374 rounded-schedule witnesses. These bounded tests
support the reduction proof; they are not a proof for every possible model.

A separate post-run artifact audit verified:

- All 104 exact rational fractions and common denominators.
- All 1,248 layer records: prefix mass at layer i equals `9^(i-1)`.
- Nonincreasing feasible counts with age and nondecreasing counts with width.
- Exact probability one throughout the proved rounding region.
- All six frozen source/protocol hashes still match.

Joining the existing R9 base-family summaries to the exact values gives a
maximum absolute Monte Carlo difference of **1.661381 percentage points**.
Every exact value lies in its saved pointwise Wilson interval. This is a
descriptive consistency observation; the cells reuse the same Monte Carlo
plans and are not independent confidence-coverage experiments. There are
**23 cells** with positive exact probability but zero observed successes.
Do not relabel those cells mathematically infeasible.

The audit used only saved artifacts; it did not rerun R9 Monte Carlo or the
full exact calculation. Development at N=6 remains separately labelled.

## Numerical handoff and later presentation

All files are under `results/isa_review_r10/exact_share/`:

| File | Content |
|---|---|
| `exact_probabilities.csv` | All 104 integer numerators, denominator, reduced fractions, probabilities, percentages, resource statuses and timings |
| `state_layers.csv` | Group counts and represented prefix mass for every cell/layer |
| `monte_carlo_comparison.csv` | Exact/old Monte Carlo values and saved Wilson intervals, joined by age and width |
| `validation.json` | Bounded scalar/compiler counts and any failures (none) |
| `manifest.json`, `summary.json` | Frozen inputs, revision, grid, limits, command and completion outcome |
| `postrun_audit.json` | Saved-artifact aggregation/provenance checks, distinct from an experiment rerun |

For a later Figure 8 revision, use exact curves or a supplement table for this
base model and retain the existing Monte Carlo markers as a labelled sample.
Keep other R9 generator families labelled Monte Carlo: R10 did not compute
their exact probabilities. An inset or log-scale supplementary panel can show
positive rare-event probabilities; if zeros are displayed on a log scale,
handle them explicitly rather than silently dropping them. The denominator
and synthetic model must remain visible. No plot is generated in this task.

Human proof approval, physical benefit and applicability to naturally
occurring timing requirements remain outside this calculation.
