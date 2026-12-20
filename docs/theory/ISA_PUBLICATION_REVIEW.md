# ISA Transactions publication review

Reviewed 2026-12-20. Baseline: `0ed6346d30fece4192f174bc406c0a78cf777bfb`,
tag `isa-request-frontier-r1`. Article: [main_theory.tex](../../Paper%20Files/main_theory.tex).
Supplement: [supplement_theory.tex](../../Paper%20Files/supplement_theory.tex).
Proof record: [COMMAND_FRONTIER.md](COMMAND_FRONTIER.md).

**Decision: REVISE before submission.** Keep ISA Transactions as a possible
target, but recast the work as a compact analytical contribution about a
particular controller interface. I do not recommend submitting the present
29-page author manuscript as a strong full research paper. A shorter Analysis
article, or a Technical Note if the contribution remains this narrow, is a more
defensible direction. Neither format removes the need for originality and
engineering significance.

This is an internal AI-assisted review, combining three separate reviews of
literature priority, journal fit and manuscript logic with a primary-agent
source check. It is not an ISA editorial decision or external peer review.
No data collection, simulation, replay, numerical sweep, fitting, bootstrap or
research experiment was performed. The manuscripts and numerical results were
left unchanged so the findings refer to one fixed version.

**What is now established, and what is not.**

| Question | Assessment |
|---|---|
| Does the subject fit ISA? | Yes: measurement interfaces, timed supervision and scheduling fit the stated scope. |
| Did the central proofs survive this review? | Yes, under the declared regular clock, positive persistence, immediate expiry, empty state, sustained demand and exact-time service assumptions. This is analytical checking, not formal verification. |
| Is the whole mathematical package substantially new? | Not established. The interface characterization is a plausible narrow contribution; most of its mathematical ingredients are known. |
| Is a useful deployment improvement demonstrated? | No. The new construction has not been evaluated, and the nominal NFT timings yield zero additional placement penalty. |
| Are the old results useful? | Yes, as motivation and examples of held-source and service-metric problems. They do not validate the new periodic gate. |
| Is lack of new hardware testing automatically disqualifying? | No blanket hardware requirement applies to all analytical submissions. Whether the examples suffice remains an editorial judgment. |
| Is the submission package complete? | No. Author details and declarations remain incomplete, and the substantive issues below come first. |

