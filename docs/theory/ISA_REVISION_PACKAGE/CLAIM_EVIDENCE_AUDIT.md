# Claim–evidence audit for the next ISA revision

Prepared 2026-12-22 against repository `89433c9` (`isa-mycodo-software-study`).
The manuscript itself remains revision `isa-finite-age-r11`, titled *Which
Dosing Schedules Can a Measurement Gate Realize?* This is a documentation-only,
AI-assisted internal audit. It is not external ISA review, a fresh proof
certification, a literature-priority claim or human sign-off. No experiment,
build, manuscript edit or figure change was performed for this package.

Location shorthand: **M** = `Paper Files/main_theory.tex`; **S** =
`Paper Files/supplement_theory.tex`. Line numbers refer to these unchanged files;
the accompanying TeX labels or quoted phrases should be used if lines move.
The reviewed source includes the main statements/proofs, S9–S11 and the relevant
historical replay passages. Earlier R10 documents saying “paper deferred” are
historical run records: many of their corrections were integrated into R11.
Do not overwrite that history or present those completed edits as still pending.

Status vocabulary:

- **Integrated:** present in the current R11 source; bounded saved evidence
  supports the stated model, subject to human review.
- **Evidence complete / insertion pending:** completed outputs exist but are
  absent from the current manuscript; the text in this package is a proposal.
- **Human review pending:** only an author can supply the missing review or
  declaration; automated checks do not close it.
- **Open:** the evidence does not establish the proposed claim.

## Core analytical claims and assumptions

| Claim and current location | Evidence and scope | Status / action |
|---|---|---|
| Exact block characterization, M `prop:held`, lines 182–205 | The source includes startup/cooldown, internal-block inequalities and separate terminal tests. `src/aasvr/finite_age_windows.py`, `tests/test_finite_age_windows.py`, `docs/theory/HELD_SOURCE_CANDIDATE.md`, `results/isa_panel_r6/verification/` and R7 age checks support bounded cases. | **Integrated; human review pending.** Preserve the exact update order, not merely the names of the timers. |
| Model: regular ticks, one sustained executable demand, empty initialization, no other inhibitor, M `sec:problem` / `def:supervisor`, lines 111–150 | Source age is inclusive; acceptance precedes validity testing; persistence accumulates during cooldown; requests reset cooldown only. Demand histories may change value but not executable direction. M 134 explicitly handles `p=0`. | **Integrated.** Does not cover arbitrary changing demands, installed NFT firmware or Mycodo by parameter substitution. |
| Finite horizon versus permanent quiescence, M 137 and `eq:heldterminal`, lines 184–196 | Finite horizon leaves later requests unspecified; permanent quiescence refuses all future readings and excludes later requests. M 212 illustrates a forced tail. | **Integrated.** A short successful trace does not establish quiescence. |
| Universal boundary `q >= max(p,a)+1`, M `cor:timerboundary`, lines 227–239 | Explicitly “under either terminal contract” and “at every horizon.” Seconds condition in M 239 is sufficient, not equivalent. NFT replay `p=2,q=38,a<=4` is explicitly unrestricted. | **Integrated.** Do not claim the NFT parameters demonstrate a binding restriction. |
| Maximum admissible age, M `cor:repair`, lines 243–258 | `v_j>H_j` means infeasible at every age; otherwise the bound applies to that fixed timer-compatible schedule. Infinite maximum means every finite age, not an immortal source. R7 endpoint results and R8 precision checks support the distinction. | **Integrated.** For an infeasible family of windows, changing the age of one selected schedule does not automatically solve all windows. |
| Small-age adjacent-gap rule, M `prop:schedule`, lines 260–277 | Valid throughout `0<=a<=p`, under either terminal contract. The construction is one witness, not a unique necessary interval. S `sec:r8extra`, line 677 gives alternative valid intervals. | **Integrated.** Earlier positive-age overgeneralization and unique-endpoint wording are absent. |
| WindowGate exactness/lexicographic minimum and complexity, M `alg:windowgate`, lines 285–313; `prop:windows`, 339–343 | Contract is an input; output is compact inclusive intervals. Expected `O(N+K^2)` time/space assumes unit-cost tick arithmetic and expected constant-time hashing. S 673–675 proves state sufficiency, lexicographic selection and transition count. `finite_age_windows.py` and its tests implement the model. | **Integrated; human review pending.** This is not a bit-complexity or hard real-time execution guarantee. |
| Guaranteed count is maximin, M `def:retention`, lines 361–374 | `p>=1`, finite horizon, only exact reference ticks, universal freeze budget; `S(g)=min_y |U_g(y)|`, then maximize over gates. S 557 gives a gate that exceeds the guarantee on changing values. | **Integrated.** The count is not a pointwise upper bound on every history and not a general late-window optimizer. |
| Finite-age retention branches, M `prop:service`, lines 394–423 | `0<B<d` for the principal branches and simplified small-age formula; separate `B=0` and `B>=d` cases. Final short run must end at the last reference tick; trailing zeros need a sufficiently long final run. `finite_age_retention.py`, its tests and `results/isa_review_r7/retention/summary.json` report 682,500 checked cells. | **Integrated; human review pending.** The `B<r_min`, `n>0` branch can leave requests pending and is neither recurring service nor permanent quiescence. |
| Zero placement cost, M `eq:placement`, lines 430–437 | For `0<B<d`, needs all three conditions: `B>=r_min`, `rho<=d-B`, `h<=d`. Equal maximum counts do not imply equal feasible-schedule sets; both noncontainment examples are retained. | **Integrated.** Do not rank one interface as universally more capable. |
| Jitter equivalence, M 441; S `sec:r8extra`, lines 592–607 | S states sufficient inequalities, matched acceptance sequences, sample-evaluated timers and tail coverage for quiescence. Positive timer multiples have zero positive uniform margin; zero timers are handled separately. `R8_JITTER_PROOF.md` and saved `results/isa_review_r8/jitter/` contain checks. | **Integrated; human review pending.** Failure of this sufficient certificate is not proof that every compiled gate fails. |
| Assigned-request elapsed theorem, M `prop:elapsed`, lines 443–464 | One-to-one episode ownership, `A<L`, sustained demand, empty state; uniqueness is assigned uniqueness, not membership in overlapping windows. Part 2 additionally needs prior service, strict separation and samples bracketing the deadline with gaps at most gamma. `R10_ELAPSED_THEORY.md`, script 100 and `tests/test_isa_r10_elapsed_checks.py` document the repair. | **Integrated; human review pending.** The 62,344 saved checks are bounded support, not a replacement for proof. |

