# R10 AI-assisted technical audit

This is an internal source-guided technical check, **not human author
verification, independent peer review, or formal proof-assistant verification**.
The reviewing agent read scripts 100 and 102 and their proof/method notes without
changing them or rerunning their experiments. It authored script 101 and later
audited that script's saved artifacts; it does not claim independent authorship
of the comparator implementation. Separate agents' checks can still share
model-family errors.

## Assigned-target theorem and sampling coverage

Reviewed `scripts/100_isa_r10_elapsed_checks.py`,
`docs/theory/R10_ELAPSED_THEORY.md`, and the frozen
`src/aasvr/elapsed_gate.py`. The source freeze is `7c3e6d4`.
No blocking discrepancy was found in the reviewed argument or instrumentation.

Episode ownership stays fixed when an expired target pointer advances. The
gate cannot refresh the old episode's source for a new target until an invalid
observation clears the old demand. After a request, `A<L` prevents another
request from the old source before cooldown ends. These facts support the
assigned uniqueness statement; they do not make overlapping service windows
disjoint or justify raw interval-membership uniqueness.

For lateness, the preceding target must have been served by its own episode.
The strict separation inequality guarantees a refused clearing observation
before `x_i-P`. Subsequent acceptances preserve demand until the persistence
and cooldown bounds permit a request. The finite-record version brackets the
interval from the previous target through the current fixed deadline and
includes intervals crossing those endpoints. Local gamma is calculated
without selecting a segment based on the current service outcome. It is a
conservative retrospective sufficient certificate, not a prospective clock
guarantee or a necessary feasibility condition. Zero persistence, zero age,
late old-episode requests and finite record truncation are explicitly covered.

The saved `elapsed/summary.json` reports 57,344 bounded exhaustive cases plus
5,000 seeded cases, 12 recorded/nominal arms and zero mismatches. This audit
read those outputs; it did not independently rerun them. At the recorded
64-second allowance, `recorded_coverage_summary.csv` reports 1,918 certified
transitions, all served, and 871 uncertified transitions, of which 217 are
nevertheless served. The first target is separate. The whole-record maximum
gap is 32,295 seconds, precluding a global 64-second certificate from the
`2*gamma` condition. The local results do not hide that global failure.

## Exact synthetic feasibility calculation

Reviewed `scripts/102_isa_r10_exact_share.py`, its tests and
`docs/theory/R10_EXACT_FEASIBILITY.md`, frozen at `6696945`.
No blocker was found in the state reduction, counting weights or rounding proof.

At a fixed last request, the remainder `r=max(0,b-p+a-t)` captures the future
forced-validity constraint. A cooldown-spaced continuation replaces it with
`max(0,r-q)`; a restart requires `r<q` and a gap of at least `r+p+2`. Smaller
remainders dominate larger ones at the same request tick for both subsequent
transitions and permanent termination. Keeping an attained minimum per window
offset therefore preserves existence of a completion.

The normalized state and next gap determine the next state. Initial translation
by `X_0` preserves empty initialization and permanent quiescence, so the exact
denominator is `9^11`, not an unreported Monte Carlo sample. Infeasible states
retain their weight. The rounding argument for width at least four and age at
most five is valid for the separated R9 generator; it is not a claim for
arbitrary overlapping windows.

The saved exact-share outputs report 104/104 resolved cells with no resource
limits, 1,215 scalar-oracle comparisons and 1,701 released-compiler comparisons,
all without disagreement. The validation formulations and bounded domains are
correctly distinguished from a general proof. The five highlighted percentages
match the review's rounded values. In particular, `113993/31381059609` is a
positive probability of about `0.000363254%`, so zero Monte Carlo successes
must not be called impossibility. `exact_share/postrun_audit.json` records
mass/fraction/monotonicity checks; this reviewing agent read that record rather
than independently rerunning the full DP.

## Saved comparator-artifact audit

After the root ran script 101 from `6696945`, this agent reconstructed all 60
arm summaries from `comparison/target_records.csv.gz` and `request_events.csv.gz`:
147,540 target rows and 108,078 requests. The check covered counts, one-to-one
event assignments, sample denominators and lateness quantiles. It reconstructed
all 12 fixed-versus-feedback target-set comparisons and checked all nine
source/input hashes. The failure file is empty. The audit record is
`comparison/postrun_audit.json`; no experiment was rerun for this step.

The interpretation must follow the result: at the primary 64-second allowance,
both policies serve the same 2,136 targets with 13 extras. The predetermined
policy serves at least as many targets with no more extras at every tested
allowance. These data do not establish a benefit from supervisor-state
feedback. Overall service is 76.56%; 99.12% is conditional on individual
sample coverage, not a jointly achievable optimum. The unfavorable 16-second
result remains in the saved tables and result note.

No manuscript or image changed in these checks. The full manuscript's earlier
proofs were not re-audited here. Human proof/code approval, actual author
oversight, declarations, field performance and a deployed mandatory
acceptance-only interface remain outside this technical audit.
