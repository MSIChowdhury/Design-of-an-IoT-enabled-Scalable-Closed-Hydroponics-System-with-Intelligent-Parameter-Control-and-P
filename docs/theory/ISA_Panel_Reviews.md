# ISA Transactions panel reviews — findings, actions and tracker

**Round 1: revision r5, reviewed 2026-12-20.**

**Living document.** Any agent or author working on the theory manuscript reads this file first, works from the tracker in Section 4, and records what it did in Section 9.

| Field | Value |
|---|---|
| Manuscript | *Request-Schedule Realizability under Measurement Gating, Source Expiry and Dosing Timers* |
| Files reviewed | `Paper Files/main_theory.tex` / `.pdf` (25 pages), `Paper Files/supplement_theory.tex` / `.pdf` (30 pages), highlights, cover letter, bibliography |
| Revision reviewed | `isa-source-expiry-r5` (commit `c7299e0`) |
| Target | ISA Transactions (Elsevier, Q1); 30-page limit, 125-word abstract |
| Review date | 2026-12-20 |
| Kind of review | AI-simulated five-seat panel. **Not external peer review.** See Section 10 for its limits. |
| Decision | **Major revision. In its present form a desk rejection is likely.** |
| Mathematics | No error found by any seat; two separate exhaustive checks agree with the theorem (Section 3). |

---

## 1. How to use this file

1. **Read Sections 2–7 before editing the manuscript.** Sections 11–15 hold the five reviews in full; open them when a tracker row needs detail.
2. **Work from the tracker (Section 4) and the figure plan (Section 5).** Each row has a stable ID (`T01`, `F-A`, …). Refer to these IDs in commit messages and in the work log.
3. **Update the row when you act.** Change `Status`, and fill `Done in` with the commit hash or tag and a few words. Allowed statuses:
   - `open` — not started
   - `in progress` — say who and since when in `Done in`
   - `done` — changed in the manuscript and checked in a built PDF
   - `partly done` — say what remains
   - `declined` — the authors decided not to do it; give the reason
   - `needs author decision` — blocked on a choice only the authors can make (Section 7)
4. **Never delete a row or a review.** If a finding turns out to be wrong, set `declined` and say why. The appendices are a record and stay verbatim.
5. **Append to the work log (Section 9)** after every change set: date, who, row IDs, what changed, what was checked, commit.
6. **Do not mark `done` on the strength of an edit alone.** Build the PDF, check the page count and the abstract length, and say so in the log.
7. **Later review rounds go in this same file.** Add a new dated round (decision, new tracker rows with fresh IDs, and the reports in a new appendix) below the existing material. Keep earlier rounds and their rows; do not overwrite them.

### Standing constraints that every change must respect

**R6 authorization update, 2026-12-20:** the author subsequently instructed us to run all needed computational experiments and save results/values/instructions, while prohibiting paper edits and plots/diagrams. For the isolated r6 package this supersedes the earlier no-new-computation bullet below. Existing data only; no new physical collection, frozen-result changes or submission. See `R6_RUN_PROTOCOL.md`. The original review and its former constraints remain below as history.

- **No new experiments, data, replays, simulations, fits or benchmarks.** Proofs, hand-worked examples, figures drawn from closed-form results, and deterministic software checks of the mathematics are the only permitted new material. Rows that sit on this line are marked `needs author decision`.
- **Frozen results stay frozen.** Do not change stored numerical outputs, protocols or raw data. Failed predictions stay reported as failed.
- **No "first" or priority claim.** State the result and its closest antecedents.
- **Never write a bibliography entry from memory.** Fetch each reference from its DOI or publisher page and check it before adding it. Section 6 lists what was and was not verified.
- **ISA limits:** main text at most 30 pages including figures and tables; abstract at most 125 words.
- **Builds run in Docker** (`make paper-theory`); keep `Paper Files/` owned by the workspace user with group-writable files.
- **Every completed change set is committed, pushed, and recorded in the `AGENTS.md` change log.**
- **Two copies of the manuscript exist.** The repository copy (`Paper Files/main_theory.tex`) is the source of truth. The authors' Literati project mirrors it with different citation keys and floats in separate files; it must be re-synced after the repository changes (row `T22`).

---

## 2. Decision and reviewer recommendations

| Seat | Role | Recommendation | Confidence |
|---|---|---|---|
| EIC | Journal fit (ISA associate-editor view) | Major revision; "would probably be returned without review" as submitted | 4/5 |
| R1 | Methodology and proofs | Major revision (lower edge); no mathematical error | 4/5 |
| R2 | Domain and prior work | Major revision; Reject if positioning is not fixed | 4/5 positioning, 3/5 novelty |
| R3 | Practitioner perspective | Major revision | 4/5 usability, 2/5 mathematics |
| DA | Devil's advocate | Reject as a regular article; Major revision only with a real binding case or as a short note | 4/5 mathematics, 3/5 novelty |

**What the panel agrees on**

1. **The mathematics is sound** (all five).
2. **The main text needs figures** (all five). The paper is about timing, yet every example is a list of tick numbers in prose. Pages 7–11 and 13–16 have no float. There is room: 25 of 30 pages are used.
3. **No real design is shown where the result binds** (EIC, R2, R3, DA). The authors' NFT system (`p=2, q=38, a≤4`) is far inside the unrestricted region, and the text itself says this is "not … a reason to install a gate".
4. **Section 8 is mostly earlier replay results that the paper says do not test its claims** (EIC, R1, R3, DA).
5. **There is no design procedure or recommendation, and the rule is stated only in ticks** (EIC, R3).

**Where the panel disagrees**

| Point | Positions | Resolution |
|---|---|---|
| Reject or revise | DA: figures and rewriting cannot cure the significance problem. Others: repositioning may be enough. | Major revision, with row `T01` deciding the outcome. |
| Promote `trace_t3` to the main text | EIC, R1, R3 yes as motivation; DA yes only if explicitly labelled motivation; R2 no, "uninformative as drawn". | Author decision (Section 7). |
| Promote `freeze_tradeoff` | R2 yes, labelled exploratory; EIC only if space remains; R1 and DA no (different endpoint). | Author decision. Default: leave in the supplement. |
| Keep the system photograph (Fig. 2) in the main text | R3 and EIC: drop it, it is duplicated in supplement S6; R1: the timing chart could replace it; R2 and DA silent. | Author decision. |

**Devil's advocate critical issue C1 — adjudication: validated.** Three other seats raised the same point independently. One supporting claim (DA M3) was checked against the repository and holds (Section 3, fact V3). A validated critical issue blocks acceptance until it is addressed or the framing changes.

---

## 3. Verified facts and checks already done

Do not repeat these checks unless the manuscript's model changes. Do rely on them when editing.

| ID | Fact | How it was established |
|---|---|---|
| V1 | Proposition 1 (finite-age realizability) agrees with brute force on 1,310,400 schedule instances (`p≤4, q≤5, a≤7, T≤11`), zero mismatches. The repository's `realize_requests` matched on all of them. | Methodology seat: its own enumeration of every acceptance word against a simulator written from the paper's prose. |
| V2 | A second, separately written enumeration agrees: 734,720 schedules (`p≤4, q≤5, a≤6, T∈{6,9,11}`), zero mismatches; every returned witness reproduced exactly the requested schedule; Corollary 1 matched at `T=11`; 3,000 random `WindowGate` cases matched exhaustive search. | Coordinating session, before the panel ran. |
| V3 | The chamber's "documented four-interval age" (`a=4`) is a hold-age value from the authors' own frozen replay grid, not a setting of the chamber's controller. | `docs/theory/PROTOCOL_V2.md` line 50: hold age `A` in {0, 1, 2, 4} steps. |
| V4 | The chamber's `q=1` comes from the `max{1, ·}` in the definition of `q`; its replay uses no cooldown. | Manuscript Sec. 8 ("Its replay uses P=20 s and no cooldown") and the definition in Sec. 4. |
| V5 | Corollary 1 was checked on 160 `(p,q,a)` triples; Proposition 2 on 163,560 instances; Proposition 3 on 20,000 random window problems; Proposition 4 and the output-selection comparator on 7,488 cases. All agree. | Methodology seat. |
| V6 | The criterion of Proposition 1 also held at `p=0` on 327,600 instances. The proof was **not** checked at `p=0`. | Methodology seat (row `T16`). |
| V7 | Every worked example in the main text was recomputed by hand and is correct (block example; both window examples; Table 3; the Sec. 7.2 count example; NFT and chamber substitutions; `r_min`; the resumption bound). | Methodology seat; Corollary 1 and the Sec. 8 examples also by R2 and DA; three examples by R3. |
| V8 | The sufficient condition in seconds, `L ≥ max(P, A) + Δ`, implies Eq. (7) under a regular clock. | R3, by hand. Not yet in the manuscript (row `T06`). |
| V9 | The 45 software tests pass. 22 are input validation, 12 assert infeasibility with no independent oracle, 11 check witnesses (2 of them empty), and all use `p=2`. The "only if" direction is not tested independently. | Tests run by the coordinating session; composition counted by the methodology seat. |
| V10 | The seven references suggested by R2 exist in a bibliographic index (Section 6). That shows existence only. | Skill's suggested-reference script. |
| V11 | ISA's own category page says "Analysis" papers need practice relevance, explicit recommendations and credible examples, and that research articles are "normally illustrated with simulations". | EIC seat, read on 2026-12-20. Figure content of recent ISA Transactions articles could **not** be verified from full texts. |

The two enumeration scripts were written in a temporary directory and are not in the repository. Row `T18` covers adding such a test properly.

---

## 4. Action tracker

Severity is the highest any seat gave. "Source" lists the seat and its issue ID in the appendices (EIC = Section 11, R1 = 12, R2 = 13, R3 = 14, DA = 15).

### 4.1 Significance and framing

| ID | Severity | Action | Source | Status | Done in |
|---|---|---|---|---|---|
| T01 | **Critical** | **Show or honestly frame a case where the result changes a design.** Options, not exclusive: (a) lead Sec. 8 with the forced-burst case (`p=2, q=1, a=4`, three forced requests) and demote the NFT calculation to a remark; (b) give a regime table in physical units of where the rule can fail (slow sampling, long hold-last-value timeout, short-lockout gas pulsing); (c) reposition Corollary 1 as a reassurance result: "with these timers, gating costs no scheduling freedom"; (d) cite, with a checked source, a commercial or published dosing controller whose hold time is at least its lockout; (e) change format or venue (row `T23`). | DA C1, M4; EIC W1; R3 W2; R2 W4 | partly done | main_theory.tex r6 (`isa-finite-age-r6`): Secs. 1, 8 and 9 state that no deployed binding case was found and lead with the forced-burst and source-age examples; a binding deployment and the significance remain open |
| T02 | Major | **Correct the provenance of the binding example.** Say that `a=4` is the authors' replay setting and that `q=1` arises because the chamber has no cooldown (facts V3, V4). Replace "documented hydroponic timer settings" in the abstract. State that the NFT persistence was never installed and that the analysed timer semantics are those of the replay supervisor, not of a controller that ran. | DA M3, M6 | done | main_theory.tex r6 (`isa-finite-age-r6`): setup paragraph of Sec. 8, Fig. 5 caption and Sec. 9 say the replay persistence and source age were the authors' choices and that q=1 arises because the chamber has no cooldown |
| T10 | Major | **Say what the closed form buys.** Add a paragraph to Sec. 2: a parameter boundary valid for all horizons, an explicit minimum burst length, and a linear-time check with no timed automaton to build. If the block example can be encoded by hand in the framework of the cited enforcement papers, state the size of that encoding; if not, say it was not attempted. Delete the last sentence of Sec. 9 ("Their priority and practical significance remain subject to comparison and review…"), which disqualifies the paper in its own words. | EIC W6; R2 W4; DA M2 | done | main_theory.tex r6 (`isa-finite-age-r6`): Sec. 2 (elimination into block inequalities and a boundary) and the paragraph after Proposition 1 (linear scan, no plant model); no speed claim against a general tool |
| T11 | Major | **Close the gap between the motivation and the problem solved.** The introduction motivates gating unreliable readings; Definition 2 requires the same requests on every history, so every constructed gate is a precomputed tick set that ignores the readings. State this in the abstract and Sec. 1. Say that demand changes are assumed away (class 𝓗). Prove, or state as open, which bounds survive on arbitrary histories (R2 names Eq. 10). | DA M1; R2 W3 | done | main_theory.tex r6 (`isa-finite-age-r6`): Sec. 9 states the gates are feasibility witnesses and not fault detectors, and gives the changing-demand counterexample |
| T19 | Minor | **Frame the model generally.** In Sec. 1 present it as a threshold dosing loop with persistence, lockout and hold-last-value, with the two sites as parameter sources. Reconsider "hydroponics" in the title and keywords. | EIC W8 | partly done | Title, keywords and the hydroponic opening are unchanged; needs an author decision |
| T23 | — | **Format and venue.** DA: a short note fits the size of the result. The earlier internal reviews (`docs/theory/ISA_PUBLICATION_REVIEW.md`, `FULL_ISA_REFEREE_REVIEW_R2.md`) reached a similar view. | DA; EIC | needs author decision | |

### 4.2 Model, proofs and scope

| ID | Severity | Action | Source | Status | Done in |
|---|---|---|---|---|---|
| T05 | Major | **Define the supervisor formally in Sec. 4.** A three-line recursion (demand `d_k`, run start `s_k`, next-allowed tick `c_k`, request `r_k`) or a small timed automaton, cited in each proof. Include the rule that persistence accumulates during cooldown (today only in a code docstring) and the default terminal convention. | R1 W1 | done | main_theory.tex r6 (`isa-finite-age-r6`): Definition 2 (five ordered update steps) and the terminal contracts in Sec. 4.1 |
| T13 | Major | **`WindowGate` covers zero source age only.** Either (a) extend the backward recursion to `a>0` with state (target, tick, first tick of the current block) — R1 notes Eqs. (3), (5), (6) are local to a block and its successor, so a polynomial dynamic programme exists; or (b) retitle Sec. 6 as an immediate-expiry special case and take `WindowGate` out of the abstract's main sentence. Also: choose the earliest admissible tick in the forward pass (`u_{i+1} := min{t ∈ R_{i+1} : t = u_i+q or t ≥ u_i+g⋆}`) with a one-line lemma that the result is the lexicographically earliest feasible schedule, add the trivial transparency statement, and state the algorithm's cost in `N` and window sizes. Any change to the algorithm must be mirrored in `src/aasvr/window_gate.py` and its tests. | R1 W2; R2 W7; DA m7 | done | main_theory.tex r6 (`isa-finite-age-r6`): Algorithm 1 and Proposition 3 now cover any finite source age, p>=0 and both terminal contracts |
| T14 | Minor | **Define "service" as a worst case.** In Sec. 4.3 define service as the minimum over 𝓗 of retained reference requests and state Proposition 4 as "the largest guaranteed service". Note that the bound is driven by the constant history, where healthy and frozen readings are identical. | R1 W5; DA m1, m2 | partly done | The proof of Proposition 4 says 'guaranteed service'; Definition 5 was not restated as a minimum over the history class |
| T15 | Minor | **Name the semantic choices and map them to practice.** After Corollary 1, name the variant in which a request resets persistence and say the condition is not claimed for it (or derive it). Add an assumption-to-practice table: empty state at tick 0 against restart mid-demand; lockout counted from the request against from the end of a pulse; one demand direction against two-sided pH dosing; no other inhibitor against level, flow, overfeed and daily-limit inhibits. Add a retrofit paragraph in Sec. 3: a closed vendor doser where only the probe signal can be intercepted; `a=0` is substituting a fault level at once, `a>0` is hold-last-value with a timeout, `a` infinite is hold without timeout. Note that "sustained demand" is the open-loop regime. | R1 W6; R3 W5, W7; DA m3 | partly done | main_theory.tex r6 (`isa-finite-age-r6`): Sec. 9 names the excluded variants (request resets persistence, cooldown from delivery, several directions); no assumption-to-practice table |
| T16 | Minor | **Consider stating Propositions 1–2 and Corollary 1 for `p ≥ 0`**, keeping `p ≥ 1` for Sec. 7. The installed controller had `p=0`. Fact V6 supports the statement numerically; the proof must be checked at `p=0` (`s_j = b_j`) before claiming it. | R1 W7 | done | main_theory.tex r6 (`isa-finite-age-r6`): Propositions 1-3 and Corollaries 1-2 for p>=0; Sec. 7 keeps a=0 and p>=1 |
| T17 | Minor | **Close the small proof gaps.** (i) State that a deterministic causal gate on a constant history reduces to a fixed acceptance word. (ii) The proof of Corollary 1 should mention the terminal condition (it follows from `E_M ≤ v_M+q−1`). (iii) Eq. (5) is stated for non-final blocks only; under permanent quiescence it also binds the final block. (iv) Realizability is horizon-dependent (for `p=2, q=1, a=4` the schedule ⟨2⟩ is realizable at `T=2` and not at `T=3`); say so next to Definition 2. See Section 12, W8, for the full list. | R1 W8 | done | main_theory.tex r6 (`isa-finite-age-r6`): fixed-acceptance-sequence remark after Definition 3; terminal case in the proof of Corollary 1 |
| T18 | Major | **Strengthen the software evidence.** Add an exhaustive small-parameter test (every acceptance word against the existing `authorize` / `hold_estimate` routines, both directions) so the text can say "exhaustively for p ≤ 4, q ≤ 5, a ≤ 7, T ≤ 11". State the test counts by category in Sec. 8. R1 and EIC regard this as a deterministic software check, not an experiment; it is nonetheless a new computation. | R1 W3; EIC W3; DA M5 | done | main_theory.tex r6 (`isa-finite-age-r6`): Table 3 and the verification paragraph of Sec. 8 |

### 4.3 Usability for the ISA readership

| ID | Severity | Action | Source | Status | Done in |
|---|---|---|---|---|---|
| T06 | Major | **Add a half-page design procedure** at the end of Sec. 5.2, analytical only: (1) convert `P, L, A, Δ` to `p, q, a`; (2) test Eq. (7); (3) if it fails, read the forced burst `r_min` from Eq. (5) and the earliest resumption from Eq. (6), in seconds; (4) for a stuck-probe duration `D` and tolerated dose count `B`, read the retained fraction from Proposition 4; (5) choose among shortening `A`, lengthening `L`, or moving the intervention to the output. State the sufficient form in seconds, `L ≥ max(P, A) + Δ` (fact V8), and add a remark on what sampling jitter does to the margin, or say that no margin is derived. Include one worked case in seconds. | EIC W5; R3 W1, W4 | done | main_theory.tex r6 (`isa-finite-age-r6`): five-step procedure in Sec. 9, with Corollary 2 for the source-age repair |
| T07 | Minor | **State the safety reading.** In Sec. 5.2 and the Conclusions: meeting Eq. (7) does not limit dosing on a stuck reading; an independent output-side limit (overfeed timer or dose totaliser) is still required; the gate is not a safety function. Give the forced burst as dose count times dose volume, as a formula. Present Eq. (5) as a caution about hold-last-value. | R3 W6 | partly done | main_theory.tex r6 (`isa-finite-age-r6`): 'authority over the schedule and not the physical safety of a dose' after Corollary 1; an explicit sentence requiring an independent output-side limit was not added |
| T08 | Major | **Map the vocabulary.** A short table in Sec. 3: this paper's term / alarm-management term / PLC function-block term, with symbol, meaning and unit (on-delay timer for `P`, pulse or lockout timer for `L`, signal-quality watchdog for `A`; the mechanism is the cascade off-delay hold → on-delay debounce → lockout). Restate Corollary 1 as "lockout must exceed both the on-delay and the hold time". | R2 W1; R3 W8 | partly done | main_theory.tex r6 (`isa-finite-age-r6`): Sec. 2 identifies persistence with the alarm delay timer; the vocabulary table was not added (30-page limit) |
| T12 | Major | **Compress the replay material in Sec. 8** to one context paragraph pointing to supplement S7–S8 (setup, the 114,250 of 116,901 held-source count, the T3 trace as motivation). Move the negative findings on loss prediction and EC identification to the supplement in full, keeping one sentence in the main text so they stay reported. State once, in a single "Scope and limitations" subsection, the limits now repeated across sections. If the supplement already reports the sampling-gap share or demand-run lengths, cite them next to the "regular clock" and "sustained demand" assumptions; otherwise say assumption coverage on the logs is unmeasured. Rename hand-worked items "Worked example". | EIC W4; R1 W4; R3 W9; DA M7 | done | main_theory.tex r6 (`isa-finite-age-r6`): Sec. 8 keeps one setup paragraph, the sampling audit, one held-source paragraph and the negative findings; details stay in supplement S6-S8 |

### 4.4 Related work and references

| ID | Severity | Action | Source | Status | Done in |
|---|---|---|---|---|---|
| T09 | Major | **Add the missing literatures** (Section 6 lists the candidate references and their verification status). (a) Supervisory control of timed discrete-event systems: one paragraph and one Table 1 row; model the supervisor as a three-clock timed plant, state that realizability of `U` is controllability of `{U}`, and say the contribution is eliminating the fixed-point computation into Eqs. (3)–(4) and (7). (b) Input-side enforcement for synchronous controllers: cite the original work, not only its follow-up, and say the acceptance gate is an input-side enforcer with a single admissible edit. (c) Hold-versus-zero under measurement loss and weakly-hard / window constraints: one sentence each on the difference. (d) Alarm delay-timer and deadband design: extend the Table 1 alarm row with what that literature does and does not do. (e) Engage the journal's own community: none of the 24 references is from ISA Transactions; EIC names topics (hold versus zero strategies, minimum inter-event time in event-triggered control, dosing-pump or pH control with lockout and dead time) but verified no titles. | R2 W2, W5, W6; EIC W7 | partly done | main_theory.tex r6 (`isa-finite-age-r6`) and audit_references.bib: nine DOI-fetched records cited in Sec. 2 and Table 1 (Brandin-Wonham, Pinisetty, Lanotte, Bernat, Schenato, Adnan, Wang, Sun, Xu 2020); a formal encoding in timed supervisory control stays open |

### 4.5 Submission readiness and consistency

| ID | Severity | Action | Source | Status | Done in |
|---|---|---|---|---|---|
| T20 | Minor | **Complete the declarations.** Competing-interest statement and CRediT are empty. Rewrite the AI declaration in the publisher's required form: the present wording says AI helped "derive" the analysis; add that the authors verified every proof and take full responsibility, and name the tools. No seat could open the Elsevier guide, so the authors must read the required wording themselves. Author-only fields were left blank on the authors' instruction. | EIC W9; DA m8 | needs author decision | |
| T21 | Minor | **Fix small inconsistencies.** Fig. 2 caption says 30 days, the text says 29.4 days. Regular sampling is assumed while the log is described by a median interval. Highlight 5 presents unit tests as a research highlight; highlight 4 omits that `WindowGate` handles neither budgets nor positive age. See the "Minor Issues" lists in Sections 11–15 for language, notation and layout points. | DA m4, m5, m6; all seats' minor lists | done | main_theory.tex r6 (`isa-finite-age-r6`): sampling audit in Sec. 8, new Fig. 2 caption, new highlights |
| T22 | — | **Keep the Literati mirror in step.** After the repository manuscript changes, port the text to the Literati project (citation keys differ; floats live in `figures/` and `tables/`; new references go in through the catalogue, never by editing the `.bib`). Still open there from before this review: the 14 image files are not uploaded (placeholder boxes show), and two catalogue records are wrong (Kondaveeti 2011 prints "&amp;"; Renard prints authors in capitals with year 2017). New figures from Section 5 will also need uploading. | carried over | done | Literati project updated 2026-12-20: main text, 6 figure files, 3 table files, supplement sentence, 9 library papers and the 14 image files; compiles there; not staged or committed in Literati |

---

## 5. Figure plan

All five seats were asked which figures belong in the main text. Everything in 5.1 can be drawn from closed-form results or worked examples, so it needs no new data.

### 5.1 New figures (analytical only)

| ID | Figure | Content | Place | Named by | Status | Done in |
|---|---|---|---|---|---|---|
| F-A | **Timing chart of the block example** | Two panels on a common tick axis for `p=2, q=4, a=6, T=20`. Rows: accepted ticks, source-valid intervals, demand episode, requests. Left: schedule (2, 6, 12, 16), accept at ticks 0 and 10, episodes [0,6] and [10,16]. Right: schedule (2, 8, 12, 16), with the forced, unlisted request at tick 6 marked. | Sec. 5.1, after Proposition 1 | all five — the most needed | done | `Paper Files/figures/fig-timing.tex` (Fig. 3), three panels, from `scripts/89_isa_panel_figures.py` |
| F-B | **Design-region chart of Corollary 1** | Region `q ≥ max(p, a) + 1` in the `(a, q)` plane, or on normalized axes `a/q` against `p/q`; contours or shading of the forced-burst count `r_min` from Eq. (5); the NFT and chamber settings marked, each with a provenance label (see fact V3). | Sec. 5.2, after Corollary 1 | all five | done | `Paper Files/figures/fig-region.tex` (Fig. 4), p=2 slice with r_min in the cells and the source-age repair strip |
| F-C | **`WindowGate` window grid** | Tick grid for the lateness example (`p=2, q=1, a=0, T=11`, λ = 0, 1, 2): windows, pruned ticks (backward sets `R_i`), chosen ticks, acceptance intervals. | Sec. 6 or 8 | EIC, R1, R2, R3, DA | done | `Paper Files/figures/fig-windows.tex` (Fig. 5), drawn for the positive-age window example; the lateness example stays in the text |
| F-D | **Count staircases** | `C_d(n, B)` (output selection) and `C_m(n, B)` (acceptance gate) against `n`, with the placement cost Π shaded. R3's alternative: Table 3 redrawn as a raster with the accept/refuse row. | Sec. 7.2 | EIC, R1, R2, R3, DA | done | `Paper Files/figures/fig-staircase.tex` (Fig. 6) |
| F-E | **Supervisor state machine** | Timers, source expiry and reset rules as a state diagram; supports rows `T05` and `T09(a)`. | Sec. 4 | R1, R2 | not drawn | Definition 2 gives the update rule as ordered steps; Fig. 1(a) gained the held-source block. No state diagram (30-page limit) |
| F-F | Forced-burst staircase and gap set on a number line | `r_min` against hold time; the allowed-gap set Γ. Could be folded into F-B. | Sec. 5.2–5.3 | DA | done (folded) | Forced burst in Fig. 1(b) and r_min in the cells of Fig. 4; no separate number-line figure |

