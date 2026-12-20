# Finite-age window synthesis and explanatory timing certificates

Date: 2026-12-20. Research supplement to the unchanged r5 manuscript.

The user authorized computational runs and saved results after the panel review,
while explicitly withholding manuscript edits, diagrams and plots. This note
records the analytical basis for those runs. The implementation is
`src/aasvr/finite_age_windows.py`; the frozen r5 implementation
`src/aasvr/window_gate.py` is not changed. The two implementations deliberately
differ: r5 requires positive persistence and solves windows only at age zero;
this research implementation supports zero persistence, finite source age,
explicit terminal contracts and lexicographically earliest window solutions.
There is no claim of a new general dynamic-programming method, demonstrated
physical benefit, or exhaustive literature priority.

## 1. Formal supervisor and terminal contracts

Time consists of integer ticks `0,...,T`. Parameters are integers `p>=0`,
`q>=1`, `a>=0`. The acceptance decision at tick `k` is `x_k` in `{0,1}`.
Every accepted reading requests the same executable demand direction. Define
the last accepted tick `l`, demand indicator `d`, current demand start `s`,
and next permitted request tick `c`. Before tick zero set
`l=-infinity`, `d=0`, `s=undefined`, `c=0`. At each tick execute in this order:

1. `l_k = k` if `x_k=1`, otherwise `l_k=l_(k-1)`.
2. `d_k = 1` exactly when `l_k` exists and `k-l_k <= a`.
3. If `d_k=0`, set `s_k=undefined`. If `d_k=1` and `d_(k-1)=0`,
   set `s_k=k`; otherwise retain `s_(k-1)`.
4. `r_k = 1` exactly when `d_k=1`, `k-s_k>=p` and `k>=c_(k-1)`.
5. Set `c_k=k+q` if `r_k=1`; otherwise retain `c_(k-1)`.

The source is therefore valid at its expiry tick, not just before it.
Persistence accumulates during cooldown. A request resets neither persistence
nor source age. A refusal resets neither cooldown nor persistence immediately;
it only stops refreshing the source, whose eventual expiry clears demand.
With `p=0`, a newly started demand can request at the same tick.

For a prescribed strictly increasing schedule `U` within `[0,T]`:

- **Finite-horizon contract:** the complete request sequence through `T` is
  exactly `U`. Requests after `T` are unspecified.
- **Permanent-quiescence contract:** the complete sequence for all time is
  exactly `U`, assuming every input after `T` is refused. This concerns this
  continuation only; later accepting a fresh source can restart demand.

The empty schedule satisfies either contract by refusing all readings.
If a deterministic observation-dependent gate is evaluated on any fixed
sustained-demand history, it produces a fixed acceptance word. Necessity can
therefore be established for such words, including the constant history.
The constructive acceptance words below work uniformly on all histories in
the sustained-demand class; they do not diagnose faults or respond to changing
demand.

## 2. Prescribed schedules, including p=0

Require `u_1>=p` and adjacent request gaps at least `q`. Partition `U` into
maximal blocks of exactly `q`-spaced requests. For block `j` write its first
and last ticks as `b_j,v_j`, and define

`s_j=b_j-p`, and `E_j=max(v_j,b_j-p+a)`.

The exact conditions are unchanged from r5, now allowing `p=0`:

`E_j <= min(v_j+q-1, b_(j+1)-p-2)` for every nonfinal block.

The final block must satisfy `min(E_M,T)<v_M+q` for the finite contract,
or `E_M<v_M+q` for permanent quiescence. If these conditions hold, accept
every tick in `[s_j,E_j-a]` for each block and refuse all remaining inputs.

### Lemma 1: first episode of a block

The demand episode containing the first request `b_j` starts at `b_j-p`.
For the first block, there is no running cooldown, so the first request in
its episode occurs at `s+p`. For a later block, let `w` be the preceding
request. Since distinct blocks satisfy `b_j>w+q`, the demand episode that
produced `w` must end before `w+q`; otherwise that tick would be an unlisted
request. The first possible request in the episode containing `b_j` is
`max(s+p,w+q)`. Equality to `b_j>w+q` forces `s=b_j-p`.
Request-free episodes before this episode do not alter the last-request
cooldown. No step requires `p>0`; at `p=0` the first request equals the episode
start.