The R7 review's terminal-count clarification remains available in
`results/isa_review_r8/precision/summary.json`: 30,510 raw terminal-branch cells,
4,904 empty (`T<p`) and 25,606 nonempty, all with pending requests. The current
M/S source does not state the old unqualified 25,606 count; there is no need to
reinsert it merely to answer a superseded wording objection.

## Numerical interpretation and actual current wording

| Issue / anchor | What the saved evidence establishes | Current state and next action |
|---|---|---|
| Equal-lateness comparator, M `sec:experiments`, 494–496; S `tab:wall`, 773–807 | `results/isa_review_r10/comparison/arm_summary.csv` and `feedback_fixed_pairs.csv`: at 64 s both policies serve the same 2,136 targets and have 13 extras. All 48 old rows reproduce. Fixed policy is slightly better at the other tested allowances. Script 101 and `tests/test_isa_r10_comparator.py` preserve paired inputs. | **Integrated**, but M 496 still says the improvement “therefore comes from the longer acceptance and not from tracking.” Narrow this to “the matched comparison does not establish an empirical benefit from state tracking”; a causal decomposition is stronger than the comparison establishes. |
| Denominators, M abstract 56 and results 492–496 | 2,136/2,790 = 76.56% overall; 2,136/2,155 = 99.12% conditional on an observed sample in time; 635 uncovered, 19 covered misses. Coverage is an individual upper bound, not joint feasibility. | **Integrated.** Abstract now reports 77% of targets, not an unqualified 99%. S `tab:wall` explicitly distinguishes coverage from feasibility. Retain both denominators if exact values are added elsewhere. |
| Local theorem coverage, M 496; S `tab:coverage`, 812–828 | `elapsed/recorded_coverage_categories.csv`: 1,918/2,789 transitions certified and served; 871 uncertified, 217 served anyway; first target served separately. All counts reconcile to 2,136. | **Integrated.** Correct S 812's “no single gamma covers the whole log”: gamma=32,295 s bounds observed gaps, but its `2gamma` term is 64,590 s and cannot certify the tested lateness values. No future-gap guarantee follows from this retrospective maximum. |
| Unfavorable short allowance, M 498; S `tab:wall` | At 16 s: elapsed 939 served/1,201 extras; fixed 940/1,201. At 32 s: 2,066/79 and 2,067/78. | **Integrated.** Retain the unfavorable regime. M 498 and design step 6 at M 511 overgeneralize “two sampling intervals”; replace with conditional gamma/separation/cooldown/coverage wording. Two nominal 16 s intervals do not give a whole-log certificate. |
| Exact synthetic probability, M 472, 478–482; S `tab:exact`, 726–743 | `exact_share/exact_probabilities.csv`: denominator `9^11=31,381,059,609` gap sequences per cell. `(w,a)=(4,5)` is 100%; `(4,6)` is 1.4527065%; `(8,6)` is 62.3613812%; `(1,6)` is positive at 0.0003632541%. Script 102 and `tests/test_isa_r10_exact_share.py` check the exact reduction. | **Integrated.** These are generator-specific probabilities, not population estimates for actual dosing plans. The separate saved rounding proof is available in `R10_EXACT_FEASIBILITY.md`; no need to imply it was already inserted verbatim into S. |
| Algorithm comparisons, M 470, 476, 486–488; S 746–768 | DFS stores no states; it is faster on easy plans and hits 30 s on six designed obstructions. The comparison changes storage/merging and traversal together. `solver_count_reconciliation.csv` gives 312+192+81=585 case instances and 969 calls including repetitions. | **Integrated, with wording refinement pending.** M 488 should tie the bounded running time to the proved expected complexity and its assumptions, not imply a universal measured-time bound. Do not call this isolation of the backward pass or 969 distinct inputs. Sparse high-N feasible coverage remains disclosed in S. |
| Output selection, M 482, 509; S 683 and `tab:design` | Distinct increasing reference ticks are required. Equal width-q windows can share their only reference tick and fail. Selection only suppresses existing reference requests. | **Integrated, with wording refinement pending.** M 482's “selector then fails” is too broad if it means any shared reference tick: overlap alone neither guarantees nor prevents distinct assignments. Preserve the separated-start assumption behind the synthetic width result. |
| Retention recommendation, M 510, “read the guaranteed count” | Proposition 4 is scoped correctly in M 361–374, but the checklist omits those constraints. | **Future wording refinement:** explicitly finite-horizon, exact-reference-time retention with `p>=1`; window-budget testing is a separate check, not automatic constrained optimization. |
| Historical failures, M 518; S 547 | Loss prediction succeeds in 67/84, below 68 required; none of eight EC units meets the predefined combined improvement criterion. One slight hold-baseline improvement is not a success. | **Integrated and still negative.** Preserve them. New theory/Mycodo checks do not validate dose response, causal yield benefits or adaptive retuning. |
| Exploratory attribution, S 502, 513–515 | T3: bound rejection 259, immediate-expiry bound rejection 242; restrictive cap 242 but only 33,326 outside matches versus 102,806. Held-source cases: 70,629/116,901=60.4%, or 61.8% of 114,250 request-positive cases. | **Integrated.** S rounds the first percentage to 60% and calls attribution exploratory. Do not mix denominators or imply flagged windows are ground-truth harmful doses. |