### 5.2 Existing supplement figures

| File (`Paper Files/figure/theory/`) | Verdict | Notes | Status | Done in |
|---|---|---|---|---|
| `diagrams/hold_timeline` | **Promote**, redrawn in `p, q, a` notation | Named by all five. | open | |
| `trace_t3` | Disputed | EIC, R1, R3: promote as the motivating measured trace (EC at zero for about 200 min, 1,305 logged requests). DA: only if explicitly labelled motivation. R2: do not promote, uninformative as drawn. | needs author decision | |
| `freeze_tradeoff` | Disputed; default leave | R2: promote, labelled exploratory. EIC: only if space remains. R1, DA: no. | needs author decision | |
| `diagrams/stuck_or_flat`, `diagrams/system_overview` | Optional | DA: can be promoted honestly. Others silent. | open | |
| `diagrams/fault_episodes` | Leave | No seat asked for it. | — | |
| `mc_liveness_map`, `context_gates`, `frontier_d30`, `loss_prediction`, `dose_budget`, `run_cap_frontier`, `episode_lengths` | **Do not promote** | They concern the earlier accepted-reading and run-cap study, a different endpoint from this article's claim. | — | |
| `fullsystemactual.JPG` (Fig. 2) | Disputed | R3, EIC: drop from the main text, duplicated in S6. R1: the timing chart could replace it. | needs author decision | |

### 5.3 Figures that would mislead — do not draw

Listed by the devil's advocate; agreed by the coordinating synthesis.

- The theorem's boundary overlaid on replay counts.
- A synthetic pH or EC trace that looks measured.
- A sampled "fraction of schedules feasible" heat map.
- "45/45 tests passed" presented as a result.
- The six-versus-eight example drawn as a performance bar chart.
- Site markers on the design chart without provenance labels.

### 5.4 Room

25 of 30 pages are used. Dropping Fig. 2 and compressing Sec. 8 (row `T12`) recovers about three more pages. F-A to F-D plus the `hold_timeline` promotion fit. After adding figures, rebuild and confirm the page count and that the abstract is still at most 125 words.

---

## 6. Suggested references and their verification status

**Nothing here may be cited until it has been fetched from its DOI or publisher page and read at least at abstract level.** "Found" means a bibliographic index holds the record; it does not show the work supports the point.

| # | Reference | Suggested for | Index check | How far the reviewer read |
|---|---|---|---|---|
| 1 | Pinisetty et al. (2017), "Runtime Enforcement of Cyber-Physical Systems", ACM TECS, doi:10.1145/3126500 | input-side enforcement; original of the smart-I/O line (`T09b`) | Found | first page and figure list |
| 2 | Brandin and Wonham (1994), "Supervisory control of timed discrete-event systems", IEEE TAC, doi:10.1109/9.272327 | timed DES supervisory control (`T09a`) | Found | record only |
| 3 | Adnan, Izadi and Chen (2011), "On expected detection delays for alarm systems with deadbands and delay-timers", J. Process Control, doi:10.1016/j.jprocont.2011.06.019 | alarm delay timers (`T09d`, `T08`) | Found | record only |
| 4 | Wang, Yang, Chen and Shah (2016), "An Overview of Industrial Alarm Systems: Main Causes for Alarm Overloading, Research Status, and Open Problems", IEEE TASE, doi:10.1109/TASE.2015.2464234 | alarm management overview (`T09d`) | Found | record only |
| 5 | Schenato (2009), "To Zero or to Hold Control Inputs With Lossy Links?", IEEE TAC, doi:10.1109/TAC.2008.2010999 | hold versus zero (`T09c`) | Found | record only |
| 6 | Bernat, Burns and Llamosí (2001), "Weakly hard real-time systems", IEEE Trans. Computers, doi:10.1109/12.919277 | window constraints (`T09c`) | Found | record only |
| 7 | Lanotte, Merro and Munteanu (2021), "Runtime Enforcement of Programmable Logic Controllers", arXiv:2105.10668 | enforcement on PLCs | Found | abstract only |
| 8 | ANSI/ISA-18.2-2016, Management of Alarm Systems for the Process Industries | vocabulary (`T08`) | Not matched (standard, no DOI) | named by R3 |
| 9 | IEC 61131-3:2013, Programmable controllers — Part 3: Programming languages | PLC timer blocks (`T08`) | Not matched (standard, no DOI) | named by R3 |
| 10 | NAMUR NE 43 | signal-level fault information | Not matched (standard, no DOI) | named by R3 |

Unopened leads that R2 explicitly did **not** offer as suggestions: Vidal and Fargier (1999); Rajan and Takriti (2005). Verify existence before use.

EIC asked for four to six references from ISA Transactions itself and named topics only. None was verified; this needs a literature search (row `T09e`).

Novelty probe: R2's three searches found no prior statement of `q ≥ max(p,a)+1`. That is not proof of priority, and no index-level search was done.

---

## 7. Decisions only the authors can make

| # | Decision | Affects | Options the panel offered | Decision / date |
|---|---|---|---|---|
| D1 | How to answer the significance problem | `T01`, `T23` | Lead with the forced-burst case; reassurance framing; regime table; find a real binding controller; short note; other venue | |
| D2 | Whether a deterministic exhaustive test counts as permitted work under the no-new-experiments rule | `T18` | Add it as a software test; leave the 45 tests and say what they cover |  Authorized by latest user instruction, 2026-12-20; full computational package executed; manuscript/figures excluded |
| D3 | Extend `WindowGate` to positive source age, or narrow the claim | `T13` | Extend (new analytical work and code); narrow |  Finite-age extension implemented and checked in separate r6 research module; manuscript adoption deferred as instructed |
| D4 | Whether to claim the results for `p ≥ 0` | `T16` | Check the proof and extend; leave as is |  p>=0 scheduling proof and checks completed; paper unchanged and exact-count theorem remains p>=1 |
| D5 | Which supplement figures to promote, and whether the photograph stays | Section 5.2 | See the "Disputed" rows | |
| D6 | Declarations: CRediT, competing interests, funding, AI statement wording | `T20` | Authors supply | |
| D7 | Title and keywords: keep "hydroponics" or generalize | `T19` | Keep; generalize | |
| D8 | Algorithm name `WindowGate` and the future-work sentence added in r4 | carried over | Confirm or change | |

---

## 8. Questions the reviewers put to the authors

Answering these in the text, even with "not computed", closes several rows. Full lists are under "Questions for Authors" in Sections 11–14.

1. Can you name, with a citable source, one commercial or published dosing controller in which the hold time of the last accepted reading is at least the lockout between doses? (EIC) → `T01`
2. In the chamber configuration, is the three-request burst visible in the logged firmware requests, using results you already hold? If it was never computed, say so. (EIC) → `T01`, `T02`. Computing it now would be a new analysis and is not permitted without an author decision.
3. What fraction of the log's sampling intervals deviate from the nominal 16 s, and is the NFT claim a statement about nominal settings only? (EIC) → `T12`, `T21`
4. Are you willing to run the exhaustive small-horizon enumeration? (EIC) → `T18`, D2

---

## 9. Work log (append only)

| Date | Who | Rows | What was done | Checked how | Commit / tag |
|---|---|---|---|---|---|
| 2026-12-20 | Claude Code session (review coordinator) | — | Ran the five-seat panel on r5, verified fact V3 in the repository, ran the suggested-reference check, wrote this file. No manuscript, code, data or result changed. | File assembled from the five reports; appendices are verbatim copies | see `AGENTS.md` change log |
| 2026-12-20 | Codex r6 computation team | T01-T02, T05-T19, T21; F-A-F-F | Implemented finite-age synthesis/age repair and saved proofs, bounded exhaustive checks, existing-data assumption coverage, prior-evidence reconciliation, source audits and numerical figure inputs. Corrected one new chamber source anchor in a separate export. All manuscript/figure work remains pending by instruction. | 108 tests; zero mismatches in full grid; 409 protected files byte-identical; no graphical outputs. Counts/limits in R6_RESULTS.md, commands in R6_RUN_LOG.md | af16ce4 protocol; b90f61e source; 53f90b3 provenance correction; result release recorded in AGENTS.md |
| 2026-12-20 | Claude Code session (manuscript r6) | T01-T19, T21-T22; F-A-F-F | Rewrote `main_theory.tex` around the finite-age results (p>=0, two terminal contracts, Corollary 2, finite-age WindowGate), added four generated analytical figures, a verification table, the sampling audit and a design procedure, added nine references, and updated the supplement opening, highlights, cover letter and README. Mirrored everything in the Literati project, including the image files. No experiment, replay or analysis was run; figures read only `results/isa_panel_r6/analytical/`. Failed criteria (67/84, 0/8) kept. | Docker LaTeX: author and blinded 30 pages, supplement 30, no overfull boxes or undefined references; abstract 124 words; all pages viewed as contact sheets; Literati compiles main, blinded and supplement | tag `isa-finite-age-r6` |
| 2026-12-20 | Claude Code session (manuscript r7) | T01, T13, T14, T17, T18, T22; F-A, F-B, F-D | Integrated the r7 package into `main_theory.tex` as `isa-finite-age-r7`: maximin definition of guaranteed service, finite-age count (Proposition 4 with proof), gap rule for `a<=p`, terminal contract and interval output in Algorithm 1, expected O(N+K^2) bound, corrected T3 and 60.4%/61.8% attributions, design-case table, integer-program comparison, and the negative recorded-clock result (783 of 2,128 targets). Redrew the count figure from the r7 values, added the clock-sensitivity figure, corrected the age span in Fig. 1 and added the `a<=p` band to the region figure. Supplement S9 added. Still open: T01 (no deployed binding case), T08, T20, T23, F-E. |
| 2026-12-21 | Claude Code session (manuscript r8) | T01, T13, T17, T18 | Integrated the R8 package into `main_theory.tex` as `isa-finite-age-r8`: bounded-jitter lemma (proof in supplement S10), paired 600/608 s clock figure, interface-capability table, restricted-region solver comparison, ledger corrections R8-01 to R8-14. WindowGate proof moved to the supplement for space. Author and blinded 30 pages, supplement 35. Not done: declarations (R8-15, R8-16), vocabulary table, state diagram. |
| 2026-12-20 | Codex r7 computation team | R7-01–R7-12 below | Completed the updated review's mathematical/software follow-up and saved all values, negative clock-sensitivity findings and future manuscript/figure instructions. No paper, graphic, declaration or Literati edit. | 682,500 retention cells; 3,480,750 schedules per contract; 312 independent MILP cases; zero mathematical/solver disagreements. 171 tests, lint and 469-file integrity pass. See R7_RESULTS.md for limits. | b207ffa protocol; 23a7794 endpoints; d0dc637 retention; aae917a controller source; result release in AGENTS.md |
| 2026-12-21 | Codex R8 computation team | R8-01–R8-16 below | Completed paired 600/608-second sensitivity, sufficient jitter-equivalence proof/checks, restricted-region solver comparisons and saved-grid precision checks; saved future text/figure instructions. No paper, plot, figure, declaration or remote edit. | 1,767,840 clock/state checks; 576/576 solver comparisons resolved without disagreement; 234 tests and lint pass; 535 protected files unchanged. Paired timing result changes quantitatively and remains negative. | 9f69d50 protocol; 5aa3c0a jitter/precision; d892345 controller; result release in AGENTS.md |
| 2026-12-21 | Codex R10 computation team | R10-01–R10-13 below | Completed fair fixed-gate comparison, assigned-target proof/coverage checks and exact synthetic probabilities; saved corrections and figure ideas without editing the paper or images. The fixed gate matches primary elapsed-gate performance, so feedback superiority is unsupported. | 48 original rows reproduce; 62,344 synthetic cases, zero mismatches; 104 exact cells; 283 tests and lint pass; preservation record in R10 run log. Human verification remains pending. | 3a9e016 protocol; 6696945 comparison/exact; 7c3e6d4 elapsed; isa-review-r10-results |
| 2026-12-21 | Codex documentation follow-up | R10-01, R10-10, R10-11 | Saved the author's requested plain-language explanation in R10_INTERPRETATION.md: empirical feedback superiority is unsupported; core mathematics remains supported; engineering significance is the remaining publication risk. | Checked against existing R10 results; documentation only, no reruns or paper/image changes. | Follow-up commit after isa-review-r10-results |
| 2026-12-22 | Codex source investigation | R10-10; Mycodo candidate | Checked the saved Mycodo finding and similar systems; saved a source-faithful software plan and qualified timing/provenance claims in MYCODO_ASSESSMENT_AND_PLAN.md. | Pinned source/docs and hashes inspected; no third-party execution, new experiment, paper or image change. | Follow-up after 7fe041f |
| 2026-12-22 | Codex Mycodo software study | R10-10; Sections 22–24 | Executed pinned unmodified pH/Verification functions with explicit adapters, real InfluxDB query fixtures and fixed-opportunity checks. Saved all values, negative cases and figure instructions; no paper or image edits. | 1,050 grid cases; seven recorded-clock arms; 48/48 feasible schedules executed exactly; 20/20 DB checks; 541 tests. Human proof review and physical benefit remain open. | d981bd5 protocol; 30356c7 support; 664d78f controller/database; isa-mycodo-software-study |
| 2026-12-22 | Codex revision preparation | R10-10–R10-13; Section 25 | Prepared proposed text, tables/CSV extracts, design decisions, claim audit, simulated-review response, optional captions and blank author-verification/disclosure worksheets from completed evidence. | Documentation/value/hash checks only; no experiments, paper/graphic edits or new test-suite claim. | Follow-up to isa-mycodo-software-study |
| 2026-12-23 | Codex R12 review assessment | R12-01–R12-10; Section 27 | Saved a focused response plan, distinguishing essential fixed-window/reporting corrections from optional equivalence and linear-algorithm research. | Selected source/result review, analytical proposal checks and PDF/primary-reference checks; no reruns or paper/graphic changes. | Assessed isa-finite-age-r12 / 98804f9 |
| 2026-12-23 | Codex R13 computation follow-up | R12-01–R12-10; Section 28 | Completed authorized proofs, verification, existing-trace extraction, exact probabilities and optional separate linear compiler; saved proposed edits and numerical figure instructions without paper/graphic changes. | Zero mismatches in declared domains; 585 optimization case instances; 640 tests; all 950 protected files unchanged. Human signoffs blank. | dab35b9 protocol; 0466a52 methods; isa-review-r13-results |

---

## 10. Limits of this review

- It is an **AI-simulated panel**, not external peer review. All five seats ran on the same model family, each in a separate context with no access to the others' reports. That is role separation; it is not five independent error processes, and shared blind spots are possible.
- **Criteria were not committed before reading.** The review skill's two-phase protocol needs a contract file that was not supplied, so each seat opened the manuscript together with its instructions and says so in its report. The skill's mechanical conformance and synthesis checkers were not run. Status: not calibrated.
- **Two advisory checks did not run:** the reviewer-claim check, and the acronym check (the script does not read LaTeX).
- **No seat read the supplement in full.** Several existing plots were judged from captions.
- **The proofs were checked by three seats by hand and by enumeration on small integers only.** The enumeration simulators are each reviewer's reading of the prose model.
- **Novelty was probed, not established.** No index-level priority search was done.
- **Journal norms are partly unverified.** ISA's category page was read; recent ISA Transactions full texts and the Elsevier author guide could not be opened.
- The synthesis in Sections 2–8 was written from the seats' returned summaries plus targeted extraction from their reports. Where this file and an appendix differ, the appendix is the reviewer's own wording.

---

# Appendices — the five reviews, verbatim

The text below is each reviewer's report as written, with heading levels shifted so that it nests under this file. Paths under `/tmp/` inside the reports were temporary and no longer exist.


---

## 11. Journal-fit review (EIC)

### Peer Review Report — Journal-Fit Seat (EIC)

#### Pre-reading criteria commitment

No sprint contract, paper-metadata packet or criteria manifest was supplied to this seat, so the formal Phase 1 of the agent definition (contract paraphrase and scoring plan) could not be executed: `criteria_binding_unavailable`. This report therefore follows the agent's standard-mode output. The criteria below are the agent file's six protocol steps plus the task brief. They were fixed from those two sources before the manuscript was opened, but they were written down only after reading, so they are not a timestamped pre-commitment.

1. Scope fit: does the paper match an ISA Transactions article category, and would instrumentation and supervisory-control readers act on it?
2. Originality: what is new relative to the cited closest work, by the manuscript's own account?
3. Significance: is there a demonstrated case where the result changes a design decision?
4. Evidence form: does the paper contain the validation that the journal's category asks for (simulation, experiment or credible example), and result figures?
5. Structural coherence: do title, abstract, contributions, evidence section and conclusions support one claim?
6. Formal compliance: 30 pages, 125-word abstract, declarations.

#### Manuscript Information
- **Title**: Request-Schedule Realizability under Measurement Gating, Source Expiry and Dosing Timers
- **Manuscript ID**: revision `isa-source-expiry-r5` (`main_theory.tex`, 25 pages; supplement 30 pages)
- **Review Date**: 2026-12-20
- **Review Round**: Round 1 of this panel

---

#### Reviewer Information

##### Reviewer Role
Journal-Fit Reviewer

##### Reviewer Identity
ISA Transactions associate editor, process instrumentation and supervisory control.

##### Review Focus
Fit to the journal's readership and article categories, originality and significance as an editor would judge them at triage, and whether the manuscript has the evidence form of an ISA Transactions article (result figures, validation, practical takeaway). Proofs were read for what they claim, not checked line by line; that is another seat's remit.

---

#### Overall Assessment

##### Recommendation
- [ ] Accept
- [ ] Minor Revision
- [x] **Major Revision**
- [ ] Reject

As submitted, I would expect an ISA Transactions editor to return this manuscript without external review. Major Revision is the signal because the main defects are repairable by rewriting and by figures drawn from the existing closed-form results, without new data.

##### Confidence Score
4 for scope, structure and evidence-form judgements (core editorial remit). 3 for claims about what recent ISA Transactions articles contain: I verified the journal's own category definitions, but not a sample of recent articles (see "What I could and could not verify").

##### Calibration Status
`NOT_CALIBRATED`

##### Summary Assessment
The manuscript characterizes which request schedules a gate that only accepts or refuses sensor readings can produce through a fixed persistence timer, a cooldown timer and a held source of finite age. It gives a block criterion (Proposition 1), a closed-form boundary q ≥ max(p, a) + 1 (Corollary 1, Eq. 7), a window-feasibility algorithm for zero age, and a retained-request count. The mathematics is compact and the claims are bounded with unusual candour. From the journal's side the weaknesses are of one kind: the paper does not show that the result matters. The authors' own plant sits on the unrestricted side of the boundary, the text states that no site needs the acceptance-only interface, the new constructions are tested only by unit tests, and the evidence section is filled with earlier replays that the paper says do not test them. The main text has no result figure. The only case where the boundary bites (the public chamber settings, p = 2, q = 1, a = 4) is a single paragraph. A revision that leads with that case, turns Eq. (7) and Eq. (5) into a design chart and procedure, and replaces the replay recap with four analytical figures would be a credible "Analysis" article. Without it, the paper reads as a correct note in search of an application.

---

#### Strengths

##### S1: A closed-form design condition that a practitioner can check by hand
Corollary 1 reduces the question to floor(A/Δ) < q and ceil(P/Δ) < q. This is the form of result ISA Transactions readers use: three settings from a controller's configuration page and one inequality.
**Evidence Anchor**: `equation: Eq. (7), Sec. 5.2 — q ≥ max{p, a} + 1`

##### S2: The result is shown to be non-trivial by a two-schedule counterexample
Schedules (2, 6, 12, 16) and (2, 8, 12, 16) have the same gap multiset and only one is realizable. This justifies the block formulation over the earlier adjacent-gap rule in one paragraph.
**Evidence Anchor**: `text: Sec. 8 "The schedule $(2,8,12,16)$ is impossible, although it has the same multiset of gaps"`

##### S3: Claims and their evidence boundaries are stated explicitly
Table 2 separates proof, software conformance and retrospective replay per claim. A reader is not misled about what was tested.
**Evidence Anchor**: `table: Table 2 — columns Claim / Support / Boundary, seven rows`

##### S4: Formal limits are met with room to spare
The main text is 25 pages against a 30-page limit and the abstract is 118 words by my count against 125. Five pages are available for figures.
**Evidence Anchor**: `dataset: main_theory.pdf — 25 pages; abstract 118 words`

##### S5: Code, measured log and protocols are public at a tagged revision
**Evidence Anchor**: `text: Data and Code Availability "publicly available at" the repository, "revision \texttt{isa-source-expiry-r5}"`

---

#### Weaknesses

##### W1: The paper does not establish that the problem occurs in practice, and says so
**Problem**: The motivating plant has q = 38 and max(p, a) ≤ 4, so the theorem predicts no restriction there. The text also states that no site requires an acceptance-only interface, deadlines or budgets. The only setting where the boundary is violated (chamber: p = 2, q = 1, a = 4, forced burst of three requests) gets one paragraph in Sec. 8.
**Evidence Anchor**: `text: Sec. 8 "This remains a zero-obstruction result, not a measured improvement or a reason to install a gate."`
**Why it matters**: ISA's "Analysis" category asks for analysis of a practice-relevant method with stated implications and recommendations. An editor reads the quoted sentence as the authors conceding the point. This is the finding most likely to cause return without review.
**Suggestion**: Restructure around the case where the boundary fails. (a) Open Sec. 1 with the chamber configuration: no cooldown, a held source of four intervals, hence three requests that no later refusal can cancel. (b) State the general class: any dosing loop whose hold time A is at least its lockout L. (c) Move the NFT calculation to a short "the condition holds here" remark. (d) Cite documented vendor practice on hold-last-value and lockout settings if a source can be verified; do not assert prevalence without one. No new data is needed.
**Severity**: Major
**Confidence**: 4 — core editorial remit: significance at triage

##### W2: The main text has no result figure
**Problem**: The two figures are a block diagram (Fig. 1) and a photograph (Fig. 2). The results are carried by equations, three tables and tick lists in prose. Pages 7–11 and 13–16 have no float at all.
**Evidence Anchor**: `absence: Secs. 5–8 of main_theory.pdf — expected at least one figure showing a result (timeline, feasibility region or curve); checked all 25 pages, Figs. 1–2, Tables 1–3, Algorithm 1`
**Why it matters**: The central objects (source validity intervals, demand episodes, request blocks, forced bursts) are temporal. The worked examples in Sec. 8 ask the reader to simulate ticks mentally. The timer boundary is a region in parameter space that is never drawn. This is a presentation defect that also hides the practical takeaway.
**Suggestion**: Add figures A–D and promote the figures listed in the section "Answer to the figure question" below.
**Severity**: Major
**Confidence**: 4 — core editorial remit: article form

##### W3: The new constructions have no validation beyond 45 unit tests
**Problem**: The finite-age compiler and WindowGate are checked on selected cases only. The earlier simulations and replays, by the paper's statement, do not test them.
**Evidence Anchor**: `text: Sec. 8 "No raw-log replay, benchmark, plant fit or deployment test was run for these implementations."`
**Why it matters**: ISA describes research articles as normally illustrated with simulations and asks Analysis papers for credible examples. Hand-worked toy schedules with p = 2 and q = 1 or 4 are examples, but thin ones for a regular article.
**Suggestion**: Minimum remedy inside the authors' constraint: present the chamber and NFT substitutions as the worked examples, drawn as figures (A and B below), and state in one sentence that validation is by proof plus conformance tests. Stronger option, which needs an author decision because it is a new computation: exhaustive enumeration of all acceptance words for small horizons (for example every p, q, a ≤ 6 and T ≤ 16) against the existing `authorize` routine, reported as one table of agreement counts. This is a software check, not a plant experiment, and it would convert "tested on 45 cases" into "exhaustively confirmed on a stated grid". I do not predict its outcome.
**Severity**: Major
**Confidence**: 4 — core editorial remit: evidence form for the venue

##### W4: Sec. 8 spends most of its length on evidence that does not bear on the claims
**Problem**: Of the run-in blocks in Sec. 8, five ("Existing deployment and replay setup", "Results on held sources", "Results on counts and timing matches", "Results on value restriction and run caps", "Negative findings") report earlier replays of run caps, bound rejection and identification. They occupy roughly three of the section's five pages.
**Evidence Anchor**: `text: Sec. 8 "their simulations and injected freezes do not test these new constructions"`
**Why it matters**: A reader looking for the validation of Proposition 1 finds a different study's results under headings named "Results". Title, abstract and contributions are about finite source age; the evidence section is mostly about something else. That is a structural mismatch an editor notices on a first scan.
**Suggestion**: Keep one paragraph of context (setup, the 114,250 of 116,901 held-source count, the T3 trace as motivation) with a pointer to supplement Secs. S7–S8. Move the negative findings on loss prediction and EC identification wholly to the supplement; they concern predictors the theorem does not use. Use the freed space for the figures and the design procedure of W5.
**Severity**: Major
**Confidence**: 4 — core editorial remit: structural coherence

