# R8 controller evidence: completed results

The paired clock experiment changes the recorded-clock result but does not
remove its central limitation. With the same nominal age-four acceptance
decisions, changing elapsed cooldown from 608 to 600 seconds increases exact
target matches from **783/2,128 (36.80%) to 903/2,128 (42.43%)**. It also
increases extra requests from 637 to 749. Both arms remain far from exact
realization on the recorded clock.

The restricted-region comparison completed all **192 problems and 576
repeated calls**, with **288 optimal and 288 infeasible solver decisions,
zero unresolved calls and zero disagreements**. Every problem has three
resolved repeats. These are computational results for declared controller
interfaces and constructed contracts, not new plant experiments.

## Execution and provenance

The source was frozen at commit
`d892345592673e57461b2ff6462655d831739537` before the full run. The recorded
command was `python scripts/95_isa_r8_controller.py`, executed through the
project Docker service. The run began at `2026-12-21T07:24:44.629508+00:00`,
completed with exit status zero, and took 502.689 seconds; the solver
comparison occupied 502.373 seconds. No other R8 research runner was active
during timing. Shared host load was not controlled.

The recorded environment was Python 3.11.17, NumPy 1.26.4, pandas 2.2.3 and
SciPy 1.13.1 on an AMD Ryzen 7 9800X3D, with 16 logical CPUs available to the
process. Thread-count environment variables were unset. See
[`environment.json`](../../results/isa_review_r8/environment.json),
[`manifest.json`](../../results/isa_review_r8/controller/manifest.json) and
[`controller_stdout.txt`](../../results/isa_review_r8/controller_stdout.txt).
The manifest hashes the new runner, frozen R7 controller implementation,
finite-age implementation, raw timestamp source, R7 comparison table and
prospective methods/protocol. All eight hashes still match after execution.

The run follows [R8_CONTROLLER_METHODS.md](R8_CONTROLLER_METHODS.md). It
uses sample-evaluated expiry and elapsed timers, empty initialization and
declared sustained demand. The gate was not installed in the NFT deployment.
The source-age mechanism, target windows and persistence choices remain
retrospective design assumptions. This work neither measures delivered doses
nor establishes a binding commercial acceptance-only interface.

## Paired 600-second and 608-second results

All 121,244 timestamp rows are retained in their original order. The target
set is fixed in both arms:

`U = union_j {2+114*j, 40+114*j} intersect [0,121243]`.

There are 2,128 targets, corresponding to the repeating reference-opportunity
word `110`. Both arms use `P=32 s` and `A=64 s`. Each gate keeps exactly the
same acceptance vector when the cooldown changes. The output selector keeps
the same target-index filter, applied to the accept-all reference generated
under the corresponding cooldown; suppressed reference requests still
advance its cooldown.

The complete recorded-clock results are:

| Policy | L (s) | Total requests | Matched targets | Missed targets | Extra requests | Matched / 2,128 |
|---|---:|---:|---:|---:|---:|---:|
| Fixed age-zero witness, executed with A=64 s | 600 | 2,141 | 1,022 | 1,106 | 1,119 | 48.03% |
| Fixed age-zero witness, executed with A=64 s | 608 | 2,141 | 886 | 1,242 | 1,255 | 41.64% |
| Age-four compiled gate | 600 | 1,652 | 903 | 1,225 | 749 | 42.43% |
| Age-four compiled gate | 608 | 1,420 | 783 | 1,345 | 637 | 36.80% |
| Output selector | 600 | 60 | 60 | 2,068 | 0 | 2.82% |
| Output selector | 608 | 59 | 59 | 2,069 | 0 | 2.77% |

On the nominal 16-second clock, all six arms produce exactly 2,128 requests,
match all 2,128 targets and produce zero misses or extras. The six L=608 rows
(three policies on each clock) reproduce the frozen R7 counts exactly.