## Mycodo: completed new evidence, separate model, insertion pending

Mycodo is absent from M/S. The pinned release study is therefore **evidence
complete / manuscript insertion pending**, not an already completed revision.
The source-backed motivation can be strengthened without deleting M 73/514's
qualification that a mandatory acceptance-only deployment was not established.

| Defensible claim | Evidence | Boundary that must accompany it |
|---|---|---|
| Existing dosing software can reuse a stored acquisition; Verification can renew row time without renewing acquisition time. | `MYCODO_RESULTS.md`, `MYCODO_CONTROLLER_RESULTS.md`; script 104; `mycodo_harness.py`; `tests/test_mycodo_harness.py`; `results/mycodo_study/controller/cases.csv`, requests/publications traces. Stopped primary case: direct 2 requests, Verification 3, last original age 610.001 s. | Unchanged pinned pH/Verification functions execute through adapters. No pump, full daemon, measured pH trajectory or installed controller trial. Function requests are not delivered doses. |
| A shorter row age can remove row reuse while retaining raw-acquisition reuse. | `controller/recorded_clock.csv`: Verification age299 has 0 row repeats but 119 raw repeats and 99 requests at original age>360 s. Default Verification has 141/22 repeats and 121 such old-source requests. | Uses 121,244 measured arrival timestamps with imposed same-direction pH demand, not measured Mycodo actions or a target-service experiment. |
| Origin preservation repairs the tested source-age problem. | Origin age360: 0 requests above360 s, 20 raw repeats; origin age299: 0 above360 s and 0 raw repeats in primary recorded trace. Healthy primary controls retain six in-horizon requests. | Origin storage is an adaptation, not unchanged acceptance-only logic. Age299 is not a universal single-use rule: delayed actual decisions repeat sources. Healthy/sparse/tail trade-offs must stay visible. |
| Identity and freshness are distinct contracts. | Phase-grid results: once-per-raw has no repeats but 12 admitted requests older than360 s; origin age299 has 18 repeated requests across the matrix under delayed invocation. | The identity comparator has additional output authority. Neither clean primary result implies a universal guarantee outside its model. |
| Query semantics are independently exercised against a real database. | Script 106, `tests/test_mycodo_influx_check.py`, `database/boundary_checks.csv`: 20/20 fixtures, real isolated InfluxDB 2.7.12, actual pinned helper. | Not full-stack concurrency. Missing result is `[None,None]`; source dosing can raise TypeError, logged/caught by wrapper semantics. Do not describe expiry as zero-error graceful shutdown. |
| Support-aware predetermined acceptance realizes feasible schedules. | `fixed_opportunity.py`, its tests and script105; `MYCODO_FIXED_OPPORTUNITY.md`; `support/summary.json`. Script104 `schedule_cases.csv`: 48/72 compiler-feasible, all 48 exact versus 36 exact for latest-source policy. | Elementary fixed-opportunity union criterion, not WindowGate transferred unchanged or a new general synthesis theory. Both policies know the full plan. Infeasible rows are not achieved empty schedules. |

