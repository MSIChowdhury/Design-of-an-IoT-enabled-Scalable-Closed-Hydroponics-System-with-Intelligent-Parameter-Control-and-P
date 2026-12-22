# R10 author review, disclosure preparation and positioning

This file records what the automated work establishes and what remains for
human authors. It is not a signed verification, submission declaration or
manuscript edit. Author-only fields remain blank on the author's instruction.

## Concrete verification package for the authors

| Item to review | Material ready to inspect | Human reviewer / date / decision |
|---|---|---|
| Regular-clock block characterization and terminal contracts | Current manuscript; `HELD_SOURCE_CANDIDATE.md`; existing independent computational records | |
| Finite-age guaranteed retention proof, including maximin and terminal branches | `R7_RETENTION_THEORY.md`; R7 retained grid; R8 reclassification | |
| WindowGate state argument and expected quadratic complexity | `R7_ALGORITHM_AND_AGE.md`; current implementation and tests | |
| Jitter lemma's strict and inclusive inequalities, zero-timer exceptions | `R8_JITTER_PROOF.md`; R10 precision corrections | |
| Repaired elapsed-time assigned-request envelope and sampling continuation | `R10_ELAPSED_THEORY.md`, sections 1–3; script 100; overlap and truncation tests | |
| Retrospective local coverage and denominators | `R10_COVERAGE_RESULTS.md`; target-level coverage and disjoint categories | |
| Fairness and interpretation of the fixed/elapsed comparison | `R10_COMPARISON_METHODS.md`, `R10_COMPARISON_RESULTS.md`; paired target identities | |
| Exact-state reduction, dominance and generator-specific rounding proof | `R10_EXACT_FEASIBILITY.md`; script 102; scalar-oracle comparisons | |
| Literature, current reference rendering and author statements | Sources below, correction ledger and final authorized submission package | |

Reviewers should work from these notes and the current frozen source revision.
The [technical audit](R10_TECHNICAL_AUDIT.md)
records a separate agent's source inspection; it is not external peer review.

For each mathematical item the author should check definitions, quantifiers,
boundary cases and construction/proof steps, then reproduce an appropriate
small verification subset and assess the full saved run. Passing bounded
tests cannot establish a theorem by itself. For code, review independent
supervisor semantics, request ownership versus metric matching, target
generation, exact probability weights and whether reported totals are rebuilt
from detailed records. Report actual completed human procedures and outcomes,
not intended future oversight.

Historical R9 statements that author checking is pending remain truthful and
untouched. R10 supplies a repaired claim and additional technical evidence;
it does not certify that all AI-assisted proofs have now received human review.

## Factual AI-use inventory

| Field | Known record |
|---|---|
| Tool/developer in this task | OpenAI Codex agent environment, with same-model delegated agents |
| Model identity visible in this session | GPT-6 family; exact deployed snapshot/build identifier is not exposed |
| Dates | Local project session 2026-12-21; full-run manifests are dated 2026-12-22 UTC |
| R10 analytical assistance | Proof repair, assignment/coverage definitions, exact probability reduction and rounding argument, code/test construction, result interpretation and internal cross-checks |
| R10 software execution | Docker Python scripts 100–103, focused regression tests, saved-artifact audits; no new physical data |
| R10 writing assistance | Research notes, correction ledger, figure instructions and repository documentation; no manuscript writing in this task |
| Earlier manuscript assistance | Existing history records mathematical, analysis-code and writing assistance; exact tool/model/version history is not established by this session |
| Internal verification | Source freezes, independently executed downstream supervisor, scalar oracle, original-row reproduction, target-level reaggregation, tests and preserved-file hashes |
| Human oversight completed | Not certified by this session; authors must supply the actual record |

Do not invent a model snapshot for historical work or describe multiple agents
using the same model as independent human experts. No private reasoning trace
is needed for reproducibility; preserve public methods, assumptions, source,
parameters, manifests, outcomes and actual author verification.

The [Elsevier AI policy](https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals)
calls for transparent tool/purpose/oversight disclosure. Research-method use
also needs reproducible methodological detail; manuscript preparation has a
separate declaration. The authors remain responsible for checking output and
approving their work. This is a policy summary, not a completed declaration.