The journal includes sensors, hardware interfaces, discrete-event control and
scheduling. It expects a connection between mathematical grounding and credible
practical demonstration. Its Analysis category calls for practical implications
and examples. Its Technical Note category is intended for a short new concept
or initial result, approximately two journal pages, with the prescribed title
prefix. This makes a short analytical route possible, not automatically
publishable. [Official ISA description](https://www.isa.org/transactions)

**The novelty assessment.**

The best candidate contribution is Proposition 3: deriving exactly which
reference-request subsets can be realized by refusing measurements before a
fixed persistence/cooldown supervisor. The distinctive step is the mapping from
the timer semantics to the minimum internal omission run. The service formula
in Proposition 4 is a useful consequence, but its counting argument becomes
straightforward once that restriction is known. I would make the interface
result the headline and present the capacity calculation as a derived result.

| Nearest source and inspected material | Established content | What remains potentially distinctive here |
|---|---|---|
| [Stark et al., ASTRA 2023](https://www.dfki.de/fileadmin/user_upload/import/14492_franek_ma_thesis_ASTRA_paper.pdf), full text, §3.2, Eqs. (8)–(9) | Binary actuation subject jointly to a sliding activation limit and a minimum off-run. | Their constraints act directly on control inputs. This manuscript derives the restriction from measurement acceptance before fixed timers. |
| [Stark et al., EuroGNC 2024](https://eurognc.ceas.org/archive/EuroGNC2024/pdf/CEAS-GNC-2024-013.pdf), full text, p. 8, Eqs. (13)–(14), DOI 10.82124/CEAS-GNC-2024-013 | The expanded study also imposes the two timing constraints. This is an additional reference missing from the current article. | The inspected text does not state the sensor-interface mapping or the present finite-horizon retained-request formula. |
| [Qin, Yaakobi and Siegel, 2013](https://arxiv.org/pdf/1207.4530), full preprint, §III, Definition 3 and Theorem 2, DOI 10.1109/TIT.2013.2257916 | Window-weight-limited binary sequences and their constrained-system representation. | Their capacity is information rate, not maximum retained-request count. The language constraint is prior art; this is not evidence that the exact service formula was previously stated. |
| [Bloem et al., 2020](https://arxiv.org/pdf/2006.16688), full text, §§3–5, especially §5.1 Definitions 14–16 and §5.2 | Timed pre/post shields and correctness with avoidance of unnecessary restrictions. | A permitted-action pre-shield is not automatically the restricted binary measurement-acceptance interface used here. General timed synthesis is not a new contribution of this manuscript. |
| [Falcone et al., 2016](https://doi.org/10.1016/j.scico.2016.02.008), relevant full-text passages from indexed excerpts, §5.2 Definition 7 and §6 Proposition 2 | Timed suppression/delay with soundness, transparency and its own output-timing optimality criterion. | The criterion differs from guaranteed retained-request count. This rules out a broad new-enforcement claim, but does not demonstrate exact anticipation of Proposition 3. Complete PDF retrieval was unsuccessful in this review. |
| [Pearce et al., Smart I/O Modules, 2020](https://doi.org/10.1109/TII.2019.2945520), abstract and the authors' [easy-rte toolchain](https://github.com/PRETgroup/easy-rte); original full article unavailable | An enforcer between plant and controller can modify incoming measurements and outgoing commands, including timed I/O policies. | Enforcement at a measurement interface is already established. The inspected material does not establish anticipation of the restricted acceptance-only timer mapping; the original full text remains a priority-check gap. |
| [Shankar, Pinisetty and Jéron, TIME 2023](https://drops.dagstuhl.de/storage/00lipics/lipics-vol278-time2023/LIPIcs.TIME.2023.6/LIPIcs.TIME.2023.6.pdf), full text, §§5.1–5.2 and Appendix A.2, Definition 17 and Proposition 18 | Bounded-memory timed enforcement includes output-length and delay guarantees constrained by compatibility with an unbounded enforcer. | This optimizes retained events under buffer constraints, rather than freeze exposure through a measurement-to-request controller. Quantitative event retention is prior art; the particular timer-interface characterization was not identified here. |

No exact anticipation of the particular interface characterization was found in
this targeted comparison. That is not proof of priority. Conversely, the known
ingredients do not justify calling the result a copied theorem. The defensible
assessment is a specialized structural observation with a simple extremal
consequence. Its size and usefulness, rather than proof length alone, are what
an editor must judge.

**What recent ISA papers indicate.**

These are selected comparators for evidence structure, not direct competitors,
an exhaustive SOTA survey, or a statistical sample of accepted submissions.
Assessment used publisher previews and indexed abstracts, not complete
paywalled texts.

| Paper | Evidence pattern relevant to this review |
|---|---|
| [Maza, 2025, diagnostic-constrained AGV control](https://www.sciencedirect.com/science/article/pii/S0019057825000151), DOI 10.1016/j.isatra.2025.01.014 | A sensor-fault supervisory architecture is evaluated through simulations and reliability/model-checking analysis of that architecture. |
| [Mamoun et al., 2026, sensor selection and placement in Petri nets](https://pubmed.ncbi.nlm.nih.gov/43020724/), DOI 10.1016/j.isatra.2026.10.026 | A discrete-event feasibility/placement result is linked to its own optimization methods and numerical examples. |
| [Escobar-Jiménez et al., 2025, sensor fault detection under partial faults](https://pubmed.ncbi.nlm.nih.gov/40399156/), DOI 10.1016/j.isatra.2025.04.034 | Numerical tests use experimental measurements to assess the method proposed in the paper. |

The common lesson is alignment between the headline contribution and its
demonstration. The present manuscript's simulations and logs mostly concern
other policies and endpoints. Their quantity cannot repair that mismatch.
This is a reviewer judgment, not a rule requiring this project to run another
experiment. Under the constraint, the contribution must stand on its proofs,
existing worked examples and clearly justified engineering question.

**Findings to address, in order.**

1. **The engineering purpose of exact-time service is not established.**
   Article §6.3, particularly lines 267 and 300–311, defines success as preserving
   the phase of an accept-all request generator. A useful but shifted request
   does not satisfy that contract. The output selector also preserves the
   nominal generator's cooldown clock after suppressing a request. Those are
   legitimate mathematical choices, not a generic comparison with every
   downstream controller. Explain the actual design decision they support:
   whether an acceptance-only interface can reproduce a specified request
   schedule. If no existing deployment requirement mandates exact timing, say
   that the contract is an analytical compatibility requirement. Do not invent
   an immutable controller, timing requirement or biological value for it.

   The zero-penalty NFT substitution is useful as a boundary case, but it
   cannot serve as a positive demonstration of the placement cost. The chamber
   parameters permit a cost only for the stated tight budget regime. Keep both
   facts visible. The hand-worked six-versus-eight example remains illustrative.

2. **The article needs a precise, modest originality claim.**
   Article §2 and the closing paragraph of §6.3 already acknowledge prior work,
   which is a strength. Add the specific source-to-result distinctions above,
   especially Smart I/O's measurement-interface enforcement and bounded-memory
   enforcement's event-retention objective, both missing from the current
   comparison.
   Center the claim on interface realizability and the resulting placement
   condition. Describe the binary-window optimization as a consequence, rather
   than another general theory of supervision or fault resilience. No revised
   wording can guarantee that this residual contribution clears ISA's bar.

3. **The central theorem and the retrospective architecture need separation.**
   Article Algorithm 1 hardcodes run-cap/bound checks and a dose budget. The
   new construction changes the acceptance rule, uses immediate expiry and
   removes the additional budget. State that distinction where the algorithm
   appears. Bring the theorem and its existing schedule example forward, rather
   than introducing the main contribution on pages 12–15. Move the S6
   claim/evidence boundary table, or a compact version, into the main discussion
   of evidence. Retain only the held-source example, count-versus-matching
   discrepancy and T3 bound-rejection comparison in the main retrospective
   account. Preserve the other results and negative findings in the supplement
   or linked research record; do not silently discard unfavorable findings.

4. **Two timing conclusions need local repairs.**
   At article line 355, episode duration alone is said to decide whether
   persistence is sufficient. Demand initialization and cooldown state also
   matter. At line 370, failure to satisfy a sufficient no-request condition
   is used to suggest that a request therefore occurs. A cooldown that remains
   active beyond source expiry is a concrete countercase. Replace that clause
   with: “At the maximum age of 64 s, no run cap supplies this sufficient
   no-request guarantee.” Any empirical occurrence statement needs its
   separately identified existing result. These edits require no rerun.

5. **The supplementary indistinguishability statement omits timestamps.**
   Supplement lines 243–248 equate decisions from matching value histories,
   while the main definition at line 122 allows time-dependent gates. A gate
   that accepts only before a fixed time can treat identical values differently
   on different clocks. Require identical sampling times and common initial
   gate state, as well as identical values and coupled randomness. Update the
   proof to include all of these inputs. The central regular-clock result
   already compares the same clock and is unaffected.

6. **The exploratory excitation interpretation needs weaker wording.**
   Supplement lines 107–115 and article line 402 use explanatory language
   beyond the assumptions of the signal-to-noise argument. Its condition
   depends on an orthogonality assumption and a particular predictor, while
   the evaluated model contains additional terms and its gains did not
   validate. Use “was consistent with the observed failure in six of eight
   units” rather than claiming that the ratio explains the failures. Say the
   orthogonality assumption “need not hold under feedback,” rather than that it
   invariably fails. Retain the rejected hypothesis and its counts.

Findings 1–3 concern the publication case. Findings 4–6 are specific statement
repairs. Fixing the latter does not by itself resolve the former.

**A concrete revision that needs no new experiment.**

Use one central question: *When can a measurement-acceptance gate preserve a
specified request schedule under fixed persistence and cooldown?*

The proposed positioning is:

> We characterize the request schedules realizable through a binary
> measurement-acceptance interface before fixed timers. The characterization
> yields a service bound and identifies when upstream placement imposes an
> additional restriction. The result is a compatibility limit under a declared
> timing contract; it does not establish fault detection, delivered-dose safety
> or crop improvement.

An appropriate compact structure would be:

1. The interface problem, its intended engineering use and exact prior-art gap.
2. One timer/state diagram and the complete analytical assumptions.
3. The realizability result, constructive proof and derived service bound.
4. The existing worked schedule, the zero-penalty NFT case and the conditional
   chamber case, all identified as analytical examples.
5. A short existing-evidence section illustrating held sources and service
   measurement, followed by applicability limits.

For an Analysis article, a possible title is **“Request-Schedule Realizability
through Measurement Gating before Persistence and Cooldown.”** If the final
argument is too small for a regular article, use the Technical Note route with
its required title prefix and much shorter scope. Do not simply relabel the
current 29-page package a Technical Note.

| Revision step | Deliverable | Completion test |
|---|---|---|
| 1. State the engineering contract | One paragraph explaining the timing requirement and the nominal-clock comparator | A reader can identify the design decision, its assumptions and what practical consequences are not established. |
| 2. Isolate the novelty | A concise comparison with the nearest sources, including Smart I/O, TIME 2023 and the 2024 Stark paper | The claimed advance is the exact interface characterization, with known ingredients credited. Resolve the Smart I/O full-text gap before making a strong priority claim. No “first” claim rests merely on an unsuccessful search. |
| 3. Restructure and repair | Compact article, distinct retrospective algorithm, repaired statements from findings 4–6 | Every headline result points to its proof; every retained empirical claim points to an existing artifact. |
| 4. Complete author material | Correct title page, contributions, funding/acknowledgements, author approval and matching cover letter | All author-specific facts are confirmed, not inferred. |
| 5. Check and decide once | LaTeX/PDF checks and a claim-to-evidence read of the revised text | Submit only if the novelty and practice-relevance argument survives. Otherwise reposition the contribution or venue without starting an endless sequence of extra claims. |

This is one bounded revision, not a plan for new experiments. Do not implement
or replay the periodic gate, retune a baseline, add synthetic validation, fit a
plant model, or regenerate bootstrap reports to make the paper appear better
supported. The constraint also rules out treating the failed identification
result as an available dosing simulator. A diagram or hand explanation of an
existing proof is presentation work, not new empirical evidence.

**Submission details verified from the current guide.**

The official guide was accessible during this review. It specifies a blinded
manuscript of at most 30 pages in 12-point Times Roman, an abstract of at most
125 words, and 3–5 highlights of at most 85 characters. The separate title page
needs full author postal/contact details and institutional/corporate email
addresses. CRediT, funding and identifying acknowledgements belong in the
author material. The present title page has only the corresponding email and
abbreviated affiliations, with declarations still pending. The previously
verified page and abstract counts meet the numerical limits; that is not a
submission-readiness decision. [Guide for Authors](https://www.sciencedirect.com/journal/isa-transactions/publish/guide-for-authors)

**What should be preserved.**

Keep the exact realizability proof and its constructive witness, the distinction
between rolling and lifetime exposure, the zero-penalty result, the admission
that the periodic rule is predetermined throttling rather than a sensor-fault
classifier, and the negative findings. Keep the firmware-version qualifications,
the unverified chamber pH rule, the lack of independent reference/physical
actuation measurements, and the nonindependence of injected cases. These are
necessary scope statements, not deficiencies to hide.

**Access and review limits.**

Literature coverage was targeted, not exhaustive. Full-text evidence supports
the nearest-source comparisons except the partial Falcone access and Smart I/O
article/toolchain distinction noted above.
Recent ISA examples were assessed from abstracts/previews. The primary agent
also checked the official journal pages, the Stark papers and the Smart I/O
toolchain; access to some
PubMed and publisher pages varied between direct opening and indexed results.
No source establishes an acceptance probability. Prior page-layout checks
remain applicable because the manuscript PDFs were unchanged; this review did
not rebuild them. The three reviews were AI-assisted and do not replace author
verification or an external specialist's judgment.

**Final recommendation:** pursue a focused analytical revision if the authors
want to keep ISA as the target. The present work contains a plausible small
contribution, but neither the new theorem's originality nor its significance
justifies a confident “strong ISA paper” claim yet. If the engineering contract
cannot be defended without inventing an application requirement, a narrower
Technical Note or another venue is more credible than a longer full paper.
