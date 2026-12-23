# R12 review assessment and focused next-step plan

Date: 2026-12-23. Assessed checkout: `98804f9`, the commit tagged
`isa-finite-age-r12`. This is a response plan, not an implemented revision or
an actual ISA editorial decision. The supplied review is AI-simulated; its
reported independent checks were not rerun here.

## What the review changes

It supports preserving the central regular-clock results, the existing
quadratic WindowGate implementation, the fair fixed/elapsed comparison and
the Mycodo evidence. It does not identify a new counterexample to the central
block theorem or retention formula. The remaining scientific correction is
chiefly the scope of the fixed-window recommendation. Stronger presentation
of existing Mycodo results requires no new experiment.

ISA's [official scope](https://www.isa.org/transactions) includes discrete-event
control, scheduling and analysis supported by credible examples and explicit
practical implications. The current evidence fits that analytical scope;
the review's scores do not predict journal acceptance. No further greenhouse
trial is needed to address this review within the paper's stated software and
analytical scope. Physical dosing benefits remain unestablished.

## Priority and completion criteria

| ID | Priority / current state | Action and completion criterion |
|---|---|---|
| R12-01 | Essential; open | Qualify fixed-window use in Section 8 and design step 6. Establish precisely what the sufficient safeguards guarantee; count their reset coverage on saved timestamps before attaching them to the recorded example. |
| R12-02 | High; numbers already saved | Present the Mycodo comparison: 72 schedules, 48 feasible, compiler exact on 48/48, latest-reading comparator exact on 36/48 with 26 extras in the other 12. Keep the separate fixed-opportunity model and both policies' advance knowledge explicit. |
| R12-03 | Essential; extraction pending | Separate acquisition reuse, stored-row reuse and expiry. Extract both common-threshold and policy-specific age counts from saved traces with explicit timestamp definitions and denominators. |
| R12-04 | Essential clarification; open | Scope interface containment and replace “the backward pass is needed” with the precise greedy-failure statement. |
| R12-05 | Recommended; analytical check supports formula | Add exact selector probabilities for the specified base generator, with a short proof and independent finite checks before integrating them. |
| R12-06 | Valuable; candidate only | Investigate a sufficient fixed/elapsed equivalence corollary. Do not infer identical request sequences from equal service/extras. |
| R12-07 | Optional research; unverified | Investigate a linear-time threshold formulation separately. Preserve the validated quadratic algorithm unless proof and validation are complete. |
| R12-08 | Recommended wording; open | Make the abstract opening conditional and identify Mycodo as simulated execution under imposed demand. Consider adding “Request” to the title, subject to the authors' choice. |
| R12-09 | Locally resolved; final artifact check pending | References [10], [21] and [27] are already correct in local source, generated bibliography and PDF. Reconcile the reviewed/exported copy instead of changing correct entries. Check the final exported URL layout later. |
| R12-10 | Author-only; pending | Human proof/code approval, factual AI-method disclosure, competing interests and other author declarations. Retain blank author fields until supplied. |

## 1. Fixed-window safeguards: useful, but distinguish the conclusions

The supplied example is consistent with current sample-evaluated semantics:
`P=1, L=2, A=1, x=5, lambda=3`, samples `0,4,5,6.5,7,8,9`.
The fixed window `[4,8]` can request at `5,7,9`; the elapsed gate stops after
the request at `5`. A wide window therefore needs qualification even when
there is only one target.

The proposed conditions are:

\[
\lambda+A<L,\qquad
\exists t_k\in(x_i+\lambda+A,\;x_{i+1}-P)
\]

for each transition. The open endpoints matter: validity includes age `A`,
and the next window accepts at its opening. The intermediate sample must
observe expired demand while the gate refuses the reading.

Under the stated initialization and execution semantics, these conditions
are a plausible sufficient route to at most one request per target episode.
They do **not** guarantee service by the deadline: no suitable sample may
occur, or one request may occur after `x_i+lambda` but before source expiry.
Such a late request can still count as an experimental extra. Proposition 5's
separate sampling and lateness assumptions remain necessary to invoke its
sufficient service guarantee.

