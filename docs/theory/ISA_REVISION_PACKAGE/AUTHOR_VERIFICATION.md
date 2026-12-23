# Author verification and disclosure worksheet

Prepared 2026-12-22 for the proposed ISA revision package. This is a review
worksheet, not a completed author declaration. It uses the current
`isa-finite-age-r11` source, the R10 records and the completed Mycodo software
study. No experiment was rerun and no manuscript, figure or historical record
was changed in preparing it. All human signoffs and author-only fields remain
blank, as requested.

## What is already checked, and by whom

The saved evidence includes mathematical arguments, bounded computational
checks, independently written software oracles, real query-interface fixtures,
regression tests and source/result audits. These were AI-assisted internal
activities. Different agents or implementations do not constitute independent
human review or an external peer-review decision. Passing a finite test domain
does not prove a theorem. **Human approval of the proofs, code interpretation,
literature and final submission remains unrecorded.**

Start with these versioned records:

- [Current manuscript source](../../../Paper%20Files/main_theory.tex) and
  [supplement source](../../../Paper%20Files/supplement_theory.tex), revision
  `isa-finite-age-r11`. Source labels below are stable review anchors; page and
  figure numbers can change during a later authorized revision.
- [R10 author-review record](../R10_AUTHOR_REVIEW.md),
  [technical audit](../R10_TECHNICAL_AUDIT.md),
  [run log](../R10_RUN_LOG.md) and
  [saved final audit](../../../results/isa_review_r10/final_audit.json).
- [Mycodo methods](../MYCODO_STUDY_METHODS.md),
  [source audit](../MYCODO_TECHNICAL_AUDIT.md),
  [results](../MYCODO_RESULTS.md) and [run log](../MYCODO_RUN_LOG.md).
  The study release is `isa-mycodo-software-study`; the support source freeze
  is `30356c7`, and the controller/database source freeze is `664d78f`.
- [Upstream source manifest](../../../results/mycodo_study/source_manifest_v2.json)
  identifies ten pinned source/license files for Mycodo v8.20.3, commit
  `f243e649c0a846fe83fe94907c7f2c23bdc2c473`. The local cache is reacquirable
  with script 107; do not substitute the moving upstream main branch.

The [saved test output](../../../results/mycodo_study/tests_stdout.txt)
records 541 passing repository tests; the separate
[validation summary](../../../results/mycodo_study/validation_summary.json)
records source/artifact checks. The database fixture passed 20/20 cases;
all 48 feasible compiled schedule witnesses executed exactly. Those are
different checks with different scopes, not numbers to sum into an overall
count of independent experiments. The original development smoke with an
incorrect missing-row sentinel remains explicitly superseded; only the frozen
full-run outputs support the reported study results.

## Mathematical review checkpoints

For each item, the human reviewer should annotate the actual statement and
proof, record boundary cases checked and link any correction. A signature
should refer to a precise commit and the reviewed artifacts, not merely this
worksheet. A later numerical rerun can support this review but cannot replace
the reasoning; none is being requested or performed by this document.

### P1 — Supervisor, block criterion and source-age bounds

Read manuscript labels `def:supervisor`, `prop:held`, `cor:timerboundary`,
`cor:repair` and `prop:schedule`, together with
[HELD_SOURCE_CANDIDATE.md](../HELD_SOURCE_CANDIDATE.md) and
[finite_age_windows.py](../../../src/aasvr/finite_age_windows.py).

- Check update-before-expiry order, inclusive age, empty initialization,
  elapsed-interval persistence, request-relative cooldown, sustained executable
  same-direction demand, and the absence of another inhibitor.
- Verify necessity and sufficiency of the block inequalities, including
  `p=0`, the empty schedule and the distinction between finite horizon and
  permanent quiescence. Check the constructive acceptance intervals rather
  than assuming they are the only possible intervals.
