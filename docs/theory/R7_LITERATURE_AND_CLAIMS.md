# R7 literature and claim boundaries

Checked 2026-12-20. This is a focused update to `R6_LITERATURE_ACTIONS.md`,
not an exhaustive priority search. No bibliography or manuscript was changed.
Searches covered finite source age, measurement gating, exact retention,
weakly-hard admission, timed enforcement and recent hybrid enforcement.
Search-engine crawl dates were not treated as publication dates.

## Closest additional comparisons

| Work and verified source | Reading depth and relevant distinction |
|---|---|
| Shankar, Pinisetty and Jéron, **Bounded-Memory Runtime Enforcement of Timed Properties**, TIME 2023, DOI [10.4230/LIPIcs.TIME.2023.6](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.TIME.2023.6) | Publisher metadata and abstract, plus indexed introduction/contribution excerpts. Their timed enforcer buffers, delays and suppresses events with finite memory. Its resource constraint is buffer capacity. This is relevant prior work on constrained enforcement; it is not evidence that a source-age/persistence/cooldown count was already solved. No formal reduction or complete proof comparison was performed. |
| Samimi, Nasri, Basten and Geilen, **Guaranteeing Weakly-Hard Timing Constraints of Real-Time Server-Based Systems**, ETFA 2024, DOI [10.1109/ETFA61755.2024.10711035](https://research.tue.nl/en/publications/guaranteeing-weakly-hard-timing-constraints-of-real-time-server-b/) | Institutional publication metadata and [author-hosted paper](https://tbasten.estue.nl/papers/online_mk_admission_ETFA2024.pdf), abstract, problem description and Section III admission-policy passages. It constructs periodic binary admission sequences, guarantees a minimum number of admitted jobs per window, and admits extra jobs when resources permit. This directly cautions against claiming periodic scheduling or guaranteed-versus-opportunistic service as new. Our proposed result concerns an upper exposure budget combined with restrictions induced by a specific measurement/timer interface. The full resource-allocation proof was not independently audited. |
| Sarwar, Pinisetty, Ray and Jéron, **Runtime Enforcement of Hybrid System Properties**, [arXiv:2606.12022v1](https://arxiv.org/abs/2606.12022), submitted 10 June 2026 | Abstract, [full-text Section 4.1 and case-study description](https://arxiv.org/html/2606.12022v1). The enforcer can suppress, delay and insert output events and uses hybrid-state reachability. It has a broader intervention interface and continuous-state setting. This is a relevant current preprint, not a verified journal publication or a direct performance baseline. Its existence rules out describing all recent enforcement as purely discrete or lacking process examples. |
| Vreman, Cervin and Maggio, **Stability and Performance Analysis of Control Systems Subject to Bursts of Deadline Misses**, ECRTS 2021, DOI [10.4230/LIPIcs.ECRTS.2021.15](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ECRTS.2021.15) | Publisher abstract and metadata. It connects missed-deadline handling to stability/performance and uses a physical pendulum plus system benchmarks. It supports distinguishing event-count guarantees from physical performance. This project's logs cannot supply the corresponding plant-response validation. No equivalence between deadline misses and request exposure is claimed. |

The earlier verified comparisons remain relevant: timed supervisory control,
synchronous input/output enforcement, alarm delay timers, hold-versus-zero
control and weakly-hard constraints. Their reading limits remain those recorded
in `R6_LITERATURE_ACTIONS.md`; no fresh full-text audit is implied here.

## Defensible contribution after the R7 work

The contribution is the explicit elimination of this particular supervisor's
state dynamics into block feasibility, admissible source-age limits and a
constructive request-window solver. The finite-age retention extension adds an
exact minimax service count under the stated exposure convention and finite
terminal contract. Its three-way maximum records the interaction between
exposure windows, persistence reset gaps and source-age block separation.

The new expected quadratic bound describes the existing WindowGate algorithm.
It is not a new algorithm simply because the previous bound was cubic. The
`a<=p` corollary clarifies a parameter region already covered by the general
block theorem. Neither should be inflated into an independent headline result.

The targeted search did not establish an identical finite-age retention result
in the sources examined. That is not proof of priority. Avoid “first,”
“unquestionable novelty,” or claims that general enforcement cannot express this
problem. The MILP comparison evaluates one independent encoding, not every
general synthesis tool or a state-of-the-art solver ranking. There is still no
documented mandatory acceptance-only deployment matching every assumption.

## Solver and publication-method disclosures

The installed [SciPy 1.13.1 `milp` interface](https://docs.scipy.org/doc/scipy-1.13.1/reference/generated/scipy.optimize.milp.html)
uses HiGHS for mixed-integer linear programs. Its statuses distinguish an
optimal solution, a resource limit, infeasibility and other outcomes. The
benchmark must preserve those distinctions and separate model construction,
lexicographic repeated solves and WindowGate time. A timeout is unresolved,
not proof of infeasibility.

[ISA's stated scope](https://www.isa.org/transactions) permits research articles
with mathematical analysis and simulations; its Analysis category requires
practice relevance, implications and credible examples. Accordingly, the R7
software demonstration can strengthen the design argument without pretending
to supply a new plant trial. It does not settle editorial significance.

[Elsevier's AI policy](https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals)
requires research-related AI use to be described reproducibly in Methods or
another relevant section, including tools/versions where applicable, alongside
the separate manuscript-preparation declaration. This work used OpenAI Codex
GPT-6 assistance for mathematical arguments, Python implementation, test design,
literature inspection and technical documentation. Code and run manifests
provide reproducibility evidence. No claim that the human authors have already
verified or approved these new results is made. Author confirmation and exact
tool/version records from other sessions remain pending.
