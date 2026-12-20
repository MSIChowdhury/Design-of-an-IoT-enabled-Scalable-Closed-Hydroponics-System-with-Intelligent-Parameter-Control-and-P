# R6 handoff: what to change later, without changing the paper now

The requested computations and numerical exports are saved. The manuscript,
supplement, bibliography, highlights, cover letter, title page, Literati mirror
and graphical assets are untouched. This is an implementation/revision guide,
not a claim that the panel has accepted a revised paper.

Start with [results](R6_RESULTS.md), [theory](R6_FINITE_AGE_THEORY.md),
[evidence interpretation](R6_EVIDENCE_RESULTS.md), and
[figure instructions](R6_FIGURE_INSTRUCTIONS.md). Use `evidence_v2` for the
corrected provenance anchors; `evidence` retains the original export for audit.
The eight numerical tables otherwise agree; the comparison is saved separately.

## Review-item handoff

| Panel item | Supporting work now saved | Required future action / remaining condition |
|---|---|---|
| T01: significance | Exact source-age repair example; bounded vendor/source search; real-log assumption coverage | Explain the design decision and distinguish illustrative requirements from deployed need. A documented exact binding application remains unestablished; do not mark this critical objection closed. |
| T02: parameter provenance | `evidence_v2/parameter_provenance.csv`, evidence report | Correct abstract/site descriptions: persistence and source age are replay settings, chamber q=1 means no cooldown, NFT non-pH/EC lockout is assumed. |
| T05: formal supervisor | Theory note Section 1 | Insert the explicit update order, inclusive expiry and reset/non-reset rules. Use that model in every proof. |
| T06: usable design procedure | Source-age certificate, universal boundary and worked window contracts | First match controller semantics, then quantize P,L,A,Delta, test universal compatibility, solve/check the actual contract and explain a repair. Keep age-zero count formulas on their own branch. State the seconds condition as sufficient only; no jitter margin is proved. |
| T07: safety interpretation | Scope note and request-only numerical exports | State that scheduling authority does not limit indefinite dosing or establish a safety function. Do not convert requests to delivered volume without supported pulse/volume semantics. |
| T08: vocabulary | Formal model and literature-action note | Add symbol/unit/engineering-term table. Explain hold-last-value, on-delay/persistence and lockout without implying all PLC/vendor blocks share these exact transitions. |
| T09: prior work | Seven verified candidate records with reading-depth limits; two relevant ISA papers in `R6_LITERATURE_ACTIONS.md` | Check remaining full texts as specified; add only supported comparisons. No formal equivalence to singleton-language controllability has been proved. No bibliography entry has been changed. |
| T10: what the closed form buys | Two-ended block condition, exact age limit, witnesses and finite-age synthesis | State these concrete outputs affirmatively. No general-tool runtime or automaton-encoding comparison was performed; do not claim superiority over one. |
| T11: problem/motivation alignment | Constructive gate scope and changing-demand counterexample | Say constructions are precomputed acceptance schedules under sustained demand. Necessity constrains any gate on such a history. Reject the panel's proposed pointwise arbitrary-history monotonicity claim; no broader safety guarantee follows. |
| T12: evidence structure | Frozen-evidence ledger plus new sampling/demand coverage | Compress earlier replay material to a context paragraph, keep failed findings in the supplement with a main-text acknowledgement, and report assumption coverage honestly. Correct 114,250 from “held-source cases” to “request-bearing injected-freeze cases.” |
| T13: finite-age windows | New compiler, soundness/completeness proof, lexicographic property and exhaustive tests | Replace or clearly supersede zero-age-only pseudocode. Synchronize abstract, theorem, algorithm, complexity, examples and highlights. Budgets remain a separate check, not a jointly solved synthesis problem. |
| T14: service quantifier | Theory note Section 2 | Define service as the minimum retained count over the sustained-demand class, maximized over admissible gates. |
| T15: semantics mapped to practice | Model/scope note and provenance ledger | Add assumption-to-practice table. Nonempty initialization, reset-on-request persistence, delivered-action cooldown, extra inhibits and irregular timing remain outside the proved model unless separately derived. |
| T16: p=0 | Analytical extension and exhaustive p=0 checks | Extend only the prescribed/window schedule statements and timer boundary. Do not silently extend the freeze-count theorem's onset convention. |
| T17: proof details | Episode-start and episode-end lemmas, multi-episode block argument, terminal distinction | Use the expanded proof and explicitly mention the constant-history reduction and terminal implication in the corollary. |
| T18: reproducible software evidence | Script85, independent oracle, category/parameter CSVs, source hashes and zero-mismatch results | Report domains and counts accurately. The millions of checks are bounded software evidence, not independent experimental trials or proof over all integers. |
| T19: general framing | Coherent source-expiry/timer contract contribution | Frame as analytical timing compatibility for a threshold supervisor. Hydroponic records supply context/nominal parameters, not physical validation of the compiler. |
| T20: declarations | No changes, as requested | Leave author-only roles, funding, conflicts and approvals blank until the authors supply them. Any responsibility/AI wording needs author confirmation and publisher-rule checking. |
| T21: consistency | Exact sampling counts, 29.4-day span, updated algorithm scope | Reconcile terminology, notation, figure caption duration, and highlights. Keep implementation checks out of the novelty list unless described as reproducibility support. |
| T22: Literati mirror | Repository remains source of truth; no paper change to mirror yet | Only after a future paper revision, port text/references/assets and correct catalogue entries. No upload or remote edit occurred here. |
| T23: format/venue | Stronger analytical package; practical significance still unresolved | Decide regular Analysis article versus a tighter Technical Note after assessing the binding-application evidence. No venue change or submission is authorized by this results-only task. |

The panel does not contain tracker rows T03/T04; no new rows with those IDs are
invented. Its full original reviews remain a historical record.

## Recommended future order

1. Resolve the central claim and its scope using the new proof and the negative
   assumption-coverage result. Do not rewrite the evidence first to look stronger.
2. Integrate the formal model, finite-age synthesis and exact repair consequence
   as one coherent contribution. Retain the zero-age count theorem as a clearly
   identified special case or move its detail to the supplement.
3. Write the design procedure and related-work comparison. Preserve the absence
   of a demonstrated mandatory acceptance-only deployment if no source closes it.
4. Create the analytical figures from the saved CSV/JSON values following the
   figure instructions. No empirical validation imagery should be invented.
5. Reorganize the evidence: proof, software conformance, analytical examples,
   and existing-record context each have different roles. Keep negative findings.
6. Reconcile all article/submission files, build and inspect the PDFs in Docker,
   check the page/abstract/highlight requirements against current journal rules,
   then update the tracker. These actions have deliberately not been executed.

## Research limits that remain limits

No new run can produce missing actuator execution, delivered volume, independent
sensor truth or crop response from these records. The EC identification NO-GO
remains, so a fitted plant simulator has not been invented to fill that gap.
The exact result remains regular-clock/empty-state/sustained-demand. The new
software extension improves synthesis within this model; it does not remove
the model's restrictions or guarantee journal-level engineering significance.