- Verify the all-horizons quantifier in `q >= max(p,a)+1`, the counterexample
  outside that region, and schedules that are infeasible at every source age.
  An infinite bound on admissible *finite* age is not a never-expiring source.
- Check the `0 <= a <= p` reduction. Use
  [R7_ALGORITHM_AND_AGE.md](../R7_ALGORITHM_AND_AGE.md) and the saved endpoint
  checks as corroboration, not a substitute for the proof.

### P2 — WindowGate correctness and resource assumptions

Read `alg:windowgate`, `eq:successor`, `eq:terminalstate`, `prop:windows` and
the proof in supplement S10; compare with
[finite_age_windows.py](../../../src/aasvr/finite_age_windows.py) and
[its tests](../../../tests/test_finite_age_windows.py).

- Verify that `(b,t)` retains all information needed for later feasibility,
  state merging loses no solution, the backward pass retains exactly viable
  states and the selection pass is lexicographically earliest.
- Verify both terminal contracts, empty/overlapping windows and the compact
  inclusive-interval output. Expanding all accepted ticks is not covered by
  a bound depending only on the number of window ticks.
- Check `t=b+(i-j)q` and the summed state/transition bounds. The current
  statement is expected `O(N+K^2)` time **and space**, under unit-cost tick
  arithmetic and expected constant-time hashing; it is not a bit-complexity
  or worst-case hash-table guarantee.

### P3 — Finite-age guaranteed count

Read `def:retention`, `prop:service`, `eq:placement` and
[R7_RETENTION_THEORY.md](../R7_RETENTION_THEORY.md); inspect
[finite_age_retention.py](../../../src/aasvr/finite_age_retention.py) and
[its tests](../../../tests/test_finite_age_retention.py).

- Check `max_g min_y`, the constant-history upper bound and the attainable
  history-independent construction. Do not convert this into a pointwise
  upper bound on every changing history.
- Check `p>=1`, finite-horizon exact-reference-time retention, freeze onset
  convention, `0<B<d`, and the separate `B=0`, `B>=d`, `n=0` cases.
- Verify minimum nonfinal run length, internal omissions and separation of
  run starts; then verify the sliding-window upper bound and both attainment
  branches. A final short burst must end at the last reference tick.
- Check all three zero-cost conditions, including `B>=r_min`. Confirm that
  25,606 refers to nonempty terminal-service settings; the 4,904 empty settings
  are excluded from that count. Terminal service with `n>0` can leave requests
  pending and is not a recurring-service or quiescence guarantee.

### P4 — Jitter equivalence and assigned elapsed-time service

Read supplement S10's jitter lemma,
[R8_JITTER_PROOF.md](../R8_JITTER_PROOF.md), manuscript `prop:elapsed` and
[R10_ELAPSED_THEORY.md](../R10_ELAPSED_THEORY.md).

- Verify strict versus inclusive timer inequalities, positive-timer
  assumptions, zero-timer exceptions, and the `a=A=0` exception to a blanket
  zero-jitter-margin claim. The jitter condition is sufficient; failure of
  its certificate does not prove that every compiled gate fails.
- Reconstruct the overlapping-window counterexample with targets 1 and 4,
  `P=1,L=3,A=1,lambda=5`. Both requests 1 and 5 belong to the first time
  window, but episode ownership assigns one request to each target.
- Check `A<L`, empty initialization, no reassignment of an old episode, the
  extended request envelope and the finite sampling-coverage requirement.
  Check the strict separation and both terms of the lateness bound.
- Review [script 100](../../../scripts/100_isa_r10_elapsed_checks.py),
  [tests](../../../tests/test_isa_r10_elapsed_checks.py) and saved
  [precision examples](../../../results/isa_review_r10/elapsed/precision_examples.json),
  including truncated records. The saved 62,344 synthetic cases with no
  mismatches do not constitute author proof approval.

### P5 — Exact synthetic probabilities

