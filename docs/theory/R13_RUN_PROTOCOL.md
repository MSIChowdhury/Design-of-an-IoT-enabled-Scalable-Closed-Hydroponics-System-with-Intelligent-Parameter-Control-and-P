# R13 results-only follow-up: authorization and prospective protocol

2026-12-23. Starting commit: `2055578`; manuscript remains
`isa-finite-age-r12`. The author authorized all work in the
[R12 assessment](R12_REVIEW_ASSESSMENT.md), while explicitly prohibiting
manuscript, figure and plot updates. This includes the optional mathematical
investigations, but does not authorize fabricated human approval or physical
experiments. Author-only fields remain blank.

## Protected scope

New numerical outputs belong in `results/isa_review_r13/`, with scripts109–112,
focused tests, a separate candidate linear compiler and `R13_*.md` notes.
Script112 reuses the existing preservation checker and records a fresh R12
baseline. It protects paper/graphics, raw hydroponic inputs, previous results,
source, tests and historical theory records. The maintenance tracker/README/
AGENTS may record progress; earlier assessments and evidence stay unchanged.
Leave the pre-existing untracked personal PDF and `data/Actual/` untouched.
Do not run LaTeX, graphics generators or remote manuscript operations.

Use Docker project-shell for execution. First save the prospective method,
source and focused tests for each stream, then commit before its full run.
Label development smokes separately. This is a post-review investigation,
not preregistration. Record source revisions/hashes, actual domains, versions,
commands, failures and negative outcomes. Full output directories must refuse
overwrite; any changed-source rerun uses a new directory with an explanation.

## Questions fixed before full execution

1. Do the fixed-window timer/reset safeguards suffice for their precisely
   stated conclusion? Distinguish at-most-one request from timely service,
   and identical request sequences from equal service counts. Check the
   supplied counterexample, strict endpoints, horizon coverage and incoming
   cooldown state. Quantify reset coverage on the original recorded clock.
2. What do the saved Mycodo traces show when original acquisition age and
   stored-row age are evaluated separately at both common and arm-specific
   thresholds? Preserve tail/blocked distinctions and reproduce known counts.
3. Does an independent exact selector calculation establish the proposed
   base-generator probabilities, including the initial phase? Do not conflate
   the selector's `9^12` probability space with the gate's `9^11` reduction.
4. Can the proposed threshold state reduction produce a proved linear-time
   compiler with the existing contracts and lexicographic witness semantics?
   An honest counterexample or unsupported complexity claim is a valid outcome.

## Independent work streams

**Fixed windows (script109).** The owned method/proof note
`R13_FIXED_WINDOWS.md` specifies the synthetic grid before execution. Reuse
the recorded timestamps, target plan and saved R10 request records. Save
target-level reset coverage, request-sequence differences and state conditions,
alongside small independent synthetic checks. Existing core algorithms and
saved results remain frozen. A candidate equivalence claim must survive
boundary cases and cannot rely on headline equality of the primary replay.

**Evidence and exact selector (script110).** `R13_EVIDENCE.md` specifies joins,
denominators, exact probability calculations and finite oracle domains.
Reaggregate saved Mycodo records; do not rerun the controller/database study.
Reproduce the 72-schedule/48-feasible comparison, including the baseline's
36 exact outcomes and 26 extras. Save exact integer probability numerators
and denominators plus short-domain direct enumeration. All new plotted values
are CSV/JSON only; write future figure instructions without drawing them.

**Candidate linear compiler (script111).** `R13_LINEAR_WINDOW_GATE.md` contains
the independent derivation and verification/benchmark domains. Keep the new
implementation separate from the validated quadratic compiler. Prove
threshold sufficiency/necessity, terminal handling and reconstruction before
claiming complexity. Compare feasibility, lexicographic schedules and compact
witnesses against the old compiler and independent finite simulation, both
contracts, zero persistence, arbitrary ordered finite windows and restricted
parameter regions. Reuse saved optimization cases where possible. Repeated
timings must use matched inputs and preserve unfavorable outcomes; empirical
speed is not a proof of asymptotic complexity.

## Required deliverables and reporting

Save a consolidated results report, complete correction ledger/proposed text,
numerical figure/table instructions, source/command records and an updated
blank human verification/disclosure worksheet. The manuscript and graphics
remain unchanged even when supporting calculations finish. Already corrected
bibliography entries should be documented, not changed again. The optional
new algorithm remains separate until human mathematical and code review.

Run meaningful focused tests, a final repository suite and focused lint;
compare the protected baseline at completion. Commit and push verified
methods/results under the existing repository workflow. Do not reinterpret
AI-agent checks as human approval, software requests as delivered doses, or a
simulated minor-revision review as an ISA editorial decision.