### Lemma 2: end of a block and the multiple-episode case

Every acceptance at `k` gives a valid-source interval `[k,k+a]`.
Consequently, the first episode of block `j` ends no earlier than `s_j+a`.
The episode containing its last request `v_j` might be a later episode:
cooldown can allow expiry and re-priming between `q`-spaced requests.
Episodes occur in temporal order, so the end `e_j` of this final episode is
no earlier than the end of the first episode. Also `e_j>=v_j`. Thus
`e_j>=E_j` without assuming that a request block arose from one demand episode.

For a nonfinal block, that final episode must end by `v_j+q-1`, or it produces
an unlisted request at `v_j+q`. The next block's first episode starts at
`b_(j+1)-p`, by Lemma 1, and at least one zero-demand tick must separate the
episodes. Hence `e_j<=b_(j+1)-p-2`. Any intervening episode without a request
still lies between these episodes; it cannot relax either upper bound.

For the last block the next request at `v_M+q` is forbidden only if that tick
is within `T` under the finite contract, and always under the permanent
contract. This gives precisely the stated terminal inequalities.

### Necessity and sufficiency

Startup and cooldown follow from the update rule; Lemmas 1 and 2 prove all
remaining necessary bounds. To prove sufficiency, accepting `[s_j,E_j-a]`
produces continuous demand exactly on `[s_j,E_j]`. The interval is nonempty
because `E_j>=s_j+a`. The interblock inequality leaves at least one zero-demand
tick, allowing the next episode to start afresh. Its first request is `b_j`
and subsequent requests are exactly `q` ticks apart through `v_j`. The upper
bound and final condition exclude extras. The acceptance interval begins at
a nonnegative tick and ends at
`E_j-a=max(v_j-a,b_j-p)<=v_j<=T`. The construction is therefore valid for both
terminal contracts and for `p=0`.

Finite-horizon realizability is genuinely horizon-dependent. At
`p=2,q=1,a=4`, the single request `(2)` is feasible through `T=2` but not
through `T=3`; it is not permanently quiescent in either case. No method may
turn a truncated observation horizon into a claim that all pending requests
were cleared.

### Universal compatibility boundary

For both terminal conventions, every schedule satisfying startup and cooldown
is realizable, at every horizon, exactly when `q>=max(p,a)+1`.
If `p,a<=q-1`, then `E_j<=v_j+q-1`, including the final block. Across distinct
blocks, `b_(j+1)>=v_j+q+1` implies
`b_(j+1)>=max(v_j+p+2,b_j+a+2)`, establishing the interblock condition.
Conversely, when `max(p,a)>=q`, consider `(p,p+q+1)` through `T=p+q+1`.
Its first block has `E_1=max(p,a)>=q`, whereas the next block requires
`E_1<=q-1`. This contradiction applies at `p=0` as well.

This extension does not automatically extend the separate exact-time retention
theorem to `p=0`: that theorem excludes the freeze-onset sample and uses
`p>=1` to avoid an unscored startup request. Its service should explicitly be
the minimum number of retained requests over the sustained-demand histories,
maximized over admissible gates. No count theorem is changed here.

## 3. Exact finite-age window synthesis

Input consists of `N` ordered finite tick sets `W_i` within `[0,T]`, with exactly
one distinct increasing request required in each set. Windows may overlap.
All windows are known before execution. Empty target lists return an empty
schedule; a nonempty list containing an empty window is infeasible.

At layer `i`, a state `(b,t)` means that target `i` is served at `t` and the
current maximal `q`-spaced request block began at `b`. Its earlier blocks have
already passed their closure conditions. Initialize layer 1 with `(t,t)`
for every `t` in `W_1` satisfying `t>=p`. For a proposed next request `u` in
`W_(i+1)`, allow exactly these transitions:

