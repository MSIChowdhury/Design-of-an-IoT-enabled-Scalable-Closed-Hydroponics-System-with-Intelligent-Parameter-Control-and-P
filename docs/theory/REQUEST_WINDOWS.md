# Prescribed request times and finite timing windows

Analytical extension prepared on 2026-12-20 for the revision of
[`main_theory.tex`](../../Paper%20Files/main_theory.tex). It extends the
realizability argument in [`COMMAND_FRONTIER.md`](COMMAND_FRONTIER.md), using
the manuscript's notation `q` for cooldown spacing. The results below are
mathematical derivations and hand-worked examples only. No new data, experiment,
simulation, replay, fitting, sweep, controller implementation or empirical
validation was performed.

The purpose is to replace exact-time preservation, when appropriate, with an
explicit release/deadline contract. The extension gives exact feasibility for a
prescribed ordered list of requests. It does not establish a new general method
for timed enforcement, solve maximum-service selection with timing tolerance,
or establish application-specific acceptable deadlines. Literature priority for
this interface specialization is limited by the targeted comparison recorded in
[ISA_REVISION_R3.md](ISA_REVISION_R3.md). Temporal constraints and backward
reachability are established prior art; exhaustive priority is not claimed.

## 1. Model and the request contract

Retain the central model's assumptions. Samples occur at ticks `0,...,T`, with
physical spacing `Delta > 0`, persistence `p = ceil(P/Delta) >= 1` and cooldown
spacing `q = max(1,ceil(L/Delta)) >= 1`. The source, demand and cooldown are
empty before tick 0. Maximum age is `A=0`, so refusal clears demand immediately.
Requests do not reset persistence; refusing a sample does not clear the
cooldown. There is no other budget, latch, interlock or gap-reset mechanism.

The history class `H` consists of all readings that remain within one declared
admissible region demanding the same executable action. Accepted readings can
vary in value without changing that demand. The constant history and frozen
versions of histories in `H` remain in `H`.

The gate can accept or refuse a sample, but cannot command directly or bypass
the timers. A finite target schedule, or its allowed windows, is specified
before execution. The gate can therefore compile a fixed acceptance schedule
without knowing future sensor values or a fault onset. This is an offline
feasibility result for a declared contract, not an online rule for emulating
unknown future choices of another selector.

For this extension, requests need not be a subset of the accept-all reference
times `p+jq`. The required output is exactly the specified increasing schedule:
no requested target is omitted and no extra request is allowed. This changes
the service contract, while retaining the same upstream interface and timers.

## 2. Exact realizability of arbitrary prescribed times

Define the integer gap set

\[
g=\max\{q+1,p+2\},\qquad
\Gamma=\{q\}\cup\{g,g+1,g+2,\ldots\}.
\tag{1}
\]

**Proposition A (prescribed schedule).** A nonempty schedule
`0 <= u_1 < ... < u_r <= T` can be realized exactly by an upstream gate on every
history in `H` if and only if

\[
u_1\ge p,\qquad u_{i+1}-u_i\in\Gamma
\quad(i=1,\ldots,r-1).
\tag{2}
\]

The empty schedule is realized by refusing every sample.

*Necessity.* Empty initialization prevents any request before tick `p`.
Cooldown prevents a gap smaller than `q`. Suppose consecutive requests occur
at `v` and `u`, with `u-v>q`. If no reading were refused after `v` and through
`v+q`, demand would remain mature and a request would occur at `v+q`, contrary
to consecutiveness. At least one refusal is therefore necessary. The earliest
possible refused tick is `v+1`, and a new accepted demand cannot start before
`v+2`. Its persistence cannot mature before `v+p+2`. Thus a gap other than
`q` is at least both `q+1` and `p+2`, as required.

*Sufficiency.* Partition the target schedule into maximal blocks whose
successive gaps are `q`. For each block with first request `u` and last request
`v`, accept every sample in the integer interval `[u-p,v]`. Refuse all other
samples through `T`. The first interval begins at a nonnegative tick. A gap
between blocks is at least `p+2`, so there is at least one refused tick between
the preceding block's last request and the next acceptance interval. The new
demand first matures at the next block's first request `u`, and the previous
request's cooldown has elapsed because the interblock gap exceeds `q`.
Requests within the block then occur every `q` ticks through `v`. Immediate
expiry on the next refused tick prevents an extra request after a block,
including after the final block. This fixed acceptance schedule works on every
history in `H`. QED.

The original reference-subset proposition follows by restricting the `u_i` to
`p+jq`: consecutive retained times are then separated by `q`, or by a multiple
of `q` that is at least `p+2`. Arbitrary prescribed times require the explicit
cooldown restriction in (1), because their gaps need not be multiples of `q`.