Read [R10_EXACT_FEASIBILITY.md](../R10_EXACT_FEASIBILITY.md),
[script 102](../../../scripts/102_isa_r10_exact_share.py) and
[validation records](../../../results/isa_review_r10/exact_share/validation.json).
Verify normalized-state equivalence, dominance reduction, transition weights
and the rounding construction. The denominator is `9^11 = 31,381,059,609`
equally weighted gap sequences of the specified generator, not a population
of industrial plans. Check the translation argument for the initial offset,
permanent-quiescence contract and the rare nonzero feasible cell. Retain the
qualifications on shared Monte Carlo plans and dependent counts.

### P6 — The separate Mycodo fixed-opportunity bridge

Read [MYCODO_FIXED_OPPORTUNITY.md](../MYCODO_FIXED_OPPORTUNITY.md),
[fixed_opportunity.py](../../../src/aasvr/fixed_opportunity.py),
[its tests](../../../tests/test_fixed_opportunity.py) and
[support audit](../../../results/mycodo_study/support/postrun_audit.json).

- Verify `C_i={j:s_i<d_j<=s_i+A and b_i<=d_j}` and why common age and
  same-direction demand make latest-row selection equivalent to existence of
  an eligible source. Explicitly check out-of-order arrivals and availability
  at a query, with its stated visibility order.
- Verify the safe-support union criterion and singleton-support condition.
  For quiescence, include actual later decisions through expiry, refuse future
  input and distinguish a known tail from unknown future timing.
- Check `60<delta<=300` for `H=300,A=360`, source availability and an imposed
  freshness ceiling. The inclusive right endpoint depends on the exclusive
  query-time boundary. The freshness ceiling is a sensitivity parameter,
  not a documented deployed Mycodo requirement.
- Do not transfer the manuscript's persistence/cooldown theorem unchanged:
  this model has fixed opportunities and no persistence or request-relative
  cooldown. The interval result is a modest analytical bridge, not a new
  standalone novelty claim. Abstract age zero is different from API age zero.

## Software, evidence and interpretation checkpoints

### C1 — Actual code versus adapters

Review [mycodo_harness.py](../../../src/aasvr/mycodo_harness.py),
[script 104](../../../scripts/104_mycodo_study.py), the pinned upstream files
and [MYCODO_TECHNICAL_AUDIT.md](../MYCODO_TECHNICAL_AUDIT.md).
Confirm that complete unchanged function modules execute constructors,
initialization and loops; framework services, queries/storage, clocks and
output threads are adapters. Only the imposed pH-demand path is exercised.
Origin preservation is a storage adaptation; once-per-original-identity
suppression has additional output authority.

Follow the entire missing-row path: the reader returns `[None,None]`, the base
controller passes it through, dosing can raise `TypeError`, and the outer
controller logs and continues. Confirm that the harness records only the
expected missing/None exceptions for continuation and reraises unexpected
errors. Inspect `controller/controller_errors.csv.gz`. Review the focused
tests for missing values, NaN, upserts, exact equality, delayed calls and
simultaneous publication/query ordering. The outer daemon's polling cadence,
thread concurrency and hardware were not executed.

### C2 — Real database conformance and provenance

Review [database methods](../MYCODO_DATABASE_METHODS.md),
[database results](../MYCODO_DATABASE_RESULTS.md),
[script 106](../../../scripts/106_mycodo_influx_check.py) and the database
[manifest](../../../results/mycodo_study/database/manifest.json),
[queries](../../../results/mycodo_study/database/queries.json) and
[boundary checks](../../../results/mycodo_study/database/boundary_checks.csv).

Confirm actual unmodified read/query helper execution against InfluxDB 2.7.12;
the adapter adds fixed `now()` but does not rewrite range/filters/`last()`.
Check inclusive lower/exclusive upper boundaries, integer truncation, the
zero/None `-99999d` fallback, latest timestamp, upserts and the empty sentinel.
Confirm synthetic inputs, saved server/image identity and no production data.
This is a real database check with adapted client transport, not validation
of application startup, authentication, asynchronous writes or the full stack.

