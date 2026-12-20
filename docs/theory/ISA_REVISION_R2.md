# ISA analytical manuscript: publication revision

Completed 2026-12-20 against the findings in
[ISA_PUBLICATION_REVIEW.md](ISA_PUBLICATION_REVIEW.md). Revision tag:
`isa-request-frontier-r2`. The reviewed baseline remains available at
`isa-request-frontier-r1`.

**Status: substantive revision completed; author-review draft, not submitted.**
The paper now presents a compact analytical contribution. This revision does
not establish a deployment benefit or settle whether the specialized result
meets ISA Transactions' significance threshold.

## Revised package

| Artifact | Location | Size |
|---|---|---|
| Author manuscript | [PDF](../../Paper%20Files/main_theory.pdf), [source](../../Paper%20Files/main_theory.tex) | 14 pages |
| Blinded manuscript | [PDF](../../Paper%20Files/main_theory_blinded.pdf) | 14 pages |
| Supplement | [PDF](../../Paper%20Files/supplement_theory.pdf), [source](../../Paper%20Files/supplement_theory.tex) | 30 pages |
| Separate title page | [PDF](../../Paper%20Files/title_page_theory.pdf) | 1 page; author facts still pending |
| Matching cover letter | [Draft](../../Paper%20Files/cover_letter_theory.md) | Not sent; declarations require author confirmation |
| Highlights | [Text](../../Paper%20Files/highlights_theory.txt) | Five, each at most 78 characters |

The title is **Request-Schedule Realizability through Measurement Gating before
Persistence and Cooldown**. The abstract is 114 words. The author article was
29 pages before this revision. The older apparatus, bounds, protocol and full
results remain in the supplement rather than being discarded.

## Response to the six review findings

| Finding | Implemented response |
|---|---|
| Engineering meaning of exact timing | Introduction and Section 3 define an analytical schedule-compatibility contract. Shifted requests may still be useful physically. The downstream comparator retains its nominal generator clock, including suppressed outputs. No immutable hardware or crop timing requirement is invented. |
| Narrow originality | Section 2 credits measurement-interface enforcement (Smart I/O), bounded-memory event retention (TIME 2023), and joint window/minimum-off constraints (Stark 2023/2024). The claimed result is the exact timer-to-schedule mapping and its derived counting consequence. No “first” claim is made. |
| Central result versus replay architecture | Section 4 begins the main result on page 5. Section 5 contains the existing analytical example and zero-penalty NFT/conditional chamber substitutions. The main evidence table separates proofs from replay. Supplement S6 explicitly distinguishes its run-cap supervisor from the periodic construction; S7 preserves the old bounds and S8 the full replay account. |
| Timing overstatements | Supplement S8 now states that episode duration alone is insufficient: demand initialization, timestamps and cooldown state matter. Failure of the sufficient hold-time rule no longer implies a request. Main Section 6 distinguishes the nominal regular-clock formula from the recorded-time deadline used to classify the existing cases. |
| Indistinguishability inputs | Supplement S5 requires identical sampling times and initial gate state, with coupled randomness for pathwise equality. The statement, proof and explanatory caption now agree. |
| Excitation interpretation | Supplement S2 and S8, and main Section 6, report six-of-eight consistency rather than causal explanation. Orthogonality need not hold under feedback. The rejected hypothesis and failed plant-model validation remain explicit. |

The central proposition statements and constructive proofs were preserved.
Their numbering is now Propositions 1 and 2. The new diagram distinguishes
upstream acceptance from nominal-clock output selection. Reacceptance after
refusal restarts persistence; consecutive accepted samples do not.

## Evidence preservation

The main retrospective section retains three examples: held-source requests,
request-count versus timing-match disagreement, and the chamber T3 comparison
where a run cap adds no within-window reduction to bound rejection with zero
age while suppressing about two thirds of outside-window requests. It keeps
the 67/84 transfer result, rejected six-of-eight excitation interpretation and
failed identification result visible. The full protocol, all earlier displayed
results and qualifications are preserved in the supplement.

No new data collection, simulation, replay, numerical sweep, bootstrap,
parameter tuning, plant fitting or controller implementation was performed.
No tracked files in `data/`, `results/`, `src/`, `scripts/` or `configs/` changed.
The audit manuscript and user-supplied untracked files were left untouched.
The three bibliography additions change no historical result.

## Verification

- Built the article, blinded article, supplement and title page in the existing
  pinned TeX Docker image. No research pipeline was run.
- Checked both central proposition/proof blocks against the previous source
  before adding layout-only wrappers to keep statements together.
- A separate AI-assisted consistency pass checked the six findings, preserved
  numbers and local dependencies. It caught and corrected the row-agreement
  denominator, recorded-time classification wording and diagram reset wording.
  This was an internal check, not external peer review.
- Final LaTeX logs contain no undefined references/citations or overfull boxes.
  Extracted PDF text has no missing-reference markers.
- Checked the blinded PDF for author names, affiliations, email and the
  identifying repository URL. An unrelated bibliography author's shared
  surname was examined and retained as a normal citation.
- Inspected page contact sheets and enlarged the changed diagram, theorem,
  tables and front matter. Rebuilt after the layout corrections.
- Confirmed the 114-word abstract and highlight lengths of 73, 66, 78, 73 and
  74 characters, excluding bullet markers. Checked whitespace and file scope.

The old `manuscript/` scaffold is now explicitly marked historical and points
to the current theory package, preventing its AASVR cover letter from being
mistaken for the new submission material.

## Remaining author and publication decisions

The project does not supply confirmed CRediT roles, funding, acknowledgements,
complete postal affiliations or institutional emails for every author. These
were requested during the revision and were not inferred. Author approval and
exclusive-submission declarations also remain to be confirmed before using the
cover letter or submission portal.

The exact-time requirement is now honestly stated as an analytical contract,
not an empirically established deployment need. The nominal NFT case remains
a zero-penalty boundary case. The periodic construction remains unevaluated.
These limits cannot be removed through editing.

Literature checking was targeted. The Smart I/O original full article remains
unavailable; the architectural comparison is supported by its abstract and
authors' associated toolchain. No exhaustive priority or acceptance claim is
made. ISA Transactions remains the intended venue for this analytical draft,
with originality and engineering significance subject to author and editorial
judgment. No submission or external contact occurred.
