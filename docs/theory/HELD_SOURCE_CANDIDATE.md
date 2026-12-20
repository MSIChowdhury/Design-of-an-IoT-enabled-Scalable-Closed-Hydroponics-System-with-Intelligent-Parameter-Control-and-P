# Finite source age: exact request-schedule characterization

Internally checked analytical extension, 2026-12-20. The coordinating agent
and a separate literature-audit agent independently checked the argument and
found no mathematical error under the stated assumptions. Those AI-assisted
checks are not external peer review or machine-certified proof verification.
The filename is retained to preserve existing links. No research replay,
simulation, parameter search, fitting or new data was used to derive these
results. The [targeted prior-work assessment](R5_NOVELTY_AUDIT.md) limits the
novelty claim; this note does not establish exhaustive priority or physical
benefit.

## 1. Model

Retain the manuscript's regular clock, empty initial source/demand/cooldown,
single sustained executable demand, positive persistence `p>=1`, and cooldown
spacing `q>=1`. Requests do not reset persistence, and source refusal does not
reset cooldown. There is no additional inhibit, budget or gap reset.

Change only source expiry: an accepted reading at tick `k` remains valid through
tick `k+a`, where `a=floor(A/Delta)>=0` is finite. The validity condition is
inclusive. Every accepted value demands the same action. Thus a request is an
output of the existing timers, not an action chosen by the gate.

A prescribed request sequence `U=(u_1,...,u_N)` lies within integer ticks
`0,...,T`, is strictly increasing, and must be produced with no other requests
through `T`. The target sequence is known before execution. A fixed acceptance
schedule is causal in the sensor readings, but does not emulate future online
choices that are unknown before their request ticks.

## 2. The source-age mechanism

Every accepted tick `k` supplies the demand interval `[k,k+a]`. The nonzero
demand set is exactly the union of these integer intervals, intersected with
the evaluation horizon. Consecutive or overlapping validity intervals merge
into a single demand episode. A complete episode `[s,e]` has `e>=s+a`, and
distinct episodes have at least one zero-demand tick between them.

Conversely, any interval `[s,e]` with `e>=s+a` can be produced by accepting every
tick in `[s,e-a]` and refusing afterwards. This gives continuous demand on
`[s,e]` and zero demand at `e+1`. A last episode can extend beyond `T`, since
the request contract ends at `T`.

This observation separates two effects of a refusal. The gate immediately
stops refreshing the source, but it clears the demand only after that source
expires. The zero-age construction cannot simply be reused with positive age.

## 3. Exact schedule theorem

First require

\[
u_1\ge p,\qquad u_{i+1}-u_i\ge q\quad(1\le i<N).
\tag{1}
\]

Partition `U` into maximal blocks of `q`-spaced requests. Let block `j` start at
`b_j` and end at `v_j`, for `j=1,...,M`. Distinct blocks therefore satisfy
`b_(j+1)-v_j>q`. Define

\[
s_j=b_j-p,\qquad E_j=\max\{v_j,b_j-p+a\}.
\tag{2}
\]

**Proposition H1 (finite-age realizability).** A nonempty prescribed sequence
is realizable on every sustained-demand history if and only if (1) holds and

\[
E_j\le\min\{v_j+q-1,\ b_{j+1}-p-2\},\qquad j<M,
\tag{3}
\]

and

\[
\min\{E_M,T\}<v_M+q.
\tag{4}
\]

If feasible, accept every tick in each interval

\[
[s_j,E_j-a]
\tag{5}
\]

and refuse all other ticks. The empty request sequence is realized by refusing
every sample.

*Necessity.* Startup and cooldown give (1). Consider the demand episode
containing the first request `b_j` of a maximal request block. For the first
block there is no earlier cooldown, so that episode starts at `b_j-p`. For a
later block, let `w=v_(j-1)` be the preceding request. Because `b_j>w+q`, the
episode containing `w` must have ended before `w+q`; otherwise a request at
`w+q` would contradict the prescribed schedule. In the episode containing
`b_j`, the first possible request is `max(s+p,w+q)`. Since `b_j>w+q`, its start
is necessarily `s=b_j-p`.