For the primary replay, `64+64<600` holds. Future evidence extraction should
list every reset interval, whether it contains an actual sample, its adjacent
targets, and the gate states. Report the number covered and uncovered out of
the 2,789 transitions; do not substitute the unrelated 1,918 Proposition 5
certificates. Record tail/horizon coverage separately.

For a sequence-equivalence corollary, require the same initial empty state,
sustained demand, timestamps, timers and update order, with safeguards over
the whole target prefix. Alternatively, explicitly establish equal incoming
cooldown state or both cooldowns inactive before a local comparison. Resetting
demand does not reset cooldown, so local reset coverage alone cannot erase
different earlier request times. First prove the claim, then check complete
request sequences, including failures and extras, against saved traces and
small synthetic boundary cases. Human verification remains outstanding.

The current primary replay is **not** evidence of identical sequences:
[the saved comparison](R10_COMPARISON_RESULTS.md) reports equal served-target
sets and 13 extras each, but 95th-percentile lateness is 31 s for the elapsed
gate and 30.25 s for the fixed gate. Equality of aggregate results must not be
relabelled a proved algorithmic equivalence.

## 2. Mycodo: use the existing stronger comparison and correct age labels

The 48/48 versus 36/48 comparison is already in supplement S12
(`Paper Files/supplement_theory.tex`, paragraph after Proposition S7), and in
[MYCODO_RESULTS.md](MYCODO_RESULTS.md). The main text currently reports only
the compiler's 48 successes. Move the comparison into the main results when
paper editing is authorized; do not run another study solely to repeat it.
This validates the separate fixed-opportunity construction in pinned controller
functions with explicit adapters, not Proposition 1's different cooldown model.

For freshness, use the existing controller `requests.csv.gz` and case summaries
under `results/mycodo_study/`. Select permitted requests inside each case's
evaluation horizon; keep blocked attempts and tail requests separate. Join
dosing-query records by case, time and row identity to confirm the actual age
setting. Produce columns for:

1. Repeated original acquisition and repeated stored row, with their distinct IDs.
2. Original acquisition age above the common 360 s threshold.
3. Original acquisition age above the arm's 299 or 360 s value.
4. Stored-row age above that arm's actual configured row-age threshold.

`source_age = request_time - raw_time`; `stored_age = request_time - timestamp`.
The oldest validation-input age (`max_input_age`) is a separate provenance
quantity and must not silently replace either. Ordinary Verification's
configured expiry applies to the stored row. Thus the 99 requests with
original age above 360 s under the 299 s arm do not themselves demonstrate a
violation of that stored-row filter. Column 3 evaluates an acquisition-age
contract at the same numerical threshold; label it accordingly. Origin
preservation and single-use behavior remain distinct properties.

## 3. Interface scope and exact selector probabilities

Within Definition 5's exact-reference retention problem, every gated request
schedule is a subset of reference requests, which an unrestricted output
selector can retain. Outside this restriction, neither interface uniformly
dominates across parameter regimes; do not claim incomparability for every
fixed parameter setting. Equality of optimal retention counts alone does not
establish equality of feasible schedule sets.

Replace the backward-pass necessity claim with: “Greedy forward selection
can fail even when a feasible schedule exists. The backward pass identifies
the partial schedules that admit a feasible continuation.” Other complete
procedures can also solve the problem.

For the saved base generator only (`p=2,q=4,N=12`, independent slacks uniform
on `0,...,8`, width `w` counted in consecutive ticks), the proposed expression
passes a source-level analytical check:

\[
\Pr(\text{selector feasible})=
\left[\min\left\{1,\frac{2w+1}{9}\right\}\right]^{12}.
\]

For `w=1,2,3,4–8`, this gives approximately **0.000188%, 0.086443%,
4.900793%, 100%**. Slack residues modulo four have multiplicities `3,2,2,2`;
conditional survival from each acceptable phase is constant. This does not
require independent window phases. Starts are separated by at least four
ticks, ensuring selected reference ticks are distinct.

