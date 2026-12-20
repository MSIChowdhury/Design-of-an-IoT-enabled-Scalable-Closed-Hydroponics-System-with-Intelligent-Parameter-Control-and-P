# ISA analytical manuscript: response to the full R2 referee review

Revision record prepared 2026-12-20 against
[FULL_ISA_REFEREE_REVIEW_R2.md](FULL_ISA_REFEREE_REVIEW_R2.md). The reviewed
article is `isa-request-frontier-r2`, manuscript commit `4dd68a9`.

**Status: revision completed and document package verified; author-review
draft, not submitted. Revision tag: `isa-request-windows-r3`.** This revision corrects the local
mathematical and reporting issues and develops a prescribed-window analytical
extension. It does not establish a deployment benefit or settle the journal's
originality and engineering-significance assessment.

## Revised contribution and its limits

[REQUEST_WINDOWS.md](REQUEST_WINDOWS.md) gives the complete derivation. Under
the stated regular clock, immediate expiry, empty initialization and sustained
demand assumptions, an increasing request schedule is realizable if and only
if its first request is at or after persistence maturity and every subsequent
gap belongs to

`Gamma = {q} union {max(q+1,p+2), max(q+1,p+2)+1, ...}`.

A backward reachable-set recursion gives exact feasibility for a prescribed
ordered list of finite allowed-time sets. A feasible assignment compiles into
explicit measurement-acceptance intervals and produces no extra requests.
Singleton windows recover exact times; restricting them to nominal reference
times recovers the earlier reference-subset characterization and its
finite-freeze service-capacity result. The earlier central proofs are retained
with narrower wording about count equality.

The window calculation serves all prescribed targets. It does not optimize
which targets to keep, jointly synthesize a rolling-budget-feasible schedule,
or emulate decisions of an online selector revealed only at request time.
The rolling exposure inequality is a separate exact check on a chosen
schedule. Failure of that witness check does not prove that every assignment
within the windows violates the budget.

For the NFT replay substitution, `p=2` and `q=38`. Since `q>=p+1`, all gaps at
least `q` are permitted: after initial persistence there is no added upstream
obstruction beyond ordinary cooldown separation. The chamber substitution
`p=2,q=1` instead excludes gaps of two and three ticks. The worked tolerance
example holds the horizon and first three request windows fixed; two ticks of
lateness for the last target repair its interface incompatibility. Neither
these windows nor their acceptable delay have been established as crop or
hardware requirements.

## Response to all twelve comments