The initial acceptance at `s_j` keeps the source valid through `s_j+a`.
Let `e_j` be the end of the actual demand episode containing the final request
`v_j` of this request block, extending the gate after `T` by refusing all
samples if needed. This episode need not be the one that contained `b_j`:
when cooldown is long, demand can expire and restart between two `q`-spaced
requests. Nevertheless, episodes are temporally ordered. The first episode's
end is at least `s_j+a`, and the final episode's end is no earlier. Also
`e_j>=v_j`. Consequently `e_j>=E_j`.

For a nonfinal block, no request occurs at `v_j+q`, so its last demand episode
must end by `v_j+q-1`. The next block's episode starts at `b_(j+1)-p`, and a
zero-demand tick must separate it from the preceding episode. Hence
`e_j<=b_(j+1)-p-2`. These two upper bounds imply (3). For the final block, a
request at `v_M+q` is forbidden only if this tick lies within the horizon.
This gives (4). The reasoning allows intervening episodes without requests;
they cannot weaken these bounds.

*Sufficiency.* Each interval (5) is nonempty because `E_j>=s_j+a`. It produces
one continuous demand episode `[s_j,E_j]`. Equation (3) separates successive
episodes by at least one zero-demand tick, so persistence resets. The episode
starts at `b_j-p` and first matures at `b_j`. For later blocks, cooldown has
already elapsed because `b_j-v_(j-1)>q`. Its requests are therefore the
`q`-spaced ticks from `b_j` through `v_j`. The first upper bound in (3)
suppresses the next possible request, and (4) suppresses any unlisted terminal
request inside the horizon. Every acceptance interval starts at a nonnegative
tick and ends no later than its block's last request: `E_j-a=max(v_j-a,s_j)`.
The construction is therefore valid even when its final source remains valid
beyond `T`. It depends on neither sensor values within the demand region nor
fault information. QED.

The proof does **not** assume each maximal request block already arose from a
single demand episode. It replaces any intervening resets inside such a block
by a canonical continuous episode without creating an extra request.

### Relation to the existing zero-age theorem

For `a=0`, `E_j=v_j`. The first upper bound in (3) and the terminal condition
are automatic. The remaining condition is `b_(j+1)-v_j>=p+2`, in addition to
the cooldown requirement. This is exactly the existing allowed-gap relation
`{q} union {max(q+1,p+2),...}`.

If the contract additionally requires no requests after the horizon when all
future readings are refused, replace (4) by the stronger condition
`E_M<v_M+q`. This ensures that the final valid source expires before the next
possible request. The finite-horizon condition alone may hide an outstanding
future request and must not be described as eventual quiescence.

The finite-age result is still a linear scan of a prescribed sequence: find
its maximal `q`-spaced blocks and check (1)--(4). It is not a general
temporal-constraint optimizer, and does not by itself solve timing-window
selection or joint request-budget synthesis.

## 4. Forced bursts and terminal obligations

Suppose a demand episode starts at `s` without a running cooldown. Its first
request, if any, is at `s+p`. Even if no further source is accepted after `s`,
the original source cannot expire before `s+a`. Therefore, if `a>=p`, requests
at

\[
s+p,\ s+p+q,\ldots,\ s+p+q\lfloor(a-p)/q\rfloor
\tag{6}
\]

are unavoidable within that interval. If the horizon ends earlier, only the
listed ticks up to `T` are forced. This claim is about a demand episode that
has actually been initiated; the gate can avoid all requests by never accepting.

More generally, every nonfinal maximal request block has at least

\[
r_{\min}=\max\{1,\ 1+\lfloor(a-p)/q\rfloor\}
\tag{7}
\]

requests. This follows from `b_j-p+a<=v_j+q-1` and
`v_j=b_j+(r_j-1)q`. The same lower bound holds for a final block if the horizon
contains its next possible request tick. A short terminal horizon can hide
that future obligation; it does not mean the source was cleared.

