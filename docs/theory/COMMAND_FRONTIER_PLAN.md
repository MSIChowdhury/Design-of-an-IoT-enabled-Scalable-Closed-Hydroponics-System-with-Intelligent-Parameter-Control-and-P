**Research plan: request-level limits and attainable service in single-sensor dosing supervision**

Prepared 2026-12-20 at the authors' request. Planning baseline: commit
`f7f6c8b134776bc7907871a1941eda0df8509d78`, following manuscript revision
`isa-theory-r2`. This is a research plan, not a completed theorem, a new
experimental protocol, or a claim that publication readiness has been established.

Execution record: [COMMAND_FRONTIER.md](COMMAND_FRONTIER.md) contains the scoped
result and milestone decisions. The broad optimizer framing was rejected;
restricted realizability and service bounds were proved and independently
reviewed. The manuscript now reports that result. The plan below is retained
as the original decision framework, not as a statement of unfinished derivation.

The goal is to earn a stronger ISA Transactions contribution through mathematics:
characterize how few requests a causal gate can permit during a sensor freeze
while preserving a specified level of reference-controller service. A successful
result must identify an attainable boundary or an exact feasibility condition in
a declared policy class. A new name, another parameter grid, or an application of
standard dynamic programming is insufficient.

The intended article is an analytical research paper with existing retrospective
illustrations. It will not claim that a new policy was evaluated on the deployment,
that reference requests are physically necessary, or that a request bound proves
plant safety. ISA's [author guide](https://www.sciencedirect.com/journal/isa-transactions/publish/guide-for-authors)
explicitly includes analysis articles with practical implications and credible
examples. Acceptance remains an editorial and scientific judgment.

**The constraint is no new data and no new experiments.** This includes new
simulations, synthetic injections, numerical sweeps, measured-log replays, fitting,
bootstraps, and empirical comparisons, even when the underlying files already
exist. Allowed work is literature review, source inspection, mathematical
derivation, independent proof review, hand-worked mathematical examples, reuse of
existing results, and document/build checks. Mathematical examples must be labeled
as examples, never counted as experimental trials. A new implementation is not a
required deliverable. No unit-test or model-checker run is silently substituted for
an experiment under this plan.

**1. Fix what is new before developing an optimizer.**

The current manuscript already supplies a cap-feasibility intersection, a
sufficient hold-time condition, an exact sampled-clock condition under additional
assumptions, a special-case exact request count, and an identical-history
argument. These are starting points, not proposed discoveries.

The new question concerns controller output. The existing sample frontier
minimizes accepted frozen readings subject to refused healthy readings. Holding,
persistence, cooldown phase and reset semantics can make those counts a poor
proxy for the timing and number of requests. The proposed research must close
that mathematical gap rather than change the names of its axes.

The novelty comparison will use the following primary sources. The access column
records the scope of the review available when this plan was written; it is not a
claim that every full paper has been critically read.