## 3. An exact test for allowed timing windows

Let `r` ordered target labels have finite allowed sets

\[
W_i\subseteq\{0,1,\ldots,T\},\quad i=1,\ldots,r.
\]

A window can be an integer interval, for example
`W_i = {a_i,...,b_i}` for a release/deadline contract, or
`W_i = {theta_i,...,min(T,theta_i+ell_i)}` for bounded lateness.
Singletons recover exact timing. More general finite sets permit unavailable
ticks. Windows may overlap: the assignment remains ordered and one-to-one,
with distinct requests `u_1 < ... < u_r` and `u_i in W_i`. All targets must be
served, and there are no additional requests. Any nominal reference requests
not included in this prescribed target list are not required by this contract.

Set

\[
R_r=W_r,\qquad
R_i=\{t\in W_i:\exists v\in R_{i+1},\ v-t\in\Gamma\}
\quad(i=r-1,\ldots,1).
\tag{3}
\]

If `R_(i+1)` is empty then `R_i` is empty. Otherwise the same step is

\[
R_i=W_i\cap\left[
(R_{i+1}-q)\ \cup\
\{t\in\mathbb Z:t\le\max R_{i+1}-g\}
\right],
\tag{4}
\]

where `R-q = {v-q : v in R}`. The second branch uses the latest reachable
successor; the first retains the exact cooldown-separated possibilities.

**Proposition B (window feasibility).** For `r>=1`, the prescribed window
contract is realizable if and only if

\[
R_1\cap\{p,p+1,\ldots,T\}\ne\varnothing.
\tag{5}
\]

The case `r=0` is trivially feasible. If (5) holds, choose `u_1` in this
intersection and, successively, choose `u_(i+1)` in `R_(i+1)` with
`u_(i+1)-u_i in Gamma`. Proposition A compiles these choices into an
acceptance schedule.

*Proof.* Backward induction shows that `R_i` contains exactly those times for
target `i` that admit an ordered suffix serving targets `i,...,r` with every
gap in `Gamma`. The claim is immediate for `i=r`; the existential predecessor
step is exactly (3). Every element of `Gamma` is positive, so strict ordering
and distinct assignment follow even when windows overlap. The sole remaining
initialization constraint is `u_1>=p`, giving (5). Equation (4) follows because
an allowed successor is either exactly `t+q` or at least `t+g`; the latter
exists precisely when `max R_(i+1)>=t+g`. Proposition A proves the resulting
request schedule's realizability and absence of extra requests. QED.

The recursion is finite and exact for this contract. Enlarging allowed windows
cannot destroy feasibility, so a stated lateness allowance can be checked
without pretending that zero lateness is an engineering requirement. The
backward reachable-set construction itself is standard; the contribution under
consideration is the specific predecessor relation induced by the upstream
gate's persistence and cooldown, not reachability as a general method.

### Why choosing each earliest tick can fail

With `p=2` and `q=1`, (1) gives `Gamma = {1,4,5,...}`. Take
`W_1={2,3}` and `W_2={4}`. Choosing the first target's earliest time, 2, makes
the second target impossible because the gap 2 is forbidden. Choosing times
3 and 4 is feasible. Backward recursion gives `R_2={4}` and `R_1={3}`.
The gap set's missing intermediate values mean that an earliest-choice rule
can discard the feasible assignment. This example is a hand derivation, not a
computational search.

## 4. A separate exposure check for a chosen schedule

Window feasibility alone does not enforce a rolling request budget: moving a
request can place it in a window with more other requests. For a chosen
increasing request schedule and integers `D>=1`, `B>=1`, the exact budget test
is

\[
u_{i+B}-u_i\ge D\qquad(i=1,\ldots,r-B).
\tag{6}
\]

**Proposition C (chosen-schedule budget).** There are at most `B` requests in
every `D` consecutive ticks if and only if (6) holds. When `r<=B` the condition
is vacuous; for `B=0` only the empty schedule is permitted.

*Proof.* If (6) fails, those `B+1` consecutive requests have integer span at
most `D-1` and fit in a `D`-tick interval. Conversely, any `D`-tick interval
containing more than `B` requests contains `B+1` consecutive schedule entries
whose first-to-last span is at most `D-1`, violating (6). QED.

For the fixed acceptance construction in Proposition A, outputs are the same
on all histories in `H` and on their frozen versions. Consequently (6) also
gives the original uniform bound on requests during a freeze of duration at
most `D`. Every request occurs at tick at least `p>=1`; a violating group can
be exposed by a freeze starting immediately before its first request, so the
original convention `tau>=0`, excluding the onset tick, does not weaken this
equivalence. Boundary windows are truncated at `T`, or equivalently the output
is extended by zeros outside the analysis horizon.

