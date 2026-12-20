# ISA revision R5: finite source age, software and the quoted review

Prepared 2026-12-20 against `efedaa8` / `isa-request-windows-r4` and the review
quoted by the author. **Integrated and verified as `isa-source-expiry-r5`;
author-review draft, not submitted.**
This is an internal revision, not an external referee decision or submission.

The revised title is *Request-Schedule Realizability under Measurement Gating,
Source Expiry and Dosing Timers*. The central contribution is now the
finite-source-age block characterization and its exact compatibility boundary.
The zero-age request-window algorithm and exact-reference count result remain
explicit special cases with their original limits.

## What is concretely new in this revision

The [finite-age derivation](HELD_SOURCE_CANDIDATE.md) replaces the immediate
source-expiry restriction by a finite inclusive source age `a=floor(A/Delta)`.
For a prescribed sequence, first require startup `u_1>=p` and every adjacent
gap at least q. Partition the requests into maximal q-spaced blocks, with
first/last ticks `[b_j,v_j]`, and define

`s_j=b_j-p`, `E_j=max(v_j,b_j-p+a)`.

The complete block conditions are

`E_j <= min(v_j+q-1, b_(j+1)-p-2)` for every nonfinal block, and
`min(E_last,T) < v_last+q` for the final block.

They are necessary and sufficient under the declared model. A witness accepts
every tick in `[s_j,E_j-a]` for each block and refuses the others. The result
allows the actual controller to have restarted demand inside a q-spaced request
block; its proof constructs an equivalent continuous episode rather than
assuming that such restarts never occurred.

This yields an exact all-schedule condition:

`q >= max(p,a)+1`.

Under that condition, and only under that condition, every startup- and
cooldown-compatible finite request sequence can be realized for every horizon.
It also gives minimum forced block lengths and separates a finite scoring
horizon from a requirement to remain quiescent afterwards.

The worked example fixes `p=2,q=4,a=6,T=20`. Requests `(2,6,12,16)` are realized
by accepting at ticks 0 and 10. Requests `(2,8,12,16)` are impossible, despite
the same gap multiset `{4,4,6}`: the initial source needed for the request at 2
necessarily remains valid long enough to issue an unwanted request at 6.
The feasible example expires before its next possible terminal request, so it
does not rely on hiding an extra request beyond the scoring horizon.

This is a specific additional result with an explicit counterexample and
constructive proof. It is not a new general enforcement or reachability theory.
The [targeted novelty audit](R5_NOVELTY_AUDIT.md) identifies the closest sources
and remaining access/priority limits. Neither a name nor pseudocode establishes
novelty, and no literature search makes priority immune to challenge.

## Responses to all six issue groups

| Issue in the quoted review | Concrete action | Status and boundary |
|---|---|---|
| **Significance remains unresolved** | Move the finite-age theorem and exact persistence/cooldown/expiry compatibility boundary to the center. Show a request-block obstruction that an adjacent-gap test misses, including a fixed-horizon counterexample that also satisfies terminal quiescence. | **Materially strengthened, not certified closed.** This supplies a specific analytical design decision; it does not demonstrate physical benefit, a required crop deadline or ISA acceptance. The earlier internal rejection remains a historical assessment of the earlier article. |
| **Narrow novelty** | State the finite-age block language, constructive witness, forced-burst/terminal obligations and exact `q>=max(p,a)+1` boundary. Credit timed enforcement, uncontrollable events, temporal constraints and source-hold antecedents. Include a targeted primary-source comparison. | **Concrete analytical extension supplied.** Exhaustive priority remains unproved. No “first” or “unquestionable” claim is used. |
| **NFT has no placement penalty** | Retain that finding and generalize it honestly: `p=2,q=38,a<=4` remains in the full-schedule compatibility region. Use the chamber's already documented `p=2,q=1,a=4` to illustrate three forced requests after a newly initiated demand. | **Correctly bounded.** These are analytical substitutions of existing settings, not new empirical effects or evidence of dosing harm. A positive NFT penalty is not invented. |
| **No implementation; retrospective open-loop evidence** | Supply the A=0 WindowGate reference implementation and finite-age prescribed-schedule compiler, with focused functional checks against the existing timer supervisor. Preserve a separate status for old replays. | **Software artifact addressed, empirical gap retained.** Software correctness is distinct from deployment and physical validation. No new raw-log replay, plant experiment, benchmark or fitted model is added. |
| **Failed predictions** | Keep the 67/84 profile-transfer failure against the required 68/84. Correct the EC statement: zero cells met the required 20% improvement plus drift-only criterion; one cell slightly improved over Hold. Classify both as earlier negative findings, without using them as validation of the new theorem. | **Reporting addressed; findings remain failed.** Reframing does not reverse the outcomes or supply a validated plant simulator. |
| **Author details, Literati figures and algorithm name** | Keep author-only CRediT, funding and declaration fields blank as the author instructed. Preserve known corresponding-author information. Retain WindowGate as the existing descriptive label, without treating another naming approval as a blocker. Prepare/use the existing figure dependencies for remote synchronization. | **Name resolved as an editorial choice; author fields intentionally deferred. Literati upload remains blocked/unverified until the project can be accessed and the uploaded assets/build checked.** No missing author fact or upload receipt is invented. |

