# R7 correction ledger — instructions only, manuscript unchanged

Baseline: `009f9fa` / `isa-finite-age-r6`. The locations below refer to that
source version, not to a newly edited paper. No PDF, bibliography, caption,
figure, title page, declaration or Literati project was changed. This ledger
separates established corrections from new computational evidence.

## Required mathematical and algorithmic corrections

| Item | Future change | Saved support |
|---|---|---|
| Definition 5, source around line 182 | Define `S(g)=min_(y in H)|U_g(y)|` and maximize it over gates satisfying the reference and freeze restrictions universally. Remove a pointwise-optimality reading. | `R7_RETENTION_THEORY.md`, `R7_ALGORITHM_AND_AGE.md`, binary-history counterexample test |
| Gap proposition and line 293 | Extend the same adjacent-gap characterization to `0<=a<=p`; qualify claims of block dependence outside that region. Use acceptance interval `[b-p,v-a]` in the witness. | Algebra `E=max(v,b-p+a)=v`, exhaustive corollary checks |
| Algorithm 1 signature | Include the terminal contract explicitly. | Existing `permanent` argument and independent MILP comparison |
| Algorithm 1 output | Return inclusive interval endpoints, not an expanded accepted-tick set. Define membership in those intervals. | Compact-output test with huge persistence and one target |
| Complexity proposition/proof | State expected `O(N+K^2)` time and `O(N+K^2)` space, or `O(K^2)` space for nonempty windows, with expected hashing and unit-cost arithmetic. | Block-start-index state count in `R7_ALGORITHM_AND_AGE.md` |
| Retention proposition and scope | Replace the immediate-expiry-only result with the finite-age finite-horizon minimax theorem once authors verify the proof; retain immediate expiry as a special case. Keep `p>=1`, onset convention and reference-subset restriction. | `R7_RETENTION_THEORY.md`, retention verification outputs |
| Terminal service branch | Explain that `B<r` can use a horizon-ending request suffix and may force requests after `T`. Do not imply permanent quiescence, shutdown or indefinite safe operation. | Constructive examples, per-cell `pending_after_T`, controller tail traces |
| Largest source age, Table 3 | Describe endpoint checks at every finite ceiling and its successor, with separate impossible and unbounded classifications. Keep old R6 counts tied to ages 0–7. | `results/isa_review_r7/endpoints/` |
| Age repair, source around line 474 | Reduce age only if at least one nonnegative age admits the schedule. Startup/cooldown/reset-gap failures may be irreparable by age. | Certificate `max_age=None` and fixed design cases |

## Frozen replay numbers and their correct interpretation

The source tables are unchanged. T3 comes from
`docs/theory/RESULTS_V2_FOLLOWUP.md`, supplement S8 and the corresponding
`results/theory_v2_followup/` CSVs. These are retrospective requests/matches,
not delivered doses or independent fault truth.

| T3 policy | Requests inside flagged windows | Outside-window matches |
|---|---:|---:|
| Reference | 5,131 | 102,806 |
| Bound rejection | 259 | 102,806 |
| Bound rejection with immediate expiry (`A=0`) | 242 | 102,806 |
| Cap 2 with immediate expiry (`A=0`) | 242 | 33,326 |

Correct the main-text attribution of 242: immediate expiry accounts for the
additional 17 removed requests compared with bound rejection alone. The cap
loses 69,480 outside-window matches with no further reduction inside these
flagged windows. This is a trial-specific replay comparison, not a universal
ranking of controllers.

The injected-freeze attribution is exploratory. Its source is
`results/theory_v2_followup/x1_split.csv`, reproduced in the frozen r6 ledger.

| Quantity | Count or fraction |
|---|---:|
| Outside-rule cases | 116,901 |
| Cases with a request during the freeze | 114,250 |
| Newly accepted repeats only | 43,621 |
| Held readings only | 23,626 |
| Both mechanisms | 47,003 |
| Held reading involved | 70,629 |
| Held involvement / all outside-rule cases | 70,629 / 116,901 = 60.4178% |
| Held involvement / request-bearing cases | 70,629 / 114,250 = 61.8197% |
| No request during the freeze | 2,651 |

Do not say that all remaining outside-rule cases used newly accepted repeats:
2,651 had no request. The remaining **request-bearing** cases are the 43,621
new-repeat-only cases.

The loss-transfer prediction remains **67/84**, below the fixed 80% criterion
(at least 68/84). The EC identification primary criterion remains **0/8** and
NO-GO. One cell with any improvement over Hold is a different endpoint and does
not change the primary failure. These results must remain visible in a later
revision; the R7 demonstration does not rehabilitate the plant model.

## Editorial and figure-related corrections to record for later

| Review item | Required action or disposition |
|---|---|
| Abstract boundary | State `p,q,a` as integer tick counts. Keep conversion/rounding separate from exact tick conditions. |
| Figure 1 age span | An accepted reading at tick `k` is valid through `k+a`: `a+1` sampled ticks, not `a` samples. See the figure instruction file; do not redraw now. |
| Placement cost versus horizon | Replace monotonic-growth wording with an asymptotic trend plus bounded finite-horizon oscillations. The difference of two floor/remainder count formulas need not increase at every step. |
| 640-second threshold | Explain `(p+q)Delta=(2+38)*16=640 s`. The original physical timers sum to `32+600=632 s`; quantizing 600 seconds at 16 seconds gives 38 ticks or 608 seconds. |
| Real NFT context | Keep `p=2,q=38,a<=4` in the unrestricted region. The retrospective settings are not an installed finite-age gate. |
| Recorded timestamps | Label the new exercise as software clock sensitivity with declared sustained demand, evaluated only at observation events. It is not measured-demand replay or proof of jitter robustness. |
| General solver | Describe the independent Boolean encoding and equal terminal/lexicographic contracts. Scope timing comparisons to this encoding, workload and machine; a timeout is unresolved. |
| Reference [17] | Current local `.bib` and `.bbl` already give EuroGNC 2024. The [official proceedings](https://eurognc.ceas.org/archive/EuroGNC2024/html/CEAS-GNC-2024-013.html) confirm it. Check the reviewed PDF/Literati catalogue later; do not damage the correct local entry. |
| Reference [22] | Current local `.bib`/`.bbl` use correct LaTeX `\&`. No local HTML-entity correction is needed. Check any remote catalogue rendering later. |
| Competing interests, funding, CRediT, approvals | Remain blank at the author's explicit instruction. Never infer declarations. They remain submission prerequisites. |
| AI declaration | Separate reproducible research-method disclosure from manuscript-preparation disclosure. Name actual tools/versions and activities, and require truthful human review/approval wording. See `R7_LITERATURE_AND_CLAIMS.md`. |
| Scores and simulated reviewer votes | Retain as feedback provenance only. They are not actual editorial decisions or calibrated acceptance probabilities. |

The current manuscript still contains these pending changes. Completion of the
supporting research package must not be described as completion of the paper
revision or as ISA acceptance readiness.