1. If `u=t+q`, continue the block: `(b,t) -> (b,u)`.
2. If `u>t+q` and `max(t,b-p+a)<=min(t+q-1,u-p-2)`, close the old block
   and open another: `(b,t) -> (u,u)`.

All other transitions are prohibited. The forward pass stores every reachable
state at every layer, without storing the request words that lead there.

A state `(b,t)` in the last layer is terminally viable exactly when
`min(max(t,b-p+a),T)<t+q`, or `max(t,b-p+a)<t+q` under permanent quiescence.
The backward pass marks a reachable state viable when at least one permitted
transition reaches a viable next-layer state. It stores the smallest next
request tick with this property. Select the smallest viable first tick and
follow these stored successors. Finally compile its request word using the
prescribed-schedule construction.

### Soundness

Every chosen path respects startup and minimum spacing. Exactly `q`-spaced
transitions remain in the same maximal block; every larger gap closes a block
only after both required bounds hold. The last state passes the terminal
condition. The prescribed-schedule theorem therefore supplies a witness for
every returned schedule, with no extra requests under the selected contract.

### Completeness

Every realizable choice of one request per window has a unique sequence of
maximal-block states. Startup puts its first state in the initial set. Every
step is either a permitted continuation or a block closure that satisfies the
theorem, so induction places every state in the forward reachable sets. The
last state passes the appropriate terminal test. Backward induction marks
every state of that path viable. Thus, a solution exists if and only if the
initial viable set is nonempty.

Merging paths at the same `(i,b,t)` loses no needed information: all previous
blocks are already closed; future block validity depends only on `b,t`, the
parameters and subsequent request times. The canonical acceptance construction
does not depend on the internal demand episodes of a previously chosen witness.

### Earliest-schedule property and termination

Membership in a viable state guarantees a completing suffix. Taking the
smallest viable first tick and then the smallest viable successor cannot
discard a lexicographically earlier feasible schedule. If another solution
first differed at position `i`, its smaller tick would have been an available
viable choice at that same prefix, contrary to the selection rule. This proves
lexicographic minimality, not minimum total lateness, minimum refusal count or
joint budget optimality. If the tuple of the minimum tick of each window is
already feasible, it is necessarily returned. This restricted transparency
statement does not claim preservation of arbitrary input plans.

There are finitely many targets and finite windows; transitions only advance
the layer. Both passes and the reconstruction therefore terminate.

### Computational cost

Let `K` be the total number of supplied window entries before deduplication.
Reading and validating empty windows costs `O(N+K)`. Otherwise `N<=K`.
At layer `i`, `t` belongs to `W_i`, and `b` is a tick from a preceding or the
current window. Thus there are at most `K |W_i|` states and at most `K^2`
states over all layers. Testing every next-window tick for every state costs
at most `K sum_i |W_i| |W_(i+1)| <= K^3`. Both passes obey this bound.
Sorted windows cost at most `O(K log K)`; reconstruction and final compilation
cost `O(N)`. No adjacency-edge list or full prefix words are stored.

The resulting worst-case bounds are `O(N+K log K+K^3)` time and `O(N+K^2)`
space under unit-cost integer arithmetic. Integer operations additionally
depend on the bit lengths of tick and parameter values. The algorithm does
not enumerate all ticks up to `T`, and this is an input-size bound, not a
runtime advantage established against another synthesis tool.

### Worked finite-age window example

Use `p=2,q=4,a=6,T=20` and windows
`{2}, {6,8}, {12}, {16}`. The choice `6` continues the first block, yielding
`(2,6,12,16)` and acceptance intervals `[0,0]`, `[10,10]`. Choosing `8`
would close the first block with `E_1=6`, but the next block requires an end
no later than `8-2-2=4`, and a request at `6` would be unlisted. The solver
therefore eliminates this branch. This is an analytical contract, not a
crop-derived timing requirement.

## 4. Explanatory certificates and an exact age repair

