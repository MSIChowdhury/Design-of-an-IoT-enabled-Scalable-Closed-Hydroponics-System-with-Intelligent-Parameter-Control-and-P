# Finite-age guaranteed retention: theorem, proof and implementation contract

This is a separate post-review research note. It does not edit the manuscript.
The candidate expression was supplied in the author's pasted R6 review. The
argument below was reconstructed from the released block characterization.
Neither the inaccessible review PDF nor its Python file was used. The proof and
implementation were developed with AI assistance and need author review before
publication. Literature priority is a separate question.

## 1. Objective and assumptions

Use the ordered supervisor update in `R6_FINITE_AGE_THEORY.md`: empty initial
state, regular integer ticks, persistence `p >= 1`, cooldown `q >= 1`, inclusive
source age `a >= 0`, and one sustained executable demand direction. A request
resets cooldown but does not reset persistence or source age. Persistence
accumulates during cooldown. A refused sample does not itself reset a timer.

Let `H` contain all such sustained-demand observation histories, including the
constant history and histories with changes inside the same demand region.
A freeze after tick `tau >= 0` repeats the onset value for `1 <= delta <= D`
ticks, truncated at the last evaluated tick `T`. Its onset sample is excluded.
Let `G` contain deterministic causal gates satisfying, **on every history**,
both the reference-subset constraint and the budget of at most `B` requests
inside every such freeze. Only the reference opportunities `p+j*q <= T` may
be retained. A gate may know `p,q,a,T,D,B` in advance but not the freeze onset.

The objective is

```
S* = max_{g in G} min_{y in H} |U_g(y) intersect [0,T]|.
```

This is maximum guaranteed service. It is not a pointwise upper bound on the
requests of every admissible adaptive gate on every changing history.

For example, with `p=q=1,a=0,T=D=2,B=1`, accept ticks 0 and 1 and accept tick 2
only if the first two values differ. On a changing history this can retain both
reference requests. A freeze after tick 0 makes those values equal and prevents
the second request; a freeze after tick 1 contains only the second request.
Thus the gate obeys the freeze budget, while its minimum service is one.

The contract is **finite horizon**: requests after `T` are unspecified. This
qualification is essential and is not replaced by an assumption that the
controller can safely shut down at `T`.

## 2. Statement

Define

```
n   = 0 if T < p, otherwise 1 + floor((T-p)/q),
d   = ceil(D/q),
rho = max(1, ceil((p+2)/q)-1),
r   = max(1, 1 + floor((a-p)/q)),
h   = ceil((a+2)/q),
m   = max(d, B+rho, h).
```

For `0 < B < d`, the maximum guaranteed service is

```
S* = min(n,B)                             if B < r,
S* = B*floor(n/m) + min(n mod m, B)       if B >= r.
```

For `B=0`, `S*=0`. For `B>=d`, `S*=n`. These cases include `n=0` without an
additional exception. The implemented count is constant time under unit-cost
integer arithmetic. Constructing the explicit retained-request list also costs
its output size.

## 3. Consequences of the block theorem on the reference lattice

Write a retained schedule as a binary word of length `n`. A block of ones of
length `ell` starts at request tick `b` and ends at `v=b+(ell-1)q`. Its earliest
source-demand end is `E=max(v,b-p+a)`.

If this block is nonfinal, avoiding an unlisted request at `v+q` requires
`b-p+a <= v+q-1`. Equivalently `ell >= r`. For an internal zero run of length
`z`, the next block starts at `u=v+(z+1)q`; resetting persistence requires
`u-v >= p+2`, equivalently `z>=rho`. The additional source-age reset condition
`u>=b+a+2` means consecutive block starts are separated by at least `h`
reference positions. These three conditions also suffice for every nonfinal
block by the released exact block theorem.

A final block with fewer than `r` requests is permitted if it ends at the last
reference opportunity: its next possible request lies after `T`. Every other
final block has its next reference opportunity inside the horizon and needs
the same `ell>=r` condition. The residual ticks between the last reference
opportunity and `T` therefore do not alter the optimum.

## 4. Upper bound

Consider the constant sustained-demand history. A freeze changes no observed
value, so every admissible gate's request schedule on that history obeys the
freeze budget regardless of the putative onset. Any `d` consecutive reference
opportunities fit in `D` ticks, and an interval of `D` ticks contains no more
than `d`. Because the first request is at least tick 1, the excluded onset
sample does not leave a startup request unscored. Thus every `d`-position
window of the request word, extended by zeros beyond its boundaries, has at
most `B` ones. In particular, each ones block has length at most `B`.

If `B<r`, there can be no nonfinal block. There is at most one ones block and
at most `min(n,B)` requests in total.

For `B>=r`, two further window bounds hold:

1. Every `(B+rho)`-position window contains at most `B` ones. Otherwise, it
   contains `B+1` ones belonging to at least two blocks and a complete internal
   zero run of at least `rho`, exceeding the window length.
