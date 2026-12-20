# R7: algorithm cost, source-age endpoints and corrected quantifiers

This is a research note and future-edit specification. The manuscript, its
figures and the frozen R6 reports are unchanged. The source changes only the
complexity docstring of `src/aasvr/finite_age_windows.py`; its behavior and API
are unchanged. These arguments are AI-assisted and require author review.

## 1. Expected quadratic time for the existing WindowGate

Let `N` be the number of ordered windows, `K` the total supplied entries before
deduplication, and `w_i=|W_i|` after deduplication. At layer `i`, suppose the
current request block began at target `j<=i` with tick `b in W_j`. Every later
request in that block is exactly `q` ticks after its predecessor. Consequently

`t = b + (i-j)q`.

The pair `(j,b)` determines the state `(b,t)`. Different pairs may merge, but
cannot create more states. Therefore

`|S_i| <= sum_(j<=i) w_j`.

Each forward or backward pass tests at most

`sum_(i<N) |S_i| w_(i+1)
 <= sum_(j<k) w_j w_k
 = ((sum_i w_i)^2 - sum_i w_i^2)/2
 <= K^2/2`

transitions. The backward pass's early exit can only reduce this count. The
implementation stores reachable states and one chosen successor per viable
state, not paths or lists of all transition edges. If every window is nonempty,
`N<=K` and the total number of stored states is at most `NK<=K^2`.

Input validation costs `O(N+K)`. Sorting costs at most `O(K log K)`, absorbed
by `O(1+K^2)`. Terminal filtering costs `O(K)`. Reconstruction and compilation
of at most `N` acceptance intervals cost `O(N)`. Empty targets and empty windows
are handled before the state passes. Thus the complete implementation has
**expected `O(N+K^2)` time and `O(N+K^2)` space**, assuming unit-cost tick
arithmetic and expected constant-time set/dictionary operations. For nonempty
windows the space statement may be shortened to `O(K^2)`.

This is not a worst-case bound for arbitrary hashing, a bit-complexity bound,
or proof that the solver outperforms a general constraint solver. Arbitrarily
large integer parameters increase arithmetic/hash costs with their bit length.
The former cubic bound was a valid loose bound for the state passes.

## 2. Compact witness and explicit terminal contract

The future Algorithm 1 signature must include the finite-horizon versus
permanent-quiescence contract. The Python interface already exposes it as the
keyword `permanent=False`.

The result should be a request sequence plus a list of inclusive intervals

`[b_j-p, max(v_j-a,b_j-p)]`.

The gate accepts exactly when the current tick belongs to one of these
intervals. Do not expand intervals into individual accepted ticks in the
pseudocode or complexity statement. For `W_1={p}`, `a=0`, and `T=p`, there is
one interval `[0,p]`; enumerating its members requires `p+1` output entries
despite `K=1`. An expanded representation needs an additional output-size
term. The code already returns interval endpoints.

## 3. Adjacent-gap characterization for 0 <= a <= p

For any maximal cooldown-spaced block with first request `b` and last request
`v`, its earliest source-validity endpoint satisfies

`E=max(v,b-p+a)=v`, because `a<=p` and `b<=v`.

Thus under either terminal contract a nonempty prescribed schedule is
realizable exactly when its first request is at least `p` and every adjacent
gap belongs to

`{q} union {max(q+1,p+2), max(q+1,p+2)+1, ...}`.

For distinct blocks this is the same reset-gap condition as at immediate
expiry. The terminal condition is automatic since `E=v<v+q`.

The witness must be adjusted to positive age: accept `[b-p,v-a]` for each
block. Its endpoint is no earlier than its start because `v-b+p-a>=0`, and
its held source remains valid exactly through `v`. Reusing the zero-age
witness `[b-p,v]` can create extra requests. The existing implementation
already uses the correct general interval.

Positive age can introduce block dependence outside this region; it does not
always do so. In particular, the universal compatibility boundary also gives
unrestricted timer-compatible scheduling in some regimes with `a>p`.

## 4. Correct guaranteed-service objective

Let `H` be the stated sustained-demand history class, and `G` contain causal
gates that satisfy the reference-time restriction and freeze exposure budget
on every admissible history. Define

`S(g)=min_(y in H) |U_g(y)|`, and `S*=max_(g in G) S(g)`.

The constant-history argument upper-bounds this guaranteed service. A
history-independent construction attaining it on every history establishes
the minimax optimum. It does not upper-bound each gate's service separately
on every changing history.

For `p=q=1,a=0,T=D=2,B=1`, accept ticks 0 and 1 and accept tick 2 only when
the first two values differ. The gate has one request on constant histories
and two on changing histories. A freeze after tick 0 makes those first two
readings equal and prevents the second request; a freeze after tick 1 scores
at most the tick-2 request. Thus the gate is admissible, its guaranteed service
is one, and its pointwise service can be two. The test enumerates all binary
three-reading histories and all relevant freeze onsets/durations.

## 5. Finite ceiling bound and verification protocol

For a structurally admissible fixed schedule, the finite maximum age is the
minimum of quantities `H_j-b_j+p`, where the active endpoint bound obeys
`H_j<=v_j+q-1<=T+q-1` and `b_j-p>=0`. Every finite nonnegative ceiling is
therefore at most `T+q-1`. A structurally impossible schedule has no admissible
age. A schedule with no finite active endpoint bound permits every finite
age; this is distinct from never expiring.

`scripts/91_isa_r7_endpoints.py` reuses the independent scalar recurrence and
acceptance-word enumeration of script 85, not the block inequalities, as its
oracle. Its full domain is `p=0..4,q=1..5,T=0..11,a=0..16`, for both terminal
contracts. Since `T+q-1<=15`, this crosses every finite age ceiling in that
domain. It checks:

1. Feasibility of every candidate request subset at every age against the
   oracle and against the age certificate's prediction.
2. Each unique schedule's classification as impossible, finitely bounded, or
   unbounded over finite ages. Counts are not multiplied by the age sweep.
3. Attainability at each finite `a_max`, nonattainability at `a_max+1`, and
   the analytical ceiling bound.
4. Every endpoint witness through the independent scalar recurrence and
   through the released elapsed-time `hold_estimate`/`authorize` functions.
5. The adjacent-gap condition at all tested ages satisfying `a<=p`.

The expected full sweep has `25*17*sum_(T=0..11)2^(T+1)=3,480,750`
candidate-schedule instances per terminal contract. This is a domain size,
not a predeclared passing result. The runner saves all finite endpoint rows,
per-grid feasible counts, classification counts, mismatch records, execution
metadata and source hashes. It refuses output-directory reuse.

Unbounded/impossible classifications receive boundary checks at ages 0 and
16 in addition to the full age sweep. Numerical checks do not prove these
claims for every integer; the certificate proof supplies that conclusion.

## 6. Interpretation and future edits

The manuscript's definition, gap proposition and witness, algorithm signature
and output, complexity proposition/proof, and verification table need later
reconciliation with this note. The frozen R6 counts remain unchanged and must
be cited with their original age domain. New counts belong to R7 separately.
The new expected bound describes the same solver; the positive-age corollary
clarifies its model. Neither establishes physical benefit or literature priority.