### C3 — Counts, controls and comparison fairness

Review the saved data as well as their summaries:

- R10 [comparison records](../../../results/isa_review_r10/comparison/feedback_fixed_pairs.csv)
  and [target-level theorem coverage](../../../results/isa_review_r10/elapsed/recorded_target_coverage.csv.gz):
  fixed and elapsed gates both serve 2,136/2,790 targets with 13 extras at
  64 s. The 99.12% denominator is 2,155 individually sample-covered targets,
  not a jointly attainable optimum; overall service is 76.56%. There are
  1,918 certified transitions out of 2,789, all served; another 217 successes
  are uncertified, and the first served target is counted separately. At
  16 s, retain 939 served and 1,201 extras. No empirical feedback superiority
  follows from these results.
- Mycodo [cases](../../../results/mycodo_study/controller/cases.csv) and
  [recorded-clock rows](../../../results/mycodo_study/controller/recorded_clock.csv):
  preserve raw acquisition identity, stored-row identity, publication time
  and their distinct ages. Healthy equal-valued new acquisitions are negative
  controls. The 121,244 timestamps supply arrivals only; values are imposed.
  There is no target plan in this stress, so counts are not service rates or
  measured doses. Tail and exception denominators differ from in-horizon
  counts.
- Mycodo [schedule rows](../../../results/mycodo_study/controller/schedule_cases.csv):
  72 instances, 144 policy rows; 48 compiler-feasible, all exact. The fixed
  latest-source policy is exact in 36/72; within the 48 feasible cases its
  remaining 12 produce 26 extras and no misses. Both policies know the full
  plan and arrival clock. The 24 infeasible compiler cases are not failed
  executions or successful empty schedules.
- Mycodo [precision records](../../../results/mycodo_study/controller/precision.json):
  shorter nominal age does not ensure one use under delayed calls; age 299
  permits the source at 598 s to request at 599 and 600 s. A once-per-source
  rule is not by itself a freshness rule. Preserve both negative results.

### I1 — Engineering recommendations and submission interpretation

Review the manuscript's Discussion steps against the actual theorem domains.
In particular, step 5 must retain finite-horizon exact-reference-time and
`p>=1` qualifications; step 6's informal “two sampling intervals” language
must not replace Proposition 5's coverage, separation and cooldown conditions.
An output selector requires distinct increasing reference ticks; it cannot
create shifted requests. The R11 introduction's measurement proxy is a
proposed architecture. Mycodo supplies evidence of retained-source software
behavior, not an inaccessible-firmware deployment or proof that the proposed
gate is necessary. Timestamp preservation is a simpler successful remedy for
the tested age contract. No physical dosing benefit, crop improvement,
unquestionable novelty or acceptance probability is established.

Verify all citations against actual sources, including the upstream version
and the scope of the literature read. Check the final authorized PDF's
bibliography and figure/data consistency separately after any later edits.
Keep the failed older criteria (67/84 and 0/8) visible and correctly scoped.

## Blank human review record

Add an annotated proof, code-review note or independently prepared calculation
for each completed item. Record unresolved issues rather than signing around
them. All cells below are intentionally blank.

| Item | Human reviewer | Date | Reviewed commit/artifacts | Outcome and correction record | Signature/approval |
|---|---|---|---|---|---|
| P1 — Core characterization | | | | | |
| P2 — WindowGate | | | | | |
| P3 — Guaranteed count | | | | | |
| P4 — Jitter/assigned service | | | | | |
| P5 — Exact probabilities | | | | | |
| P6 — Fixed-opportunity bridge | | | | | |
| C1 — Function execution/adapters | | | | | |
| C2 — Database/provenance | | | | | |
| C3 — Results/comparison interpretation | | | | | |
| I1 — Scope, recommendations, references | | | | | |
| Final manuscript, supplement and figures | | | | | |

