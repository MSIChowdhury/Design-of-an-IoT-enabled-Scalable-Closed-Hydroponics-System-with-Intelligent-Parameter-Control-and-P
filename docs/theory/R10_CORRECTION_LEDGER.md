# R10 correction ledger — instructions only

Baseline: `dba806c`, current integrated R9. The supplied review describes a
30-page manuscript; the local author PDF has 29 pages (436,234 bytes, metadata
timestamp 2026-12-21 22:22:05 UTC). The existing project log records different
pagination between server pdfLaTeX and the live XeLaTeX preview. Use section
and statement names, not the review's page numbers, when making future edits.
No local or remote manuscript was changed during R10.

“Evidence complete” below means the supporting work is saved. It does not mean
the paper has been edited or a human author has approved the mathematics.

| Concern | Supporting result / exact future action | Status |
|---|---|---|
| R1.1: overlapping windows invalidate interval-based uniqueness | Use the episode/target ownership definition and corrected statement in `R10_ELAPSED_THEORY.md`. Requests at 1 and 5 in the review example have distinct owners although both lie in `[1,6]`. Uniqueness concerns assignment, not interval membership. | Evidence complete; paper deferred |
| R1.2: missing sampling continuation | Require an unbounded continuing sample sequence with bounded gaps, or finite coverage bracketing the proof interval. State empty initialization, sustained demand, sample-evaluated timers, `A<L`, previous assigned service and strict target separation. | Proof and checks complete; human review open |
| R1.2: connect Equation 19 to actual timestamps | Report 1,918 certified/served, 871 uncertified with 217 successes, plus the separately served first target at allowance 64. Global maximum interval 32,295 s prevents a whole-log 64 s certificate. Include the disjoint categories in `R10_COVERAGE_RESULTS.md`. | Evidence complete; paper/figure deferred |
| R1.3: arbitrary width-q windows do not ensure output selection | Require distinct increasing reference ticks inside the ordered windows. Duplicate windows `{2,3,4,5}` at `p=2,q=4` fail. A width argument is valid only with the extra separated-start condition used by the synthetic generator. | Executed counterexample and correction saved |
| R1.4: simplified small-age retention count | Add `0<B<d` to the simplified `a<=p` formula. Preserve the general formula's other branches. | Precise future edit saved |
| R1.4: terminal burst | Qualify the forced pending-burst discussion with `n>0`; an empty reference horizon has no retained request. | Precise future edit saved |
| R1.4: zero jitter margin | Exempt `a=A=0` from a blanket zero-margin conclusion; omit persistence inequalities when `P=0`. State the exact positivity/strictness conditions in the proof note. | Edge tests and wording saved |
| R1.4: sufficient is not necessary | Failure of Lemma 1 or Equation 19 does not prove every gate fails. The nominal 16 s allowance serves all 2,128 targets despite zero certified transitions. | Numerical counterexample saved |
| R2.1: regular-clock results | Preserve the existing block, window and retention results; do not rerun old exhaustive grids or sum overlapping verification domains as independent evidence. | Existing evidence preserved |
| R2.2: exact feasibility model | Add the 104 exact cells, five key integer ratios and generator-specific rounding proof to the supplement. Distinguish exact probability from Monte Carlo frequency and retain rare positive cells with zero observed successes. | Complete |
| R2.3: ablation attribution | Rename the comparator “depth-first search without memoization.” It changes state storage/merging and traversal, so the experiment does not isolate the backward pass alone. The irreversible forward-only comparator remains a separate method. | Saved-source audit complete; labels deferred |
| R2.4: MILP counts | Report 312 R7 case instances, 192 restricted-region instances repeated three times (576 calls), and 81 R9 instances. Total 585 case instances excluding timing repeats, 969 actual solver calls. Do not call the cross-package total globally deduplicated input sets. | Saved totals reconciled |
| R3.1: unfair feedback attribution | Add the predetermined equal-lateness policy and remove the causal claim that state feedback caused the main improvement. At 64 s, both serve identical 2,136-target sets with 13 extras. No tested allowance shows more service or fewer extras for the elapsed gate. | Critical experiment complete; interpretation must change |
| R3.2: hidden denominator | Abstract/results/conclusion must give 2,136/2,790 (76.56%) overall, then 2,136/2,155 (99.12%) among sample-covered targets, 635 without samples, 19 covered misses and 13 extras. Availability is not joint feasibility. | Values complete; text deferred |
| R3.3: short allowance | Explain 939 served and 1,201 extras at 16 s. A held source can remain valid after a deadline and generate a late request. The fixed policy is similarly poor: 940/1,201. Bound failure alone is not an impossibility result. | Complete |
| R3.4: engineering use | Introduce a proposed measurement gateway upstream of inaccessible controller firmware and actuator outputs. Its only runtime authority is accepting or withholding updates; timers/expiry must be known. The software demonstration implements that contract, not an installed controller claim. | Architecture and illustration instructions saved |
| Proof awaits authors in public R9 docs | Keep historical R9 protocols intact. Link this subsequent proof repair and numerical checks, explicitly retaining human verification as outstanding. Do not replace “awaiting author checking” with an AI-generated sign-off. | Technical work complete; author decision required |
| AI declaration | Save factual tool/task/verification inventory and separate method/writing templates in `R10_AUTHOR_REVIEW.md`. Exact historical model versions and actual author oversight must be supplied or verified by authors. | Preparation complete; author fields blank |
| Competing interests and other author statements | Leave blank as instructed. Do not infer “none,” approvals, funding, CRediT or exclusive-submission status. | Intentionally pending |
| EuroGNC year | Local bibliography and generated `.bbl` already give 2024; official proceedings agree. Inspect the eventual submitted rendering; no local repair needed now. | Locally resolved |
| Literal HTML entity | Local Kondaveeti title already uses LaTeX `\&`, not `&amp;`. Check the future rendered bibliography and any remote mirror separately. | Locally resolved |
| Isolated URL / pagination | The local file has no page 30. Review final pagination only after an authorized build; no build or remote inspection was performed here. | Deferred |