The recorded-clock paired differences below use **600 minus 608**. A gained
target is present only in the 600-second arm; a lost target is present only
in the 608-second arm.

| Policy | Requests only at 600 | Requests only at 608 | Targets gained | Targets lost | Net matches | Net extras | Agreement change (percentage points) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed age-zero witness | 524 | 524 | 248 | 112 | +136 | −136 | +6.3910 |
| Age-four compiled gate | 343 | 111 | 196 | 76 | +120 | +112 | +5.6391 |
| Output selector | 58 | 57 | 58 | 57 | +1 | 0 | +0.0470 |

All nominal-clock paired differences are zero. The saved gained/lost lists
show that changing cooldown can shift request phase: a positive net match
change does not imply that every previously matched target remains matched.
For the compiled gate, 76 previously matched targets are lost while 196 are
gained. The net match improvement is therefore not an exact-schedule repair.

The 600-second arm should accompany, rather than silently replace, the R7
608-second result in a later revision. It resolves the physical-time timer
ambiguity and preserves the negative conclusion that nominal tick
compilation is insufficient for exact execution on this recorded clock.
These percentages measure agreement at observation indices. They are not
wall-clock deadline satisfaction, crop response, safety, delivered-volume
accuracy or closed-loop performance. No policy-ranking objective was fitted
to these results; the fixed age-zero witness has more matches and more extras
than the compiled gate in the 600-second arm.

The exact numbers and event times are saved in
[`cooldown_arms.csv`](../../results/isa_review_r8/controller/cooldown_arms.csv),
[`cooldown_pairs.csv`](../../results/isa_review_r8/controller/cooldown_pairs.csv)
and
[`cooldown_request_events.csv`](../../results/isa_review_r8/controller/cooldown_request_events.csv).
The latter saves every request's observation index, elapsed time and target
membership; no figure was generated.

## Restricted-region correctness and coverage

The grid uses four `(p,q,a)` configurations, N in `{6,12,24,48}`, widths in
`{2,4,8}`, feasible and infeasible families, and both terminal contracts.
Each feasible case contains at least two separated three-request blocks.
The infeasible family pins a middle-block violation while keeping other
windows nonempty and widening them normally. Its failures are therefore
neither empty-window nor startup-only failures. Six targets are necessary
for two terminating blocks in the strongest retention configuration.

| Configuration | Region or obstruction tested | Unique problems | Optimal repeated calls | Infeasible repeated calls | Unresolved | Disagreements |
|---|---|---:|---:|---:|---:|---:|
| (2,4,3) | Unrestricted baseline; pinned cooldown violation | 48 | 72 | 72 | 0 | 0 |
| (2,4,6) | Forced source-age request omitted by pinned targets | 48 | 72 | 72 | 0 | 0 |
| (5,2,3) | Persistence/reset spacing violated | 48 | 72 | 72 | 0 | 0 |
| (2,1,4) | Strong retention; forced early request omitted | 48 | 72 | 72 | 0 | 0 |
| Total | Both terminal contracts | 192 | 288 | 288 | 0 | 0 |

WindowGate and the independent Boolean MILP agree on feasibility and the
entire lexicographically earliest request list in every repeated comparison.
Every returned feasible witness from both methods passes independent
tick-by-tick execution, including the terminal tail when permanent
quiescence is required. All declared feasible/infeasible family labels
agree. These checks concern the specified 192 problems; they do not turn
finite enumeration into a proof for arbitrary inputs.

## Timing results and limits

Three repetitions were completed for every problem. The two method orders
occurred 288 times each. Windows, horizon, terminal contract and lexicographic
objective were identical between methods within each comparison. Horizons
are fixed across widths for each family/configuration/count. Horizons differ
between configurations, and pinning changes K; cross-configuration timings
should therefore not be presented as equal-size comparisons.

The following tables give **median [minimum, maximum]** over all three
repetitions of each largest feasible case (`N=48`, width 8). WindowGate time excludes
witness execution. MILP time includes model construction and all sequential
lexicographic optimization steps.