Suggested structure for a later methods note (fields intentionally incomplete):

> AI-assisted methods used [tool, developer, model/version and dates] for
> [specific analytical and coding tasks]. The reproducible source and settings
> are archived at [release/commit]. Verification comprised [actual procedures,
> responsible human reviewers, counterexamples addressed and outcomes].

Suggested structure for a later preparation declaration:

> During manuscript preparation the authors used [actual tools/versions] for
> [actual writing tasks]. The authors [describe completed review and editing]
> and take responsibility for the submitted content.

These are templates, not assertions that the bracketed work occurred. Do not
insert them into the manuscript until the authors have supplied and checked
the facts. CRediT, funding, acknowledgements, competing interests, complete
contact details, submission approval and exclusive-submission confirmation
remain blank.

## Engineering motivation and the defensible contribution

The useful conditional application is an upstream measurement gateway whose
only runtime permission is to accept or withhold updates. Downstream firmware
retains its last accepted source and applies known expiry, persistence and
cooldown semantics; firmware and request output are inaccessible to the
gateway. The design question is whether that restricted authority can meet
specified request windows, and when changing source age or granting more
timing authority is necessary.

Scripts 100/101 execute this software separation: a gate produces only
acceptance decisions, and a separate supervisor produces requests. The
elapsed gate's internal state is a model driven by timestamps and its own
decisions, not measured actuator feedback. Conformance checks show agreement
with that stipulated supervisor. This demonstrates the proposed interface in
software, not a commercial installation, mandatory architecture or closed-loop
hydroponic benefit. The fixed policy's equal primary performance means a
simpler acceptance schedule can suffice for this sparse example.

Position the paper around exact restricted-interface realizability,
constructive window scheduling, finite-age guaranteed retention and carefully
qualified timing analysis. Exact synthetic probabilities strengthen the
specified-model evidence. The current data do not support claims of necessity
or empirical superiority for feedback, successful physical dosing, improved
crops, or a validated dose-response simulator. No claim of unquestionable or
first-ever novelty is warranted from these checks.

## Bounded primary-source check

Checked in this session; this is a focused positioning check, not a new
exhaustive SOTA review or journal-quartile audit.

- [ISA's journal scope](https://www.isa.org/transactions) includes measurement,
  discrete-event control, timing, scheduling and simulation, while emphasizing
  credible connections between theory and practice. A Research Article in the
  Analysis category remains a plausible target for the narrowly defined
  contribution; suitability and acceptance remain editorial decisions.
- [Bruns, Walter and Rauh, 2025](https://www.sciencedirect.com/science/article/pii/S0019057825005166),
  *Contract-based design for robust networked control systems in industrial
  automation*, ISA Transactions 167(B), 1469–1485,
  DOI `10.1016/j.isatra.2025.09.011`: the publisher metadata/abstract supports
  relevance of formal communication and timing contracts. It does not
  establish that the present acceptance-gate characterization is new.
- [Baldit Sollier, Ourghanlian and Amari, 2025](https://www.sciencedirect.com/science/article/abs/pii/S0019057824004956),
  *A new formal approach to safe response time upper bound evaluation for
  distributed control systems using dioid algebra*, ISA Transactions 156,
  365–373, DOI `10.1016/j.isatra.2024.10.021`: publisher abstract/introduction
  describes formal timing bounds with an application and experimental
  comparison. It is a scope precedent, not proof that every mathematical
  manuscript needs no physical validation. Full proofs were not compared here.
- The [official EuroGNC record](https://eurognc.ceas.org/archive/EuroGNC2024/html/CEAS-GNC-2024-013.html)
  confirms 2024 and DOI `10.82124/CEAS-GNC-2024-013`. Local bibliography and
  `.bbl` already agree. The reported ampersand issue is also already corrected
  locally. A future submitted PDF/remote mirror still needs its own rendering
  check after authorized editing.

No quartile claims, acceptance probabilities or simulated-review scores are
used as evidence of readiness. The work is ready for substantive author review
and later manuscript integration, not automatically ready for submission.