The selector depends on the initial phase, so its full probability space is
`9^12`, whereas acceptance-gate translation invariance permits `9^11` gap
sequences. Do not reuse that initial-offset reduction for the selector.
Save a proof and independent short-horizon enumeration before replacing a
published curve; no such new enumeration or graphical change occurred here.

## 4. Optional linear algorithm: a separate, bounded research task

The review's threshold proposal is promising, not established by this
assessment. The prototype was not supplied. Its reported validation counts
must remain attributed to the reviewer.

Before implementation, prove downward-closed suffix viability in
`E=max(t,b-p+a)` for fixed `t`, derive continuation/restart/terminal thresholds,
and show how to reconstruct the same lexicographically selected witness.
Cover both terminal contracts, zero persistence, empty/overlapping windows,
input ordering/normalization, compact interval output and arithmetic/hash
assumptions in the claimed total complexity. Then compare an independent
implementation with the frozen quadratic compiler, exhaustive small domains,
seeded larger cases and the existing optimization oracle. Include restricted
parameter regions. Keep the current algorithm if any proof obligation remains
open; this enhancement is not needed to correct the essential review issues.

## 5. References, disclosure and final artifact consistency

Read-only extraction of the current PDF confirms **29 pages locally**. The
existing R12 build log records 30 pages in the Literati preview; the review
also says 30. This difference is consistent with the documented renderers,
but the remote preview was not inspected in this task.

All three alleged bibliography errors are absent from the local `.bib`,
`.bbl` and PDF:

- [10] uses 2019 for volume 29(1), pp. 169–214. The publisher separately lists
  online publication in 2017: [Cambridge record](https://www.cambridge.org/core/journals/mathematical-structures-in-computer-science/article/abs/optimal-enforcement-of-timed-properties-with-uncontrollable-events/44DC95D658B6990D63FA74A0E8833C34).
- [21] uses EuroGNC 2024, matching the [official proceedings](https://eurognc.ceas.org/archive/EuroGNC2024/html/CEAS-GNC-2024-013.html).
- [27] renders “Control & Automation”, with no literal HTML entity.

Use content anchors and verify the final exported artifact, rather than
assuming the supplied review's page numbers identify the current local copy.
A compact software citation can improve the long repository URL; do not
invent an archival DOI. Visual pagination remains a later authorized check.

The abstract can begin: “A dosing controller that retains its last accepted
measurement can continue requesting doses after subsequent readings are
withheld.” Explicitly state simulated Mycodo execution under imposed demand.
The proposed title adding “Request” is more precise about the measured object;
it remains an author choice.

The [Elsevier AI policy](https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals)
supports separate manuscript-preparation disclosure and reproducible disclosure
of research-method use. Record actual tools/versions, purposes and real human
verification, without inventing missing historical model details or author
approval. Existing [author worksheet](ISA_REVISION_PACKAGE/AUTHOR_VERIFICATION.md)
remains the starting point. Declarations and signoffs stay blank as instructed.

## Execution order and limits of this assessment

1. Prepare the fixed-window correction and scope clarifications; extract reset
   coverage and correctly labelled age counts from existing saved artifacts.
2. Prepare main-text Mycodo comparison and conditional abstract wording.
3. Verify and save the small exact-selector proof/checks. Pursue gate equivalence
   only with explicit state assumptions and complete-sequence comparisons.
4. Complete human verification/declarations; then integrate the approved text
   and any approved figure changes in a later manuscript revision.
5. Keep the optional linear algorithm independent of submission readiness.

This task read selected source/proof/result records, checked the review's
new proposals at assessment level, verified the three references against the
built PDF and primary records, and saved this plan. It did not rerun published
numerical studies, execute the proposed new checks, certify a new theorem,
inspect the full remote manuscript, edit the paper/graphics, or complete any
human signoff. Existing numerical claims retain their original provenance.