| Comment | Revision and location by topic | Disposition |
|---|---|---|
| **R1.1 — Count equality versus schedule equivalence** | The abstract, exact-time capacity discussion and conclusion distinguish equality of maximum retained-request counts from equality of feasible schedule sets. The prescribed-schedule theorem still tests each target schedule. The review's equal-count counterexample motivates the window extension. | Local mathematical wording corrected; no capacity claim strengthened. |
| **R1.2 — Missing finite freeze duration** | Supplement, hold-time discussion: restore `min{D,c-1+floor(A/Delta)} < ceil(P/Delta)` under its stated new-demand, regular-clock, no-inhibitor assumptions, consistently with the exact-count section. | Corrected without replay. |
| **R1.3 — Excitation error-target domain** | Supplement, exploratory excitation proposition: require positive noise standard deviation, error targets strictly between zero and one, and their sum below one. The proof states power **at least** the requested level. | Corrected; existing 5% calculations are unchanged. |
| **R1.4 — Scope of constructive causality** | Main model and prescribed-window sections specify the request schedule or windows before execution. The gate can prepare persistence from this declared contract; the theorem does not reproduce an arbitrary downstream keep decision first disclosed at its request time. | Clarified. |
| **R2.1 — Identification threshold wording** | Main retrospective limitations and supplement report that zero of eight cells met the required 20% RMSE reduction versus Hold together with improvement over drift-only. One cell slightly improves over Hold. A dated clarification is appended to the historical identification-results note. | Corrected; the NO-GO decision and frozen results remain unchanged. |
| **R2.2 — E6 concatenation and inference** | Supplement methods, context-gate caption and results disclose concatenation of unflagged, in-range finite values without original timestamps; neighboring values may cross excluded observations and gaps. The conclusion is restricted to the tested window-range/change-count heuristics and declared comparison tolerance. Separate timestamp-aware profile calculations are distinguished. | Corrected; no general claim that chronological context is uninformative. |
| **R2.3 — No evaluated adaptive retuning controller** | Supplement rejected-hypothesis discussion describes agreement of adjacent-block fixed-cap profile predictions. It identifies the different temporal partitions behind 309/336 and 67/84. Updating profiles is a possible implication, not demonstrated adaptive-controller improvement. | Corrected; numbers unchanged. |
| **R2.4 — Prior outcome inspection** | Main retrospective-evidence provenance and supplement methods state that logs and earlier aggregate command counts, flag fractions, replay counts, benchmark coverages and identification outputs had been inspected. The specified calculations and criteria were frozen before their respective runs; they are not untouched prospective holdouts. | Disclosure corrected. |
| **R3.1 — Missing consequential exact-time requirement** | Main introduction, contract definition and discussion replace reliance on exact timing with prescribed allowed-time windows. They state that archives supply neither a mandatory exact-dose deadline nor an immutable acceptance-only intervention interface. The result is a conditional integration feasibility test. | **Partially addressed.** The analytical contract is broader; practical stakes remain unestablished. |
| **R3.2 — Consequence of the examples** | Main engineering implications distinguish the NFT regime with no added obstruction beyond cooldown from the chamber regime with forbidden intermediate gaps. A fixed-horizon example computes the minimum lateness needed for its particular prescribed windows. A failed test identifies a contract requiring changed windows, timers or intervention capabilities. | **Partially addressed.** This is a conditional design decision, not a validated deployment improvement or biological requirement. |
| **R3.3 — Earlier replay does not evaluate the new contract** | Main claim/evidence mapping and retrospective section keep the new proofs and hand derivations separate from frozen replays with hold age, irregular timestamps and tolerant matching. Neither the periodic gate nor the window-based construction is claimed implemented or empirically validated. | Evidence claim corrected and explicit; practical usefulness is not empirically established. |
| **R3.4 — Residual contribution and prior art** | Main related work and analytical sections identify the residual claim as the interface-induced gap relation, its constructive realization and specialized window-feasibility calculation. Temporal constraints, backward reachability, timed enforcement and combined activation/off-time restrictions are credited. | New analytical extension supplied; exhaustive priority and ISA-level significance remain uncertain. |

The identification clarification is in
[IDENTIFICATION_RESULTS.md](../multisite/IDENTIFICATION_RESULTS.md). Its
slight-improvement example is line 2, trial T4, primary 30-minute horizon:
RMSE 9.2495 versus 9.3105 for Hold, ratio 0.993448. These are existing stored
values, not a new analysis or a successful validation of the plant model.

## Engineering evidence checked

The recovered January controller acts on single readings without persistence
and uses an earlier 20-minute lockout. The authors confirm a 10-minute lockout
for experiment 2; the recovered version is not a verified experiment-2 build.
See the [firmware provenance](../../Code%20Files/Controller%20Firmware/README.md).
The positive persistence and nominal-clock substitutions belong to the
retrospective supervisory configuration in
[PROTOCOL_V2.md](PROTOCOL_V2.md) and the
[multi-site protocol](../multisite/PROTOCOL.md).

The repository's other 64-second command-lifetime, source-freshness, clock-bound
and dispatch-bound studies also state assumed research contracts, not measured
crop deadlines or guaranteed deployed timing bounds. See the
[timing-feasibility protocol](../timing_feasibility/PROTOCOL.md) and
[recovery-contract protocol](../recovery_contract/PROTOCOL.md). They therefore
do not close R3.1 by themselves.

## Literature comparison and access update

