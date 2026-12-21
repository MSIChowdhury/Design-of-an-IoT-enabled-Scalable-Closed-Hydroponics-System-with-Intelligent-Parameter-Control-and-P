# R8 version, journal scope and disclosure record

Checked 2026-12-21. No manuscript or author-only declaration changed.

## Version reconciliation

The baseline is local Git revision `440a5d9`, following integration commit
`b23e138` and tag `isa-finite-age-r7`. The local main PDF has **30 pages**, a
404,428-byte size and creation/modification time 2026-12-21 02:07:59 UTC. These
are `pdfinfo` metadata, not a fresh visual review. The pasted R7 review describes
31 pages; its exact reviewed PDF and code provenance were not supplied as local
artifacts for this run. Do not assume identical pagination or a synchronized
remote copy. The fresh protection baseline stores hashes of the local files.

The current bibliography source and generated `.bbl` already show:

- `stark2024mixedinteger`: 2024 CEAS EuroGNC, DOI
  `10.82124/CEAS-GNC-2024-013`, matching the
  [official proceedings](https://eurognc.ceas.org/archive/EuroGNC2024/html/CEAS-GNC-2024-013.html).
- `kondaveeti2011delaytimers`: `Control \& Automation`, with no literal HTML
  entity in that entry.

These two local issues are closed by inspection, not by a new edit. The
manuscript's interval-necessity, trailing-zero, timing and interface wording
issues do occur in the source and remain scheduled for later correction.

## Publication framing

The official [ISA Transactions description](https://www.isa.org/transactions)
includes discrete-event control, scheduling and mathematical analysis. Its
Analysis category expects practical implications and credible examples.
The appropriate claim is a conditional design result, supported by software
demonstrations and transparent limits. Neither a new physical trial nor a
documented mandatory acceptance-only installation has been added. Journal
significance and acceptance remain editorial judgments, not outcomes measured
by the review's numerical scores.

R8 adds a direct bridge from timer quantization to sampling uncertainty, plus
paired timing and restricted-region comparisons. Bounded interval arithmetic,
periodic binary schedules and general runtime enforcement are not claimed as
new. The contribution remains the exact characterization and service result
for this specific ordered interface. Existing focused literature comparisons
are preserved in `R7_LITERATURE_AND_CLAIMS.md` and `R6_LITERATURE_ACTIONS.md`.
No exhaustive priority search or new “first” claim is made in R8.

## AI-assistance inventory and unfinished templates

[Elsevier's current policy](https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals)
distinguishes manuscript-preparation disclosure from reproducible description
of AI used in research methods. The latter should identify the tool/model,
version and developer where applicable. The authors must accurately describe
their own oversight; this execution record cannot supply it.

Facts available for this R8 work:

| Item | Recorded fact / limit |
|---|---|
| Tool and provider | OpenAI Codex; the session identifies the model family as GPT-6. Exact deployed snapshot/build identifier is not exposed in the project record. |
| Activities | Interpretation of the supplied review; proposed proof and counterexamples; Python runner/tests; reuse and execution of deterministic simulators and SciPy/HiGHS; documentation and future revision instructions. |
| Mathematical checking | Separate AI-agent review, focused counterexamples, independent program formulations and bounded numerical enumeration. These are not human referee review or formal proof-assistant verification. |
| Computational reproducibility | Committed protocol/sources, manifests, package versions, input hashes, run logs, saved case data and scripts. “Independent” refers to different computational formulations, not an independent institution or independent model provider. |
| Manuscript work in R8 | No manuscript prose, figure or plot was changed. Proposed replacement text is saved separately. Earlier assistance is recorded in the R7 and prior logs. |
| Author oversight | The author instructed and constrained the work. Proof-by-proof human review, disclosure approval and final author acceptance are not established by these logs. |
| Historical model versions | Not reconstructed from guesswork. Authors should reconcile their actual service histories before submission. |

Research-method template for later author completion:

> Computational and analytical development used [tool/model, version,
> developer, dates]. Assistance covered [actual derivations, code and design
> tasks]. The reported implementation was evaluated through [specific checked
> methods and bounded domains], with committed sources and numerical artifacts
> at [release]. The authors performed [actual human verification, to complete].
> Numerical agreement is distinguished from the analytical proofs.

Separate manuscript-preparation template:

> During preparation, [tool/model/version/provider] assisted with [actual
> literature organization, drafting and consistency work]. The authors
> [describe review and editing actually performed] and [confirm responsibility
> only after author review].

These are incomplete factual templates, not submission-ready declarations.
Funding, CRediT, competing interests, acknowledgements and approvals remain
blank at the author's request. No authorship or responsibility is assigned to
an AI system. The R8 records do not claim that the author has completed checks
which the software/agents performed.