## Replacement design procedure

1. Establish the actual intervention rights and timer/expiry semantics. If the
   gateway has command authority, explain why the restricted-input model is
   still relevant; otherwise do not claim it is a mandatory design choice.
2. Under regular sampling, empty state and sustained demand, apply the block
   condition or WindowGate to the requested schedule/windows and terminal
   contract. The all-horizons universal boundary remains
   `q>=max(p,a)+1`.
3. If infeasible, use the maximum-age characterization to distinguish a
   repairable age restriction from a schedule impossible at every age.
4. Revise windows/timers when needed. Output inhibition works for a subset of
   existing reference requests; for ordered windows, explicitly find distinct
   increasing reference ticks. Otherwise additional timing authority is needed.
5. Apply Proposition 4 only to finite-horizon, exact-reference-time retention
   with `p>=1`, its freeze budget and all branch conditions.
6. For an irregular clock, distinguish the sufficient sample-index equivalence
   lemma from the elapsed-time episode theorem. Check their respective
   prerequisites, sampling coverage and transition conditions. Otherwise label
   performance empirical. Compare with the predetermined lateness-aware policy
   before recommending state-dependent logic for this application.

## Algorithm counts and remaining coverage limits

`results/isa_review_r10/solver_count_reconciliation.csv` and
`evidence_reconciliation.json` were derived from saved R7/R8/R9 tables without
rerunning HiGHS. All 969 calls resolve (499 optimal, 470 infeasible), but repeats
do not add distinct feasibility problems. The R9 random draw limit produced
20 cases each at N=4,8,16; only 11 at N=32 (one feasible), and 10 at N=64
(none feasible). Do not imply balanced feasible/infeasible scaling at all sizes.

The existing forward-only results remain 4,804 misses among 4,804 feasible
high-age cases and 591 among 46,316 low-age feasible cases. They establish a
limitation of irreversible greedy selection in those families. The DFS
comparison establishes the combined cost of traversal and lack of memoization;
it does not isolate the backward pass. No new memoized solver is needed to
make that narrower interpretation accurate.

Retain the earlier failed loss prediction (67/84, below its criterion), EC
identification result (0/8), exploratory replay labels, retrospective timer
choices and lack of physical dose measurements. None is repaired by these
new mathematical checks.
