# R8 technical audit

## Scope and attribution

This is a source-guided, read-only review by a separate AI agent of
`scripts/94_isa_r8_jitter.py`, `R8_JITTER_PROOF.md`,
`scripts/95_isa_r8_controller.py`, `R8_CONTROLLER_METHODS.md` and their focused
tests. The review also inspected the relevant released scalar and MILP routines
in scripts 85 and 92. It is not a blind external referee report, a clean-room
implementation or human author approval. The collaborating agents use the same
model family, so separate-agent review does not remove shared-model error risk.

The reviewing agent authored script 96 and its precision note; it therefore
does **not** claim an independent audit of those files. The lead agent separately
reviewed their source, tests and proof note and reported no blocker before the
source freeze. That lead-agent review is attributed here rather than presented
as a second independent review by the author of script 96.

The lead executed scripts 94 and 96 from commit
`5aa3c0a7d380358174459d4b88e05747cae4d68b`. Their saved summaries and manifests
were read for this note. No computation was rerun for this audit, and no
additional execution was started while script 95's timing run was active.

## Jitter proof and implementation

No blocking mathematical or implementation error was found in the reviewed
statement. The proof first establishes identical source validity, then identical
demand episodes and persistence maturity, and finally identical cooldown and
request predicates by induction on previous requests. It also covers cooldown
permission on observations where the source is invalid; those flags can be
compared independently of whether a request is possible.

The strict lower bounds for positive persistence/cooldown and strict upper
bound for source expiry match the inclusive threshold conventions. The special
cases `P=0`, `L=0` with `q=1`, and `a=0` are consistent with at most one request
per observation. Exact rational margin calculations preserve whether the
supremum is included. The hypothetical `(P,L,A)=(24,600,72)` second setting has
inclusive certificate margin `4/19` seconds; both original NFT timer variants
have zero positive margin because persistence and expiry lie on tick boundaries.

The Boolean oracle checks one further refused observation than the released
scalar request oracle. At that final observation every source is necessarily
invalid, so the request masks remain legitimately comparable. The exhaustive
prefix clocks and two alternating tail patterns are accurately distinguished:
the latter are stress patterns, not all possible tail clocks.

The completed saved summary reports:

| Check | Comparisons | Mismatches |
|---|---:|---:|
| Clock-state equivalence | 1,767,840 | 0 |
| Boolean requests versus released scalar recurrence | 16,256 | 0 |
| Interior timer certificates | 160 | 0 |
| Strict/inclusive endpoint cases | 12 | 0 |

The saved margin and counterexample checks also report zero mismatches. These
counts describe overlapping deterministic software checks, not independent
empirical observations or a numerical proof of the general theorem.

## Paired cooldown and restricted solver methods

No blocking issue was found in the reviewed controller source and protocol.
The 600/608-second pairs preserve timestamp order, target indices, acceptance
vectors and all other timers. Each output selector operates on its own
regenerated accept-all reference; suppressed requests still advance the
reference cooldown. The explicit two-target `110` construction agrees with the
claimed target count. The code checks the six frozen R7 rows at 608 seconds and
requires exact nominal-clock target reproduction.

The feasible scaling family contains separated three-request blocks. Its
control intervals admit an independent scalar execution, including permanent
termination. In the infeasible family, the pinned middle pair violates cooldown,
source retention or persistence-reset spacing as intended. Widening other
windows cannot merge the pinned block with its predecessor: the construction
leaves a separation exceeding the cooldown even at the largest tested width.
Thus the cases exercise restrictions beyond startup and empty windows.

The solver and WindowGate receive the same windows and lexicographic objective.
MILP model construction and sequential solves are included in its timing;
WindowGate witness verification is excluded from its timed path. Solver limits
are treated as unresolved, not infeasible. Every planned repetition retains a
status, and summaries retain the resolved denominator, avoiding a claim that
censored calls were successful agreements.

One nonblocking metadata caveat: `method_order` records assigned order. A row
whose MILP call is skipped can still say `milp_first` although only WindowGate
was executed. Interpret that field alongside `status`; it is not evidence of
an attempted MILP call. This audit does not report script 95's ongoing runtime
results. Final integration checks can be appended after completion.

## Precision results and remaining limits

Reading script 96's completed output confirms that the saved R7 grid was
reclassified, rather than rerunning its 682,500 original retention computations.
There are 30,510 raw terminal-branch settings, including 4,904 empty settings and
25,606 nonempty settings. All 25,606 saved nonempty witnesses have pending
requests; branch-label, count and focused precision checks report zero
mismatches. This empirical wording concerns the saved witnesses, not all
histories of every adaptive optimal gate. The stronger constant-history
statement has a separate argument in `R8_PRECISION_AND_INTERFACES.md`.

The jitter result assumes a common acceptance word, sustained executable
demand, empty initialization and sample-evaluated timers. It preserves request
indices, not absolute-time deadlines. Failure of its sufficient inequalities
does not by itself prove that a particular measured clock or schedule fails.
The solver comparison uses declared synthetic design instances and cannot
establish universal runtime superiority. The proposed measurement proxy is an
architecture scenario, not a documented mandatory deployed interface.

None of these bounded checks establishes physical dosing benefit, practical
necessity of acceptance-only intervention, exhaustive literature priority,
external peer acceptance or human approval of the proofs. Manuscript, figure,
declaration and publication changes remain outside this audit. Final integrated
tests and protected-file checks are to be recorded by the lead agent.

## Final integration checks (lead agent)

The source-frozen controller run subsequently completed successfully: 12 paired
clock arms, six reproduced R7 rows, and all 576 solver calls resolved across
192 cases with three repetitions each. There were 288 feasible and 288
infeasible calls, zero mismatches, zero unresolved/skipped calls, and successful
execution of both returned witness types. The assigned-order/skipped-row caveat
therefore does not affect this completed run.

The final relevant regression suite passed 234 tests; targeted Ruff passed.
All source/input hashes in the three full-run manifests were recomputed and
matched. All 535 protected files remain byte-identical, with no added protected
files or graphical outputs. These checks are recorded in the raw logs,
`artifact_check.json` and `integrity_check.json`. None constitutes author
approval of the proof, a remote manuscript synchronization check or physical
validation.