For nonfinal blocks, the other part of (3) can also be written

\[
b_{j+1}\ge\max\{v_j+p+2,\ b_j+a+2\}.
\tag{8}
\]

Thus resumption depends on both the previous block's last request and its
first request. Finite age creates a block-duration constraint in addition to
the zero-age adjacent-gap rule.

For a hand-worked example, take `p=2,q=4,a=6,T=20`. The sequence
`(2,6,12,16)` is realizable: accept only at ticks 0 and 10. The source-valid
episodes are `[0,6]` and `[10,16]`, giving exactly the four desired requests.
The terminal episode ends at `E_M=16<16+q=20`, so the gate also remains
quiescent after the horizon if future readings are refused. In contrast,
`(2,8,12,16)` is not realizable, although its gap multiset is the same
`{4,4,6}` in a different order and both sequences satisfy the zero-age rule.
After the first acceptance at 0 needed for the request at 2, the source stays
valid through 6 and forces an unlisted request at 6. A pairwise allowed-gap set
alone does not characterize the positive-age language. This comparison does
not rely on truncating a pending terminal request at the horizon.

## 5. Exact condition for no extra scheduling restriction

**Corollary H1.** For fixed `p,q,a`, every finite schedule satisfying startup
`u_1>=p` and cooldown gaps `>=q` is realizable, at every finite horizon, if and
only if

\[
q\ge\max\{p,a\}+1.
\tag{9}
\]

*Sufficiency.* Assume `p<=q-1` and `a<=q-1`. For any maximal block,
`E_j=max(v_j,b_j-p+a)<=v_j+q-1`, so terminal and within-block suppression hold.
Across blocks, `b_(j+1)>=v_j+q+1`, which implies both
`b_(j+1)>=v_j+p+2` and `b_(j+1)>=b_j+a+2`. Thus (3) holds, and Proposition H1
realizes the sequence.

*Necessity.* If `max(p,a)>=q`, consider two requests at
`U=(p,p+q+1)` with horizon `T=p+q+1`. This sequence satisfies startup and
cooldown. Its first singleton block has `E_1=max(p,a)>=q`, while the second
block requires `E_1<=b_2-p-2=q-1`. The contradiction proves that not every
startup/cooldown-compatible sequence is realizable. QED.

Equation (9) is a co-design condition on persistence, cooldown and maximum
source age. It strengthens the zero-age condition `q>=p+1` by requiring `a<q`.
It is a request-scheduling statement, not a physical dose-safety guarantee.

### Substitution of already documented replay settings

The NFT replay has `p=2,q=38` and tested source ages up to four sample intervals,
so `a<=4`. It remains in the equality region of (9). A positive gate penalty
must **not** be invented for those settings.

The chamber replay has `p=2,q=1`. At the already documented four-interval age,
`a=4`, (7) gives three requests per completed first demand episode, at `s+2`,
`s+3` and `s+4`, even if only the initial sample at `s` was accepted. At zero
age, the gate can instead stop after a single request by refusing the next
sample. These are analytical substitutions into existing timer settings, not
new replay outcomes, identified crop needs or evidence of physical harm.

## 6. Infinite source age and limits

If the source never expires, the first acceptance starts a demand that can
never be cleared by refusal on this sustained-demand class. The nonempty
realizable schedules are exactly

\[
u,\ u+q,\ldots,\ u+q\lfloor(T-u)/q\rfloor,\qquad u\ge p,
\]

obtained by first accepting at `u-p`. No later choice of refusal can select
or stop requests inside this suffix. This is the limiting architectural
obstruction, and not an assertion about the installed NFT firmware.

The new results retain regular sampling, a single demand direction, known
initialization, no other inhibitors and a prescribed schedule known in advance.
They do not claim physical benefit, distinguish healthy constant values from
frozen ones, provide a new general reachability algorithm or establish
unquestionable novelty. Their originality and engineering value must be assessed
against the closest timed-enforcement and sensor-hold literature.
