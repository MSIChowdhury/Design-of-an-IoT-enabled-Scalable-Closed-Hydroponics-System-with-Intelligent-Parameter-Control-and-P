# ISA panel follow-up: completed computations and saved results

2026-12-20. **Results-only package; the manuscript and all figures are unchanged.**
Result release tag: `isa-panel-r6-results`.

The full computational work specified in [R6_RUN_PROTOCOL.md](R6_RUN_PROTOCOL.md)
was run from source commit `b90f61e`, following initial protocol commit `af16ce4`.
A provenance-only correction at `53f90b3` was exported separately as
`evidence_v2`; all numerical values were verified unchanged.
The current user instruction authorized these computations after the earlier
no-new-runs restriction. No physical experiment, measurement collection, plant
fit, controller deployment, synthetic plant trajectory or new empirical dataset
was created. Existing frozen outputs were read, not rerun or overwritten.

## Main outcome

The finite-age theory now has a separate constructive window solver, explicit
finite/permanent terminal contracts, zero-persistence support and explanatory
source-age repair certificates. Bounded exhaustive checks found **zero
mismatches** with an independent tick-state oracle. The earlier r5 compiler
remains unchanged and still passes its tests.

The existing-data audit also found an important limitation: the NFT log's median
16-second interval does not establish a regular clock. Only 63.1319% of adjacent
intervals are exactly 16 seconds, and no observed same-direction fragment with
strictly regular 16-second spacing lasts through the nominal 640-second
persistence-plus-cooldown threshold. These results strengthen the need to keep
nominal parameter substitutions distinct from field validation.

## 1. Software verification results

Source: [verification summary](../../results/isa_panel_r6/verification/summary.json)
and [category CSV](../../results/isa_panel_r6/verification/verification_summary.csv).

| Check | Domain / instances | Outcome |
|---|---|---|
| Prescribed schedules, finite horizon | p=0..4, q=1..5, a=0..7, T=0..11; **1,638,000** candidate schedules | 0 feasibility mismatches |
| Prescribed schedules, permanent quiescence | Same **1,638,000** candidates | 0 feasibility mismatches |
| Maximum admissible age certificates | **1,638,000 comparisons per terminal convention** | 0 mismatches on tested ages |
| Returned finite witnesses | **43,798**; executed with both scalar and existing hold/timer routines | 0 mismatches |
| Returned permanent witnesses | **38,999**; executed with both routines | 0 mismatches |
| Legacy r5 prescribed compiler | **1,310,400** candidates, p>=1; **24,046** witnesses | 0 mismatches |
| Independent scalar oracle versus released supervisor | **50,800** acceptance words on T<=6 | 0 mismatches |
| Universal timer boundary | **200** parameter triples: 55 unrestricted, 145 restricted | 0 mismatches; constructive counterexample horizon checked separately |
| Exhaustive window families | p=0..2,q=1..3,a=0..3,T=0..3,N=0..3; **181,944 per terminal convention** | Feasibility and lexicographically earliest result agree |
| Seeded broader windows | **20,000 per terminal convention**, seed 20261220, p=0..4,q=1..5,a=0..7,T=0..11,N<=5 | Feasibility and earliest result agree |
| Exact-time retained-count formula | **7,488** p/q/T/D/B instances, age zero | Acceptance and output-selection formulas both agree with enumeration |

Finite and permanent checks reuse parameter instances; these are not independent
experiments. Window instances include empty/infeasible cases, and the reported
counts are not successful-witness counts. Successful exhaustive window witnesses
number 9,392 finite and 8,202 permanent; seeded witnesses number 12,879 finite and
10,392 permanent. Each was executed with the scalar oracle. The full verification
took 44.6045 seconds in the recorded environment. Timing is reproducibility
metadata, not a performance comparison against formal-methods tools.

The check compares every acceptance word and request subset on its finite domain.
It does not prove the theorem for unbounded parameters or validate physical
control. The separate [proof note](R6_FINITE_AGE_THEORY.md) supplies the analytical
arguments. Unit/regression validation passed **108 tests** in Docker, including
45 legacy tests; targeted lint passed. See [execution log](R6_RUN_LOG.md).

## 2. New analytical capability and concrete values

Implementation: [`finite_age_windows.py`](../../src/aasvr/finite_age_windows.py).
It is separate from the r5 `window_gate.py`; the future paper must explicitly
adopt this version before describing its capabilities.

The finite-age solver returns the lexicographically earliest feasible request
schedule and inclusive acceptance intervals. It handles p=0, overlapping/empty
windows and either terminal contract. The proof gives unit-cost bounds of
O(N+K log K+K^3) time and O(N+K^2) space, where K counts supplied window entries.
It does not jointly optimize a rolling budget or control a changing plant.

Saved examples in [schedule certificates](../../results/isa_panel_r6/analytical/schedule_certificates.json):

