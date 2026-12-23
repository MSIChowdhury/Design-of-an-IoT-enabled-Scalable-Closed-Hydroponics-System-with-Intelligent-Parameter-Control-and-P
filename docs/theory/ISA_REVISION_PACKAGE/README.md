# ISA revision package using completed evidence

Prepared 2026-12-22 against `89433c9` and the unchanged R11 manuscript,
*Which Dosing Schedules Can a Measurement Gate Realize?*

**Status 2026-12-22: integrated in shortened form as revision `isa-finite-age-r12`
(tracker Section 26). The files below are kept as prepared.**

**This package contains the proposed revision, not an edited manuscript.**
No new hardware, data collection, numerical experiment, model run, LaTeX build,
plot, figure or remote manuscript change was performed. The numerical tables
are extracts and reconciliations of already frozen results. Competing interests,
funding, CRediT and human approval fields remain blank as requested.

The recommended revision keeps the exact scheduling theory central, adds one
compact Mycodo software case and corrects the remaining overgeneralized design
advice. The supporting results establish a concrete retained-reading mechanism
and a practical timestamp distinction. They do not establish a mandatory
installed acceptance-only architecture, physical dosing benefit or feedback
superiority.

## Start here

| Material | What is ready |
|---|---|
| [Proposed text](PROPOSED_TEXT.md) | Exact future insertion/replacement blocks, current-source anchors, conclusion and availability wording, compact supplementary methods |
| [Engineering decisions](ENGINEERING_DECISIONS.md) | Interface classification, actionable decision table, three worked examples and contribution positioning |
| [Numerical tables](NUMERICAL_TABLES.md) | Proposed captions and tables with explicit policies, denominators, horizons, negative controls and errors |
| [Claim–evidence audit](CLAIM_EVIDENCE_AUDIT.md) | Main mathematical and empirical claims mapped to current wording, code, tests and saved results |
| [Reviewer response draft](REVIEWER_RESPONSE_DRAFT.md) | Point-by-point response to the supplied simulated R9 review, separating completed R11 changes from future insertions |
| [Figure captions](FIGURE_CAPTIONS.md) | Optional captions and data mappings only, with no rendered graphics |
| [Author verification](AUTHOR_VERIFICATION.md) | Proof/code review tasks, factual AI-use inventory, disclosure drafts and blank human sign-off/declaration fields |

Machine-readable table extracts are under `tables/`. Their original source
hashes, selections and formulas are recorded in `TABLES_PROVENANCE.json`.
The existing full study remains in `results/mycodo_study/`, with its own
protocol, frozen source and audited traces. This package does not replace it.

## What this revision should say

1. **Main contribution:** the exact attainable schedules for the specified
   gate–source-age–persistence–cooldown interface, constructive window synthesis
   and finite-age guaranteed retention. Preserve the assumptions and both
   terminal contracts. Make no “first” or unquestionable-novelty claim.
2. **Engineering example:** a published database row can be fresh while its
   original acquisition is old. On the saved Mycodo recorded-clock case,
   original-age exceedances are 121 for ordinary Verification, 99 after
   shortening row expiry and zero with origin-preserving storage. These are
   software requests under imposed demand, not unsafe delivered doses.
3. **Simple remedies and contrary cases:** retain the healthy control, startup
   infeasibility, delayed-loop short spacing, zero-range fallback and expected
   missing-reading TypeErrors. Explain when timestamp preservation is enough
   and when the stated intervention cannot enforce the desired contract.
4. **Empirical limits:** the fixed and elapsed-time gates still match on the
   primary R10 comparison. The earlier 67/84 and 0/8 failed criteria remain
   failures. No plant-response model or crop benefit is inferred.

## Actual residual corrections found in R11

These are current-source findings, not repeated objections already fixed in
an earlier revision. Exact proposed text is in the E-numbered blocks.

| Current anchor | Correction | Proposed block |
|---|---|---|
| Main line 496, causal attribution to longer acceptance | State that the matched comparator does not establish a benefit from state tracking | E4 |
| Main lines 498 and 511, “two sampling intervals” recommendation | Require the actual gap bound, separation, cooldown and sampling coverage; median spacing is not a guarantee | E5–E6 |
| Main line 510, retention checklist | Repeat finite-horizon, exact-reference-time and p≥1 restrictions | E6 |
| Supplement line 812, “no single gamma covers the whole log” | The observed maximum is a bound, but its 2γ term is 64,590 s and cannot certify the tested lateness values | E9 |
| Supplement line 773, nominal 2,128 versus recorded 2,790 targets | Explain the different elapsed horizons for the same number of samples | E10 |
| Main line 482, overlap and selector failure | Require a distinct increasing reference-tick assignment; overlap alone does not imply failure | E11 |
| Main line 488, interpretation of the algorithm comparison | Attribute the expected complexity to the proved assumptions and retain the easy-case advantage of DFS | E11 |

The source audit found no newly demonstrated counterexample to the core block
or retention results. It is a scoped internal review and does not replace
human verification of the proofs.

## Minimal future integration route

1. Have the authors complete the proof/code checkpoints and approve the factual
   interpretation. This package cannot provide a human signature or fabricate
   historical oversight.
2. When manuscript editing is separately authorized, apply the current-source
   precision corrections first, then the short introduction/motivation and
   software-case paragraphs. Keep the present title and abstract unless there
   is a specific editorial reason to change them.
3. Use one compact provenance example in the main paper if space permits.
   Put full seven-policy tables, source-boundary checks and the separate
   fixed-opportunity argument in the supplement/repository. All three proposed
   graphics are optional; the argument can be presented with text and tables.
4. Apply the factual methodological disclosure and writing declaration after
   the authors fill the missing tool/version/oversight facts. Keep author-only
   declarations blank until supplied, and do not submit with required fields
   unresolved.
5. Check the authorized final render, references, labels, anonymity and version
   metadata, then make a new manuscript release. No current page-count claim
   is made for these uncompiled additions.

This route uses completed evidence. A new crop trial, another controller
benchmark and another large computational grid are outside this package and
are not prerequisites for carrying out these editorial steps.

## Verification and preservation

`PRESERVATION_BASELINE.json` records 751 protected files, covering the current
paper/figures, previous research artifacts and the completed Mycodo study.
The final `PACKAGE_CHECKS.json` records the actual preservation, table and
document-reference checks for this package. A check is marked complete only
after it has been performed.

The earlier study's 541 passing tests remain historical validation. They were
not rerun or relabelled as new evidence here. Documentation and extraction
checks are sufficient for this package because no controller, algorithm or
test source was changed. Sources and outputs remain at their recorded hashes.

The work is committed and pushed under the repository's standing workflow.
The submission-ready status remains conditional on human review, accurate
author declarations and an authorized manuscript integration. This package
does not assert journal acceptance or physical validation.