| Prior work | Established overlap | Required distinction | Access inspected |
|---|---|---|---|
| [Zhou, Shang and Chen, 2025, Automatica](https://doi.org/10.1016/j.automatica.2024.112073) | Performance analysis of combined alarm timers on correlated signals | Finite-horizon requests, held-source semantics and explicit service obligations | Publisher abstract and excerpts |
| [Franc, Prusa and Voracek, 2023, JMLR](https://www.jmlr.org/papers/v24/21-0048.html) | Optimal rejection/coverage tradeoffs and randomized selection | A request-level objective with stateful supervision, not sample acceptance | Open abstract and relevant full-text passages |
| [Konighofer et al., 2017, Shield synthesis](https://doi.org/10.1007/s10703-017-0276-9) | Runtime enforcement with minimum output deviation and liveness considerations | A dosing-specific structural theorem, not the idea of minimal intervention | Publisher full-text definitions and relevant sections |
| [Bloem et al., 2020, timed shields](https://arxiv.org/abs/2006.16688) | Timed pre/post-shields and recovery guarantees | The quantified consequence of hidden healthy/frozen ambiguity | Author abstract and indexed passages |
| [Falcone et al., 2016, timed event enforcement](https://doi.org/10.1016/j.scico.2016.02.008) | Suppression/delay semantics and correct operational monitors | Why this supervisor admits a new tight bound or structural characterization | Publisher abstract and author-paper excerpts |
| [Ji, Yin and Lafortune, 2021, Automatica](https://doi.org/10.1016/j.automatica.2020.109359) | Quantitative supervisory control under partial observation | A result beyond state augmentation and worst-case optimization | Publisher formulation excerpts |
| [Goorden and Reniers, 2024](https://doi.org/10.1016/j.ifacol.2024.07.020) | Consistent control under observational equivalence and permissiveness | A quantified request/service boundary beyond identical-observation reasoning | Institutional abstract and introductory passages |
| [Shankar, Pinisetty and Jeron, 2023](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.TIME.2023.6) | Bounded-memory timed enforcement with suppression/delay | A physical-interface-specific applicability result, not memory limits alone | Open abstract and introduction |
| [OPC UA DataValue](https://reference.opcfoundation.org/specs/OPC-10000-4/7.11) | Separate source/server timestamps and measurement quality | Consequences of missing provenance for the stated request guarantee | Official specification |

The first deliverable is a comparison of the exact proposed central statement
against these sources: assumptions, information, controlled action, endpoint,
quantifiers and conclusion. Abstract-only access cannot support a claim that a
particular theorem is absent. Where decisive full text is unavailable, mark
novelty unresolved and narrow the claim accordingly. Do not contact authors or
purchase access as part of this plan.

**2. Freeze the mathematical problem and prevent an oracle solution.**

Start with one scalar channel, one executable dosing direction, a finite horizon,
a regular clock, fixed setpoint/persistence/cooldown/maximum-age semantics, and one
uninterrupted last-value freeze. The initial software state is declared. No plant
response, stochastic fault law, learned healthy distribution, budget, latch or
interlock is required for the core result.

Persistence, cooldown and setpoints stay fixed. Maximum age `A` is also fixed
within each optimization problem. Compare different globally preselected ages
in a separate outer design step, using the same reference and service definition.
Give fixed-cap and state-aware classes the same allowed ages. No policy may
adapt its age using hidden fault onset or the future clean continuation.

The mathematical specification must state these items before a proof is pursued:

| Item | Required definition |
|---|---|
| Admissible clean histories, `H` | A symbolic class justified by explicit assumptions, not a favorable subset selected from logs. Unflagged measured data are not verified healthy members. |
| Freeze worlds | A clean history with a latent onset and a duration in a declared set. The policy does not receive the onset, duration, fault label or clean continuation. |
| Observation | Readings and their available timestamps/status, with missing metadata treated as missing. A latent physical state is not observed. |
| Reference `R` | A fixed supervisor with specified initialization and event order. Its requests define a reference service requirement, not known-needed doses. |
| Core policy class `G` | Deterministic causal acceptance/refusal rules upstream of the same fixed supervisor. They cannot issue arbitrary commands, bypass timers or change setpoints. |
| Fixed-cap subclass | At a fixed `A`, globally selected caps fixed before a history is observed. The outer design comparison may also select `A`. A different setting chosen with knowledge of each fault is not admissible. |
| State-aware extension | A gate may use its own reconstructible software state. This broadens the run-length-only policy class, but supplies no new physical observation. |
| Initial conditions | Specify source value/age, demand age, run position and residual cooldown. For each policy, clean/frozen worlds share a common pre-fault history and state. Different policies may have different states induced by that history. |
| Event order | Resolve gap handling, sample acceptance, age expiry, demand update, persistence and cooldown checks, and request issuance. Equality at every boundary is explicit. |

Identical observed prefixes must lead to identical gate decisions. If a proof
uses a branching representation, decisions belong to shared observation prefixes,
not to hidden world labels. An optimizer that chooses separately on clean and
frozen branches is an offline oracle. It is not an implementable solution.

Supervisor-state knowledge also requires care: the core known-initial-state
result must not silently become a guarantee for unknown deployment state. An
extension to an initial-state set must work uniformly over that set using only
the information actually available to the policy.

**The endpoints must measure requests without disguising timing errors.**

For a clean analytical history `h`, let `R(h)` and `Q_g(h)` be the reference and
candidate request lists, including time and direction. Define a one-to-one,
same-direction matching rule with a fixed tolerance/deadline convention. Let
`M_epsilon` be the matched count, `L_g = |R| - M_epsilon` the unmatched reference
count, and `X_g = |Q_g| - M_epsilon` the unmatched candidate count. Keep both
counts; one cannot cancel the other. Define the finite-horizon endpoint convention
so boundary requests cannot escape scoring. Start with exact same-tick matching
if necessary, then treat positive tolerance as an explicitly separate extension.
The tolerance is a declared service requirement, not a knob chosen after seeing
a favorable result. New theoretical scores must not be assigned to old tables
unless they are exactly the same stored quantity.

For a frozen world `w`, define `F_g(w)` as all requests during its fixed freeze
interval, irrespective of which reading supplied them. This is freeze-period
request exposure, not harmful dose count. Requests during recovery are a separate
endpoint; a policy cannot improve the freeze score and have its recovery behavior
described as solved without analysis.

A candidate problem statement is

\[
 V(b,e) = \inf_{g\in G}\ \sup_{w\in W} F_g(w),
 \qquad L_g(h)\le b,\quad X_g(h)\le e\quad\text{for every }h\in H.
\]

Here `W` is the declared family of frozen worlds and the budgets are fixed
analytical service requirements. A relative-loss version must define its
denominator and handle clean histories with no reference request. Infeasibility
is an allowed answer. No probability distribution is estimated from the project.
If a later randomized result uses expectations, distinguish those from pathwise
request bounds; do not convexify a hard guarantee by silently averaging policies.

The first formulation review must check for two opposite failures. Unrestricted
healthy histories may make the entire optimum an immediate indistinguishability
result. Artificially restrictive healthy histories may manufacture an advantage.
Require a defensible declared class, a hand-worked feasible instance and an
incompatible instance. If no useful nontrivial class survives, stop the ambitious
claim rather than add unsupported healthy-process assumptions.

**3. Develop a theorem ladder with explicit success and failure conditions.**

All statements below are targets, not results already established.

| Target | Proof obligation | Acceptance condition |
|---|---|---|
| T1: state and order | Identify sufficient software state for request behavior; account for initial source/demand age and cooldown phase. Characterize when accepted-sample inclusion implies request-count or request-time inclusion, and provide counterexamples outside those conditions. | Reproduces supplementary S3 as a special case; separates total counts, direction, time alignment and selected windows. A small formula extension remains a supporting lemma. |
| T2: service under ambiguity | Convert common observed prefixes into a lower bound on service loss under a freeze-request budget. Determine whether discriminating information can arrive before a service deadline. | Gives a quantified bound beyond merely saying identical observations produce identical decisions; causality and timer state are explicit. |
| T3: attainable restricted frontier | Characterize feasible request/service pairs for fixed-cap gates at a fixed `A`, then characterize the outer choice of globally preselected `A`. Establish necessity, sufficiency and settings attaining the boundary. | An analytical design rule returns admissible settings or proves none exist. A finite sweep or relabeled sample frontier does not qualify. |
| T4: value of supervisor state | Determine whether a state-aware causal acceptance rule strictly improves on fixed caps at the same service requirement and `A`, or prove conditions under which it cannot. Any outer comparison gives both classes the same allowed ages. | A structural separation or optimality result with a constructive causal witness and matching lower bound, in a meaningful declared class. No fault-onset/future-information access. |
| T5: boundary of applicability | Examine uncertain initial state, clock irregularity, gaps/resets and recovery. Distinguish which assumptions preserve each guarantee and which admit counterexamples. | A scoped robust statement or explicit failure boundary. A guarantee for one uninterrupted run is never presented as a guarantee across arbitrary rearming resets. |

T1 and T2 support the main contribution. T3 is the minimum ambitious target;
T4 is the preferred additional result if it supplies a substantive separation.
T5 must explain limitations, but need not solve all extensions. Do not expand
into a general synthesis engine, multi-sensor controller or new plant model.

Standard finite-state reasoning, dynamic programming or timed-enforcement
arguments can be proof tools. Their use is not itself the novelty claim. The
work should seek a specific structural result, its sharpness and an attaining
causal rule. If only an upper bound survives, state its gap and reconsider the
paper's contribution instead of calling it an exact frontier.

**4. Use the firmware to audit the information contract.**

Map acquisition, preprocessing/substitution, publication, acceptance and request
authorization. Identify which operations can replace a value or renew a timestamp
without a new usable acquisition. Distinguish three issues:

- Transport or receiving freshness does not establish acquisition freshness.
- An authentic acquisition timestamp establishes when acquisition occurred, not
  that the sensor was accurate. A physically stuck probe can produce freshly
  acquired identical values.
- A request does not establish relay execution or delivered volume.

This is a supporting applicability analysis, not a claim to have invented
timestamp/quality metadata. Compare explicitly with OPC UA. A conditional
provenance proposition may explain a guarantee's necessary inputs, but must not
claim that adding timestamps solves stuck-sensor diagnosis.

The archived Nano variants implement different failure behavior and output
formats. Separate per-version source facts, author-confirmed experiment-2 facts
and compatibility observations in the log. Do not silently repair historical
firmware or describe the archive as a version-matched deployment bundle.

**5. Reuse the existing evidence with a strict claim-to-artifact boundary.**

| Existing asset | Role in the proposed paper | Limit |
|---|---|---|
| `Paper Files/supplement_theory.tex`, Section S3; `gate_theory.freeze_requests`; historical tests | Special-case exact count and previously completed 1,296-case check | Does not verify a new arbitrary-state or state-aware theorem |
| `src/aasvr/gate_theory.py`, `supervise` | Current supervisor semantics and source-level review | Not a physical-controller verification |
| `docs/theory/PROTOCOL_V2.md`; `RESULTS_V2.md` | Existing 51-policy design, initialization and retrospective status | No new holdout and no evaluation of a new optimal rule |
| `docs/theory/RESULTS_V2_FOLLOWUP.md`; `Paper Files/tables_theory/field_windows.tex` | T3: immediate-expiry bound rejection and cap-two both leave 242 flagged-window requests, while cap-two loses 68% of outside-window reference matches | A specific observed comparison, not universal dominance or physical benefit |
| `request_split.tex`, `freeze_output.tex` and existing follow-up CSVs | Newly accepted versus held sources; freeze versus recovery; each policy's clean trace | Logged-message age is not independently verified acquisition age |
| `matching_tolerance.tex` | pH example: 7% fewer total requests but 66% unmatched at four intervals | Demonstrates endpoint differences; unmatched is not known-needed |
| `transfer.tex`; `docs/theory/RESULTS.md` with revision caveats | Failed temporal-transfer criterion and variability of repeat costs | Cannot certify future healthy loss or identify a healthy distribution |
| `docs/multisite/RESULTS.md`; `IDENTIFICATION_RESULTS.md` | Independently logged EC requests; failed physical-response identification | No delivered volume, causal crop benefit or validated plant model |
| `Code Files/Controller Firmware/` | Dated source mechanisms and version uncertainty | Does not establish the exact deployed sensing chain |

Use three principal illustrations: T3's simple-rule comparison, the split between
newly accepted and held sources, and mismatch versus request-count loss. Preserve
original denominators, exploratory labels, failed hypotheses and dependence
warnings. Existing policies illustrate the problem; they do not validate a newly
derived policy. No new empirical score, favorable subset or uncertainty interval
is required or authorized.

**6. Execute in gated milestones, with an independent challenge before writing.**

| Milestone | Concrete output | Decision |
|---|---|---|
| M1: novelty and scope | Exact proposed central statement; prior-art comparison; frozen evidence list | Continue only if a specific structural gap remains. Unavailable decisive literature leaves a qualification. |
| M2: problem specification | Definitions, information restrictions, state/event order, service endpoint and non-vacuity examples | Independent reviewer can reconstruct the problem and finds no oracle access or invented truth labels. |
| M3: core derivation | T1/T2 support and T3 proof attempt, with a constructive witness or a documented obstruction | Continue toward an ambitious paper only with a substantive exact feasibility/attainability result. |
| M4: ambitious extension | T4 proof or a rigorous restriction/no-improvement result; T5 applicability boundaries | Retain only proved statements. Narrow once to a meaningful class if needed; do not keep adding assumptions to rescue a title. |
| M5: adversarial review | Claim-by-claim proof review and corrections independent of the derivation | Clear initial states, observation consistency, boundary equalities and the distinction between expected and worst-case guarantees. |
| M6: manuscript and package | Revised article/supplement, existing illustrations, provenance table, complete submission statements | Every headline claim maps to a proof or an existing artifact, and every remaining limitation is explicit. |

Keep the working derivations, counterexamples, literature matrix and decision
record in one authoritative future note, `docs/theory/COMMAND_FRONTIER.md`, once
research begins. Do not create empty scaffolds now. Record failed proof attempts
and narrowed assumptions there; the manuscript should present the final scientific
argument, not a chronological research diary.

The independent proof review must challenge: hidden onset knowledge; separate
clean/frozen optimization; demand already active at onset; active cooldown;
expired or missing sources; `P = 0` and `L = 0`; equality at age/persistence
limits; horizon boundaries; one-to-one matching and unmatched candidate requests;
resets that rearm a freeze; and different policy classes or assumptions being
compared as if they were equal. Where an edge case is excluded, justify the
exclusion and identify what the theorem then does not cover.

Do not promise a submission date before M3/M4. A research result cannot be
scheduled as if it were a routine edit. The first research action would be
M1/M2, not a manuscript rewrite or an experiment launcher. Preparing this plan
does not begin the derivations or revise the manuscript.

**The stopping rule is part of the plan.**

Proceed with the ambitious article if there is at least one nontrivial structural
request-level theorem, tightness or exact feasibility in its declared class, and
a causal constructive rule or explicit infeasibility certificate. The assumptions
must remain relevant to the controller problem and the novelty comparison must
support the claimed difference.

Narrow the article if a meaningful restricted theorem survives but a general
claim fails. Preserve counterexamples and make the restriction visible in the
title, abstract and conclusions as appropriate.

Stop the new-optimal-supervisor claim if the result reduces to supplementary S3,
the old sample frontier, elementary identical-history reasoning, enumeration of
caps, or standard synthesis without a new structural result. Also stop expanding
if success needs a learned plant model, unidentified healthy probabilities, fresh
labels, new simulations or replay. Report the outcome and retain the narrower
design-analysis route; do not quietly change the no-experiment constraint.

**7. Rewrite only after the theorem survives.**

A provisional title is *Request and Service Limits of Single-Sensor Dosing
Supervision*. Add words such as "optimal" or "tight" only when the proved scope
justifies them. The intended contribution sequence is:

1. An observation and supervisor model that distinguishes receiving, accepting
   and acquiring evidence.
2. Request-level lower bounds and conditions for preserving specified service.
3. An attainable frontier or exact feasible-design procedure for the stated class,
   plus a state-aware separation if T4 succeeds.
4. Existing retrospective illustrations and explicit applicability boundaries.

Structure the article as problem and closest prior art; model and information;
lower bounds; constructive result and design procedure; existing illustrations;
limitations and engineering implications. Put classical sample-level knapsack
details and secondary historical analysis in the supplement. Rewrite the
introduction independently rather than following the supplied style reference's
sentence templates. Remove future-work promises to collect data that the authors
know cannot be collected.

Correct these existing issues as part of that revision: empty-state segment
initialization versus supposed recovered deployment state; omitted assumptions
on the exact condition; software bounds called physical bounds; universal
zero-cost claims; mixed firmware versions; and overbroad statements in old theory
notes. Mark superseded notes historical without rewriting frozen numerical
results or their original protocol record.

**The file scope is deliberately limited.** The present deliverable is this plan,
a README pointer and the AGENTS maintenance entry. Future analytical work can
reach the single proof note, `main_theory.tex`, `supplement_theory.tex`,
`title_page_theory.tex`, `highlights_theory.txt`, `audit_references.bib`, historical
notices in theory notes, and necessary conceptual diagrams. The blinded wrapper
already includes the main source. Verify it rather than duplicating prose.
Complete author-confirmed CRediT, funding and acknowledgement statements.

Preserve `isa-theory-r2`, historical supervisor semantics, results, raw data and
archived firmware. No source API, caller, fixture, configuration or export change
is needed for this theory-only plan. An implementation would require a separate
scope decision: `gate_theory.py` is shared by scripts 77, 78, 80, 81 and 83 and its
tests, so changing it can alter historical reproduction.

Do not run `make gate-theory`: it reruns experiments. Do not rerun script 84 as
mere formatting: it performs bootstrap resampling and rewrites numerical tables.
Script 81 can overwrite later corrected table fragments. Reuse the existing
fragments. Future `make paper-theory` and PDF inspection are document checks;
run builds in the prescribed container and preserve workspace ownership and
permissions. Any necessary editorial generator change must keep values and
frozen outputs intact, with no automatic regeneration.

Verification of this plan itself consists of source/path checks, scrutiny of its
assumptions and constraints, a reviewed documentation diff, and repository
consistency. A final theory revision needs independent proof review and document
checks, not a new empirical validation claim. Commit and push completed
documentation changes as required by AGENTS.md.

Not done by this plan: a proof, an implementation, a new experiment or a complete
full-text novelty review. The main risk is that the ambitious boundary is already
implied by established theory or becomes trivial under honest information limits;
the gates above are designed to detect that before a major rewrite.