The ideal support model uses actual known queries, common finite age,
source-preserving timestamps, empty initialization, available sources and
sustained executable demand. Quiescence requires query coverage through last
expiry and no future acceptance. Its abstract age zero differs from the actual
API's zero/None long-range fallback. Under periodic queries, isolated service
needs `0<delta<=H`, `delta<=A` and `delta+H>A`; actual source phase and freshness
must also permit such an acquisition. This is a useful composition/contract
lesson, not evidence of unquestionable novelty.

## What remains genuinely open

1. **Human verification and responsibility.** `R10_AUTHOR_REVIEW.md` and the
   Mycodo internal audit explicitly lack author proof/code sign-off. The
   manuscript's AI statement at M 536–538 remains generic. Save factual tool,
   task and verification records; never claim human review happened because
   agents checked code or a test suite passed.
2. **Author-only declarations.** Competing interests at M 533–534 is
   intentionally blank. Funding, CRediT and other author facts stay blank at
   the user's instruction; this package cannot truthfully fill them.
3. **Engineering reach.** A documented restrictive installed architecture,
   physical actuator volumes, chemical safety, agronomic benefit and
   a validated EC dosing simulator remain unestablished. Mycodo strengthens
   software relevance while not closing these distinct gaps.
4. **Novelty and acceptance.** The exact model-specific characterization,
   constructive search and finite-age retention remain the defensible
   contribution. No exhaustive new literature review was performed here;
   “first,” “cannot be questioned,” acceptance probabilities and simulated
   reviewer scores are not evidence.
5. **Final submission rendering.** The local bibliography already has EuroGNC
   2024 (`audit_references.bib`, 487–495) and LaTeX `\&` in Kondaveeti
   (278–285). Recheck the eventual authorized build and submission mirror,
   rather than blindly repeating stale page-number corrections. No build or
   external submission was performed in this package.

The concrete next revision blockers are therefore the remaining overstrong
interpretations/recommendations at M 482/488/496/498/510/511 and S 812, integration of
the separately completed Mycodo evidence if chosen, and author verification/
declarations. This audit identifies no newly demonstrated counterexample to
the core block or finite-age retention results; it also does not certify their
proofs on behalf of the authors.