| (p,q,a) | Contract | T | K | WindowGate (ms) | MILP total (s) |
|---|---|---:|---:|---:|---:|
| (2,4,3) | Finite horizon | 340 | 384 | 1.268 [1.254, 1.272] | 23.5808 [23.5335, 23.6087] |
| (2,4,3) | Permanent quiescence | 340 | 384 | 1.299 [1.246, 1.344] | 24.8314 [24.8259, 24.8443] |
| (2,4,6) | Finite horizon | 388 | 384 | 0.980 [0.970, 1.000] | 18.9434 [18.9276, 18.9467] |
| (2,4,6) | Permanent quiescence | 388 | 384 | 0.945 [0.906, 0.993] | 19.5660 [19.5391, 19.6272] |
| (5,2,3) | Finite horizon | 307 | 384 | 0.913 [0.861, 0.951] | 21.5228 [21.4472, 21.5408] |
| (5,2,3) | Permanent quiescence | 307 | 384 | 0.896 [0.890, 0.960] | 21.5848 [21.5815, 21.5943] |
| (2,1,4) | Finite horizon | 257 | 384 | 0.681 [0.628, 0.709] | 0.7048 [0.7030, 0.7201] |
| (2,1,4) | Permanent quiescence | 257 | 384 | 0.706 [0.674, 0.727] | 0.7075 [0.7038, 0.7120] |

The corresponding infeasible cases have `K=370` because two windows are
pinned to singletons. Their MILP medians range from 4.0 to 7.6 milliseconds
across the eight configuration/contract pairs, with individual observations
from 3.9 to 7.9 milliseconds. Their WindowGate medians range from 0.289 to
0.497 milliseconds. These inexpensive infeasible decisions are retained in
the complete CSV summaries and should accompany any later timing figure.

The largest observed MILP total was 24.8443 seconds, below the declared
30-second per-call limit. No time budget or configuration cap censored a
case. No universal speedup, typical industrial workload distribution or
peak-memory advantage follows from these structured cases and three repeats.
The saved matrix-storage field measures sparse constraint storage, not peak
process RAM. The `milp_solve_s` field is total minus build time and includes
lexicographic setup/extraction overhead; it is not pure solver-kernel time.

All individual timings, model dimensions and statuses are in
[`restricted_solver_repeats.csv`](../../results/isa_review_r8/controller/restricted_solver_repeats.csv).
Every median/range, including build and solve/lexicographic time, is in
[`restricted_solver_summary.csv`](../../results/isa_review_r8/controller/restricted_solver_summary.csv).
Complete inputs and witnesses are preserved in
[`restricted_cases.json`](../../results/isa_review_r8/controller/restricted_cases.json)
and
[`restricted_solver_solutions.json`](../../results/isa_review_r8/controller/restricted_solver_solutions.json).

## Saved-artifact audit and revision instructions

A separate post-run aggregation audit reconstructed all 12 arm summaries
and six paired differences from the saved event sets, reproduced the six
frozen R7 rows, recomputed every timing aggregate from the 576 individual
rows, checked all three repeats per case and compared saved request lists.
It also confirmed that both failure files are empty and all eight source/data
hashes match. All 15 recorded audit checks passed; this audit read completed
artifacts and did not rerun the experiment. Its record is
[`postrun_audit.json`](../../results/isa_review_r8/controller/postrun_audit.json).

For a later manuscript revision, distinguish the original 600-second replay
timer from the 608-second tick-equivalent demonstration timer; state the
two-target `110` construction; report both recorded-clock arms and their
matched, missed and extra counts; and describe the restricted solver grid
with its feasible and infeasible outcomes. Preserve the conditional nature
of the proposed acceptance-only architecture and the negative clock result.
The manuscript, old results and all plots/figures were not modified by this
controller evidence stream.