For fixed `p,q,T,U`, block partitioning does not depend on age. Define each
nonfinal block's end upper bound
`H_j=min(v_j+q-1,b_(j+1)-p-2)`. For the final block set `H_M=v_M+q-1` if
permanent quiescence is required or `v_M+q<=T`. Otherwise set `H_M=+infinity`.

Startup or cooldown failure means that no age can repair the schedule.
If any `v_j>H_j`, no age works either: even immediate expiry cannot provide
the necessary reset gap. Otherwise the feasible nonnegative integer ages
are exactly

`0 <= a <= min_j (H_j-b_j+p)`.

This follows by separating `max(v_j,b_j-p+a)<=H_j` into its two inequalities.
The returned `max_age` is this minimum, `None` when no nonnegative age works,
and infinity when every **finite** age works. The latter is distinct from
never expiring; it can arise because the finite horizon hides all terminal
obligations, or because the target schedule is empty. JSON exporters must
encode infinity with an explicit status/string, not a non-standard numeric
`Infinity` token.

The certificate reports each block's earliest possible episode end, latest
allowed end, local age limit and any violated inequality. It is a local
explanation of the exact feasibility theorem, not a minimum unsatisfiable
core or a joint multi-parameter optimization result.

For `(2,8,12,16)`, `p=2,q=4,T=20`, the first block requires `a<=4`. At `a=6`
its minimum end is 6 and latest permissible end is 4. Changing age to 4
repairs this same schedule; the witness becomes `[0,0]`, `[6,12]` and also
satisfies permanent quiescence. In contrast, universal freedom at `p=2,q=4`
requires `a<=3`. Thus a particular contract can tolerate a larger age than
the sufficient-and-necessary rule for **every** contract. No physical cost
function or optimal sensor timeout is inferred from this illustration.

## 5. Scope and reviewer corrections

- Source-age constraints and timer rules concern requests, not measured dose
  volumes. Consecutive requests do not establish either distinct pulses or
  continuous pump operation without an actuator-interface specification.
- Demand changes are outside the exact construction. The panel's suggested
  monotonicity for every request window is false: at `p=1,q=3,a=0` with every
  input accepted, sustained demand gives requests at `1,4,...`; demand first
  appearing at tick 1 gives `2,5,...`. Window `{2}` has more requests in the
  latter case. A rolling-budget guarantee on arbitrary histories needs a
  separate proof, not a pointwise comparison with a sustained-demand trace.
- A bounded freeze is not distinguished from healthy constant observations.
  The constructions are witnesses of scheduling authority, not recommended
  sensor-quality decisions or validated safety functions.
- Reset-on-request persistence, a nonempty initial state, delivered-action
  cooldown, multiple demand directions, irregular clocks and additional
  inhibitors can change the reachable schedules. This note neither silently
  reparameterizes nor proves general results for those alternatives.
- The source-age/no-restriction rule in seconds remains a regular-clock
  statement. `L>=max(P,A)+Delta` is sufficient, not the exact continuous-time
  boundary or a jitter margin.
- A formal equivalence to timed supervisory controllability requires an
  explicit event alphabet, uncontrollable tick progression, request projection,
  prefixes and terminal semantics. The panel's suggested equation with
  controllability of a singleton request language is not adopted without that
  construction.

## 6. Verification and future manuscript use

Focused tests compare witnesses with the existing `hold_estimate`/`authorize`
routines, check terminal distinctions, age repairs, lexicographic examples and
invalid inputs. Exhaustive small-domain enumeration is owned by the separate
R6 run protocol and runner; its counts and outcomes must be read from the saved
results rather than inferred from this proof. Such checks provide finite-domain
software evidence, not an exhaustive proof for all inputs or a deployment test.

For a later manuscript revision: formalize the supervisor and terminal contract,
replace or clearly supersede the zero-age-only algorithm with this finite-age
result, give the maximum-age certificate as a design consequence, and preserve
the scope restrictions above. The zero-age exact-count result remains a
separate special case. No manuscript, figure, frozen result or historical
derivation has been edited by this note.