##### W5: There is no stated recommendation or design procedure
**Problem**: The paper derives a design condition and then declines to recommend anything. Discussion and Conclusions end on what remains unestablished.
**Evidence Anchor**: `text: Sec. 9 "Their priority and practical significance remain subject to comparison and review; formal correctness alone does not establish either."`
**Why it matters**: The category asks authors to state implications and recommendations explicitly. The repeated disclaimers (abstract's last sentence, end of Sec. 1 paragraph 4, Sec. 8 after every example, Sec. 9 paragraphs 2, 4, 6 and 7, Sec. 10 last sentence) are honest, but in aggregate they replace the takeaway.
**Suggestion**: Add a half-page "Design procedure" at the end of Sec. 5.2: given Δ, P, L and A, compute p, q, a; test Eq. (7); if it fails, read the minimum burst from Eq. (5) and the earliest resumption from Eq. (6); then choose among shortening A, lengthening L, or moving the intervention to the output. State the limitations once, in a single "Scope and limitations" subsection, and delete the repeats. Delete the quoted sentence; significance is for reviewers to judge, not for the authors to disclaim.
**Severity**: Major
**Confidence**: 4 — core editorial remit: practical takeaway

##### W6: Originality is positioned as a specialization, without showing what the specialization buys
**Problem**: Sec. 2 and Table 1 concede that suppression, delay, reachability, measurement-interface enforcement and window budgets are known, and call the result an explicit specialization. The paper does not show that a general timed-enforcement synthesis would not return the same answer with equal ease, nor what the closed form adds over running such a tool.
**Evidence Anchor**: `text: Sec. 2 "Our window recursion is a specialization of these ideas to the gap relation that we derive, and it is not a new general scheduling algorithm."`
**Why it matters**: "Correct specialization of known theory" is a common desk-rejection reason. The actual novelty (closed form, hand-checkable, shows the gap-multiset rule is wrong for a ≥ 1) is present but understated.
**Suggestion**: Add one paragraph to Sec. 2 stating the three things the closed form provides that an automaton-based enforcer does not: a parameter boundary valid for all horizons, an explicit minimum burst length, and a linear-time check without constructing a timed automaton. If the authors can encode the block example of Sec. 8 in the framework of ref. [4] or [21] by hand, state the size of that encoding; if not, say that no such comparison was made.
**Severity**: Major
**Confidence**: 3 — adjacent field: I know the enforcement literature at editor level, not specialist level

##### W7: The reference list does not engage the journal's own community
**Problem**: None of the 24 cited references is from ISA Transactions. The hold-versus-reset choice at the centre of the paper has a control-side literature (hold-input versus zero-input under lossy measurements, sample-and-hold with staleness limits, event-triggered actuation with minimum inter-event times, pH and chemical dosing with dead time and lockouts) that is not cited.
**Evidence Anchor**: `absence: References [1]–[24] — expected citations to ISA Transactions and to control-side work on holding versus clearing stale measurements; checked the compiled reference list in main_theory.pdf, pp. 23–25`
**Why it matters**: Editors use the reference list as a quick test of readership fit. A list drawn from formal-methods venues and horticulture suggests the paper belongs elsewhere.
**Suggestion**: Search and add four to six verified references on (i) hold versus zero strategies under measurement loss, (ii) minimum inter-event time in event-triggered control, (iii) dosing-pump or pH control with lockout and dead time, with at least some from ISA Transactions. I name topics, not titles, because I did not verify specific papers; each addition must be checked against its source.
**Severity**: Minor
**Confidence**: 4 — core editorial remit: readership fit

##### W8: Title and keywords promise hydroponics; the result is about any timer-gated dosing loop
**Problem**: The keyword "hydroponics" and the Fig. 2 photograph frame an application paper, while the hydroponic plant is the case where nothing happens.
**Evidence Anchor**: `text: Sec. 9 "The NFT settings remain on the unrestricted side of this boundary, including their tested positive ages."`
**Why it matters**: The framing narrows the audience and invites the question "where is the plant result?".
**Suggestion**: Frame the model in Sec. 1 as a threshold dosing loop with persistence, lockout and hold-last-value, and present the two sites as parameter sources. Consider dropping Fig. 2 from the main text (it is duplicated in supplement Sec. S6) to make room for a result figure.
**Severity**: Minor
**Confidence**: 4 — core editorial remit

##### W9: The manuscript is not submission-ready on declarations
**Problem**: The Competing Interest section is empty, the AI declaration lacks the responsibility statement, and it says AI helped derive the analysis. The cover letter is an internal draft with open items.
**Evidence Anchor**: `text: Declarations "AI-assisted tools were used to help derive and check the analysis, write analysis code, draft text and check consistency."`
**Why it matters**: Elsevier's submission system requires these statements, and a declaration that AI derived results without a statement of author verification will draw an editor's query.
**Suggestion**: Complete the competing-interest statement and CRediT. Rewrite the AI declaration in the publisher's required form, add that the authors verified every proof and take full responsibility, and name the tools. I could not open the Elsevier guide to quote the required wording; the authors must read it.
**Severity**: Minor
**Confidence**: 3 — publisher policy recalled, not re-verified today

---

#### Answer to the figure question

The author is right. A regular article in this journal with only a block diagram and a photograph will look unfinished, and here the missing figures are also the missing explanation. Figures do not substitute for validation (W3), but under a no-new-data constraint they are the largest available improvement. Five spare pages allow four to five figures.

##### New figures that can be drawn from the closed-form results alone

**Figure A — Timeline of the block obstruction (highest priority). Place in Sec. 5.1, directly after Proposition 1.**
Two stacked panels on a tick axis 0–20 for p = 2, q = 4, a = 6. Rows per panel: accepted samples (filled dots), source-validity bars [k, k + a], demand episode, persistence maturity marker, cooldown bars, requests (vertical ticks). Panel (a): schedule (2, 6, 12, 16), acceptances at 0 and 10, episodes [0, 6] and [10, 16]. Panel (b): schedule (2, 8, 12, 16), with the unlisted forced request at tick 6 drawn in red. It shows in one glance why equal gap multisets differ in feasibility. Source: the Sec. 8 paragraph "A block obstruction missed by adjacent gaps".

**Figure B — Design chart of the timer boundary. Place in Sec. 5.2, after Corollary 1.**
Panel (a): plane with horizontal axis max(p, a) and vertical axis q (log scales), the line q = max(p, a) + 1, the region above shaded "acceptance adds no restriction", the region below shaded "restricted". Mark the NFT settings (max(p, a) = 4, q = 38) and the chamber settings (max(p, a) = 4, q = 1). Panel (b): minimum burst length r_min from Eq. (5) as a stepped map over (a − p, q), with the chamber point at r_min = 3. This is the practitioner's takeaway and the natural graphical abstract. Source: Eqs. (5) and (7) and the two substitutions in Sec. 8.

**Figure C — Retained requests versus horizon. Place in Sec. 7.2.**
Staircase curves of C_d(n, B) (output selection) and C_m(n, B) (acceptance gate) against n for p = 2, q = 1, D = 5, B = 3, with the gap Π(n) shaded and the asymptotic slopes B/d and B/(B + ρ) drawn as dashed lines. An optional second panel shades the zero-penalty region p + 2 ≤ q(d − B + 1) of Eq. (13) in the (d − B, p/q) plane. Table 3 can stay as the n = 12 cross-section or be folded into the figure as a binary strip.

**Figure D — WindowGate on the lateness example. Place in Sec. 6.2 or with the Sec. 8 timing-window example.**
Tick axis 0–11, one row per target. Shade the windows W_i, outline the backward sets R_i, mark the selected ticks, and draw the acceptance intervals [0, 3], [5, 7], [9, 11] beneath. Three small columns for λ = 0, 1, 2, the first two ending in "nil". It replaces a paragraph of tick lists.

**Optional Figure E — the gap set Γ.** A number line of allowed gaps {q} ∪ [g⋆, ∞) with the forbidden band (q, g⋆) shaded, for (p, q) = (2, 1), (2, 4), (2, 38). It can be an inset of Figure B.

All five are drawings of stated inequalities or of worked examples already in the text. None requires an experiment, replay or simulation.

##### Supplement figures that deserve promotion

I opened `trace_t3`, `freeze_tradeoff`, `dose_budget` and the diagram `hold_timeline`. I judged the other six plots from their captions and their use in the supplement only.

1. **`diagrams/hold_timeline.pdf` (supplement Sec. S7) — promote, redrawn.** It shows a refused repeat while the held source still authorizes a dose, which is the first sentence of the abstract. It uses the old run-cap notation (c, A, hold time (c − 1)Δ + A). Redraw it in the article's p, q, a notation and place it in Sec. 3 next to Fig. 1, or merge it into Figure A as a third panel.
2. **`trace_t3` (supplement Sec. S4) — promote as the motivating figure in Sec. 1 or Sec. 3.** It is the only measured time series available: about 200 minutes of EC readings at zero in the public chamber, with 1,305 logged firmware requests. It gives the reader a reason to care. The caption must keep the caveat that a flagged reading is not a proven fault. The middle panel should draw request events or a cumulative count; at present each policy is a solid bar and the "Cap 2, A = 0" row is barely visible.
3. **`freeze_tradeoff` (supplement Sec. S4) — promote only if space remains, labelled exploratory.** It is the one plot that shows requests during a freeze against lost reference requests, and it separates policies whose hold time is below P from the rest. It supports the "held sources" paragraph. The overlapping markers at the top-left of each panel need jitter or a table inset.

**Do not promote** `frontier_d30`, `run_cap_frontier`, `context_gates`, `mc_liveness_map`, `episode_lengths`, `loss_prediction` and `dose_budget`. They belong to the accepted-reading frontier of supplement Sec. S5 and to the failed predictions, which have a different endpoint from the article's claim. Promoting them would make the main text look validated by results that the paper states do not test it (W4).

##### What I could and could not verify about ISA Transactions

Verified today, from ISA's "Contributing to ISA Transactions" page: the category definitions. "Analysis" asks for a mathematical analysis of a practice-relevant application or methodology, explicit implications and recommendations, and credible examples. "Application" asks for pilot- or plant-scale experimental data. Research articles are described as normally illustrated with simulations.

Not verified: the figure counts and validation content of a sample of recent ISA Transactions articles. My searches did not reach article full texts (ScienceDirect was not indexed by the search tool, and I found no open copy to inspect). The statement that regular articles there almost always carry simulation or experimental result figures is my editorial recollection, not something I checked today. The 30-page and 125-word limits were given in the task; the ISA page I read does not state them.

---

#### Detailed Comments

##### Title & Abstract
- The title is accurate and specific. "Dosing Timers" is the only hint of application; consider "Hold-Last-Value" in place of "Source Expiry", since that is the term practitioners use.
- The abstract ends with two sentences of disclaimers. Replace "earlier replays provide context" and "Physical dosing benefit remains unestablished" with the chamber consequence: with no cooldown and a four-interval hold, one accepted reading forces three requests.

##### Introduction
- Paragraph 4 tells the reader what the records do not establish before the reader knows the result. Move it to the limitations subsection.
- Contribution 4 refers to "the existing supervisor", which a new reader cannot identify. Name it as the previously released timer routines.

##### Results / Findings
- Fig. 1 carries two long annotations inside a `\resizebox`; at print size they are small. Move them to the caption.
- Table 2's last row ("Physical process benefit") is a non-claim. Remove it from a table of claims.

##### Discussion and Conclusion
- Seven paragraphs, of which five are limitations. See W5.
- The Conclusions do not over-infer; they under-state. One sentence should state the design rule.

##### References
- Twenty-four references is light for this journal, and the control-side literature is missing (W7).

---

#### Questions for Authors

1. Can you name, with a citable source, one commercial or published dosing controller in which the hold time of the last accepted reading is at least the lockout between doses? That single fact would convert W1 from an assertion into a demonstrated case.
2. In the chamber configuration (no cooldown, 20 s persistence, 40 s source age), is the three-request burst visible in the logged firmware requests around any accepted reading, using results you already hold? If yes, cite the existing table; if it was never computed, say so.
3. The model requires a regular clock and an empty initial state. What fraction of your own log's sampling intervals deviate from the nominal 16 s, and does the manuscript's claim for the NFT settings survive that, or is it a statement about the nominal settings only?
4. Are you willing to run the exhaustive small-horizon enumeration of W3, given that it is a software check and not a plant experiment?

---

#### Minor Issues

##### Language / Notation
- `E` denotes both the set of executable directions (Sec. 4) and the episode end `E_j` (Eq. 2). `T` is the horizon and also labels chamber trials T1–T4. Rename one of each.
- "29.4-day log" (Sec. 1, Sec. 8) against "operated for 30 days" (Fig. 2 caption): state both facts once, consistently.
- Sec. 8 uses run-in headings "Results on ..." for hand-worked examples. Use "Example:" for those and reserve "Results" for measured outcomes.

##### Figures and Tables
- Pages 7–11 and 13–16 contain no float; the new figures should fall there.
- Table 3 caption explains the conclusion; keep the caption descriptive and leave the conclusion in the text.

##### Layout
- The AI and competing-interest sections contain source comments marking them incomplete (W9).
- The cover letter cites the "R5 revision" and internal checks; rewrite it for an editor before sending.

---

#### Criterion-Bound Judgements

Calibration status: `NOT_CALIBRATED`

| Dimension | Criterion source | Judgement | Evidence anchor(s) | Rationale | Uncertainty / scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| Journal fit (scope and category) | ISA "Analysis" category definition, read today | PARTLY_MEETS | `text: Sec. 8 "This remains a zero-obstruction result, not a measured improvement or a reason to install a gate."` | Topic is in scope; practice relevance and recommendations are not delivered | Category wording read from the ISA page, not the Elsevier guide | Yes — main triage risk (W1, W5) |
| Originality | Framework §1; manuscript's own Sec. 2 | PARTLY_MEETS | `table: Table 1 — "Distinction in this paper" column` | A real but narrow closed-form result, positioned defensively | I did not check priority against the full enforcement literature | Yes — repairable by positioning (W6) |
| Methodological Rigor | Framework §1 | NOT_ASSESSED | — | Proof checking belongs to the methodology seat | Outside this seat | No |
| Evidence Sufficiency | ISA research-article description; framework §2.2 | DOES_NOT_MEET | `absence: Secs. 5–8 — expected a simulation, exhaustive check or result figure for the new constructions; checked main text and Table 2` | Proof plus 45 unit tests; earlier replays do not test the claim | The proofs may be sufficient for a pure-theory venue | Yes — repairable in part within the constraint (W2, W3) |
| Argument Coherence | Framework §1 | PARTLY_MEETS | `text: Sec. 8 "their simulations and injected freezes do not test these new constructions"` | Evidence section and claim do not line up | none identified | Yes — repairable by restructuring (W4) |
| Writing Quality | Framework §1 | MEETS | `text: Sec. 5.2 "It concerns scheduling authority, not physical dose safety."` | Precise and readable; over-hedged but not unclear | none identified | No |
| Literature Integration | Framework §1 | PARTLY_MEETS | `absence: References [1]–[24] — expected ISA Transactions and control-side hold/reset literature; checked the compiled reference list` | Enforcement literature covered; control community absent | Topics named, titles not verified | No — minor (W7) |
| Significance & Impact | Framework §1; agent Step 3 | DOES_NOT_MEET | `text: Sec. 9 "Their priority and practical significance remain subject to comparison and review; formal correctness alone does not establish either."` | No demonstrated case in which the result changes a decision is developed | The chamber case could carry this if developed | Yes — the unresolved decision-bearing criterion (W1) |
| Formal compliance | Limits given in the task brief | MEETS | `dataset: main_theory.pdf — 25 pages; abstract 118 words` | Within limits; declarations incomplete | Limits not re-verified against the Elsevier guide | No — but W9 blocks submission |

The recommendation rests on three unresolved decision-bearing criteria: significance, evidence form and journal fit. All three are repairable by rewriting, by the analytical figures A–D, and by developing the chamber case. They are not repaired by the strengths on writing and formal compliance.

---

#### Recommendation Signal

**Major Revision.** In its present form the manuscript would probably be returned without review, because it states that its own plant is unaffected, offers no result figure and validates the new result only by unit tests. The path to a reviewable article exists within the authors' constraint.

**Confidence**: 4 of 5 on the editorial judgement; 3 of 5 on statements about what recent ISA Transactions articles contain, which I could not verify from article full texts.

---

## 12. Methodology review (R1)

### Peer Review Report — Peer Reviewer 1 (Methodology)

#### Phase 1 — Criteria commitment

Process disclosure: no sprint contract, binding manifest or Target Criteria Brief was supplied, so the contract-paraphrase format of the agent definition could not be produced. I also opened the manuscript in the same tool batch as the agent definition, so the commitment below was written after seeing the manuscript and is **not paper-blind**. It records the criteria I applied, nothing more.

`criteria_binding_unavailable`

Criteria applied (theoretical/analytical article with software and retrospective support):

| Dimension | What I look for | Block trigger | Warn trigger |
|---|---|---|---|
| Model definition | Supervisor and gate semantics stated precisely enough to re-implement | A proof depends on a semantic the text does not fix | Semantics only in prose or only in code |
| Proof correctness | Each "if and only if" holds in both directions, boundary cases included | A counterexample to a stated proposition | A proof step that is true but not argued |
| Worked examples | Every number reproducible by hand | A wrong number that a claim rests on | Incomplete statement of an example |
| Software evidence | Tests exercise necessity as well as sufficiency | Tests contradict the propositions | Coverage far narrower than the wording suggests |
| Claim–evidence fit | Each empirical item supports the claim it is attached to | Evidence presented as validating a claim it cannot test | Evidence that is disclosed as non-validating but occupies core space |
| Scope statements | No sentence stronger than what is proved | Headline claim exceeds the theorem | Ambiguous quantifiers |

---

#### Manuscript Information
- **Title**: Request-Schedule Realizability under Measurement Gating, Source Expiry and Dosing Timers
- **Manuscript ID**: revision `isa-source-expiry-r5` (main_theory.tex, 25 pages; supplement 30 pages)
- **Review Date**: 2026-12-20
- **Review Round**: Round 1 (simulated panel)

#### Reviewer Information

##### Reviewer Role
Peer Reviewer 1 (Methodology)

##### Reviewer Identity
Discrete-event and timed-systems theorist.

##### Review Focus
Model assumptions, correctness and completeness of Propositions 1–4, Corollary 1 and Algorithm 1; recomputation of the worked examples; what the 45 software tests establish; whether each retrospective item supports the claim it is attached to. Literature coverage, novelty and journal fit are other seats' remit and are not assessed here.

---

#### Overall Assessment

##### Recommendation
- [ ] Accept
- [ ] Minor Revision
- [x] **Major Revision** (lower edge; no mathematical error found)
- [ ] Reject

##### Confidence Score
4 — timed supervision and finite-state scheduling arguments are core expertise; hydroponic practice is not.

##### Calibration Status
`NOT_CALIBRATED`

##### Summary Assessment
The paper characterizes which request schedules an accept/refuse measurement gate can produce through fixed persistence (p), cooldown (q) and finite source age (a), gives the boundary q ≥ max(p,a)+1, a window-feasibility recursion for a = 0, and an exact-time retained-request count. I found no mathematical error: I recomputed every worked example by hand and ran an independent exhaustive enumeration (1,310,400 schedule instances for Proposition 1, plus Corollary 1, Propositions 2–4) with zero disagreement. The analysis is correct and honestly scoped. The weaknesses are methodological rather than mathematical. The supervisor semantics, on which every proof depends, are given only in prose. The software tests check nine non-empty witnesses, all with p = 2, and never test infeasibility against an independent oracle. The window algorithm stops at a = 0 although the headline result is finite age. About half of the evidence section reports replays that the authors themselves say do not test the new results, and no documented setting is shown to satisfy the model's assumptions. "Service" in Definition 4 is not defined as a worst case, which Proposition 4 needs. All of this is repairable without new data, but the repairs (a formal model, an extended algorithm or a narrowed claim, a restructured evidence section, figures) need a second look.

---

#### What I checked, and how

**Hand recomputation (all agree with the manuscript):**
- Sec. 8 block example, p=2, q=4, a=6, T=20. (2,6,12,16): blocks {2,6},{12,16}; E₁=max(6,6)=6 ≤ min(9,8); E₂=16, min(16,20) < 20; accept {0},{10}; permanent quiescence 16 < 20 holds. (2,8,12,16): E₁=max(2,6)=6 > min(5,4), infeasible; forced request at 6. Both pass the zero-age gap test (g⋆=5, Γ={4}∪{5,…}).
- Sec. 6.2 example p=2, q=1, W₁={2,3}, W₂={4}: Γ={1}∪{4,…}; (2,4) forbidden, (3,4) allowed.
- Sec. 8 window example: gaps 7→9=2, 7→10=3 forbidden, 7→11=4 allowed; acceptance [0,3],[5,7],[9,11]; budget spans 5 and 8 (and 5, 6 for the original ticks).
- NFT substitution: p=⌈32/16⌉=2, q=⌈37.5⌉=38, ρ=1. Chamber: p=2, q=1, ρ=3, forced ticks s+2, s+3, s+4 at a=4; a < p+q for a single request.
- Table 3: ρ=3, m=6, C₆(12,3)=6, C₅(12,3)=8; every 5-window of 111001110011 has exactly three ones; gap 4→7 = 3 < 4.
- Sec. 7.2 example: C₅(8,2)=4 for both; 11000101 gives ticks 2,3,7,9 (gap 2 forbidden); 11000110 is realizable.
- Eq. (5) r_min and Eq. (6) follow from Eq. (3) by the stated substitution. Corollary 1: both directions verified algebraically.
- Counts: 70,629/116,901 = 60.4%; 33,326/102,806 = 32.4% retained; 67/84 < 68 required.

**Throwaway code (only code I ran):** `/tmp/claude-1000/s/847744434113/scratchpad/review/check.py` and `check_p0.py`. I wrote a supervisor simulator from the manuscript's prose (source valid through k+a; persistence counted from the first tick of the current demand run; request when k−since ≥ p and cooldown expired; nothing reset by a request). For each parameter set I enumerated **all** 2^(T+1) acceptance words to get the true set of producible request sequences, then compared with a criterion I coded from Eqs. (1)–(4), not from the repository.
- Proposition 1: p∈{1..4}, q∈{1..5}, a∈{0..7}, T∈{0..11}, every subset of {0..T} as candidate schedule: 1,310,400 instances, 0 mismatches.
- The repository function `realize_requests` (loaded directly from `src/aasvr/window_gate.py`, bytecode writing disabled, nothing written to the repository; no repository script, test, replay or Makefile target was run): same 1,310,400 instances, 0 mismatches; all 24,046 returned acceptance intervals reproduce the schedule in my simulator.
- Proposition 2: 163,560 non-empty instances at a=0, 0 mismatches.
- Corollary 1: 160 (p,q,a) triples, "all compatible schedules realizable for every T ≤ 11" ⇔ q ≥ max(p,a)+1 in all 160.
- Proposition 3: `window_gate` against brute force on 20,000 random window problems (p,q ≤ 4, T ≤ 9, N ≤ 4, windows of 0–4 ticks, empty windows included): 0 mismatches.
- Proposition 4: brute-force maximum over all realizable reference-tick schedules with at most B requests in any D consecutive ticks inside [1,T], for p∈{1..4}, q∈{1..3}, T∈{0..12}, D∈{1..8}, B∈{0..5}: 7,488 cases, equal to C_m(n,B) in all; the selector comparator equals C_d(n,B) in all.
- p=0 (outside the paper's domain): Eqs. (1)–(4) and Corollary 1 still hold, 327,600 instances and 40 triples.

Limits of this check: small integers only; my simulator encodes my reading of the prose model; it is evidence, not a proof.

---

#### Strengths

##### S1: The central characterization is correct in both directions
Proposition 1, Corollary 1 and Propositions 2–4 survive hand checking and exhaustive enumeration, including a=0, p=1, q=1, T < p, empty schedules, empty windows and the horizon-truncation case.
**Evidence Anchor**: `equation: Eqs. (1)–(4), (7), (11) — iff conditions`

##### S2: Horizon truncation is handled explicitly
The terminal condition uses min{E_M, T}, and the text gives the strengthened condition E_M < v_M+q for permanent quiescence. My enumeration confirms the finite-horizon form exactly.
**Evidence Anchor**: `text: Sec. 5.1 "A shorter evaluation horizon can otherwise hide a future request."`

##### S3: The block example isolates what the finite-age result adds
Two schedules with the same gap multiset, one realizable and one not, show that an adjacent-gap test is insufficient for a > 0. It is the most informative example in the paper.
**Evidence Anchor**: `text: Sec. 8 "although it has the same multiset of gaps"`

##### S4: Evidence boundaries are stated rather than blurred
Table 2 and Sec. 8 say which items are proofs, software checks and earlier replays, and that the replays do not test the new constructions. Negative findings are kept.
**Evidence Anchor**: `table: Table 2 — "Boundary" column, all seven rows`

---

#### Weaknesses

##### W1: The supervisor is defined only in prose; no transition rule appears in the article
**Problem**: Every proof depends on exact tie-breaking: source valid through k+a inclusive, persistence measured from the first tick of the demand run, maturity at k−s ≥ p, a request when "both timers permit", cooldown not reset by refusal, persistence not reset by a request, accumulation of persistence during cooldown. These are spread across Sec. 3 and one paragraph of Sec. 4. The last one (persistence accumulates during cooldown) is stated only in the code docstring of `authorize`.
**Evidence Anchor**: `absence: Sec. 4 — expected a formal update rule or automaton for demand, persistence and cooldown; checked Secs. 3, 4, 5.1 and Algorithm 1`
**Why it matters**: A reader cannot check the necessity argument of Proposition 1 without reconstructing the state machine. I could reproduce it, but only by cross-reading the code.
**Suggestion**: Add to Sec. 4 a three-line recursion (demand d_k, run start s_k, next-allowed tick c_k, request r_k) or a small timed-automaton figure, and cite it in each proof.
**Severity**: Major
**Confidence**: 5 — core expertise: timed supervision models

##### W2: The window algorithm does not cover the case the title and headline result are about
**Problem**: WindowGate and Proposition 3 require a = 0. For a > 0 the paper offers only verification of a schedule someone else chose. The chamber's documented setting is a = 4, so the algorithm applies to none of the documented positive-age settings; at the NFT settings the boundary holds and window selection is trivial.
**Evidence Anchor**: `text: Sec. 6 "For positive age, Proposition 1 checks a chosen schedule, but this window recursion is not sufficient."`
**Why it matters**: The contribution list presents block characterization (finite age) and window feasibility as parts of one result, but synthesis stops where the new theory starts.
**Suggestion**: Either (a) extend the backward recursion to a > 0 with the state (target i, tick t, first tick b of the current block): Eqs. (3), (5), (6) are local to a block and its successor, so a polynomial dynamic programme exists and needs no data; or (b) retitle Sec. 6 as an immediate-expiry special case and remove WindowGate from the abstract's main sentence.
**Severity**: Major
**Confidence**: 4 — core expertise; I have not written out the extended recursion

##### W3: The software tests are much narrower than the wording suggests, and never test infeasibility independently
**Problem**: Of the 45 tests, 22 check input validation, 12 assert that the function returns `None` (compared with nothing but the expected value typed into the test), and 11 compare a returned witness with the existing supervisor; two of those 11 are empty schedules. All non-empty cases use p = 2; q ∈ {1,4,38}; a ∈ {0,4,6}. No test shows that a schedule the code rejects is truly unproducible, so the "only if" half of every proposition is untested.
**Evidence Anchor**: `text: Sec. 8 "Forty-five deterministic functional tests cover invalid inputs, empty targets, overlapping windows, the worked examples, forced bursts and the finite-horizon boundary."`
**Why it matters**: The abstract and the fourth contribution present the conformance checks as support. Nine witnesses at one value of p support very little.
**Suggestion**: Add an exhaustive small-parameter enumeration test of the kind described above (all acceptance words against `authorize`/`hold_estimate`, both directions). It is a deterministic software check, not a new experiment, runs in seconds, and lets the text say "exhaustively for p ≤ 4, q ≤ 5, a ≤ 7, T ≤ 11". State the counts by category in Sec. 8.
**Severity**: Major
**Confidence**: 5 — I read all tests and ran the stronger check

##### W4: None of the retrospective evidence tests the propositions, and no site is shown to satisfy the model's assumptions
**Problem**: Five paragraphs of Sec. 8 (held sources, timing matches, value restriction, negative findings, replay setup) concern the earlier run-cap supervisor. The authors say so. What is missing is any statement of how often the three assumptions hold in the records: the NFT log is described only by a median interval of 16 s, and nothing reports the length of single-direction demand runs relative to p+q.
**Evidence Anchor**: `text: Sec. 8 "These counts concern injected freezes, not observed field-fault prevalence, and do not validate the new constructions."`
**Why it matters**: The theorem's only link to the sites is the substitution of three integers. Evidence that cannot bear on the claim uses about two of the nine pages that carry results.
**Suggestion**: Cut these paragraphs to one short paragraph pointing to the supplement, keeping the negative findings in one sentence. Use the space for the figures below. If the existing supplement already reports sampling-gap share or demand-run lengths, cite those numbers next to the "regular clock" and "sustained demand" assumptions; if not, say explicitly that assumption coverage on the logs is unmeasured.
**Severity**: Major
**Confidence**: 4 — I did not read every supplement table

##### W5: "Service" in Definition 4 is not defined as a worst case over histories
**Problem**: Condition 3 says the service is "the largest among all acceptance gates". On a history whose value changes at every tick a gate can see that no freeze is in progress and retain every reference request, so the per-history maximum is n, not C_m(n,B). Proposition 4 is true only for the service guaranteed on every history in H, which the proof uses.
**Evidence Anchor**: `text: Sec. 7.1 "This constant member of H bounds the guaranteed service of every gate."`
**Why it matters**: As written, Proposition 4 can be read as false. The word "exactly" in the abstract depends on this quantifier.
**Suggestion**: In Sec. 4.3 define service as the minimum over H of retained reference requests, and state Proposition 4 as "the largest guaranteed service".
**Severity**: Minor
**Confidence**: 5 — core expertise

##### W6: The block structure depends on one semantic choice whose alternative is common and is not discussed
**Problem**: Requests inside a block are q-spaced because persistence keeps accumulating during cooldown and is not reset by a request. A controller that re-evaluates demand after a lockout gives different block spacing and a different boundary.
**Evidence Anchor**: `text: Sec. 4 "A request does not reset persistence, and refusal does not reset cooldown."`
**Why it matters**: The paper presents q ≥ max(p,a)+1 as a design condition. A designer with reset-on-request firmware would apply it wrongly.
**Suggestion**: Add a remark after Corollary 1 naming the variant and stating that the condition is not claimed for it, or derive the variant's spacing.
**Severity**: Minor
**Confidence**: 4 — core expertise; I did not derive the variant

##### W7: The restriction p ≥ 1 excludes the authors' installed controller and appears unnecessary for Propositions 1–2 and Corollary 1
**Problem**: The installed controller had no persistence. The model requires p ≥ 1. In my enumeration Eqs. (1)–(4) and the boundary also hold at p = 0 (327,600 instances).
**Evidence Anchor**: `text: Sec. 8 "The positive persistence is retrospective; the archived single-reading controller did not use it."`
**Why it matters**: The result could cover the deployed configuration at no cost. Proposition 4 does need p ≥ 1 for its scoring convention.
**Suggestion**: Check the proof at p = 0 (s_j = b_j; nothing else changes) and state Propositions 1–2 and Corollary 1 for p ≥ 0, keeping p ≥ 1 for Sec. 7 only.
**Severity**: Minor
**Confidence**: 3 — enumeration evidence only; proof at p = 0 not written out

##### W8: Small gaps and incomplete statements in the proofs and examples
**Problem**: (i) The necessity proof of Proposition 1 never says that a gate, evaluated on the constant history, reduces to a fixed acceptance word; the argument relies on it. (ii) The proof of Corollary 1 does not mention the terminal condition (it follows from E_M ≤ v_M+q−1). (iii) Eq. (5) is stated for non-final blocks only; under permanent quiescence it also binds the final block. (iv) Finite realizability is horizon-dependent (for p=2, q=1, a=4 the schedule ⟨2⟩ is realizable at T=2 and not at T=3), yet Definition 2 does not say which convention is the default. (v) The Table 3 description omits the refusals at ticks 11–13.
**Evidence Anchor**: `equation: Eqs. (4), (5), (7) and the proofs of Proposition 1 and Corollary 1`
**Why it matters**: None changes a result; each costs a careful reader time.
**Suggestion**: One sentence each. For (iv), state Proposition 1 in two parts (finite horizon; permanent quiescence).
**Severity**: Minor
**Confidence**: 5 — core expertise

---

#### Detailed Comments

##### Title & Abstract
- The abstract is 118 words (limit 125). "Characterize exactly" is justified for prescribed schedules; it is not justified for windows, which are solved for a = 0 only (W2).

##### Methodology / Research Design
- Model: sound once formalized (W1). The class H makes reading values irrelevant, so every constructed gate is a time-triggered acceptance pattern. This should be said plainly in Sec. 4, because "measurement gate" suggests a decision that depends on the measurement.
- Proposition 1: correct. Necessity argument is complete apart from W8(i).
- Corollary 1: correct. The quantifier "at every horizon" is needed; the counterexample needs T ≥ p+q+1.
- Proposition 3 / Algorithm 1: correct, including overlapping and empty windows. The forward pass's choice of max R_{i+1} is valid because membership of u_i in R_i guarantees a gap of at least g⋆.
- Eq. (9) budget test: correct. The remark that a failed test does not prove infeasibility is correct and important.
- Proposition 4: correct under the guaranteed-service reading (W5).

##### Results / Findings
- All worked examples are right.
- The table of claims (Table 2) is accurate.
- No result figure exists; see the figure answer below.

##### Discussion and Conclusion
- No over-inference found. The conclusions restate the limits.

---

#### Answer to the panel question on figures

From the methodology side the author is right, and the reason is not journal convention: the three central objects (a demand episode outliving a refusal, the boundary in parameter space, the count penalty) are all easier to verify from a picture than from the inequalities, and the paper currently asks the reader to draw them. All of the following come from closed forms or worked examples already in the text. The paper is at 25 of 30 pages; W4's cut frees more than a page.

**New figures from the analytical results**

1. **Timeline of the block example** (Sec. 5.1, directly after Proposition 1; or with the example in Sec. 8). Two stacked panels on a tick axis 0–20 for p=2, q=4, a=6. Rows: accepted ticks; source-valid interval [k, k+a]; persistence build-up; cooldown bars; requests. Panel (a) ⟨2,6,12,16⟩ with acceptances at 0 and 10. Panel (b) ⟨2,8,12,16⟩ with the forced, unlisted request at tick 6 marked. This is the single most useful figure and could replace the photograph if space is short.
2. **Feasibility map of Corollary 1** (Sec. 5.2, after Eq. (7)). Axes a (horizontal) and q (vertical) for fixed p = 2, integer grid. Shade the unrestricted region q ≥ max(p,a)+1; in the restricted region colour cells by r_min from Eq. (5). Mark the NFT settings (q=38, a=0..4; use a broken or log axis) and the chamber settings (q=1, a=0 and a=4). A second small panel can show the allowed gap set Γ on a number line with the forbidden band between q and g⋆ for (p,q) = (2,1) and (2,38).
3. **Service staircase for Proposition 4** (Sec. 7.2). C_d(n,B) and C_m(n,B) against n for p=2, q=1, D=5, B=3, with the difference Π(n) as a lower strip; optionally a second panel with the asymptotic fractions B/d and B/(B+ρ) against B. Table 3 can then shrink or move to the supplement.
4. **WindowGate on the lateness example** (Sec. 6.2 or Sec. 8). Grid of targets (rows) against ticks (columns) for λ = 0, 1, 2: window cells W_i outlined, cells pruned by the backward pass hatched, selected ticks filled, acceptance intervals drawn underneath. It shows why λ = 2 is the smallest feasible allowance.
5. **Supervisor state machine** (Sec. 4), which also resolves W1.

**Existing supplement figures**

- Promote `trace_t3` (the measured EC trace in chamber trial T3 with requests under three policies and the source age). It is the only data plot that shows a held source and requests on a real record, and the main text already reports the T3 numbers. Place it with the "value restriction and run caps" paragraph, labelled as context.
- Promote or adapt `hold_timeline` (S7). It shows a held source reaching the persistence, which is the mechanism behind Eq. (5). It can be merged into figure 1 above.
- Do not promote `mc_liveness_map`, `context_gates`, `frontier_d30`, `run_cap_frontier`, `loss_prediction`, `dose_budget`, `episode_lengths` or `freeze_tradeoff`. They concern the accepted-reading frontier and the run-cap replay, a different endpoint; putting them in the main text would attach plots to claims the paper says they do not test, and `freeze_tradeoff` is exploratory.

---

#### Questions for Authors

1. Is the supervisor rule I reconstructed (request at tick k iff demand at k, k − s ≥ p with s the first tick of the current demand run, and k ≥ last request + q) exactly the analysed model? If so, please state it formally.
2. Does the proof of Proposition 1 go through at p = 0? The enumeration says the statement does.
3. Which terminal convention do you intend a designer to use by default, the finite-horizon one or permanent quiescence?
4. What fraction of the NFT log satisfies the regular-clock assumption, if an existing table already reports it?

#### Minor Issues

##### Language / consistency
- Fig. 2 caption says the system was operated for 30 days; Sec. 1 and Sec. 8 say the log covers 29.4 days.
- Symbol D is a freeze design duration in the article and a number of repeats in supplement S3; k and j also change meaning between the two files.
- The supplement reuses the labels `sec:exact` and `sec:experiments` of the article; harmless in separate builds, confusing if merged.

##### Layout
- The Declaration of Competing Interest is empty and the AI declaration is incomplete.

---

#### Criterion-Bound Judgements

Calibration status: `NOT_CALIBRATED`

| Dimension | Criterion source | Judgement | Evidence anchor(s) | Rationale | Uncertainty / scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| Originality | review_criteria_framework §1 | NOT_ASSESSED | — | Other seats' remit | — | — |
| Methodological Rigor | §1, §2.2 (argument logic, definition precision) | PARTLY_MEETS | Eqs. (1)–(4), (7), (11); Sec. 4 | Proofs correct; model not formalized (W1); algorithm stops at a = 0 (W2); Definition 4 ambiguous (W5) | Enumeration limited to small integers | Yes |
| Evidence Sufficiency | §1, §2.2 (testability) | PARTLY_MEETS | Sec. 8; Table 2; tests/test_window_gate.py | Mathematical claims proved; software support thin (W3); replays do not bear on the claims (W4) | Supplement not read in full | Yes |
| Argument Coherence | §1 | MEETS | Table 2; Sec. 9 | Claims, support and limits are traceable and consistent | — | No |
| Writing Quality | §1 | PARTLY_MEETS | Sec. 4; Sec. 8 | Precise but dense; no result figure; proofs need a formal model to follow | — | Yes (repairable) |
| Literature Integration | §1 | NOT_ASSESSED | — | Other seats' remit | — | — |
| Significance & Impact | §1 | NOT_ASSESSED | — | Other seats' remit | — | — |

Recommendation rationale: the unresolved decision-bearing criteria are Methodological Rigor (W1, W2, W5) and Evidence Sufficiency (W3, W4). All are repairable without new data or experiments. Correctness of the mathematics does not offset the gap between the finite-age headline and the zero-age algorithm, nor the thin software support; those are why the signal is Major rather than Minor.

#### Recommendation signal

**Major revision** (lower edge). Confidence 4 of 5: high for the correctness verdict (hand recomputation plus exhaustive enumeration), moderate for the judgement that W2 and W4 need re-review rather than editorial handling.

---

## 13. Domain and prior-work review (R2)

### Peer Review Report

#### Manuscript Information
- **Title**: Request-Schedule Realizability under Measurement Gating, Source Expiry and Dosing Timers
- **Manuscript ID**: none (pre-submission; source revision named in the manuscript: `isa-source-expiry-r5`)
- **Target journal**: ISA Transactions
- **Review Date**: 2026-12-20
- **Review Round**: Round 1 (simulated panel, mode `full`)
- **Files read**: `main_theory.tex` in full (531 lines; PDF is 25 pages); section/figure/table captions of `supplement_theory.tex`; the bibliography entries cited in Sec. 2; three supplement figures viewed (`hold_timeline.pdf`, `trace_t3.png`, `freeze_tradeoff.png`). The supplement body text was not read line by line.

---

#### Phase 1 — Criteria statement (disclosure)

The agent definition asks for a paper-blind pre-commitment under a sprint contract. **No sprint contract or criteria binding was supplied, and I opened the agent file and the manuscript in the same step, so the criteria below were not committed blind.** They are the criteria I applied, stated for transparency.

`criteria_binding_unavailable`

| Domain criterion | What I look for | What I treat as decision-bearing |
|---|---|---|
| Literature coverage | Timed runtime enforcement (incl. uncontrollable events, input-side/bidirectional enforcement), shields, supervisory control of timed DES, temporal constraint networks, alarm delay-timer/deadband/latch design, hold-vs-zero and data-validity work, window (weakly-hard) constraints | A whole neighbouring theory that already answers the paper's question in general form is absent |
| Framework fit | Whether the chosen formalism is the field's standard one, or is mapped onto it | Results cannot be compared with prior work because standard notions are neither used nor mapped |
| Argument accuracy | Whether statements about cited work and about the mechanism are correct | A misattributed capability or a wrong statement about prior art |
| Contribution | New result vs. routine specialization; overclaiming | The residual result is a direct instance of a published theorem |

---

#### Reviewer Information

##### Reviewer Role
Peer Reviewer 2 (Domain)

##### Reviewer Identity
Specialist in runtime enforcement, shield synthesis and alarm management (delay timers, deadbands, chattering), with working knowledge of supervisory control of discrete-event systems and temporal constraint networks.

##### Review Focus
Positioning of the residual contribution against enforcement, shielding, supervisory-control, temporal-constraint and alarm-timer literature; accuracy of domain statements; whether the result is new or a routine specialization. Proof-level methodology, journal fit and cross-disciplinary impact belong to other seats.

---

#### Overall Assessment

##### Recommendation
- [ ] Accept
- [ ] Minor Revision
- [x] **Major Revision**
- [ ] Reject

##### Confidence Score
4 — the mechanism (on-delay, hold/off-delay, lockout, input-side enforcement) is inside my area. My novelty judgement is limited by a bounded web search (listed below) and by not having full-text access to several comparison papers.

##### Calibration Status
`NOT_CALIBRATED`

##### Summary Assessment
The manuscript characterizes which request sequences a fixed three-timer supervisor (source hold of `a` ticks, persistence `p`, cooldown `q`) can emit when the only intervention is accepting or refusing each sensor reading. Proposition 1 gives block inequalities, Corollary 1 the boundary `q ≥ max(p,a)+1`, and for `a=0` a gap rule, a window recursion (WindowGate) and a retained-request count follow. I re-derived Corollary 1 and both worked examples in Sec. 8 and found no error. The positioning is unusually candid: the manuscript itself says the result is "an explicit specialization of timed enforcement". From the domain side, three things hold the paper back. First, the mechanism is the textbook cascade off-delay → on-delay → lockout, yet the paper never says so and never maps its terms onto alarm-timer or PLC vocabulary, so the readers who own this problem will not recognize it. Second, supervisory control of timed discrete-event systems — where "is this output language realizable through the controllable inputs" is the central question — is not mentioned at all. Third, the hard part of enforcement (uncontrollable plant events, here demand changes) is assumed away, and the compiled gate ignores the readings entirely. My searches found no prior statement of the specific boundary, so I do not claim it is published; I judge it a correct, small, routine specialization that needs reframing and a visual presentation before a Q1 control journal would weigh it.

---

#### Strengths

##### S1: The limits of the novelty claim are stated in the paper itself
Sec. 2 and Table 1 concede the measurement-interface architecture, reachability, windows and budgets to prior work and claim only the mapping from timer semantics to realizable blocks. This removes the usual overclaiming problem and makes the residual claim checkable.
**Evidence Anchor**: `text: Sec. 1 "Temporal constraints, backward reachability, timed enforcement and window budgets are established ideas."`

##### S2: Corollary 1 is a usable design rule
`⌊A/Δ⌋ < q` and `⌈P/Δ⌉ < q` is a one-line integration check on hold time, debounce and lockout that a practitioner can apply without a model. I verified both directions of the proof by hand.
**Evidence Anchor**: `equation: Eq. (7) — q ≥ max{p,a}+1`

##### S3: The block example shows that an adjacent-gap test is insufficient with a held source
Schedules (2,6,12,16) and (2,8,12,16) have the same gap multiset and only the first is realizable for `p=2, q=4, a=6`. I checked both against Eqs. (3)–(4). This is the one place where the finite-age result is visibly more than the `a=0` gap rule.
**Evidence Anchor**: `text: Sec. 8 "although it has the same multiset of gaps, {4,4,6}, and both schedules pass the zero-age gap test"`

##### S4: Negative and zero-effect findings are retained
The authors report that their own NFT settings lie on the unrestricted side of the boundary and keep the failed transfer and identification criteria.
**Evidence Anchor**: `text: Sec. 9 "a penalty must not be inferred where the model predicts none"`

---

#### Weaknesses

##### W1: The mechanism is never identified with standard timer blocks, so the result is invisible to its natural audience
**Problem**: A source that stays valid for `a` ticks after the last acceptance is an off-delay (hold/latch with timeout) on the "valid demand" signal; persistence is an on-delay (debounce); cooldown is a lockout / minimum re-trigger interval. The paper cites three alarm-timer papers in a single clause and then uses private terms (source, age, persistence, cooldown, freeze, service) throughout. The never-expiring source in Sec. 5.2 is a latch — the subject of the cited Kondaveeti et al. paper — and that link is not made.
**Evidence Anchor**: `text: Sec. 2 "alarm research analyzes the effects of persistence and delay timers"`
**Why it matters**: In alarm management the on-delay/off-delay pair is the standard design object, and results are stated in those terms (the cited Automatica 2025 paper has "on/off-delay timers" in its title). Without the mapping a reader cannot tell that Corollary 1 says "the lockout must exceed both the on-delay and the hold time", nor compare it with existing timer-design results. This is the main reason the contribution reads as isolated.
**Suggestion**: Add a short subsection in Sec. 3 with a three-row table (this paper's term / alarm-management term / PLC function-block term) and restate Corollary 1 and Eq. (5) (`r_min`) in those terms. Extend the Table 1 row for alarm work with what that literature does (false/missed alarm rate and detection delay under random signals) and what it does not (the set of realizable output schedules). Add Adnan, Izadi and Chen (2011) and the Wang et al. (2016) overview (both verified, see below).
**Severity**: Major
**Confidence**: 4 — core expertise: alarm delay-timer design.

##### W2: Supervisory control of timed discrete-event systems is absent, although it poses exactly this question
**Problem**: "Which request sequences can be produced by choosing accept/refuse, given that requests fire automatically when timers allow" is a controllability question: accept/refuse are controllable, the request is forced by the timers, and the tick cannot be stopped. Brandin and Wonham (1994) formalized this with forcible events and a tick event; a specification language is achievable exactly when it is controllable with respect to the plant. Neither this paper nor Ramadge–Wonham theory appears in the manuscript or the bibliography (grep of `audit_references.bib`, `main_theory.tex`, `supplement_theory.tex` for "wonham|ramadge": no hits), although "timed supervision" is a keyword.
**Evidence Anchor**: `absence: Sec. 2 and Table 1 — expected positioning against supervisory control of timed discrete-event systems; checked main_theory.tex, supplement_theory.tex, audit_references.bib`
**Why it matters**: A referee from that community will say Proposition 1 is the controllable-sublanguage computation for one small timed plant, written out in closed form. The authors can answer that — a closed form with an explicit parameter boundary is a legitimate product — but only if they raise it first. As written, the novelty paragraph compares against enforcement and constraint networks and leaves the closest general theory unaddressed.
**Suggestion**: Add one paragraph and one Table 1 row: model the supervisor as a three-clock timed plant, state that realizability of `U` is controllability of `{U}`, and say that the contribution is the elimination of the fixed-point computation into Eqs. (3)–(4) and (7). A small state diagram of the supervisor (see figure proposals) makes the mapping concrete.
**Severity**: Major
**Confidence**: 4 — adjacent core field. I verified the Brandin–Wonham bibliographic record (Crossref) and read secondary descriptions of its forcible-event/tick model; I did not access its full text.

##### W3: The uncontrollable part of the problem is assumed away, and the constructed "gate" is a time mask that ignores the readings
**Problem**: The class 𝓗 fixes one sustained executable demand, so the plant has no uncontrollable move left. Under that assumption the supervisor is a deterministic function of the accept word, and the compiled gate reads no measurement at all. Definition 1 calls the gate a causal map "from the readings", but every constructed gate is a precomputed tick set. In a working dosing loop the demand clears after a dose — that is what the cooldown waits for — so a `q`-spaced block of requests occurs only when dosing is not restoring the band.
**Evidence Anchor**: `text: Sec. 6.2 "The gate accepts at k if and only if k∈α."`
**Why it matters**: The manuscript cites Renard et al. for enforcement with uncontrollable events and then studies the case with none. The title and abstract say "measurement gating", which in sensor validation and alarm work means a decision that depends on the value. The gap between that expectation and an open-loop blanking schedule is the largest positioning risk. It also bounds significance: exact realization is impossible as soon as demand can clear on its own.
**Suggestion**: (i) In the abstract and Sec. 4, say plainly that the compiled gates are value-independent acceptance schedules. (ii) State which results survive on arbitrary histories. I expect the upper bounds do: under a compiled acceptance set, any history yields no more requests in any window than the sustained-demand history, so Eq. (10) remains a safety bound, while exact realization does not survive. Prove that monotonicity lemma or state it as a conjecture. (iii) Either treat demand changes as uncontrollable events in a two-player formulation, or list this as the first limitation rather than the fifth paragraph of Sec. 9.
**Severity**: Major
**Confidence**: 4 — core expertise: enforcement with uncontrollable events.

##### W4: The residual result is a routine specialization; the paper does not yet give a reason to value it beyond correctness
**Problem**: After the concessions in Sec. 2, what remains is: the image of the accept-word under a three-timer transducer (Prop. 1), a two-clause gap language `{q} ∪ [g⋆,∞)` (Prop. 2), a chain dynamic programme over it (Prop. 3), and a count for a run-length plus sliding-window constraint (Prop. 4). Each is a short exercise once the mechanism is drawn as an automaton. The authors' own system has zero obstruction, and no documented requirement makes any schedule mandatory.
**Evidence Anchor**: `text: Sec. 9 "Their priority and practical significance remain subject to comparison and review; formal correctness alone does not establish either."`
**Why it matters**: The paper asks the reviewer to supply the significance argument. From my searches (listed below) I found no prior statement of `q ≥ max(p,a)+1` or of the forced-burst count `r_min`, so I cannot call it published. I can say that its depth is that of a lemma in a design paper, not of a stand-alone regular article, unless it is turned into something a designer uses.
**Suggestion**: Make the design-rule reading the product: a parameter chart of the boundary with the two documented configurations placed on it, the forced-burst count as a function of hold time, and the chamber configuration (`p=2, q=1, a=4`, forced triple request) promoted from a paragraph in Sec. 8 to the lead example, since it is the only documented setting where the result bites. If the authors cannot extend beyond sustained demand, a shorter format is the honest fit; that judgement belongs to the journal-fit seat.
**Severity**: Major
**Confidence**: 3 — novelty assessed from a bounded search; absence of evidence is not proof of priority.

##### W5: Input-side enforcement for synchronous controllers is cited only through its follow-up
**Problem**: Pearce et al. (2020) is cited for the measurement-interface architecture, but the framework it builds on is not: Pinisetty et al. (2017) formalize bidirectional enforcement in which the enforcer first edits the inputs from the plant and then the controller's outputs, with policies as discrete timed automata, and they give an explicit example of a non-enforceable property. That notion of non-enforceability is the direct counterpart of this paper's "unrealizable schedule". Lanotte, Merro and Munteanu's enforcement of PLCs (arXiv:2105.10668) uses edit automata on sensor readings and actuator commands and is also not discussed.
**Evidence Anchor**: `absence: Sec. 2 para. 1 — expected the bidirectional/input-side enforcement framework underlying the cited smart-I/O work; checked main_theory.tex, audit_references.bib`
**Why it matters**: The paper's upper interface in Fig. 1 is an input enforcer restricted to one edit (replace the reading by "no new reading"); its lower interface is a suppress-only output enforcer. Saying this in the field's terms makes the comparison in Table 1 precise.
**Suggestion**: Cite Pinisetty et al. (2017) in Sec. 2 para. 1 and in the Table 1 "Smart I/O" row; state that the acceptance gate is an input-side enforcer with a single admissible edit, and that Prop. 1 characterizes its enforceable set for this controller.
**Severity**: Minor
**Confidence**: 4 — I read the first page and figure list of the 2017 paper; I read only the arXiv abstract of Lanotte et al.

##### W6: Hold-versus-zero and window-constraint literatures are missing
**Problem**: The choice `a=0` versus `a>0` is the zero-versus-hold choice studied for lossy links (Schenato 2009). The exposure budget "at most B requests in any D ticks" (Eq. 10) and the periodic witness `(1^B 0^{m−B})^∞` are window constraints of the kind formalized as weakly-hard constraints (Bernat, Burns and Llamosí 2001). The paper cites network calculus and one coding paper for windows, which are further from control practice than these two.
**Evidence Anchor**: `absence: Sec. 2 para. 2 — expected hold-versus-zero and weakly-hard window-constraint references; checked main_theory.tex, audit_references.bib`
**Why it matters**: Both are the standard references a control reviewer will reach for; citing them costs two sentences and shows the authors know where their Eq. (10) sits.
**Suggestion**: Add one sentence each in Sec. 2 para. 2, noting the differences: Schenato compares closed-loop LQ cost under random loss, whereas here refusal is a deliberate choice; weakly-hard constraints bound deadline misses, whereas here the window bounds requests and interacts with the reset gap `ρ`.
**Severity**: Minor
**Confidence**: 4 — both records verified (Crossref; White Rose repository page with abstract).

##### W7: WindowGate has no stated enforcement property, and its forward pass selects the latest admissible tick
**Problem**: When the `q`-successor is unavailable, Line 17 sets `u_{i+1} := max R_{i+1}`. Any `t ∈ R_{i+1}` with `t ≥ u_i + g⋆` would do; choosing the maximum postpones the request as far as the window allows. No property (earliest schedule, minimal total lateness, transparency when the input plan is already realizable) is stated for the returned schedule.
**Evidence Anchor**: `text: Algorithm 1, Line 17 "u_{i+1} := max R_{i+1}"`
**Why it matters**: In the enforcement work the paper cites, the output is characterized by soundness, transparency and an optimality notion, not only by existence. A reader from that field will ask which schedule is returned and why. `[FIELD-NORM UNVERIFIED]` — I am asserting the "optimality is expected" norm from my own knowledge of that literature; I did not open the Falcone or Renard full texts in this session, so the severity is held at Minor.
**Suggestion**: Replace Line 17 by `u_{i+1} := min{t ∈ R_{i+1} : t = u_i+q or t ≥ u_i+g⋆}` and add a one-line lemma that the result is the lexicographically earliest feasible schedule (greedy choice is safe because membership in `R_{i+1}` already guarantees a feasible suffix). Add the trivial transparency statement: if the earliest ticks of all windows are realizable, they are returned.
**Severity**: Minor
**Confidence**: 4 — I checked the correctness of the proposed replacement by hand, not by running code.

##### W8: The main text has no timing diagram, state diagram or parameter chart for its central result
**Problem**: The only figures are a two-row block diagram and a photograph. Proposition 1 is about intervals on a time axis (acceptance, source validity, demand episode, maturity, cooldown) and is presented in prose and inequalities only.
**Evidence Anchor**: `absence: Secs. 5–8 — expected at least one timing diagram and one parameter-region figure for Prop. 1 and Cor. 1; checked all figure environments in main_theory.tex (Fig. 1 block diagram, Fig. 2 photograph)`
**Why it matters**: Comparable papers show these. Pinisetty et al. (2017) contains an architecture figure, a timing diagram, four automaton figures including a non-enforceable example, and a results table; Bloem et al. (2020) contains a "types of shielding" figure, specification and monitor automata, a zone diagram and result plots (figure lists extracted from the PDFs I fetched). The norm is therefore grounded for the enforcement side. Core claims are unaffected, hence Minor, but this is the cheapest high-yield change available.
**Suggestion**: See "Answer to the panel's figure question" below.
**Severity**: Minor
**Confidence**: 4 — figure lists read from two fetched full texts; alarm-side papers checked by abstract only.

---

#### Answer to the panel's figure question

**What comparable papers show.** Enforcement and shield papers are figure-led even when purely formal: an architecture figure, a timing diagram of input and output words, the property or plant as a (timed) automaton, an explicit non-enforceable example, and either an overhead table or result plots (verified on Pinisetty et al. 2017 and Bloem et al. 2020, see W8). Alarm delay-timer papers work with Markov-chain diagrams and design curves; I could confirm this only from the abstract of Adnan et al. (2011), which reports Markov-process derivations checked by Monte Carlo, not from its figures. The author's instinct is right for this area: a 25-page paper with one block diagram is below what these communities publish. The remedy does not need new data.

**Supplement figures worth promoting** (there are five pages of headroom under the 30-page limit):
1. `figure/theory/diagrams/hold_timeline.pdf` (supplement Sec. S7 hold-time figure). It already draws accepted and refused samples, the source-valid bar and `t_τ + P`. It is the visual statement of "refusal cannot revoke a held source". Promote it into Sec. 3 or Sec. 5.1, relabelled in `a`, `p` ticks.
2. `figure/theory/freeze_tradeoff.png` (three panels, requests during a 30-min freeze against unmatched reference share, with "hold time < P" and "hold time ≥ P" as separate markers). It is the only existing data plot that speaks to the held-source theme and shows the trade-off the introduction describes. Promote it into Sec. 8 with its existing "exploratory" label and the sentence that it does not test the new constructions.
3. Not recommended as it stands: `trace_t3.png`. The request rows render as solid bars, so the panel conveys only the four counts that Sec. 8 already gives in text.
4. Do not promote `mc_liveness_map`, `context_gates`, `frontier_d30`, `run_cap_frontier`, `loss_prediction`, `dose_budget`, `episode_lengths`. They belong to the earlier accepted-reading frontier, which the manuscript says has a different endpoint; moving them forward would blur the claim boundary that is currently the paper's main virtue.

**New figures that can be drawn from the analytical results alone:**
- **A. Timing diagram for Proposition 1** on the Sec. 8 example (`p=2, q=4, a=6, T=20`). Two panels on a common tick axis with rows: accepted ticks, source-valid interval `[k, k+a]`, demand episode, cooldown, requests. Panel (a): schedule (2,6,12,16), accept only ticks 0 and 10. Panel (b): schedule (2,8,12,16), with the forced unlisted request at tick 6 marked. This is the single most valuable addition.
- **B. Parameter chart for Corollary 1.** Axes `p/q` and `a/q` (or `P` and `A` in seconds for given `L`, `Δ`). Shade the unrestricted square `max(p,a) ≤ q−1`; outside it, mark the band `p ≥ q` (reset-gap restriction, Eq. 8) and the staircase contours of `r_min = 1+⌊(a−p)/q⌋` (Eq. 5). Plot the documented settings as points: NFT (`p=2, q=38, a=0…4`) inside; chamber (`p=2, q=1, a=0…4`) outside with `r_min=3` at `a=4`. This turns the paper's main result into a design chart and shows at a glance why one site is unaffected and the other is not.
- **C. State diagram of the supervisor** (source valid / demand pending with persistence counter / cooldown running), with accept and refuse as controllable inputs and the request as a forced output. It serves W1 and W2 and is the figure an enforcement or DES reader looks for first.
- **D. Placement-cost curves from Eq. (12)–(13).** Staircases `C_d(n,B)` and `C_m(n,B)` against `n` for `p=2, q=1, D=5, B=3`, with the gap `Π(n)` shaded and the asymptotic slopes `B/d` and `B/(B+ρ)` annotated; optionally a small grid over `(ρ, d−B)` showing where the cost is zero. Table 3 can become a tick raster under the same axis.
- **E. Window lattice for the WindowGate example** (`W_1…W_4`, `λ ∈ {0,1,2}`): windows as columns of ticks, the backward sets `R_i` filled, the selected path drawn, and the forbidden gap band `(q, g⋆)` indicated.

Recommended set within the page limit: A, B, C, D plus the two promoted supplement figures. All of A–E are evaluations of closed-form expressions or redrawings of hand-worked examples already in the text.

---

#### Detailed Comments

##### Title & Abstract
- "Measurement gating" suggests a value-dependent validity decision; the constructed gates are value-independent schedules (W3). Say so in the abstract.
- "Source expiry" is the paper's own term; add "hold time" on first use.

##### Introduction
- The motivation (long runs of repeated readings) is a stuck-at/flatline problem. The paper then studies realizability of prescribed schedules, which no cited deployment requires. The bridge between the two is one sentence in para. 4; it needs the chamber forced-burst case as its concrete instance (W4).

##### Literature Review / Theoretical Framework
- **Coverage**: missing supervisory control of timed DES (W2), the bidirectional enforcement framework (W5), hold-versus-zero and weakly-hard constraints (W6), and alarm delay-timer/deadband design beyond the three cited items (W1).
- **Integration quality**: Sec. 2 is organized by capability and ends with a distinction table; that is better than enumeration. The alarm paragraph is enumeration only.
- **Research gap argument**: honest but not persuasive, because it defines the gap by subtraction from prior work and does not show anyone who needs the remainder.
- **Appropriateness of framework**: integer-tick interval arguments are adequate for the result. A timed-automaton or TDES model would make the result comparable with prior work at almost no cost.
- **Alternative frameworks**: controllability in TDES (general), timed games with demand as the adversary (for W3), run-length-limited sequence counting for Prop. 4 (search lead only, not verified).

##### Academic Argument Quality
- **Factual accuracy**: I found no misstatement about the cited enforcement and shield papers. The description of Bloem et al. matches the arXiv abstract I opened (pre-shield "provides a set of safe outputs"; post-shield "corrects the system's output only if necessary"). I did not verify the manuscript's descriptions of Falcone 2016, Shankar 2023, Renard 2019, Qin 2013, Stark 2023/2024 or the 2026 preprint against their texts.
- **Argument logic**: Corollary 1, Eq. (5), Eq. (6) and both Sec. 8 examples check out by hand. Proposition 1's necessity argument for blocks containing several demand episodes is terse ("Their temporal ordering nevertheless implies…"); I leave its full verification to the methodology seat.
- **Terminology**: see W1. Also "freeze" for stuck-at, and "service/loss" for retained/omitted requests, are non-standard; define against the standard terms once.

##### Contribution to the Field
- **Incremental contribution**: a closed-form realizable-schedule characterization and parameter boundary for one hold–debounce–lockout cascade under sustained demand.
- **Positioning**: accurate against enforcement and constraint networks; missing against TDES and alarm-timer design.
- **Overclaiming**: none found in the main text. The risk runs the other way: the hedging is so dense that the one usable result (Cor. 1) is hard to find.

##### Results / Findings (figures and tables only)
- Table 2 is a claims ledger, appropriate. Table 3 would read better as a raster (figure D).

##### Discussion / Conclusion
- The last paragraph of Sec. 9 hands the significance judgement to reviewers. Replace it with the design-rule statement and its scope.

##### References
- `sarwar2026hybridenforcement` is a 2026 preprint; I did not verify it. Confirm it is retrievable at submission.

---

#### Search log (what I searched, what I could open)

Queries run (WebSearch, no author names or e-mail used):
1. Pinisetty/Roop et al. "Runtime Enforcement of Cyber-Physical Systems" ACM TECS
2. Brandin Wonham "Supervisory control of timed discrete-event systems" forcible events tick
3. Schenato "To zero or to hold control inputs with lossy links?"
4. Bernat Burns Llamosí "Weakly hard real-time systems"
5. Adnan Izadi Chen "On expected detection delays for alarm systems with deadbands and delay-timers"
6. Wang Yang Chen Shah "An overview of industrial alarm systems…"
7. Novelty probe: realizable output sequences / on-delay timer / lockout timer / held last valid measurement / dosing controller / sensor validity gating
8. Novelty probe: runtime enforcement / input sanitization / sensor readings / delay timer or persistence / enforceable output language / synchronous enforcer / edit inputs only
9. Novelty probe: sensor gating / last accepted or last valid / hold timeout / persistence cooldown / realizable request schedules / timed automaton controllability / input masking
10. Vidal Fargier "Handling contingency in temporal constraint networks…"
11. Rajan Takriti "Minimum up/down polytopes of the unit commitment problem…"

Opened and read:
- Pinisetty et al. 2017 author PDF (rtsys.informatik.uni-kiel.de/~biblio/downloads/papers/tecs17emsoft.pdf): first page and figure captions; record confirmed at api.crossref.org/works/10.1145/3126500.
- Bloem et al. arXiv:2006.16688: abstract page and figure captions of the PDF.
- Lanotte, Merro, Munteanu arXiv:2105.10668: abstract page only.
- Bernat et al. 2001: eprints.whiterose.ac.uk/id/eprint/6199/ (record and abstract).
- Crossref records only (title, authors, venue, pages; no full text): Brandin & Wonham 1994 (10.1109/9.272327), Schenato 2009 (10.1109/TAC.2008.2010999), Adnan et al. 2011 (10.1016/j.jprocont.2011.06.019), Wang et al. 2016 (10.1109/TASE.2015.2464234).

Could not access: IEEE Xplore and ScienceDirect full texts (redirects not followed); the Schenato preprint PDF yielded only its cover letter page. Vidal & Fargier (1999) and Rajan & Takriti (2005) appeared consistently in search results but I did not open a record, so they are leads, not suggestions.

Outcome of the novelty probes (7–9): no source found that states the realizable-schedule set or the boundary `q ≥ max(p,a)+1` for a hold–persistence–cooldown cascade. Results were vendor timer documentation, enforcement frameworks and timed-automata supervisory synthesis. Three general-web queries are not a priority search of IEEE/IFAC/Scopus indexes.

---

#### Missing Key References

Verified (record opened this session):
- Pinisetty, Roop, Smyth, Allen, Tripakis, von Hanxleden (2017), ACM TECS 16(5s) — bidirectional enforcement, discrete timed automata, non-enforceable properties (W5).
- Brandin, Wonham (1994), IEEE TAC 39(2):329–342 — timed supervisory control with forcible events (W2).
- Adnan, Izadi, Chen (2011), J. Process Control 21(9):1318–1331 — deadbands and on/off delay timers (W1).
- Wang, Yang, Chen, Shah (2016), IEEE TASE 13(2):1045–1061 — alarm-system overview (W1).
- Schenato (2009), IEEE TAC 54(5):1093–1099 — zero versus hold (W6).
- Bernat, Burns, Llamosí (2001), IEEE Trans. Computers 50(4):308–321 — window constraints (W6).
- Lanotte, Merro, Munteanu (2021), arXiv:2105.10668 — enforcement of PLCs with edit automata (W5); preprint, journal version not checked.

Search leads only `[UNVERIFIED]` — do not cite without checking: simple temporal networks with uncertainty and their controllability notions (Vidal and Fargier); minimum up/down-time polytopes in unit commitment (Rajan and Takriti); run-length-limited sequence counting for Prop. 4; age-of-information and data-validity-interval work for the source-age semantics; the IEC 61131-3 TON/TOF function blocks and the ISA-18.2 / IEC 62682 alarm standards for the vocabulary table in W1.

~~~yaml suggested-references
- title: "Runtime Enforcement of Cyber-Physical Systems"
  authors: ["Pinisetty, S.", "Roop, P. S.", "Smyth, S.", "Allen, N.", "Tripakis, S.", "von Hanxleden, R."]
  year: "2017"
  doi: "10.1145/3126500"
  arxiv_id: null
- title: "Supervisory control of timed discrete-event systems"
  authors: ["Brandin, B. A.", "Wonham, W. M."]
  year: "1994"
  doi: "10.1109/9.272327"
  arxiv_id: null
- title: "On expected detection delays for alarm systems with deadbands and delay-timers"
  authors: ["Adnan, N. A.", "Izadi, I.", "Chen, T."]
  year: "2011"
  doi: "10.1016/j.jprocont.2011.06.019"
  arxiv_id: null
- title: "An Overview of Industrial Alarm Systems: Main Causes for Alarm Overloading, Research Status, and Open Problems"
  authors: ["Wang, J.", "Yang, F.", "Chen, T.", "Shah, S. L."]
  year: "2016"
  doi: "10.1109/TASE.2015.2464234"
  arxiv_id: null
- title: "To Zero or to Hold Control Inputs With Lossy Links?"
  authors: ["Schenato, L."]
  year: "2009"
  doi: "10.1109/TAC.2008.2010999"
  arxiv_id: null
- title: "Weakly hard real-time systems"
  authors: ["Bernat, G.", "Burns, A.", "Llamosí, A."]
  year: "2001"
  doi: "10.1109/12.919277"
  arxiv_id: null
- title: "Runtime Enforcement of Programmable Logic Controllers"
  authors: ["Lanotte, R.", "Merro, M.", "Munteanu, A."]
  year: "2021"
  doi: null
  arxiv_id: "2105.10668"
~~~

---

#### Questions for Authors
1. Under a compiled acceptance set, is the number of requests in every window on an arbitrary history (demand may clear or change direction) bounded by the number on the sustained-demand history? If yes, Eq. (10) is a safety guarantee beyond 𝓗 and should be stated as such; if no, give the counterexample.
2. The output-selection comparator lets suppressed requests advance the cooldown. In the installed pH/EC controller the ten-minute lockout started after a dose. Under that semantics, what is the comparator's schedule set, and does the placement cost in Eq. (13) grow?
3. Is there any documented controller (yours, the chamber's, or a vendor's) in which the validity check is the only available intervention point and the hold time is at least the lockout? One such case would change the significance assessment in W4.
4. Why does the forward pass take `max R_{i+1}` rather than the earliest admissible tick (W7)?

---

#### Minor Issues

##### Language / Terminology
- Sec. 4, Definition 1: "observe the onset of a fault" is a restriction on information, not on the mapping; move it to the model assumptions.
- Sec. 5.2: call the never-expiring source a latch and cite the already-listed Kondaveeti et al. paper there.
- "This paper attempts to address this challenge" (Sec. 1): state what is done.

##### Figures and Tables
- Fig. 1 caption carries a result (`a ≥ 1` held source can continue authorizing); move it to the text once figure A exists.
- Table 1: add rows for supervisory control of timed DES and for alarm on/off-delay timer design.

---

#### Criterion-Bound Judgements

Calibration status: `NOT_CALIBRATED`

| Dimension | Criterion source | Judgement | Evidence anchor(s) | Rationale | Uncertainty / scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| Originality | review_criteria_framework §1; seat remit | PARTLY_MEETS | `text: Sec. 9 "this is an explicit specialization of timed enforcement"`; `equation: Eq. (7)` | No prior statement of the boundary found, but the result is a short specialization of established theory | Bounded web search; no index search | Yes — repairable only by reframing as a design rule or extending beyond sustained demand |
| Methodological Rigor | — | NOT_ASSESSED | — | Reviewer 1's remit; I spot-checked Cor. 1 and two examples only | — | No |
| Evidence Sufficiency | — | NOT_ASSESSED | — | Outside remit | — | No |
| Argument Coherence | review_criteria_framework §1 | PARTLY_MEETS | `text: Sec. 6.2 "The gate accepts at k if and only if k∈α."` | Motivation is unreliable readings; the constructions ignore readings (W3) | none identified | Yes — repairable by rewording and one lemma |
| Writing Quality | review_criteria_framework §1 | PARTLY_MEETS | `absence: Secs. 5–8 — expected a timing diagram for Prop. 1; checked all figure environments in main_theory.tex` | Precise but private vocabulary and no visual carrier for the main result (W1, W8) | none identified | No — presentation |
| Literature Integration | review_criteria_framework §1; agent Step 1 | PARTLY_MEETS | `absence: Sec. 2 and Table 1 — expected supervisory control of timed DES; checked main_theory.tex, supplement_theory.tex, audit_references.bib` | Enforcement and constraint networks covered well; TDES absent; alarm timers named but not integrated | Seven additions verified by record, most not by full text | Yes — repairable by rewriting Sec. 2 |
| Significance & Impact | review_criteria_framework §1 | PARTLY_MEETS | `text: Sec. 9 "a penalty must not be inferred where the model predicts none"` | The authors' own system is unaffected; one documented configuration is affected | Journal-level significance is the journal-fit seat's call | Yes |

Unresolved decision-bearing criteria: Originality, Literature Integration, Argument Coherence, Significance. All four are repairable by rewriting and by figures drawn from existing analysis; none requires new data. Originality is repairable only up to the size of the result itself.

---

#### Recommendation signal

**Major Revision.**

Confidence: 4 of 5 on the positioning and missing-literature findings (W1, W2, W3, W5, W6); 3 of 5 on the novelty judgement (W4), because it rests on three general-web probes and Crossref-level access to several comparison papers, not on an index-level priority search. If the reframing in W1–W4 is not carried out, my signal would move to Reject for a regular article, on the ground that the residual result is then a correct but isolated lemma.

---

## 14. Practitioner perspective review (R3)

### Peer Review Report

#### Manuscript Information
- **Title**: Request-Schedule Realizability under Measurement Gating, Source Expiry and Dosing Timers
- **Manuscript ID**: main_theory.tex / main_theory.pdf (25 pages), revision string in text `isa-source-expiry-r5`
- **Target**: ISA Transactions
- **Review Date**: 2026-12-20
- **Review Round**: Round 1 (mode `full`)

---

#### Phase 1 note (criteria commitment)

No sprint contract, binding manifest or Target Criteria Brief was supplied to this seat, so the formal paper-blind Phase 1 card of the agent definition could not be produced: `criteria_binding_unavailable`. No venue-alignment claim is made beyond the two limits given in the brief (30 pages, 125-word abstract).

The questions this seat applied were fixed by the seat brief before the manuscript was opened; I wrote them down only afterwards, so treat them as the brief's criteria, not as an independently timestamped pre-commitment:

1. Would a dosing-controller designer use `q >= max(p,a)+1` and the feasibility test, and for what decision?
2. Do the assumptions (regular sampling, one sustained demand, empty initial state, fixed timers, accept/refuse-only gate) match PLC and embedded dosing controllers?
3. Can an instrumentation engineer read it (units, vocabulary, diagrams)?
4. What worked case, figure or procedure would make it usable?
5. Connections to alarm management, debounce, PLC timers, watchdog and stale-data handling; practical and safety implications.

---

#### Reviewer Information

##### Reviewer Role
Peer Reviewer 3 (Perspective)

##### Reviewer Identity
Practising automation engineer who designs fertigation, pH/EC dosing and gas-dosing controllers on PLC and embedded platforms. I am an outsider to timed-enforcement theory and do not referee the proofs; I spot-checked three worked examples by hand only.

##### Review Focus
Whether the results change a design decision, whether the model matches real controllers, and whether the paper can be read and applied by an instrumentation engineer. The figure question set for every seat is answered in its own section.

---

#### Overall Assessment

##### Recommendation
- [ ] Accept
- [ ] Minor Revision
- [x] **Major Revision**
- [ ] Reject

##### Confidence Score
4 for the practical and readability assessment; 2 for the mathematics (outside this seat).

Confidence is an uncertainty/scope disclosure only; it never changes consensus counts, severity, decision bearing, or arbitration.

##### Calibration Status
`NOT_CALIBRATED`

##### Summary Assessment
The paper asks which dosing-request schedules can be produced by a gate that may only accept or refuse sensor readings ahead of a fixed on-delay (persistence `p`), a lockout (cooldown `q`) and a held-value timeout (source age `a`). It gives an exact block condition (Proposition 1), the boundary `q >= max(p,a)+1` (Corollary 1), a window-feasibility routine at `a=0`, and a retained-request count. From a designer's bench, the three hand-worked examples I recomputed are correct, and one result is directly useful: a single accepted out-of-band reading with a held value commits the controller to `1+floor((a-p)/q)` doses that later refusals cannot cancel (Eq. 5). The rest is hard to use as written. No designer holds a prescribed request schedule or request windows; the headline rule is met with a wide margin by the authors' own system and by any doser whose lockout is minutes and whose debounce and stale timeout are seconds; the text is entirely in ticks with a dozen symbols and no timing diagram; and two pages of Sec. 8 report replay results that, by the paper's own statement, do not test the new results. All of this is repairable without new data: a timing diagram, a design-region plot in seconds, a short design procedure and a regime table would make the paper usable. Hence major revision.

---

#### Strengths

##### S1: The forced-burst count is an actionable hold-last-value result
Eq. (5) and the sentence before it state how many doses one accepted reading commits when the held value outlives the on-delay. I recomputed the chamber case (`p=2, q=1, a=4`): demand on `[s, s+4]`, requests at `s+2, s+3, s+4`, three doses, as stated. This is a number a designer can put next to a tank volume.
**Evidence Anchor**: `equation: Eq. (5), r_min = max{1, 1+floor((a-p)/q)}`

##### S2: The adjacent-gap check is shown to be insufficient
The pair `(2,6,12,16)` versus `(2,8,12,16)` at `p=2, q=4, a=6` has the same gaps and opposite feasibility; I confirmed both by hand (`E_1 = 6 <= 8` and `E_1 = 6 > 4`). Anyone who would have written a schedule checker on consecutive gaps learns something here.
**Evidence Anchor**: `text: Sec. 8 "The schedule (2,8,12,16) is impossible, although it has the same multiset of gaps"`

##### S3: The test is a linear scan that returns acceptance intervals
The output is a list of inclusive intervals, with no plant model and no search. That fits a PLC or microcontroller.
**Evidence Anchor**: `text: Sec. 5.1 "The criterion is a linear scan of a prescribed request sequence."`

##### S4: Claims and their limits are stated plainly
Table 2 and the Discussion say what is proved, what is only software-checked and what is not shown, including that the authors' own settings give no obstruction.
**Evidence Anchor**: `table: Table 2 — row "Physical process benefit / Deployment context only"`

---

#### Weaknesses

##### W1: No designer has the input the main results require, and no design procedure is given
**Problem**: Proposition 1, WindowGate and Proposition 4 take a prescribed request schedule, request windows, or a budget `(D,B)` as input. In a dosing loop the request times are not planned; they come out of the process through the threshold rule. The paper says the records supply no deadlines and stops there. The closest it comes to a procedure is one paragraph in Sec. 8 ("For a prescribed schedule, the designer checks Proposition 1 ...").
**Evidence Anchor**: `text: Sec. 8 "The records supply no application-required deadlines."`
**Why it matters**: Without a path from quantities a designer does hold (`P`, `L`, `A`, `Δ`, dose volume, tank volume, longest tolerable stuck-probe time) to a decision, the results will not be applied.
**Suggestion**: Add a half-page "Design procedure" (a numbered box, analytical only): (1) convert `P, L, A, Δ` to `p, q, a`; (2) test Eq. (7); (3) if it fails, compute the forced burst `r_min` (Eq. 5) and the earliest resumption (Eq. 6) and state them in seconds and in dose volume as a formula; (4) for a stuck-probe duration `D` and a tolerated dose count `B`, read the retained fraction from Proposition 4; (5) state the remedy for each failure (shorten `A`, lengthen `L`, or move the limit to the output). Follow it with one fully worked case in seconds. State up front that the schedule `U` is a design-time worst case under a stuck out-of-band reading, since that is what "sustained demand" amounts to.
**Severity**: Major
**Confidence**: 4 — core practice: dosing controller design

##### W2: The headline rule is never shown to bind in a realistic controller
**Problem**: With `P = 32 s`, `L = 600 s`, `Δ = 16 s` the authors' system has `p=2, q=38, a<=4`. Any doser with a lockout of minutes and a debounce and stale timeout of seconds satisfies Eq. (7) by an order of magnitude. The only violating case in the paper is the chamber with no cooldown (`q=1`), where a "request" is in effect one pump-on tick of a continuously driven pump.
**Evidence Anchor**: `text: Sec. 8 "This remains a zero-obstruction result, not a measured improvement or a reason to install a gate."`
**Why it matters**: A reader concludes the boundary is of no practical concern, which undercuts the paper's central result for an applications journal.
**Suggestion**: Add a short regime table, in physical units, of configurations where Eq. (7) fails or is marginal, derived by substitution only: slow sampling where `Δ` approaches `L` (battery or radio nodes reporting every 5 to 15 min against a 10 min lockout give `q` of 1 or 2); a hold-last-value timeout on communication loss that is as long as the lockout; short-lockout gas pulsing. For `q=1`, say explicitly that the result is a minimum on-run and minimum off-run constraint on a sampled pump signal (the same shape as anti-short-cycle or minimum up/down-time rules), which is how an engineer would recognise it. If the authors cannot name a realistic regime, the paper should say so and reposition Corollary 1 as a reassurance result.
**Severity**: Major
**Confidence**: 4 — core practice: timer settings in commercial and custom dosers

##### W3: The timing results have no timing diagram and no plotted region
**Problem**: The main text has a block diagram, a photograph, one algorithm and three tables. Every result is about ticks, intervals and gaps, and none is drawn. The block example and the window example are given as prose lists of tick numbers.
**Evidence Anchor**: `absence: Secs. 5-8 of the main text — expected a timing diagram of a worked example and a plot of the Eq. (7) region; checked Figs. 1-2, Algorithm 1, Tables 1-3 and the float map of all 25 PDF pages`
**Why it matters**: I had to draw the `p=2, q=4, a=6` example on paper to follow Proposition 1. Controls engineers read timer logic as timing charts. This is a readability defect, not a defect in the claims, so I rate it Minor under the severity definitions; it is nonetheless the highest-value presentation fix. Details are in "Answer to the figure question".
**Suggestion**: Add figures A to D below; there are five pages of headroom.
**Severity**: Minor
**Confidence**: 5 — reader experience

##### W4: The rule is stated only in ticks, with rounding that hides the margin
**Problem**: Eq. (7) is in `p, q, a`, defined with a ceiling for `P` and `L` and a floor for `A`. The only physical-unit statement is the sentence after the corollary, still in floor and ceiling form. The regular-clock assumption is carried by a log whose interval is described as a median.
**Evidence Anchor**: `equation: Eq. (7) and the following sentence, floor(A/Δ) < q and ceil(P/Δ) < q`
**Why it matters**: Settings are entered in seconds. Near a boundary, one sample of jitter changes `p`, `q` or `a` by one.
**Suggestion**: State a sufficient condition in seconds. For a regular clock, `L >= max(P, A) + Δ` implies Eq. (7): `ceil(L/Δ) >= ceil(P/Δ)+1` and `floor(A/Δ)+1 <= A/Δ+1 <= L/Δ`. Then add one remark on what an irregular interval does to the margin, or say explicitly that no margin is derived.
**Severity**: Minor
**Confidence**: 4 — checked the inequality by hand

##### W5: Model assumptions are listed but not mapped to real controller behaviour
**Problem**: The model fixes: empty state at tick 0, a request that does not reset the on-delay, a lockout counted from the request, one demand direction, and no other inhibitor. Real dosers restart mid-demand after a watchdog reset or power cycle, count the lockout from the end of a pulse whose length may be proportional to the error, dose pH in two directions, and always carry other inhibits (level, flow, overfeed time, daily dose limit). The Discussion lists these as outside the scope without saying which ones merely shift a parameter and which ones break the result.
**Evidence Anchor**: `text: Sec. 4 "A request does not reset persistence, and refusal does not reset cooldown. There is no other inhibitor, budget or gap reset."`
**Why it matters**: A designer cannot tell whether Eq. (7) is still safe to use on a controller that differs in one of these ways.
**Suggestion**: Add a compact table: assumption, usual counterpart in a PLC or embedded doser, and effect on Corollary 1 (unchanged / reparametrised / not covered). Some rows can be argued analytically within the model, for example a lockout that starts at the end of a fixed pulse of `w` ticks is the same model with `q+w`. Rows that cannot be argued should say "not covered".
**Severity**: Minor
**Confidence**: 4 — core practice

##### W6: The safety reading of the rule is left to the reader
**Problem**: The text says Eq. (7) is about scheduling authority, not dose safety, and elsewhere that the periodic gate is not a recommended policy. It does not say what an engineer must still install. A reader skimming the abstract and conclusions can take `q >= max(p,a)+1` for a safe-settings rule. It is not: with a stuck out-of-band probe and an accepting gate, the controller doses every `L` indefinitely whether or not Eq. (7) holds.
**Evidence Anchor**: `text: Sec. 5.2 "It concerns scheduling authority, not physical dose safety."`
**Why it matters**: Acid, base and CO2 overdosing are the real hazards of these loops; misuse of a published rule is a foreseeable consequence.
**Suggestion**: Add two sentences in Sec. 5.2 and the Conclusions: satisfying Eq. (7) does not limit dosing on a stuck reading; an independent output-side limit (overfeed timer or dose totaliser) remains necessary; the gate is not a safety function. Also state the forced burst as dose count times dose volume, as a formula, so the hold-last-value consequence is visible.
**Severity**: Minor
**Confidence**: 4 — core practice

##### W7: When the acceptance-only interface would actually be forced is not said, and "refuse" is not a primitive on real signal paths
**Problem**: The paper states that its records do not establish a mandatory acceptance-only interface, and does not name a situation that does. On an analogue or serial probe input there is no "refuse": an interposer must output something, either a held value, an in-band substitute, or a fault level that triggers the downstream controller's own bad-signal logic.
**Evidence Anchor**: `text: Sec. 1 "The records of our system and of the public sites do not establish a mandatory acceptance-only interface, crop deadlines or request budgets."`
**Why it matters**: If the designer owns the firmware, output-side limiting is simpler and strictly more capable, as Sec. 7.2 shows. The paper needs the case where that option is closed.
**Suggestion**: One paragraph in Sec. 3: the retrofit of a closed vendor doser where only the probe signal can be intercepted (the smart-I/O placement already cited). Map the model onto it: `a=0` corresponds to substituting an in-band value or a fault level at once; `a>0` to hold-last-value with a timeout; `a` infinite to hold without timeout, which the paper already shows cannot be stopped. Say that otherwise output selection is preferable.
**Severity**: Minor
**Confidence**: 3 — retrofit practice; the vendor behaviour on a fault level varies by product

##### W8: Notation load and vocabulary shut out the instrumentation reader
**Problem**: Sections 4 to 7 introduce `p, q, a, T, U, s_j, E_j, b_j, v_j, r_min, g*, Γ, ρ, d, m, C_m, Π, D, B, n` plus "source", "service", "request word" and "reference", with no notation table and no link to the terms engineers use (on-delay, lockout, hold-last-value, stale timeout). The cited alarm delay-timer work is mentioned in one clause of Related Work and never used.
**Evidence Anchor**: `absence: main text — expected a notation table with engineering equivalents; checked Secs. 3-7 and Tables 1-3`
**Why it matters**: The intended user must translate before reading.
**Suggestion**: One table: symbol, meaning, unit, engineering name, and the standard PLC element (on-delay timer for `P`, pulse or lockout timer for `L`, signal-quality watchdog for `A`). One sentence relating persistence to alarm on-delay and the reset behaviour to off-delay of zero.
**Severity**: Minor
**Confidence**: 5 — reader experience

##### W9: About two pages of Sec. 8 report results that do not bear on the paper's claims
**Problem**: The paragraphs "Results on held sources", "counts and timing matches", "value restriction and run caps" and "Negative findings" (PDF pp. 19-21) report earlier replays of a run-cap supervisor. The paper says these do not validate the new constructions. They use other objects (run cap `c`, flagged windows, matching tolerances) that the main text never defines.
**Evidence Anchor**: `text: Sec. 8 "These counts concern injected freezes, not observed field-fault prevalence, and do not validate the new constructions."`
**Why it matters**: The reader meets precise numbers (116,901 cases, 102,806 requests, RMSE 9.2495) that support nothing in Secs. 5-7, and the headings "Results on ..." for hand-worked examples add to the confusion.
**Suggestion**: Keep one paragraph of context with a pointer to Secs. S7-S8, where all of it already is. Use the space for the figures and the design procedure. Rename the hand-worked items "Worked example".
**Severity**: Minor
**Confidence**: 4 — reader experience

---

#### Answer to the figure question

The author is right, with one correction to the reasoning. The paper does not need data plots to be credible, because its claims are analytical. It needs figures because its subject is timing, and it currently asks the reader to visualise tick lists. Space is not a constraint: the PDF is 25 pages against a limit of 30.

##### Existing figures

| File | Verdict | Reason |
|---|---|---|
| `diagrams/hold_timeline.pdf` | Promote, after relabelling | The only existing drawing of a held value outliving the on-delay, which is the paper's central mechanism. It uses supplement notation (run cap `c`, "command", hold time `(c-1)Δ+A`); redraw with `a`, `p`, "request" and no run cap. Place in Sec. 3 beside Fig. 1 or at the start of Sec. 5.1. |
| `trace_t3.png` | Promote as motivation, top panel and request counts only | An EC reading at zero for about 200 min with 1,305 requests logged by the firmware is the one image that shows why anyone would gate readings. Place in Sec. 1 or Sec. 3. Caption must say it is a public-chamber record and motivation only. Drop the third panel (source age under bound rejection) or explain it; as drawn, an age of 120 s against a 40 s maximum is not self-explanatory. |
| `diagrams/system_overview.pdf` | Optional swap for the photograph | It tells an instrumentation reader more than Fig. 2 does, but it shows run cap, bound rejection and dose budget, which the main model excludes. Use only if those blocks are greyed out. Otherwise leave it in S6. |
| `diagrams/stuck_or_flat.pdf` | Leave in supplement | Illustrates the indistinguishability used in the proof of Proposition 4, but its run-cap framing belongs to S5. |
| `diagrams/fault_episodes.pdf` | Leave in supplement | Illustrates the earlier command bound, not a result of the main text. |
| `freeze_tradeoff.png` | Leave in supplement | Exploratory, seven policy families, three different y-scales, a legend too small to read at column width; none of the policies is the paper's construction. |
| `dose_budget.png`, `loss_prediction.png`, `mc_liveness_map.png`, `context_gates.png`, `frontier_d30.png`, `run_cap_frontier.png`, `episode_lengths.png` | Leave in supplement | All belong to the earlier accepted-reading frontier and replay; promoting them would contradict the paper's own statement that those studies do not test the new results. |

Fig. 2 (photograph) is duplicated in supplement Sec. S6 and can be removed from the main text.

##### New figures, drawn from the closed-form results only

**Figure A — timing chart of Proposition 1 (highest priority).** Two stacked panels for `p=2, q=4, a=6, T=20`: (a) schedule `(2,6,12,16)`, realizable; (b) schedule `(2,8,12,16)`, infeasible. x-axis: tick 0 to 20, with a secondary axis in seconds for one stated `Δ`. Rows, top to bottom: accept/refuse marker per tick; held-value validity bar `[k, k+a]`; demand bar; on-delay ramp reaching maturity at `s+p`; lockout bar of length `q` after each request; request ticks. Panel (b) marks the unlisted request forced at tick 6 in a contrasting colour. Annotate `s_j`, `b_j`, `v_j`, `E_j` on panel (a) so the figure also defines the notation. Placement: Sec. 5.1, directly after Proposition 1. The Sec. 8 paragraph "A block obstruction missed by adjacent gaps" becomes the caption.

**Figure B — design region of Corollary 1 with forced-burst contours.** x-axis: `a/q` (equivalently about `A/L`), log scale; y-axis: `p/q` (about `P/L`), log scale. Shade the square where both are below one as "acceptance adds no restriction beyond startup and lockout" (Eq. 7, with the integer boundary noted in the caption). Outside it, draw stepped contours of `r_min` from Eq. (5) for the `a > p` part and label the `p >= q` part "resumption gap `p+2` exceeds lockout" (Eq. 8). Mark two points from documented settings: the NFT replay (`p/q = 2/38`, `a/q <= 4/38`) and the chamber replay (`p/q = 2`, `a/q = 4`). Mark them as substituted settings, not measurements. Placement: Sec. 5.2 after Corollary 1. This single figure answers "does my controller care" at a glance.

**Figure C — WindowGate on the lateness example.** A tick grid for `p=2, q=1, T=11` with three small panels, `λ = 0, 1, 2`. Rows: windows `W_1..W_4` as shaded cells; surviving sets `R_i` from the backward pass as outlined cells; chosen `u_i` as filled cells; bottom row the acceptance intervals `[0,3], [5,7], [9,11]` and refused ticks 4 and 8 for `λ=2`. Panels `λ=0` and `λ=1` show where `R_3` (or `R_1`) empties. Placement: Sec. 6.2, replacing the first paragraph of "Results on a timing-window example" in Sec. 8.

**Figure D — retained requests, gate versus output selection.** Either (i) redraw Table 3 as a raster with a fourth row showing the gate's accept/refuse decisions per sample (ticks 0-4 accepted, 5 refused, 6-10 accepted), which the table omits and which is the part an implementer needs; or (ii) two staircases `C_d(n,B)` and `C_m(n,B)` against `n` for `p=2, q=1, D=5, B=3`, with the asymptotic slopes `B/d` and `B/(B+ρ)` as dashed lines. x-axis: number of reference opportunities `n`; y-axis: retained requests. Placement: Sec. 7.2. Option (i) can replace Table 3 outright.

A fifth, small option if space allows: the long-run retained fraction `B/max{d, B+ρ}` against `p` for two or three values of `q`, showing the plateau `B/d` and the knee at `p+2 = q(d-B+1)` (Eq. 12).

All of these are evaluations of stated formulas at stated parameters or drawings of hand-worked examples; none needs a replay, a simulation study or data.

##### Room within 30 pages
Figures A to D need roughly 2.5 to 3 pages; the design procedure and tables of W1, W2, W5 and W8 about 1.5. Headroom is 5 pages, and the following cuts recover about 3 more: remove Fig. 2 (duplicated in S6); reduce the four replay paragraphs and "Negative findings" of Sec. 8 to one paragraph (W9); move the third paragraph of "Existing deployment and replay setup" (flagging and matching protocol) to S8; let Figure A's caption replace the block-obstruction paragraph and Figure C the window-example paragraph; shorten Table 2 by merging its three replay rows.

---

#### Detailed Comments

##### Assumption Audit
- **Explicit assumptions** (Sec. 4, Sec. 9 para. 5): regular clock, empty initial state, one sustained executable demand, fixed `p` and `q`, no other inhibitor. Sustained demand is reasonable as a worst case, since it is what a stuck out-of-band probe produces, and that is when gating matters. The paper never says this, and it should (W1). Empty initial state is the weakest: controllers restart mid-demand (W5).
- **Implicit assumptions**: (i) a request is an instantaneous event of fixed size, whereas pulses have duration and are often proportional; (ii) "refuse" is available as an input primitive (W7); (iii) the gate is the only place a designer can intervene, which the paper disclaims but does not replace with a motivating case (W7); (iv) a tick-exact request time has meaning for a process whose mixing time is minutes. The paper partly answers (iv) with windows.
- **Paradigmatic assumptions**: the paper treats the controller as a timed automaton and the dosing plan as a specification. Practice treats dosing as feedback with protective limits. The translation between the two is the missing design procedure.

##### Cross-Disciplinary Connections
- **Parallel practice**: alarm on-delay and off-delay timers and deadbands; contact debounce; minimum on-time and off-time (anti-short-cycle) logic; signal-quality handling with hold-last-value and timeout; transmitter fault signalling on current loops. The paper's `p`, `q` and `a` are these three elements. Saying so costs one table (W8).
- **Borrowing opportunities**: alarm rationalisation documents state each timer with its purpose and consequence of failure; the same layout would suit the design procedure. Standard PLC timer blocks give a vocabulary the audience already knows.
- **Methodological borrowing**: timing charts as the primary exposition device (Figure A).

##### Practical Impact
- **Real-world application**: three usable outputs exist today: the forced-burst count (Eq. 5), the fact that an unexpiring held value cannot be stopped by refusal (Sec. 5.2), and the insufficiency of gap-only checks. The window algorithm and the retention count have no identified user until a deadline or budget source is named.
- **Implementation feasibility**: the compiler is trivial to implement. The barrier is input, not code.
- **Stakeholders**: growers and operators bear overdosing risk; the paper should not let its rule be read as protective (W6).

##### Broader Implications
- **Safety**: see W6. The hold-last-value result deserves to be stated as a caution in plain words.
- **Future directions**: unknown initial state after restart; lockout counted from pulse end; irregular sampling margin. These three would decide whether the result reaches practice.

##### Title & Abstract
- "Realizability" and "Source Expiry" will not be found by a dosing engineer searching for hold-last-value or stale data. Consider adding "held value" or "stale reading" to the keywords.
- Abstract: "the existing supervisor" is undefined at that point. The abstract never states the rule itself; `q >= max(p,a)+1` in words (lockout longer than both the on-delay and the hold time) would fit.

##### Results
- Sec. 8 headings "Results on ..." cover hand-worked examples; see W9.

##### Discussion and Conclusion
- Appropriately cautious. Missing: the two practitioner sentences of W6.

---

#### Cross-Disciplinary Reading Recommendations
- ANSI/ISA-18.2-2016, *Management of Alarm Systems for the Process Industries*. Practice context for on-delay, off-delay and deadband settings; useful for the vocabulary table. Existence confirmed on the ISA and ANSI sites.
- IEC 61131-3 (Edition 3.0, 2013), *Programmable controllers — Part 3: Programming languages*. Defines the standard on-delay, off-delay and pulse timer blocks to which `P` and `L` map. Existence confirmed through vendor documentation citing the edition; I did not open the standard itself.
- NAMUR NE 43, *Standardization of the Signal Level for the Failure Information of Digital Transmitters*. How a "bad reading" is signalled on a current loop, relevant to what "refuse" means in a retrofit (W7). Title and current edition confirmed on the NAMUR and DIN listings.

These are standards, cited for vocabulary and practice context, not as prior art for the theorems.

~~~yaml suggested-references
- title: "ANSI/ISA-18.2-2016, Management of Alarm Systems for the Process Industries"
  authors: ["International Society of Automation"]
  year: "2016"
  doi: null
  arxiv_id: null
- title: "IEC 61131-3:2013 Programmable controllers - Part 3: Programming languages"
  authors: ["International Electrotechnical Commission"]
  year: "2013"
  doi: null
  arxiv_id: null
- title: "NAMUR NE 43: Standardization of the Signal Level for the Failure Information of Digital Transmitters"
  authors: ["NAMUR"]
  year: "2021"
  doi: null
  arxiv_id: null
~~~

---

#### Questions for Authors
1. Can you name one realistic controller configuration, in seconds, in which Eq. (7) fails, other than a controller with no lockout? If not, how should a reader weigh Corollary 1?
2. Where would a designer obtain the request windows or the pair `(D, B)`? Is the intended use a worst-case check under a stuck out-of-band reading?
3. If the lockout is counted from the end of a dose pulse of fixed length, does the analysis carry over with `q` replaced by `q` plus the pulse length in ticks?
4. After a controller restart with a demand already present and an unknown lockout state, is Eq. (7) still sufficient, or is nothing claimed?

---

#### Minor Issues

##### Language / Vocabulary
- "source" for the held reading and "service" for retained requests are unfamiliar; define once against "held value" and "retained requests".
- Highlight 5 ("Reference compilers include functional checks against the existing supervisor") tells a reader nothing; replace with the rule in words.

##### Figures and Tables
- Table 3 omits the row an implementer needs: which samples are accepted and refused.
- Fig. 1 caption carries a definition (`a = floor(A/Δ)`) that appears before Sec. 4 defines `A` and `Δ`.

##### Layout
- "Declaration of Competing Interest" is an empty heading in the PDF.
- The path `src/aasvr/window_gate.py` breaks mid-word across lines on p. 16.

---

#### Criterion-Bound Judgements

Calibration status: `NOT_CALIBRATED`

| Dimension | Criterion source | Judgement | Evidence anchor(s) | Rationale | Uncertainty / scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| Originality | review_criteria_framework §1 | NOT_ASSESSED | — | Prior-art comparison belongs to Reviewer 2 | outside seat | no |
| Methodological Rigor | review_criteria_framework §1 | NOT_ASSESSED | — | Proof checking belongs to Reviewer 1; three worked examples recomputed and found consistent | spot check only | no |
| Evidence Sufficiency | review_criteria_framework §1, practical claims only | PARTLY_MEETS | `text: Sec. 8 "This remains a zero-obstruction result, not a measured improvement or a reason to install a gate."` | Analytical claims are bounded honestly; no realistic case shows the boundary binding | realistic regimes may exist that the authors can name | yes — W2 |
| Argument Coherence | review_criteria_framework §1 | PARTLY_MEETS | `text: Sec. 8 "These counts concern injected freezes, not observed field-fault prevalence, and do not validate the new constructions."` | Sec. 8 mixes results that bear on the claims with results that do not | none identified | no — repairable by cutting |
| Writing Quality | review_criteria_framework §1 | PARTLY_MEETS | `absence: Secs. 5-8 — expected a timing diagram; checked Figs. 1-2, Algorithm 1, Tables 1-3` | Precise but in ticks only, heavy notation, no timing chart, no notation table | reader-dependent | yes — W3, W8 jointly affect usability |
| Literature Integration | review_criteria_framework §1, adjacent practice only | PARTLY_MEETS | `text: Sec. 2 "alarm research analyzes the effects of persistence and delay timers"` | Alarm timers are cited in one clause and not connected to the model; PLC timer and signal-quality practice absent | systematic coverage is Reviewer 2's remit | no |
| Significance & Impact | review_criteria_framework §1 | PARTLY_MEETS | `text: Sec. 8 "The records supply no application-required deadlines."` | One actionable result (forced burst); the main results lack a user and a procedure | could change with W1 and W2 addressed | yes — W1, W2 |

The recommendation rests on W1 and W2: the significance for the journal's applied readership is not yet shown, and the paper gives no route from a designer's quantities to a decision. Both are repairable by analytical additions and rewriting, with no new data. Strengths in honesty of scope do not offset them.

---

#### Recommendation signal
**Major revision.**

**Confidence**: 4 of 5 on usability, assumption fit and readability, from practice in dosing-controller design. 2 of 5 on mathematical correctness, which I did not referee beyond recomputing three examples. I read the whole main text source, PDF pages 9-11 and 16-18 as rendered, the float map of all 25 pages, the supplement's section and caption outline, and five of the existing figures as images (`hold_timeline`, `system_overview`, `fault_episodes`, `trace_t3`, `freeze_tradeoff`, `dose_budget`); the other figures were judged from their supplement captions. I did not read the supplement body in full.

---

## 15. Devil's advocate review (DA)

### Devil's Advocate Review — "Request-Schedule Realizability under Measurement Gating, Source Expiry and Dosing Timers" (target: ISA Transactions)

Seat: Devil's Advocate, mode `full`. Reviewed: `main_theory.tex` (whole), `main_theory.pdf` page count, `highlights_theory.txt`, `cover_letter_theory.md`, structure and captions of `supplement_theory.tex`, figure inventory in `figure/theory/`.

#### Phase 1 note (pre-commitment)

The agent definition describes a paper-blind Phase 1 that runs "when invoked under a sprint contract". No sprint contract, paper-metadata block or criteria binding was supplied, so there are no contract dimensions to paraphrase or score. **Disclosure:** I opened the agent definition and the manuscript in the same step, so the plan below was written after seeing the manuscript and is not a blind commitment.

Challenge plan used (the agent file's dimensions): core thesis; cherry-picking; confirmation bias; logic chain; overgeneralization; alternative paths; stakeholder blind spots (names only); "so what?"; field-norm calibration of my own severities.

`criteria_binding_unavailable`

#### Devil's Advocate Review

##### Calibration Status
`NOT_CALIBRATED`

##### Criterion-Bound Judgements

| Dimension / criterion | Criterion source | Judgement | Evidence anchors | Rationale | Uncertainty or scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| Argument logic structure (premise → inference → conclusion) | review_criteria_framework §2.2 | PARTLY_MEETS | text: Def. 2; Prop. 1 proof; §9 ¶4 | Inside the stated model the chain is complete; I re-derived Cor. 1, eq. (5), eq. (6) and all worked examples by hand and found no error. The chain from the motivation (unreliable readings) to the theorem (reading-independent schedules) is broken (M1). | Hand check only; no mechanized proof | Yes: correctness is the paper's only asset |
| Theoretical novelty | §2.2 | PARTLY_MEETS | text: §1 "Temporal constraints, backward reachability, timed enforcement and window budgets are established ideas." | Residual claim is one specialization; the paper itself declines to assert priority (M2). | I ran no literature search (R2's remit) | Yes |
| Testability / discriminating implications | §2.2 | DOES_NOT_MEET | text: §8 NFT paragraph | The one real-timer substitution returns "no restriction"; no case is shown where the theorem changes a decision (C1). | none identified | Yes |
| Evidence sufficiency | §1 | PARTLY_MEETS | table: Table 2 (tab:evidence) | Each claim is honestly mapped to its support; the support for the central theorem is proof plus 45 selected tests (M5). | none identified | Yes |
| Counterargument handling | §2.2 | MEETS | text: §9 ¶2, ¶5–7 | The limitations are stated more candidly than in most submissions. | none identified | No: candour does not supply significance |
| Significance & impact | §1 | DOES_NOT_MEET | text: §9 last ¶ | The manuscript states that its practical significance is not established. | Venue expectation read from a search summary only | Yes |
| Conclusion conservatism | §2.1 | MEETS | text: abstract last sentence | Conclusions do not exceed the proofs. | none identified | No |

Judgements are local to each criterion and are not totalled.

##### What the manuscript does well (not manufactured)

The model is stated precisely enough to check. The finite-age block criterion (Prop. 1) is, as far as I can verify by hand, correct, and the gap-multiset example in §8 ((2,6,12,16) realizable, (2,8,12,16) not, same gaps) is a clean, non-obvious illustration. Negative findings and evidence boundaries are disclosed, and the abstract (118 words), page count (25) and highlights (≤ 79 characters) are within limits.

##### Strongest Counter-Argument

The paper proves, correctly, a theorem about a problem that it then tells us nobody is known to have. Its question is: can a component that may only accept or refuse readings reproduce a request plan fixed in advance, through timers it cannot touch? The introduction concedes that no record establishes such an interface, such a plan or such deadlines. The answer for the authors' own machine is "yes, always": cooldown is 38 ticks, persistence 2, source age at most 4, so the boundary q ≥ max(p,a)+1 holds with a factor of seven to spare. The only setting where anything binds is a replay of a public chamber with "no cooldown", where q=1 comes from a floor in the definition and a=4 from the authors' own replay configuration; there the "unavoidable burst" is the statement that an output driven by a held reading stays on until the reading expires.

Worse, the gates that the theorem constructs do not look at the measurement. A solution must issue the same requests on every history, so it is a pre-compiled accept/refuse timetable. The title says "measurement gating", the introduction says "unreliable reading", and the theorem says "duty-cycle an enable line". Physical reasoning predicts the boundary almost always holds: a cooldown exists so a dose can mix (minutes), persistence filters glitches (seconds), and nobody holds a stale reading longer than a mixing time. So the practical content is a reassurance one sentence long: keep expiry and persistence shorter than cooldown. Everything else is bookkeeping on a three-counter state machine, accompanied by 30 supplementary pages about a different, earlier study that the authors say does not test it.

##### Issue List

###### CRITICAL

| # | Dimension | Issue Description | Evidence Anchor | Confidence | Field-Norm Boundary | Evidence-Crossing Rationale |
|---|-----------|-------------------|-----------------|------------|---------------------|-----------------------------|
| C1 | So what? / Core thesis | **No instance is shown in which the result constrains or changes a design.** The premise (a mandatory accept/refuse-only interface, fixed timers, a request plan with deadlines) is declared unestablished; the authors' own system lies far inside the unrestricted region; the paper concludes that its result is "not ... a reason to install a gate". A design condition that is satisfied wherever it has been evaluated on a real timer setting, for a constraint nobody has been shown to face, does not carry a regular article. **Resolves it:** document (from literature, vendor manuals or open firmware; no experiment needed) at least one deployed or commercial controller whose expiry/persistence/cooldown violate q ≥ max(p,a)+1 *and* whose intervention point is acceptance-only; or reposition the result openly as a short no-interference certificate (Technical Note), dropping the framing of an intervention problem. I judge it fixable by revision only if such an instance exists. | text: §1 ¶4 "The records of our system and of the public sites do not establish a mandatory acceptance-only interface, crop deadlines or request budgets." and §8 "This remains a zero-obstruction result, not a measured improvement or a reason to install a gate." | 4 — control/automation reviewing; the admission is the authors' own | ISA's contributor guidance (isa.org, "Contributing to ISA Transactions") asks Analysis papers for a mathematical analysis of a practice-relevant application or methodology with explicit implications for practice. I read this through a search-result summary, not the page itself. | The manuscript itself states that neither the interface nor the timing requirement is established and that the only real-timer substitution yields no restriction; the implication for practice is therefore asserted to be empty by the authors, not merely under-argued. |

###### MAJOR

| # | Dimension | Issue Description | Evidence Anchor | Confidence | Field-Norm Boundary | Evidence-Crossing Rationale |
|---|-----------|-------------------|-----------------|------------|---------------------|-----------------------------|
| M1 | Logic chain | **The problem solved is not the problem motivated.** The introduction motivates gating by stale/repeated readings. Definition 2 requires the same requests on every history, so every solution is reading-independent: a pre-compiled timetable. The phrase "measurement gating" in the title, and "unreliable reading" in §1–§3, describe a data-driven gate that the theorem never analyses. **Resolves it:** state the theorem as what it is, the image of the map from acceptance words to request words, and say explicitly that its *necessity* half bounds any data-driven gate on each sustained-demand history while its constructions are open-loop; then either drop the unreliable-reading motivation or show one consequence for a data-driven gate (e.g. the request sequences a run-cap gate can never produce). | text: Def. 2 "The solution is an acceptance gate that, on every history in $\mathcal H$, issues exactly the requests in $U$" and §9 ¶4 "refuses readings periodically even when the sensor is healthy" | 5 — follows from the definitions | | |
| M2 | Core thesis (triviality) | **Once the model is written down the main results are close to immediate.** Demand is a union of intervals [k,k+a]; requests fire at max(s+p, last+q) and then every q. Prop. 1 is the bookkeeping of that automaton, Cor. 1 says "cooldown must exceed both persistence and source age", and WindowGate is conceded to be a specialization of backward reachability. The discussion ends by declining to assert priority or significance. A referee will quote that sentence back. **Resolves it:** identify and foreground the one consequence a competent engineer would not write down unaided (the gap-multiset example and the two-ended resumption bound, eq. (6), are the candidates), state the priority claim affirmatively after a documented comparison with timed-enforcement synthesis on this automaton, and delete the self-disqualifying sentence only if that comparison supports doing so. | text: §9 last ¶ "Their priority and practical significance remain subject to comparison and review; formal correctness alone does not establish either." | 3 — I did no literature search; triviality is a judgement | | |
| M3 | Overgeneralization / claims vs evidence | **The only binding "documented" setting is an artefact of analyst choices.** The chamber has no cooldown; q=1 is produced by the max{1,·} in the definition of q, and with q=1 a "burst of three requests" is an output held on for three ticks. The age a=4 is called "documented", but the chamber's controller is described with no source-age mechanism; it appears to be the authors' replay setting. Likewise the NFT persistence of 32 s was never installed and the non-pH/EC cooldown is "an assumption of the replay", yet the abstract says "documented hydroponic timer settings". **Resolves it:** state for each of p, q, a at each site whether it is a property of the deployed controller or a parameter of the authors' replay; change "documented" in the abstract to "replay"; say that q=1 means "no cooldown" and what a burst means in that case. | text: §8 "The chamber replay has $p=2$ and $q=1$. At its documented four-interval age, $a=4$" and "Its replay uses $P=20$~s and no cooldown." | 4 — read from the manuscript; origin of a=4 inferred, not confirmed | | |
| M4 | Cherry-picking (example selection) | **Every demonstrated obstruction uses a cooldown of 1 or 4 ticks.** The block example has q=4; the window example, the count example and Table 3 have q=1. The one real cooldown evaluated is 38 ticks and shows nothing. The paper's own definition of cooldown (time for a dose to mix) implies cooldown ≫ persistence and ≫ any sensible source age, i.e. the unrestricted side of eq. (7). The examples are therefore drawn from the region the paper's own physical account says is atypical, and the text never says so. **Resolves it:** add a short paragraph (and the feasibility-region figure proposed below) stating in seconds, not ticks, when eq. (7) can fail (L ≤ max(P, A) up to rounding), and which classes of actuator (continuous valves, on/off without lockout) plausibly sit there. | text: §3 "The \emph{cooldown} is the minimum time between two requests, which gives a dose time to mix." | 4 | | |
| M5 | Evidence sufficiency for the central theorem | **The central "if and only if" rests on a dense one-paragraph necessity proof and 45 selected test cases against the authors' own supervisor code.** Two steps are asserted, not argued: that the ordering of several demand episodes inside one block gives e_j ≥ s_j+a, and that request-free intervening episodes "cannot weaken these upper bounds". The AI declaration says AI tools helped derive and check the analysis; no independent or mechanized check is reported. I found no error by hand, but a referee has no reason to take that on trust. **Resolves it:** split the necessity proof into two lemmas (episode start of a block; end of the last episode) with the multi-episode case written out. The statement is finite and combinatorial, so an exhaustive comparison of Prop. 1 against all acceptance words for small (p,q,a,T) would settle it; whether that counts as a "software check" or a forbidden "simulation" under the authors' constraint is their call, and the lemma rewrite is needed either way. | text: §8 "These checks establish conformance on the tested cases, not an exhaustive proof or a new empirical study." | 4 — I re-derived the proposition and examples | | |
| M6 | Hidden assumption | **The timer semantics analysed belong to a supervisor the authors wrote for replay, not to a controller that ran.** The installed controller had a lockout but no persistence and no gate. "A request does not reset persistence", "refusal does not reset cooldown", "empty initial state", and "request at the first sample both timers permit" are modelling choices; §4 notes that a controller whose cooldown starts on delivered action "has different semantics and is outside this comparison". The exact boundary is exact only for these choices. **Resolves it:** show analytically how Prop. 1 and eq. (7) change under the two obvious alternatives (request resets persistence; non-empty initial cooldown), or cite one documented controller with exactly these semantics. | text: §3 "The gates and the persistence were not installed, and we evaluate them retrospectively on the log of the system." | 4 | | |
| M7 | Confirmation bias / halo evidence | **About 1.5 pages of §8 and the 30-page supplement report results the paper says do not test its theorem.** Five of the nine "Results" paragraphs (held sources, timing matches, value restriction, negative findings, deployment setup) concern the earlier replay. Large counts (121,244 samples; 116,901 cases; 102,806 requests) sit next to the theorem and lend it an empirical weight it does not have, despite the disclaimers. The identification RMSE figures have no bearing on any proposition in the main text. **Resolves it:** cut the replay material in the main text to one paragraph that points to the supplement, and use the space for the analytical figures and the expanded proof. | text: §8 "These counts concern injected freezes, not observed field-fault prevalence, and do not validate the new constructions." | 4 | | |

###### MINOR

| # | Dimension | Issue Description | Evidence Anchor | Confidence |
|---|-----------|-------------------|-----------------|------------|
| m1 | Logic chain | Definition 3 defines "service" without saying on which history; the proof silently switches to "guaranteed service" (worst case over the class). State the minimax in the definition. | text: Prop. 4 proof "This constant member of $\mathcal H$ bounds the guaranteed service of every gate." | 4 |
| m2 | Overgeneralization | The count bound is driven by the constant history, where healthy and frozen are identical. On any history with changing values a gate can tell them apart, so the bound says little about ordinary operation. §7.3 half-acknowledges this; say it next to Prop. 4. | text: §7.3 "since changing values can restart its raw run during a mature demand and shift the request ticks" | 4 |
| m3 | Hidden assumption | "Sustained demand" means doses never clear the demand within the horizon. This is plausible for small doses but is the open-loop regime; the paper should say what fraction of a real schedule it expects to fall in it, or state that it does not know. | text: §9 ¶5 "one sustained executable demand and no other inhibitor" | 3 |
| m4 | Claims vs evidence (highlights) | Highlight 5 presents unit tests as a research highlight; highlight 4 omits that WindowGate does not handle budgets or positive age. | text: highlights "Reference compilers include functional checks against the existing supervisor" | 4 |
| m5 | Internal consistency | Regular sampling is assumed, while the only log is described by a median interval; the tick conversion p=⌈32/16⌉ presumes regularity that the record is not shown to have. | text: §8 "121,244 samples over 29.4 days at a median interval of 16~s" | 4 |
| m6 | Internal consistency | Fig. 2 caption says 30 days; the text says 29.4 days. | figure: Fig. 2 caption "operated for 30 days" | 5 |
| m7 | Completeness | WindowGate's cost is not stated ("operates on the supplied finite tick sets"); give it in terms of N and window sizes. | text: §8 "the window routine operates on the supplied finite tick sets" | 4 |
| m8 | Submission readiness | Competing-interest declaration is empty and the AI declaration lacks the responsibility statement; the cover letter leaves contributions and funding blank. | absence: Declaration of Competing Interest section — expected a completed statement; checked main_theory.tex end matter and cover_letter_theory.md | 5 |
| m9 | Claims vs evidence [FIELD-NORM UNVERIFIED] | A reader of an automation journal may expect at least one closed-loop demonstration. I could not ground this as a requirement for an Analysis paper, so it is not raised above MINOR. | absence: main text results — expected any closed-loop or plant-response result; checked §8, Table 2, Table 3 and supplement section list | 2 |

##### Challenges the manuscript already answers

- *"The replays do not validate the theorem."* Answered: §8 and Table 2 say so repeatedly.
- *"The periodic gate is not a sensible policy."* Answered in §9 ¶4 ("a witness of feasibility").
- *"This is just timed enforcement."* Partly answered: §2 and Table 1 concede the precedents and narrow the claim; what is missing is an affirmative statement of what is left (M2).
- *"Equal counts do not mean equal schedules."* Answered with a counterexample in §7.2.
- *"The NFT case shows no problem."* Admitted in §8 and §9; admitting it does not remove C1.
- *"Horizon truncation hides a forced request."* Answered: the strengthened terminal condition after Prop. 1.
- *"The proofs might be wrong."* Not answered by the paper, but my hand check of Prop. 1, Cor. 1, eqs. (5)–(6), Prop. 2–4 on the worked examples found no error.

##### Ignored Alternative Explanations/Paths

1. **Intervene at the output.** The paper's own comparator (an output selector) can choose requests directly. Nothing explains why a designer who can set the source age a and knows p and q exactly would be barred from adding an output inhibit.
2. **Set the expiry.** If a is a design parameter, choosing a < q (and P < L) removes every obstruction. The theorem then reduces to a configuration rule.
3. **Off-the-shelf formal tools.** The supervisor is a small timed automaton. Timed-enforcement synthesis or a temporal-constraint solver would answer each instance; the paper makes "no comparative runtime or generality claim" and so does not show what the closed form buys.
4. **Reassurance framing.** The honest positive message is that acceptance gating costs no scheduling authority when cooldown exceeds persistence and source age. A short note built around that, with the block example as the warning case, is a different and more defensible paper.

##### Missing Stakeholder Perspectives

- Growers and agronomists (whether any dose-timing window matters).
- Controller vendors and firmware integrators (which interfaces are actually fixed).
- Runtime-enforcement / formal-methods researchers (whether the specialization is new to them).

##### Unexamined Premise

That a *request schedule* is the right object. The paper states that a request is not evidence of a delivered dose and that demand is exogenous. A theory of which request timetables are reachable, with the plant removed, cannot say whether any reachable or unreachable timetable matters; the whole compatibility question inherits that silence.

##### Observations (Non-Defects)

- Abstract 118 words, 25 pages, five highlights of 66–79 characters: within the stated limits.
- The release tag `isa-source-expiry-r5` named in the availability statement exists locally; the test file has six parametrized test functions, consistent with (but not a count of) the stated 45 cases. I did not run them.
- The candour of §9 is unusual and creditable, and it is also the source of the most quotable rejection sentences.

#### The figure question

**Position: mainly a symptom, partly a presentation gap.** There are no result plots because the central result has no empirical content: nothing was measured, simulated or replayed for Prop. 1, and nothing can be plotted from data without implying a validation that does not exist. Figures will not cure C1. But an analytical paper can and should carry analytical figures, and their absence makes a correct theorem harder to believe and to use. That part is fixable.

**Supplement figures that can honestly be promoted** (schematics, or context explicitly labelled as such):
- `diagrams/hold_timeline` — a held reading staying valid after refusals. It depicts the finite-age mechanism itself and is a schematic, not a result. Best candidate.
- `diagrams/stuck_or_flat` — indistinguishability on a constant history, the fact used in Prop. 4's proof.
- `diagrams/system_overview` — could replace or accompany the photograph; it shows which blocks were installed.
- `trace_t3` — only as a *motivation* figure in §1 or §3 ("held sources and long repeated runs occur in records"), with a caption stating that it predates and does not test Prop. 1. Borderline, because its middle panel shows replayed policies and will be read as a result.

**Not promotable:** `freeze_tradeoff`, `run_cap_frontier`, `frontier_d30`, `context_gates`, `mc_liveness_map`, `dose_budget`, `episode_lengths`, `loss_prediction`. They belong to the earlier frontier/replay study with a different endpoint; in the main text they would read as validation of the new theorem.

**New figures drawable from the analysis alone:**
1. **Tick timeline of the block obstruction** (p=2, q=4, a=6): two rows, (2,6,12,16) and (2,8,12,16), showing acceptance ticks, the demand episodes [0,6] and [10,16], listed requests and the forced unlisted request at tick 6. This is the figure the paper most needs.
2. **Feasibility region of eq. (7)**: the (p, a) plane for fixed q, or (P/L, A/L), with the boundary q = max(p,a)+1. The two sites may be marked only with labels saying "replay settings, persistence not installed" and "replay setting, no cooldown".
3. **Forced-burst staircase**: r_min = max{1, 1+⌊(a−p)/q⌋} against a, with the resumption bound (6) alongside.
4. **Gap set Γ on a number line**: allowed gap q, forbidden band (q, g⋆), allowed from g⋆ onward, for a few p.
5. **WindowGate worked example**: windows, the backward sets R_i and the chosen ticks for λ = 0, 1, 2.
6. **Count formulas**: C_m(n,B) and C_d(n,B) against n, or the asymptotic fractions B/d and B/(B+ρ) against p; Table 3 redrawn as a three-row raster.

**Tempting but misleading:**
- Any plot that puts the theorem's boundary on measured-log or replay counts (for example a bar chart of the 16,359 and 116,901 injected-freeze cases beside Prop. 1). Those counts test the earlier hold-time deadline, not this theorem.
- A synthetic pH/EC time series with gate decisions drawn to look like a measured or simulated run.
- A heat map of the "fraction of feasible schedules" obtained by sampling schedules: that is a simulation study, and its values depend on an arbitrary schedule distribution.
- "45/45 tests passed" as a results figure.
- "Acceptance gate 6 versus output selection 8" drawn as a performance bar chart; it is one hand-picked parameter set.
- The site markers on the feasibility map without the provenance labels above.

#### Recommendation signal

**Reject** in the present form as a regular article. The case weakens to **Major revision** only if the authors can document a real controller for which the boundary binds (C1), or resubmit the result as a short note with the reassurance framing.

**Confidence:** high (4/5) that the mathematics is correct as stated and that C1, M1, M3 and M4 are accurate readings of the text; moderate (3/5) on novelty/triviality (M2), since I ran no literature search; moderate on the venue expectation behind C1, which I read from a search-result summary of the ISA contributor page and not from the page itself.

**Not checked:** the supplement's propositions and tables in detail, the bibliography, the tests (not run), the blinded PDF, and prior-art claims. Risk to note: my hand check of Prop. 1 is not a substitute for the lemma-level proof asked for in M5.

Source for the venue norm: https://www.isa.org/standards-and-publications/isa-publications/isa-transactions/contributing-to-isa-transactions

---

## 16. Updated r6 evaluation and r7 computational response

**Date: 2026-12-20.** The author supplied an updated evaluation of the 30-page
`isa-finite-age-r6` manuscript. It describes three simulated reviewers, all
recommending major revision, and reports independent numerical checks. This is
not an actual journal decision. The supplied PDF/script links pointed outside
the accessible workspace; this record is based on the pasted evaluation.

The author then authorized all needed computational work but prohibited
manuscript and plot/figure changes. The r7 package is complete as supporting
research. Rows requiring manuscript changes remain **partly done**, consistent
with this tracker's definition of done. Earlier review appendices and statuses
remain historical records and are not rewritten to imply that r7 is integrated.

| ID | Updated-review concern | Status | Supporting work / remaining action |
|---|---|---|---|
| R7-01 | Practical relevance and a consequential design decision | partly done | Independent controller cases show precise age repair, irreparable schedules, terminal obligations and interface differences. Recorded-clock sensitivity is negative. A matching mandatory deployed interface and physical benefit remain unestablished. |
| R7-02 | Definition 5 conflates guaranteed and pointwise service | partly done | Correct minimax definition, proof and adaptive-history counterexample saved in R7_RETENTION_THEORY.md and R7_ALGORITHM_AND_AGE.md; manuscript definition unchanged. |
| R7-03 | Positive-age adjacent-gap claim overgeneralized | partly done | Proved exactness for 0<=a<=p with shortened witness; 614,250 checked cases per contract agree. Future proposition/text correction recorded. |
| R7-04 | WindowGate quadratic bound and compact output | partly done | Expected O(N+K²) proof and implementation-docstring correction complete; terminal input/output instructions saved. Paper pseudocode and proposition still pending. |
| R7-05 | Maximum-age endpoint coverage | partly done | Full a=0..16 sweep and every finite ceiling/successor checked. Counts 13,141/14,541 and 127/498 above seven reproduce the review. Verification table pending. |
| R7-06 | Finite-age retention extension | partly done | Complete constructive minimax proof and implementation; 682,500 cells agree. Finite-horizon caveat is material: all 25,606 terminal-suffix cells leave pending requests. Human proof review and paper integration pending. |
| R7-07 | General constraint solver comparison | partly done | Independent Boolean MILP, 312/312 resolved with zero disagreement, saved timing/size diagnostics. Scoped to one encoding and tested families; paper presentation pending. |
| R7-08 | T3 policy attribution and held-source denominator | partly done | Frozen numbers reconciled in R7_CORRECTION_LEDGER.md. 259 plain bound rejection versus 242 with A=0; 60.4% denominator116,901 versus61.8% denominator114,250. Main text unchanged. |
| R7-09 | Figures, integer age, cost trend and 640 s rounding | partly done | Exact corrections and figure plans with data paths saved. No new or altered graphics, captions or manuscript text. |
| R7-10 | Source-age repair overpromised | partly done | Distinguish finite/unbounded maximum age from impossible-at-all-ages cases; fixed design examples and instructions saved. Manuscript design procedure unchanged. |
| R7-11 | Bibliography and research-related AI disclosure | partly done | Local entries already print2024 and LaTeX ampersand correctly; remote rendering uninspected. Current policy and truthful disclosure requirements saved. No bibliography/declaration edit or author-verification claim. |
| R7-12 | Author-only submission details | needs author decision | Remain blank on the author's explicit instruction; funding, CRediT, competing interests and approvals cannot be inferred. No submission occurred. |

Primary records: `R7_RESULTS.md`, `R7_RUN_LOG.md`, `R7_CORRECTION_LEDGER.md`,
`R7_FIGURE_INSTRUCTIONS.md`, `R7_LITERATURE_AND_CLAIMS.md`, and
`results/isa_review_r7/`. The paper remains revision r6.

## 17. Record of the supplied updated review

This is a condensed record of the pasted evaluation, not a transcription of its
inaccessible eight-page PDF or checking script. It reported stronger rigor and
novelty, with practical relevance as the principal desk-rejection risk. Its
scores were explicitly editorial judgments rather than acceptance probabilities.

The substantive recommendations were:

1. Preserve the exact finite-age block theorem, universal boundary, constructive
   intervals, terminal contracts, forced bursts, maximum age and zero-persistence
   results.
2. Correct the guaranteed-service quantifier and the positive-age gap claim.
3. Strengthen WindowGate's complexity to expected quadratic time and align the
   pseudocode with compact interval output and explicit terminal input.
4. Extend maximum-age verification beyond seven and test actual endpoints.
5. Demonstrate controller-design consequences, recorded-time sensitivity,
   interface placement and comparison with a general constraint solver.
6. Correct the T3 policy attribution and the exploratory held-source percentage
   denominators.
7. Investigate the proposed finite-age retention formula, which the reviewer
   reported checking in682,500 combinations without disagreement. Numerical
   agreement alone was expressly not offered as proof.
8. Correct tick/expiry wording, placement-cost growth wording, rounded timing,
   age-repair scope, bibliography formatting and declarations; retain ISA as
   the preferred target after substantive revision.

The reviewer reported the same earlier schedule/window counts plus3,480,750
extended-age checks per contract, and finite maximum-age counts13,141/14,541
with127/498 above seven. R7 independently reproduces those age counts and
checks the proposed retention expression with separately implemented code.
No assertion about the inaccessible script's independence, completeness or
execution provenance is made. The new software evidence improves the package;
it does not convert these simulated recommendations into journal approval.

## 18. Third-round R7 review: R8 results-only response

The author supplied a new three-perspective R7 review, then authorized its
follow-up analyses while explicitly prohibiting manuscript, plot and figure
changes. This section tracks the new issues against local baseline `440a5d9`.
The supplied score of 8.7/10 and simulated minor/minor/major recommendations
are judgments from that review, not journal decisions or acceptance estimates.
Earlier sections remain historical records of their stated revisions.

The local PDF is 30 pages, whereas the review describes 31. The two requested
bibliography repairs are already present locally. The substantive interval,
trailing-zero, timing and interface wording issues remain in the current paper.

| ID | Review issue | Status | R8 evidence / remaining action |
|---|---|---|---|
| R8-01 | Acceptance endpoint presented as necessary | partly done | Executed nonunique witnesses and saved replacement wording; compiler unchanged. Paper edit deferred. |
| R8-02 | Trailing-zero exception | partly done | Finite/permanent examples and terminal argument saved. Paper edit deferred. |
| R8-03 | 25,606 terminal cases lack nonempty qualifier | partly done | Existing grid reclassified: 30,510 raw branch, 4,904 empty, 25,606 nonempty/pending; all branch labels agree. Wording deferred. |
| R8-04 | Complete zero-cost condition | partly done | Proof and focused scalar checks distinguish all-horizons equality from equality at one horizon. Paper edit deferred. |
| R8-05 | Restricted-region solver coverage | partly done | All 192 problems resolve in all three repetitions (576 calls; 288 feasible, 288 infeasible), zero disagreements/unresolved cases. Genuine multiple-block and obstructed cases, both witness checks, full inputs and timings saved. Manuscript/plot integration deferred. |
| R8-06 | 600 versus 608 seconds | partly done | Paired 12-arm run saved. Compiled gate matches 903/2,128 at 600 versus 783/2,128 at 608, with 749 versus 637 extras. Old 608 rows reproduce; nominal arms agree. Paper/figure correction deferred. |
| R8-07 | Target generation and extra-request counts | partly done | Explicit two-request `110` formula, preserved denominators and setting-specific counts saved in correction/figure instructions. |
| R8-08 | Output inhibition overgeneralized | partly done | Four executed capability cases show reference-subset limitation and incomparable arbitrary-schedule capabilities. Revised decision procedure saved. |
| R8-09 | Plausible acceptance-only engineering architecture | partly done | Proposed proxy and explicit parameter/intervention rights documented. A matching mandatory deployed interface and physical benefit remain unestablished. |
| R8-10 | Sampling-jitter bridge | partly done | Sufficient sample-index equivalence proof, exact margin calculation and 1,767,840 conformance checks (zero mismatches) saved. Assumptions, zero timers and non-necessity limitations explicit; human author review and paper integration pending. |
| R8-11 | Abstract assumptions and all-horizons boundary | partly done | Exact future-edit instructions saved; abstract unchanged. |
| R8-12 | Exploratory labels, earlier negative findings | partly done | Preservation and interpretation instructions saved; prior results unchanged. |
| R8-13 | Current README/navigation and version mismatch | done | Navigation/history updated; local 30-page metadata and already-correct references documented. Remote mirror not inspected. |
| R8-14 | AI-method and writing disclosure | partly done | Factual tool/activity/verification inventory and incomplete separate templates saved. Actual author oversight and historical exact model versions are not invented. |
| R8-15 | Competing interests, funding, CRediT and approval | needs author decision | Intentionally blank on the author's continuing instruction. No submission. |
| R8-16 | EuroGNC year and HTML entity | done | Current `.bib` and `.bbl` already contain 2024 and escaped ampersand; official proceedings checked. No bibliography edit required locally. |

The row status distinguishes completed supporting computations from a completed
paper revision. The latter is intentionally deferred. Read `R8_RESULTS.md`,
`R8_RUN_LOG.md`, `R8_CORRECTION_LEDGER.md` and `R8_FIGURE_INSTRUCTIONS.md` for
the exact values and next edits. AI-agent checks are internal assistance, not
external peer review; mathematical/software progress does not by itself close
the practical-significance objection.

## 19. R9 revision: evaluation rebuilt (2026-12-21)

Requested by the authors after a further review of the manuscript against the Au (2025) paper and
the Princeton writing guide. Files: `R9_EVALUATION_PROTOCOL.md`, `R9_RESULTS.md`.

| ID | Issue | Status | Evidence / remaining action |
|---|---|---|---|
| R9-01 | Evaluation listed checks instead of answering questions | done | Sec. 9 has one setup and four results, each with a takeaway |
| R9-02 | Backward pass never evaluated | done | Fig. 7; result is mixed and reported so (backtracking is faster on easy plans) |
| R9-03 | No evidence of how often the restriction matters | done | Fig. 8, Table S16; synthetic plans only |
| R9-04 | Recorded-clock failure had no remedy | done | Sec. 8.2, Proposition 5, Fig. 9; author check of the proof pending |
| R9-05 | Caveats repeated and placed before the contributions | done | Scope in the introduction, limits in Sec. 10 |
| R9-06 | Deployed binding case and measured dosing benefit | open | Needs evidence that the project does not have |
| R9-07 | Declarations, CRediT, AI-use statement | needs author decision | Left blank |

## 20. Review of R9: R10 results-only response (2026-12-21)

The author authorized analyses, values, plans and figure ideas using existing
data, while prohibiting manuscript and image changes. Earlier status tables
remain historical; this section supersedes their interpretations where stated.
The supplied scores and simulated reviewer decisions are not journal ratings.
Current local PDF: 29 pages; the review describes 30. See the R10 correction
ledger for the version/rendering distinction.

| ID | Review concern | Supporting-work status | Evidence / remaining action |
|---|---|---|---|
| R10-01 | Equal-lateness fixed comparator | complete | 60 arms, all 48 original rows reproduce. At 64 s fixed and elapsed serve identical 2,136-target sets with 13 extras each. Remove the feedback-causality claim in the later paper. |
| R10-02 | Proposition 5 overlapping service windows | complete; human review pending | Explicit episode ownership repairs uniqueness; counterexample and 62,344 synthetic cases saved. Frozen gate decisions unchanged. |
| R10-03 | Sampling continuation and empirical Equation 19 coverage | complete | Conservative local check certifies 1,918/2,789 transitions at 64 s, all served; 217 additional successes outside certification. Whole-record maximum gap 32,295 s prevents a global small-gap guarantee. |
| R10-04 | Output-selector overgeneralization | complete | Duplicate-window counterexample executed; require distinct increasing reference ticks. Generator-specific rounding remains valid with separated starts. |
| R10-05 | Mathematical edge qualifications | complete | Saved 0<B<d, n>0, A=a=0/P=0 exceptions and sufficient-not-necessary wording; paper deferred. |
| R10-06 | Exact Figure 8 probabilities | complete | All 104 cells solved exactly over 9^11 gap sequences per cell; five quoted ratios reproduced; rounding proof and rare positive cases saved. |
| R10-07 | Ablation and solver-count attribution | complete | Rename DFS without memoization and avoid isolated-backward-pass claim; 585 case instances versus 969 actual MILP calls reconciled, with N=32/N=64 draw shortfalls. |
| R10-08 | Overall versus sample-covered service | complete | 2,136/2,790=76.56% overall; 2,136/2,155=99.12% conditional; 635 without samples, 19 covered misses, 13 extras. Availability is only an upper bound. |
| R10-09 | Unfavorable 16 s regime | complete | Elapsed 939 served/1,201 extras; fixed 940/1,201. Interpretation and future figure instructions retain this result. |
| R10-10 | Measurement-proxy motivation and architecture | partly done | Proposed architecture and software interface conformance documented. No mandatory commercial/deployed instance or physical dosing benefit established. |
| R10-11 | Human verification and AI disclosure | needs author decision | Repaired proofs, internal technical audits and factual disclosure inventory saved; no invented human sign-off or historical model version. |
| R10-12 | Competing interests and other author fields | needs author decision | Intentionally blank under the continuing author instruction. No submission. |
| R10-13 | Bibliography, pagination, paper and figures | partly done | Local year 2024/escaped ampersand already correct. Exact future edits/data sources saved; no paper, graphic, build or remote-manuscript change. |

Primary entry: [R10_RESULTS.md](R10_RESULTS.md). Supporting details are in the
comparison, coverage and exact-result notes, correction ledger, figure
instructions, author-review record and run log. Numerical artifacts are under
`results/isa_review_r10/`; release tag `isa-review-r10-results`. Completed
supporting analyses do not mean the intentionally deferred paper edits or
human proof approval are complete. The original regular-clock contribution
survives; the newly tested comparison requires a narrower engineering claim.

## 21. Integration of R10 into revision `isa-finite-age-r11` (2026-12-21)

| ID | Status in the paper | Where |
|---|---|---|
| R10-01 | done | Sec. 8, Sec. 9 (recorded timestamps), Fig. 9, conclusions |
| R10-02, R10-03 | done; human proof check pending | Proposition 5; supplement Sec. S11 (coverage table) |
| R10-04 | done | Sec. 9 (restriction), design step 4, supplement Sec. S11 |
| R10-05 | done | Proposition 4 and the text after it; Sec. 8 |
| R10-06 | done | Fig. 7, supplement Sec. S11 |
| R10-07 | done | Sec. 9 (running time), Fig. 8, Table 1 |
| R10-08, R10-09 | done | Abstract, Sec. 9, Fig. 9 |
| R10-10 | partly done | Gateway stated as a proposed application in the introduction; no installed case |
| R10-11, R10-12 | needs author decision | Proof checks, AI disclosure and declarations |
| R10-13 | done | Rebuilt: 29 pages locally, 30 in Literati |

The authors kept the elapsed-time gate as a smaller result, kept Table 1 in the main text and chose the title
"Which Dosing Schedules Can a Measurement Gate Realize?".

## 22. Candidate real-controller case: Mycodo (2026-12-21)

Source reading of an open-source hydroponic dosing function, saved in
[BINDING_CASE_MYCODO.md](BINDING_CASE_MYCODO.md). With default settings (period 300 s, maximum age 360 s) one stored
reading can trigger two doses. Because Mycodo doses on a fixed loop, Corollary 1 does not transfer unchanged, and
frequent readings between loops remove the restriction. R10-10 stays **partly done**: the case narrows the
"no installed controller" gap and does not close it. Nothing was run and the paper is unchanged. A software test
and a bench test are described there and await the authors' decision.

## 23. Mycodo and related systems: source assessment (2026-12-22)

[MYCODO_ASSESSMENT_AND_PLAN.md](MYCODO_ASSESSMENT_AND_PLAN.md) rechecks the
finding against pinned v8.20.3. Repeated use is supported, but healthy 15 s
sampling removes the blanket scheduling obstruction. The phase-anchored loop
requires actual-spacing assumptions for the single-use age rule. Verification
can republish one original acquisition with new timestamps; reducing downstream
age alone need not prevent reuse of that acquisition. The approximate 720 s
argument is idealized, not a measured unconditional bound; zero age in the
query helper is not the paper's immediate-expiry convention.

Related Home Assistant and ESPHome sources show different downstream responses
to unavailable/invalid measurements. Reef-pi did not establish the same retained
reading mechanism. AoI and OPC UA are prior context, so timestamp preservation
itself is not claimed as novel. The proposed next step is one pinned real-code
software demonstration with fair simple-policy controls and a small fixed-slot
validity argument, using existing/synthetic timing only. R10-10 remains partly
done; no actual controller experiment, manuscript/figure edit or physical
validation has occurred in this source investigation.

## 24. Completed Mycodo software study (2026-12-22)

The author authorized the software plan following Section 23. The complete
[results](MYCODO_RESULTS.md), [run log](MYCODO_RUN_LOG.md) and
[future figure/table instructions](MYCODO_FIGURE_INSTRUCTIONS.md) are saved.
This section supersedes the earlier “nothing run” status for this candidate.
No physical trial, manuscript, graphic, old result or Literati edit occurred.

| Question | Completed evidence | Interpretation / remaining limit |
|---|---|---|
| Real software retaining measurements | Pinned Mycodo v8.20.3 function constructors/loops executed; 1,050 synthetic cases | Actual function behavior, with framework/output adapters; not installed-stack validation |
| Derived-row versus original-source freshness | Recorded clock: Verification 121 original-age >360 s requests; shorter row age 99; origin preservation 0 | Timestamp composition matters; simple origin preservation suffices for this tested age contract |
| Negative controls and timing caveats | Healthy new equal-valued acquisitions, sparse/stopped inputs, late calls, exact timer equality and zero-range behavior saved | No blanket default restriction, no automatic inference that repeated values or requests are bad |
| Database mock conformance | 20/20 cases against real isolated InfluxDB 2.7.12 using actual query/read helper | Supports tested boundaries and point identity; concurrency/async writes untested |
| Fixed-opportunity synthesis | 48/72 instances feasible; all 48 execute exactly; latest-source comparator exact in 36/72 | Distinct from the paper's persistence/cooldown model; both policies know the plan in advance |
| Proof and bounded checks | 326,592 desired schedules per contract, 200 irregular cases per contract, 288 phase/freshness cells; zero mismatches | Elementary interval bridge; human proof verification remains required |
| Missing-reading behavior | Actual `[None,None]` sentinel preserved, dosing TypeErrors recorded; initial incorrect development mock corrected before full freeze/run | Expiry may suppress requests via exceptions; do not claim graceful or error-free execution |
| Submission significance | Concrete source-grounded engineering mechanism and software evidence now available | Mandatory acceptance-only deployment, physical benefit, human review and author declarations remain open |

R10-10 is strengthened but remains **partly done**. The work does not restore
the unsupported feedback-superiority claim or replace the central paper with a
new Mycodo theorem. The next editorial step, when authorized, is a compact case
and supplementary values, not another wholesale restructuring. Declarations
remain blank under the author's standing instruction.

## 25. Documentation-only revision package (2026-12-22)

The author authorized all preparation steps while prohibiting manuscript,
figure and plot changes. [ISA_REVISION_PACKAGE/README.md](ISA_REVISION_PACKAGE/README.md)
now provides the complete package. This is a proposed revision, not a paper
edit or a journal response already sent.

| Requested step | Completed preparation | Still requires the authors / later authorization |
|---|---|---|
| Connect theory to an engineering decision | Interface mapping, decision table and three worked cases | Verify applicability to the intended architecture |
| Integrate Mycodo as the practical example | Anchored proposed introduction/results/discussion prose and precise numerical tables | Approve and insert the selected text into a later manuscript revision |
| Keep novelty focused | Exact model-specific characterization, constructive search and retention emphasized; timestamp preservation/support union not claimed as new | Human literature/priority judgment; no unquestionable novelty assertion |
| Audit all headline claims | Current R11 assumptions, denominators, terminal contracts, evidence limits and negative results mapped to artifacts | Human proof/code verification and remaining proposed wording corrections |
| Prepare revision materials separately | Six table proposals, eight CSV extracts, three optional captions, reviewer-response draft and source provenance | Any actual manuscript/graphic change or final render |
| Author verification and declarations | Detailed proof/code checkpoints, current-policy factual disclosure drafts and blank signoff fields | Actual human review, CRediT, funding, conflicts and submission approval |

The current R11 wording still overgeneralizes “two sampling intervals” as a
lateness prescription, omits retention-domain qualifications in its design
checklist and says no single gap bound covers the finite log. Proposed text
requires Proposition 5's full conditions and states the observed maximum gap
correctly. Other proposed refinements narrow causal attribution and overlapping-
window selector failure and clarify the different nominal/recorded horizons.
These are saved corrections only; the original text remains untouched.

R10-10 remains partly done: Mycodo supplies a concrete software mechanism and
checked boundaries, while mandatory installed acceptance-only authority and
physical benefit remain unestablished. R10-11/R10-12 remain author decisions.
The numerical studies and the earlier 541-test result were not rerun. The new
checks concern document references, table extraction/accounting and preservation
of 751 protected files. No submission or remote manuscript action occurred.

## 26. Integration of the Mycodo study into revision `isa-finite-age-r12` (2026-12-22)

The authors approved the plan. The prepared text of Section 25 was rewritten in the
style of the article instead of being pasted. No experiment was run or rerun.

| Block | Status | Where |
|---|---|---|
| E1 | done | Introduction: Mycodo as the example, gateway kept as a proposed application |
| E2 | done, shortened | Last contribution bullet |
| E3 | done | Sec. 9 setup and "Results on the code of a dosing controller", new Fig. 9 |
| E4, E5, E11 | done | Sec. 9: no benefit of tracking shown; no "two sampling intervals" rule; selector and running-time wording |
| E6 | done, kept short | Design steps 1, 5 and 6 |
| E7, E8 | done | Discussion, conclusions, data availability |
| E9, E10 | done | Supplement Sec. S11 |
| E12 | done | New supplement Sec. S12 with the seven policies, unfavorable cases and Proposition S7 |
| E13 | done | Mycodo cited by a footnote with the pinned commit; no bibliography change |

To stay within 30 pages, the running-time figure moved to supplement Sec. S11 (Fig. S16)
and several paragraphs were condensed. The two schedules that separate the interfaces are
now only in Table S21. The photograph, Table 1, all proofs and both failed criteria remain.

Still open: R10-10 (no installed acceptance-only gate, no measured dose), R10-11 (author check
of the AI-assisted proofs, now including Proposition S7) and R10-12 (declarations).

## 27. Assessment of the supplied R12 review (2026-12-23)

[R12_REVIEW_ASSESSMENT.md](R12_REVIEW_ASSESSMENT.md) maps the review to ten
action items. This is assessment and planning only. The simulated minor-revision
recommendation supports a focused revision, not a new paper structure or an
acceptance prediction.

The essential scientific qualification is the fixed-window recommendation:
wide acceptance can create multiple requests; the proposed timer/reset
safeguards need precise scope and saved-clock coverage checks. They must not
be confused with a service guarantee. Equal primary service/extras do not
establish identical request sequences; saved p95 latenesses differ. Interface
containment also needs the exact-reference versus unrestricted distinction.

The stronger Mycodo 48/48 versus 36/48 comparison and 26 comparator extras
already exist in S12 and can be promoted without another experiment. New age
summaries should distinguish original-acquisition thresholds from the actual
stored-row expiry rule. Exact selector probabilities are a bounded addition;
the base selector depends on all 12 random slacks. Gate equivalence and the
suggested linear compiler remain candidate research, not verified results.

References [10], [21] and [27] are already correct in the local source,
generated bibliography and PDF. The local PDF has 29 pages; the build record
documents a 30-page Literati preview, which was not inspected here. Author
verification and declarations remain pending. No manuscript, image, numerical
result, physical data or old research record was changed by this assessment.

## 28. Completed R13 results-only follow-up (2026-12-23)

The author authorized all work in Section 27, including the optional algorithm
investigation, while retaining the prohibition on paper and graphics changes.
[R13_RESULTS.md](R13_RESULTS.md) consolidates the completed results;
[R13_REVISION_NOTES.md](R13_REVISION_NOTES.md) supplies proposed prose and
numerical figure/table instructions. This is not a new manuscript revision.

| R12 item | Supporting work status | Remaining action |
|---|---|---|
| R12-01, R12-06 | Proofs and bounded checks complete; 60,600 synthetic cases, zero mismatches; all 24 saved request sequences reproduce | Human review and later integration of precisely scoped safeguards |
| R12-02 | Recounted 48/48 versus 36/48, with 26 baseline extras | Promote existing comparison into the main text when authorized |
| R12-03 | Seven-arm source/row-age and reuse extraction complete; short Verification has 129 original ages >299 s versus 99 >360 s, with zero stored-row violations | Use distinct timestamp/threshold labels in later paper/figure edits |
| R12-04, R12-08 | Replacement scope, backward-pass and abstract wording; title suggestion saved | Author choice and later manuscript integration |
| R12-05 | Exact base selector proof, eight fractions, phase DP and 67,890 direct checks complete | Human review and later exact-curve integration |
| R12-07 | Separate expected O(N+K) implementation/proof checked against exhaustive/seeded/larger domains and 585 optimization cases; faster in 264/288 runtime cases | Human proof/code approval; integrate new algorithm with its bound, not a bound-only edit |
| R12-09 | Local bibliography was already correct; artifact/version guidance saved | Final exported layout check after an authorized manuscript revision |
| R12-10 | Verification/disclosure addendum prepared | Human signoffs and author-only declarations remain blank |

At 64 s, 2,259/2,789 recorded reset intervals have samples, while the stronger
local state conditions certify 2,259 targets including the first. Those include
10 late and 120 empty outcomes; this is not a service guarantee. Both primary
policies have 2,149 requests, sharing 2,148 sample times; the other differs by 51 s.
The empirical feedback-superiority claim remains unsupported.

Source freeze 0466a52 precedes all full runs. All 640 tests and focused lint
pass. The 950-file integrity check confirms no change to the R12 paper,
graphics, old results, old source or raw observations. No new physical data,
installed controller validation or human approval is implied. Full commands,
hashes, negative outcomes and limitations are retained in the R13 run records.

## 29. Integration of R13 into revision `isa-finite-age-r13` (2026-12-23)

The authors approved the ten-step plan. No experiment was run; saved results are unchanged.

| Item | Change in the manuscript | Status |
|---|---|---|
| R12-01, R12-06 | Sec. 8 states two conditions for the fixed window gate; design step 6 requires them; Sec. S11 proves equal requests of the two gates under them and gives the log coverage, including late and missing requests | Done; author proof check open |
| R12-02 | 48/48 versus 36/48 schedules and 26 extras moved into Sec. 9 | Done |
| R12-03 | 129 requests older than 299 s added; measurement age separated from the age of the stored copy | Done |
| R12-04 | Backward-pass sentence replaced; interface containment limited to schedules outside the reference ticks | Done |
| R12-05 | Exact selector shares in Fig. 7(b), Sec. 9 and Sec. S11 with proof | Done; author proof check open |
| R12-07 | Algorithm 1, its explanation, Proposition 3 and its proof (Sec. S10) replaced by the expected O(N+K) version; the earlier version is kept as a comparison, with its 24 faster cases (Fig. S17) | Done; author proof check open |
| R12-08 | Abstract opening conditional, Mycodo named as simulated execution; title kept by the authors | Done |
| R12-10 | Declarations and human sign-off | Open, authors only |

Times of WindowGate on the random plans (Table S18) and in Table S15 and Fig. S15 are those of the
earlier version and are labelled so. Still open: no installed acceptance-only gate, no measured dose.

## 30. Final corrections after the supplied R13 review: revision `isa-finite-age-r14` (2026-12-23)

The review is AI-simulated; its scores and its own test counts were not verified here.

| Item | Action | Status |
|---|---|---|
| Algorithm 1 initialization | The set of first candidates is tested before `u_1` and `E` are computed; the code already did this | Done |
| `A<L` for the elapsed-time gate | Stated in Sec. 8 and design step 6, with the advice for `A>=L`; the gate refuses every reading when no target is left | Done |
| Mycodo age wording | Each setting is compared with its own limit | Done |
| "Doubles" | "Nearly doubles" (1,074 to 2,136) in the introduction and the highlights | Done |
| Bibliography | All 41 cited entries compared with Crossref or DataCite, or (one conference paper without a DOI) with its arXiv record. Repository: lost capitals, abbreviated author names and duplicate addresses corrected. Literati library: wrong years (Renard, Stark, Pompeo), names (Llamosi, La Rosa, Bal dit Sollier, Renard et al., Hemming et al.), titles, journal names and capitals corrected | Done |
| Threshold proof in the main text, new title | Not adopted (space; title accepted by the review) | Closed |
| Proof and code sign-off, competing interests, AI statement | Authors only | Open |

## 31. Hydroponics-first framing: revision `isa-hydroponic-r15` (2026-12-24)

The authors chose option A: keep the theorem central and ISA Transactions as the target, and
build the paper around the hydroponic problem. No experiment was run; saved results, propositions
and proofs are unchanged.

| Item | Change | Status |
|---|---|---|
| Title, abstract, keywords, highlights | Hydroponic dosing first; the abstract ends with the clock result (38.5% to 76.6%) instead of the synthetic share | Done |
| Introduction | Opens with the closed system and the 5,003 logged requests at an EC of zero | Done |
| Section 3 | New subsection and Table 1: requests caused by unreliable readings in our system, the chamber and Mycodo, from numbers already in Sec. S8 and Sec. S12 | Done |
| Results order | Mycodo, clock of our system, plans, running time, verification table (now Table 2) | Done |
| Examples | Tick examples also given in minutes or seconds | Done |
| Discussion | Settings for a hydroponic controller, significance, limitations | Done |
| Space | Selector-count details moved to Sec. S11; prose shortened; six references dropped from the article (Shafer, Kondaveeti, Stark 2023, Qin, Xu 2012, Zhou) and one added (Karimzadeh 2025) | Done |

Limits kept in the text: our own system is not a failing case; the zero readings of the chamber
were new and not held; no delivered dose or crop effect was measured. The chamber result also
appears in the companion audit manuscript, so the cover letter discloses the overlap; the authors
must confirm that paragraph. Author-only declarations and proof checks remain open.

## 32. Corrections after the supplied R15 review: revision `isa-hydroponic-r16` (2026-12-26)

The review is AI-simulated. Its numbers were compared with saved results before use; its verification
table repeats our own check counts and is not independent evidence. No experiment was run.

| Item | Action | Status |
|---|---|---|
| 5,003 requests "at an EC of exactly zero" | Error of r15 confirmed: the count covers all flagged readings, and saved rates give about 4,897 bound readings. Text, Table 1 and cover letter corrected. The exact count at zero needs a recount of the stored log | Done; recount open |
| Short episodes and persistence | Replaced by the replay result (125 to 0) and what it depends on | Done |
| Requests after the horizon | Stated in Sec. 7.3 with the request at tick 18 | Done |
| Missed second targets | Cause corrected: the source accepted by the compiled gate expires at the target at the latest. A late first request is not needed; 41 second targets with a sample in time were missed although the first was not served | Done |
| Abstract | Both gates, 2,790 targets, 13 versus 83 extra requests; 125 words | Done |
| T3 with and without a cooldown | 4,953 to 96, reported with the fall of all requests (107,937 to 1,895), so the flagged share did not fall (4.6% and 5.1%). The review omitted this | Done |
| Held-reading share | 60.4% overall, 59.8% without the simulated pH rule | Done |
| Propositions 4 and 5 in the design steps, freeze budget, 584 s, requests versus doses, Mycodo 299 s | Qualified as suggested | Done |
| Competing interests, AI statement, proof and code sign-off | Authors only | Open |
| Companion audit manuscript | Its abstract states that up to 4.5% of requests occurred at exactly zero, which had the same error | Done on 2026-12-26 at the authors' request; both audit PDFs rebuilt |

## 33. Final wording pass after the supplied R16 review: revision `isa-hydroponic-r17` (2026-12-26)

The review is AI-simulated; its scores and check counts are not outside verification. No experiment was run.

| Item | Action | Status |
|---|---|---|
| Proposition 5 "need" | Now stated as sufficient (Sec. 10, step 6) | Done |
| Compiled baseline (38.5%) | Named as the earliest-ending gate; compiled gates with a longer acceptance are possible and were not tested | Done; optional future comparison |
| Terminal burst | Limited to `n>0`, `0<B<d` | Done |
| Timer change | Check that the planned schedule stays timer-compatible | Done |
| Table 1, Sec. 3.2 | "Associated with" in place of "caused by"; sampling intervals | Done |
| pH baseline, 83 extra requests | Stated in the text | Done |
| AI use in the methods | Commented draft with blanks at the end of the supplement source | Open, authors |
| Competing interests, AI declaration, proof checks, cover-letter overlap paragraph | Authors only | Open |

## 34. Colour in the figures: revision `isa-hydroponic-r18` (2026-12-26)

Requested by the authors; not a response to a review. No experiment was run and no plotted value changed.

| Item | Action | Status |
|---|---|---|
| Colour system | Blue readings, amber valid held source and windows, purple requests and our gate, red unlisted requests and too old readings, teal output selector, orange other comparisons. Set in `scripts/89_isa_panel_figures.py`, `scripts/79_gate_theory_report.py` and `figure/theory/diagrams/preamble.tex` | Done |
| Main figures | Figs. 1 and 3 to 9 recoloured, Fig. 2 labelled; heatmap of the forced requests in Fig. 4; areas in Figs. 6 and 8 | Done |
| Supplement | All plots and four diagrams recoloured | Done |
| Checks | Drawing commands of the nine older plots identical apart from colour; afterwards two of them got a marker per series. Positions of the analytical figures unchanged. Simulated colour-blind separation and grey rendering checked | Done |