| Case | Result / values |
|---|---|
| p=2,q=4,a=6,T=20; U=(2,6,12,16) | Feasible; accept at 0 and 10 |
| Same parameters; U=(2,8,12,16) | Infeasible; initial source forces unlisted request 6; first block minimum end 6 exceeds its latest permitted end 4 |
| Same latter schedule, source age reduced to 4 | Feasible; accept [0,0] and [6,12], permanently quiescent |
| Universal compatibility at p=2,q=4 | Requires a<=3; stricter than that particular schedule's exact age limit 4 |
| p=2,q=1,a=4,T=2; U=(2) | Finite-horizon feasible, permanent contract infeasible; pending requests at 3 and 4 |
| Positive-age windows {2},{6,8},{12},{16} at p=2,q=4,a=6,T=20 | Chooses (2,6,12,16), rejects the branch through 8, returns acceptances [0,0],[10,10] |
| Immediate-expiry lateness example, allowance 0/1/2 ticks | First two infeasible; allowance 2 gives (2,3,7,11) |
| Age-zero exact-count example p=2,q=1,D=5,B=3,n=12 | Acceptance gate retains 6; output selector retains 8 under its specified nominal-clock semantics |

The panel's proposed pointwise monotonicity under arbitrary demand is refuted by
a saved counterexample: at p=2,q=4,a=0, sustained demand requests at 2,6,10;
demand beginning at tick 3 requests at 5,9. Window {5} contains zero versus one
request. This does not itself establish or refute every possible arbitrary-history
rolling bound; such a bound needs its own statement and proof.

## 3. Existing-data results

Full definitions, denominators and tables: [R6_EVIDENCE_RESULTS.md](R6_EVIDENCE_RESULTS.md).

- NFT: 121,244 rows, 121,243 adjacent intervals; 76,543 exactly 16 s (**63.1319%**),
  111,737 within 1 s (**92.1595%**). The 338 intervals above 32 s account for
  **23.4121%** of positive elapsed interval time. No invalid/backward/duplicate
  timestamps were found in this record.
- Strict nominal-clock NFT demand fragments never reach `(p+q)*Delta=640 s` in
  any of the five controlled channels. Relaxed-clock descriptions have longer
  fragments, but supply no jitter-robust guarantee or exact-theorem validation.
- Chamber exact-10-second shares range **94.9314%--99.3915%**; T1 has one duplicate
  timestamp. Six greenhouse compartments receive timing summaries only; their
  controller rules remain unknown. Decimal timestamp quantization explains their
  nonexact 300-second intervals and requires a separate caveat.
- Three optional actuator/reference/calibration files remain absent. No delivered
  volume, healthy/faulty ground truth or closed-loop benefit can be inferred.

Prior results reproduced by reading frozen tables, without changing their
criteria: **114,250/116,901** cases had a request during an injected freeze;
**70,629** involved held sources and **43,621** used newly accepted repeats only.
The loss prediction still fails at **67/84** against the required 68/84.
EC identification still fails its primary criterion in **all eight cells**;
one cell has a smaller RMSE than Hold under the weaker any-improvement endpoint.

## 4. Saved numerical inputs for future figures

No plots or diagrams were created. [Figure instructions](R6_FIGURE_INSTRUCTIONS.md)
specify panels, axes, labels, provenance and limitations for:

- 36,450 integer design-region/burst rows;
- 1,275 immediate-expiry gap values;
- 363 retained-count staircase values;
- 301 worked-example timing rows, including terminal tails;
- 20 window-candidate rows and four complete window problems;
- source-age repair values and changing-demand counterexample traces.

The region/burst/count grids evaluate formulas. They are not empirical success
rates, new sensor traces, plant simulations or independent verification cases.

## 5. What remains unresolved

The [bounded binding-case search](R6_BINDING_CASE_SEARCH.md) did not establish a
deployed controller with the exact acceptance-only restriction, timer/source
semantics and a binding timing need. Positive-age synthesis and repair improve
the technical result, but do not automatically close panel T01's engineering
significance objection. No priority or guaranteed-acceptance claim is justified.

The manuscript, supplement, bibliography, highlights, cover letter and Literati
mirror have not been updated. Author-only declarations remain blank. The
[next-step guide](R6_NEXT_STEPS.md) maps supporting results to every affected
review item; no item is marked manuscript-done here.

## 6. Reproducibility and integrity

All new results live under [`results/isa_panel_r6/`](../../results/isa_panel_r6/).
Per-run metadata record code/input hashes and versions; stdout is saved beside
the result directories. Use `evidence_v2` for corrected source anchors;
`evidence` preserves the first export and `evidence_correction_check.json`
records their numerical equality. The initial protected baseline covers **409
tracked manuscript, figure, data, configuration, frozen-result and legacy-code
files**. See `integrity_check.json` for their final byte comparison and the
check for prohibited graphical/manuscript outputs in the new result tree.

The verification and value exporters need no measured data. The observational
audit needs the locally available public-source files and prepared NFT parquet
listed in its manifest; missing sources must not be replaced with stand-ins.
Commands refuse to overwrite populated result directories. For independent
reproduction, supply fresh `--out` / `--output` destinations, keeping this release
and the earlier frozen outputs intact.