The Falcone et al. full-text access gap is closed for the present comparison:
the [accepted manuscript in HAL](https://hal.science/hal-01281727/document)
was retrieved and inspected. Section 5.2, Definition 7 describes a delayed
subsequence; Section 6.1 and Remark 4 specify the suppression strategy;
Proposition 2 and Remark 5 give earliest completion conditional on the retained
events and earlier output. The Section 7.2 discussion explicitly uses forward
or backward reachability, region/zone graphs and difference-bound matrices.
These are established general tools, not new contributions of this revision.
The inspected portions did not identify the present persistence/cooldown
measurement-gate mapping; this is not an exhaustive nonexistence claim.

Added the verified reference `dechter1991temporal`:
[Dechter, Meiri and Pearl, *Temporal constraint networks*, 1991](https://doi.org/10.1016/0004-3702(91)90006-6).
The [author PDF](https://ics.uci.edu/~dechter/publications/r10.pdf), pp.64–65,
defines unary windows and disjunctive constraints on differences between event
times. The new predecessor recursion is accordingly described as a specialized
temporal-constraint calculation derived from the interface semantics.

The earlier comparisons with timed shields, Smart I/O, bounded-memory
enforcement, and binary window/minimum-off constraints remain relevant. The
original Smart I/O article is still unavailable in full; its architectural
comparison is supported by the abstract and authors' associated toolchain.
No exhaustive priority claim or promise of journal acceptance is made.

## Preservation, package and outstanding checks

This revision adds mathematical derivations, hand-worked examples, corrected
reporting and supporting submission text. It does not add data collection,
simulation, replay, bootstrap, sweep, fitting, parameter tuning or controller
implementation. Existing numerical outputs and research protocols remain
unchanged. The separate audit manuscript is outside this revision.

The [cover-letter draft](../../Paper%20Files/cover_letter_theory.md) and
[highlights](../../Paper%20Files/highlights_theory.txt) now describe the window
extension and its limits. The cover letter remains unsent. Five highlights
were checked against the 85-character limit, excluding bullet markers.

The final article has nine sections: related work is Section 2, the controller
contract Section 3, arbitrary schedules and request windows Section 4, the
exact-time count result Section 5, analytical examples Section 6, existing
evidence Section 7, discussion Section 8 and conclusion Section 9. Propositions
1 and 2 give schedule and window feasibility; Proposition 3 gives the earlier
exact-time count bound.

## Verification completed

- Built the author and blinded manuscripts, supplement and existing title page
  using the pinned TeX Docker image. The article and blinded copy are 18 pages,
  the supplement is 30 pages and the unchanged title page is one page.
- The abstract has 120 whitespace-delimited words. The five highlights contain
  75, 58, 61, 62 and 69 characters, excluding bullet markers.
- Two separate AI-assisted mathematical checks reviewed the derivation note and
  its manuscript integration. They found no mathematical error under the stated
  assumptions. Their requested horizon-domain and integer-budget clarifications
  were incorporated. These checks are not external peer review or machine
  verification of proofs.
- Final LaTeX logs have no undefined references/citations, duplicate labels or
  overfull boxes. Extracted PDF text has no missing-reference markers. The
  blinded manuscript has no author names, affiliations, email or identifying
  repository URL from the author block.
- Inspected all revised PDF pages in contact sheets and enlarged the main
  prior-work table, new theorems, window/budget formulas and worked example,
  plus the corrected supplementary excitation, hold-time and inference text.
- Confirmed that no tracked raw data, numerical outputs, configurations,
  research scripts, implementation files or companion audit manuscript changed.
  Unchanged diagram PDFs regenerated by the build were restored. The user's
  untracked reference PDF and `data/Actual/` were not modified or staged.
- Updated the README, proof-note links, cover letter, highlights and project
  change log. Whitespace and artifact-ownership checks passed.

This verifies the revision package, not physical dosing benefit, empirical
performance of the constructions, exhaustive priority or ISA acceptance.

Author-confirmed CRediT roles, funding, acknowledgements, complete contact and
affiliation details, approval by all authors, and originality/exclusive-
submission declarations remain pending. These facts must not be inferred from
the archive or from this internal review. No external contact or submission
occurred.