## AI-use inventory and draft disclosure

The official [Elsevier journal AI policy](https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals)
was checked on 2026-12-22; the page identifies its update as December 2026.
It calls for a separate preparation declaration naming tools, purpose and
author oversight, and reproducible disclosure of research-method use,
including tool/model, version and developer. Authors remain accountable for
verification. Do not assert completed oversight before the actual review.

| Field | Verified record or intentionally incomplete entry |
|---|---|
| Present tool and developer | OpenAI Codex agent environment; OpenAI |
| Present model identity exposed by runtime | GPT-6-based Codex |
| Exact deployed model snapshot/build | Unknown; not exposed. Author-retrieved identifier: ______ |
| Delegation | Same-model AI agents; not human expert reviewers |
| Current documentation task date | 2026-12-22 |
| R10 recorded identity/dates | R10 record describes OpenAI Codex/GPT-6 family, local 2026-12-21 with full manifests dated 2026-12-22 UTC; exact snapshot not established |
| Earlier historical tool/model/version inventory | ______; recover from actual session records rather than infer from the present runtime |
| Analytical/code tasks documented | Derivation and proof repair; algorithms and tests; source inspection; software experiments; result extraction and internal cross-checks |
| Writing tasks documented | Manuscript drafting/restructuring in earlier revisions; research notes, correction plans, source-backed interpretation, documentation and proposed captions |
| Work in this package | Documentation only; no manuscript editing, image generation, new experiment or rerun |
| Human verification actually completed | ______ |
| Exact approved artifact release for submission | ______ |

**Methods disclosure draft — incomplete, for author verification:**

> AI assistance was used in developing mathematical arguments, verification
> code, software-study protocols and analysis documentation. The documented
> R10 and Mycodo work used the OpenAI Codex agent environment; the present
> runtime identifies the assistant as GPT-6-based Codex. The exact deployed
> snapshot is not exposed [additional verified tool/version history: ______].
> Assistance included the assigned-target proof repair, exact feasibility
> calculation, pinned-source controller/query harnesses and internal
> computational checks. Reproducible methods, frozen source, parameters,
> bounded verification domains, development corrections and saved outputs
> are recorded in the repository [approved release: ______]. Separate code
> paths, real database fixtures and source/result audits provide computational
> checks; these do not replace mathematical proof or human review. Human
> verification comprised [reviewer names, specific procedures, dates,
> corrections and outcomes: ______].

This draft names recorded tasks; the authors must confirm the complete history
and which tasks are included in the eventual paper. Do not retroactively label
older analytical work with today's model version. Public specifications,
source, parameters and verification records support reproducibility; private
reasoning traces are neither requested nor included.

**Separate manuscript-preparation declaration draft — incomplete:**

> During preparation of this work, AI tools were used for drafting and revising
> text, organizing material, checking consistency and preparing revision
> documentation. Recorded assistance includes OpenAI Codex, developed by
> OpenAI [complete historical tools/models/versions: ______]. The authors'
> completed review and editing consisted of [actual procedures and responsible
> authors: ______]. [Author confirmation of responsibility for the submitted
> content: ______].

This is not a submission-ready declaration until the blank author statements
are supplied truthfully. It does not say that human review has occurred.

## Author-only information left blank

| Required information | Author entry |
|---|---|
| CRediT roles for each author | |
| Funding and grant identifiers | |
| Acknowledgements | |
| Competing-interest declaration | |
| Complete postal affiliations and correspondence details | |
| Approval of the final manuscript by all authors | |
| Confirmation of submission/exclusive consideration | |
| Approval of the AI-use disclosures and completed verification record | |

Do not interpret a blank as “none,” “approved” or “verified.” This worksheet
preserves the user's instruction to defer these entries.