This is a check on a selected witness. The backward recursion (3) does **not**
jointly synthesize a budget-feasible schedule. If a witness fails (6), that
witness is inadmissible; its failure alone does not prove that all other
window-feasible schedules violate the budget. No general optimizer, maximum
service result, or budget-state synthesis algorithm is claimed here.

## 5. Hand-worked latency example with a fixed horizon

Fix `p=2`, `q=1`, `D=5`, `B=2` and **the same horizon `T=11` in all cases**.
Prescribe the first three requests at ticks 2, 3 and 7, and permit the last
target, nominally at 9, to be late by `ell` ticks:

\[
W_1=\{2\},\quad W_2=\{3\},\quad W_3=\{7\},\quad
W_4=\{9,\ldots,9+\ell\},\qquad\ell\in\{0,1,2\}.
\tag{7}
\]

| Last-target lateness allowance | Available final times | Feasibility |
| --- | --- | --- |
| 0 ticks | 9 | Impossible: gap from 7 is 2. |
| 1 tick | 9, 10 | Impossible: gaps from 7 are 2 or 3. |
| 2 ticks | 9, 10, 11 | Feasible: choose 11, giving gap 4. |

Thus two ticks, or `2 Delta` in physical units, is the minimum lateness
allowance for the last target **under the other three fixed windows in (7)**.
The witness is `{2,3,7,11}`. Accept samples on `[0,3]`, `[5,7]` and `[9,11]`,
with refusals at ticks 4 and 8. Equation (6) verifies the budget:

\[
u_3-u_1=7-2=5\ge D,\qquad
u_4-u_2=11-3=8\ge D.
\]

All four targets are therefore served within their declared windows, without
extra requests and with at most two requests in any five consecutive ticks.
The original exact times `{2,3,7,9}` already satisfy that rolling budget, but
their gap from 7 to 9 prevents upstream realization. The timing allowance
repairs this interface incompatibility in this example.

The common horizon is fixed before comparing the three allowances. This is not
a claim that a longer scoring horizon raises the previously derived exact-time
capacity. It is also not an empirically established crop deadline, a physical
dose-safety guarantee, or evidence of improved closed-loop regulation.

## 6. Engineering use and remaining boundary

An engineer can use these results in the following order:

1. Check that the actual request interface has the declared regular clock,
   empty initialization, immediate expiry, sustained demand, persistence and
   cooldown semantics. State a finite horizon and ordered required targets.
2. Specify externally justified allowed ticks for each target. Apply (3)--(5)
   to test whether all required requests can be generated through that
   upstream interface. If feasible, recover an ordered witness and compile
   its acceptance intervals using Proposition A.
3. If a rolling exposure limit is required, check that chosen witness using
   (6). Report the resulting witness and its windows, including any target
   whose deadline is binding. A failed witness check requires a different
   witness or a changed contract; it does not establish global infeasibility
   of the combined constraints.

This extension removes an unnecessary reliance on exact reference ticks for a
prescribed request list. It does not remove the model's other restrictions:
positive hold age, irregular sampling, changing demand, unknown initial state,
interlocks, physical actuation and plant response remain outside the result.
Nor does it replace the existing retrospective matching metric. That metric
allows unmatched requests and uses a specified matching rule and tolerance;
the theorem instead requires every indexed target exactly once, in order,
without extras. The new derivation must be described as analytical support,
separate from the frozen replay evidence and its limitations.

## 7. Revision checks

Two separate AI-assisted analytical reviews checked this note and its integration
into the article. No mathematical error was found under the stated assumptions.
The manuscript explicitly restricts every allowed set to integer ticks in the
fixed horizon and makes the budget parameters integers. The article uses
`g_star` for this note's `g` and `N` for its number of targets. No computational
experiment or controller implementation was added for these checks. The package
record and remaining application/priority limitations are in
[ISA_REVISION_R3.md](ISA_REVISION_R3.md).

## 8. R5 implementation and finite-age extension

The current reference software is `src/aasvr/window_gate.py`. Its `window_gate`
function implements this note's immediate-expiry construction. The separate
`realize_requests` function implements the finite-age prescribed-schedule
criterion in [HELD_SOURCE_CANDIDATE.md](HELD_SOURCE_CANDIDATE.md). It does not
extend this window-selection recursion to positive age. Focused functional
checks and the revised scope are recorded in [ISA_REVISION_R5.md](ISA_REVISION_R5.md);
no new empirical evaluation was performed. Earlier package records above remain
historical and their unimplemented status does not describe the R5 software.