2. Every `h`-position window contains at most `B` ones. Block starts are at
   least `h` positions apart, so at most one starts inside the window. A window
   meeting only one block has at most `B` ones. If it meets the suffix of an
   earlier block starting at `s` and the prefix of a later one starting at
   `s' >= s+h`, write its own start as `s+x`. Its old suffix has at most
   `ell-x` ones, and its new prefix at most `x`, because its endpoint is
   `s+x+h-1`. Their sum is at most `ell<=B`. If there is no old suffix, the
   new block alone has at most `B` ones. Zero extension handles boundaries.

One of `d`, `B+rho`, or `h` equals `m`; its window bound therefore limits every
`m`-position window to `B` ones. Partition the `n` positions into full windows
of length `m` plus a remainder. Zero extension bounds the remainder by
`min(n mod m,B)`, proving the stated count. A single constant member of `H`
bounds the minimum over `H` for every admissible gate.

## 5. Attainment

For `B<r`, use the suffix of `min(n,B)` ones, preceded by zeros. This has only
one block and meets the exposure budget. Its last request is the last reference
opportunity, so its pending continuation is outside the finite horizon.

For `B>=r`, use the length-`n` prefix of the periodic word `1^B 0^(m-B)`.
Every full ones block has length `B>=r`, internal zero runs have length at
least `rho`, and consecutive starts are separated by `m>=h`. If the final
block is shorter than `r`, it is a partial block ending at the final reference
opportunity and satisfies the finite terminal condition. If it ends earlier,
it is a full block and has length at least `r`.

Every `m` consecutive positions of the infinite periodic word have exactly
`B` ones; since `d<=m`, every `d`-position window has at most `B`. Truncation
cannot increase exposure. The finite prefix retains exactly the stated count.

For each block `(b,v)`, compile the inclusive acceptance interval
`[b-p, max(v-a,b-p)]`, refusing the remaining ticks. The block theorem proves
that these fixed decisions produce exactly the chosen requests through `T`.
They depend on neither values nor freeze onset and therefore attain the same
service and satisfy the same budget on every history in `H`. Together with the
constant-history upper bound, this proves the minimax equality. For `B=0`,
refuse everything; for `B>=d`, accepting everything attains all `n` requests.

## 6. Boundaries and interpretation

- **Permanent quiescence differs.** With `p=q=1,a=2,T=1,D=2,B=1`, the finite
  optimum is one, realized by accepting at tick 0 and requesting at tick 1.
  The same source forces another request at tick 2 after the horizon. Permanent
  quiescence admits no nonempty reference subset here. The finite formula must
  not be used as a shutdown guarantee or a guarantee over an unbounded freeze.
- **The `B<r` branch depends on the horizon.** Placing service in its terminal
  suffix requires knowing `T`; it does not give an indefinite operating policy
  with recurring positive service under the same freeze budget.
- **Zero persistence is excluded.** The onset convention leaves a tick-0
  request unscored when `p=0`; a separate definition and theorem would be needed.
- **Small positive ages recover the simpler rule.** If `0<=a<=p`, then
  `E=max(v,b-p+a)=v`, so the adjacent-gap characterization is exact under both
  terminal contracts. Its witness is `[b-p,v-a]`, not the zero-age interval
  `[b-p,v]`. Here `r=1` and `h<=rho+1<=B+rho` for positive `B`, so the retention
  formula reduces to the immediate-expiry expression.
- **The age term can bind before the terminal-only regime.** For
  `p=q=2,D=6,B=2`, age 4 gives `m=3`, while age 5 gives `m=4`. At `n=8`,
  the guaranteed counts are six and four. At age 6, `r=3>B` and only the
  terminal-suffix count two is guaranteed.
- The construction concerns software dose requests. It does not establish
  delivered dose, physiological benefit, a safety function, irregular-clock
  robustness, arbitrary changing-demand behavior, or literature priority.

## 7. Computational verification design

`scripts/90_isa_r7_retention.py` enumerates every binary acceptance word using
an incremental scalar supervisor recurrence. It does not use block feasibility
or the count formula to determine achievable masks. Prefix sharing reduces
repeated scalar work without pruning any acceptance word. For each horizon,
filter attainable outputs to the reference lattice and maximize count under
each measured sliding-window exposure. Compare that independent optimum with
the formula and execute each constructive witness using the older separate
scalar implementation in script 85. Cross-check the two scalar enumerations
for all tested `p,q,a` at `T<=5`.

The full grid is `p=1..5,q=1..5,a=0..9,T=0..14,D=1..13,B=0..13`, giving
682,500 parameter cells. Save all cells in compressed CSV, 3,750 parameter
aggregates, every mismatch, metadata/source hashes, and formula values for
future figures. These are bounded deterministic software checks; repeated
parameter cells are not independent empirical trials. The full numerical
outcome is recorded separately after source freeze and execution.