## Corrections to the review's factual summary

The [evidence audit](R5_EVIDENCE_STATUS.md) checked the current source, PDF and
stored results. Three corrections matter:

1. Here p counts elapsed persistence **intervals**. At zero source age, a
   demand starting at tick s requires accepted samples at s through s+p,
   which is p+1 samples. It is not a p-consecutive-reading counter.
2. The 114,250/116,901 figure is an aggregate from the earlier injected-freeze
   replay outside a sufficient timing condition. It is not observed fault
   prevalence or validation of WindowGate. Held readings were involved in
   70,629 of those outside-condition cases, while 43,621 requesting cases used
   newly accepted repeats only.
3. The EC result is zero of eight meeting the predefined validation threshold,
   not zero showing any numerical improvement over Hold. The stored line-2/T4
   primary-horizon RMSE is 9.2495 versus 9.3105 for Hold. The NO-GO remains.

The source-age distinction also fixes the r4 diagram's overbroad statement:
refusal immediately clears demand only with zero maximum age. With positive
age, it stops refreshing the source but cannot immediately revoke it.

## Software and verification record

- Reference implementation: [`src/aasvr/window_gate.py`](../../src/aasvr/window_gate.py).
- Focused software checks: [`tests/test_window_gate.py`](../../tests/test_window_gate.py).
- Existing independent timer semantics: `src/aasvr/reanalysis.py:authorize`.
- Mathematical derivation: [finite-age note](HELD_SOURCE_CANDIDATE.md), with
  independent AI-assisted checks by the coordinating and literature-audit
  agents. These are not external peer review or machine-certified proofs.

WindowGate remains specifically the immediate-expiry request-window algorithm.
The finite-age compiler checks a prescribed sequence; it does not solve a
general positive-age request-window or joint-budget optimization problem.
Neither implementation is a deployed dose controller or a sensor-fault detector.

The final implementation has **45 passing deterministic functional tests**.
The focused pytest command disabled its cache; targeted Ruff checks passed.
No pre-existing source implementation was modified, and no full research test
suite was run because it includes simulations and analysis pipelines.

```bash
docker compose run --rm --user "$(id -u):$(id -g)" project-shell pytest -q -p no:cacheprovider tests/test_window_gate.py
docker compose run --rm --user "$(id -u):$(id -g)" project-shell ruff check --no-cache src/aasvr/window_gate.py tests/test_window_gate.py
```

The independently reviewed finite-age theorem is Proposition 1, the zero-age
gap specialization Proposition 2, WindowGate Proposition 3/Algorithm 1, and
the exact-time count bound Proposition 4. Corollary 1 states the full-schedule
compatibility boundary. Two further integration corrections clarify that
sampled immediate expiry means `floor(A/Delta)=0`, and distinguish the separate
negative identification result from the theory-stage hypotheses.

Final document checks:

- Author and blinded manuscripts: **25 pages each**; supplement: **30 pages**;
  separate title page: **1 page**. Abstract: **118 words**. Five highlights
  have 70, 64, 73, 65 and 77 characters excluding bullet markers.
- Built in the existing pinned TeX Docker image. Final logs contain no
  undefined references/citations, duplicate labels or overfull boxes.
  Extracted PDF text contains no missing-reference markers.
- Blinded text contains no author names, affiliations, email or identifying
  repository URL from the author block. All four PDFs were visually inspected
  in contact sheets, with enlarged theorem, algorithm and evidence pages.
- All author-only declaration headings remain blank as instructed. Existing
  confirmed author/contact text is preserved. The statement that the authors
  had already reviewed the AI-assisted text was removed pending confirmation;
  actual AI assistance remains disclosed.
- Research scripts, configurations, raw data, frozen numerical outputs and the
  companion audit manuscript remain unchanged. The only new software is the
  two-function reference module and its focused tests. User-supplied untracked
  `Au25Contingency.pdf` and `data/Actual/` were not modified or staged.
- Unchanged diagram PDFs regenerated during the document build were restored.
  Artifact ownership/permissions and whitespace checks passed.


## Submission material and remaining limits

The [cover-letter draft](../../Paper%20Files/cover_letter_theory.md) and
[highlights](../../Paper%20Files/highlights_theory.txt) describe the finite-age
result and reference software. The letter remains unsent. Author-only fields
are left blank for later completion; historical funding support is documented
in the evidence audit but not automatically assigned to the new analysis.

The [Literati upload record](LITERATI_UPLOAD_R5.md) describes the local
[complete archive](../../Paper%20Files/literati_upload_r5.zip): 38 project files,
including 14 external image dependencies, plus an upload README and a manifest.
Its sources and figures were integrity-checked after extraction. A separate
Docker build of the extracted package verifies dependency completeness.

Remote upload is **blocked**, not completed. No Literati connector was found,
and the browser tool failed before opening a surface with
`Managed execution requires a usable CODEX_CLI_PATH`. The repository has no
project URL. No approval is missing; a working project/browser connection is
needed to upload and verify Literati. Local packaging is not a remote receipt.

The revision does not establish physical dosing benefit, a crop deadline,
an immutable acceptance-only installation, exhaustive priority or journal
acceptance. These limits must remain in the paper instead of being treated as
resolved by stronger adjectives or by implementation alone.
