# R10 exact feasibility under the R9 synthetic generator

This is a prospective calculation and proof note, not a manuscript or figure
edit. It is an AI-assisted mathematical/software check; human author review
is not established by this record. The model and its finite population are
exactly those used for the base family of R9 Figure 8.

## Probability model and translation

Fix `p=2,q=4,N=12,G=8`. The initial target is `u_1=p+X_0`; subsequent starts
satisfy `u_(i+1)=u_i+q+X_i`, with independent uniform `X_i in {0,...,8}`.
Each window is the inclusive integer set `[u_i,u_i+w-1]`; require one distinct
increasing request per window, no other requests, and permanent quiescence.

The initial offset does not change feasibility. Every first request is at
least p. A canonical acceptance witness begins no earlier than its first
request minus p, hence no earlier than `X_0`. Shifting all requests and that
witness back by `X_0` respects empty initialization and all relative block,
reset and terminal conditions. The reverse translation is also valid.
Thus it suffices to count the 11 subsequent gaps, each in `{4,...,12}`.
There are exactly `9^11=31,381,059,609` equally weighted sequences. Counting
all 12 random offsets would multiply numerator and denominator by nine.

The full calculation covers ages `a=0..12` and widths `w=1..8`: 104 cells.
Output both the integer numerator/denominator and probability/percentage.
In particular, a probability near `0.00000363` is a percentage near
`0.000363%`, not `0.000363` as a probability.

## Exact state reduction

After a selected request at t, let b be the beginning of its current
cooldown-spaced block. The block's minimum possible validity endpoint is
`max(t,b-p+a)`. Define its remaining forced-validity duration by

`r=max(0,b-p+a-t)`.

For a next request at distance delta from t, the block conditions reduce to:

- `delta=q`: continue the block, giving `r'=max(0,r-q)`;
- `delta>q`, `r<q`, and `delta>=r+p+2`: finish the old block and reset demand,
  giving a new block with `r'=max(0,a-p)`;
- otherwise the transition is inadmissible.

Permanent termination after the final request is possible exactly when `r<q`.
These relations follow directly from the minimum endpoint and the requirement
that it precede both the next possible unwanted request and the next block's
persistence startup by an invalid sample. Script 102 implements these expanded
relations; it does not call WindowGate or its `_successor` during counting.

At the same last request t, a smaller r dominates a larger r: every permissible
continuation for the latter is permissible for the former. A cooldown-spaced
continuation preserves the ordering through `max(0,r-q)`; a restart maps both
to the same new-block value. Terminal admissibility is also monotone. Induction
therefore proves that keeping only the minimum attainable r for each last
request tick preserves existence of every possible future completion. The
minimum is attained by a real prefix; it is not a convex relaxation or a
mixture of incompatible histories.

Normalize candidate last request ticks to offsets `j=0..w-1` from the current
window start. A state vector stores the minimum r at each offset, or a missing
marker. Given the next random gap g and candidate offset j', the request
distance is `delta=g+j'-j`, so the update depends only on the vector and g,
not on the absolute time or prior random gaps. Initially all offsets have
`r=max(0,a-p)` because startup is available. Prefixes giving the same vector
can thus be grouped and their exact integer multiplicities added.

The dynamic program begins with weight one on that vector and updates each
group for all nine gaps at every layer. An empty vector is retained as an
absorbing infeasible group; it is not dropped from the denominator. After
layer i the weights sum to `9^(i-1)`. At layer 12, sum weights of vectors
containing any entry `0<=r<q`. This is the exact feasible numerator. Integer
counting and the rational fraction precede any decimal display.

## Why width four is sufficient through age five

For this base generator, map every target start u to the next reference tick
`v=p+q*ceil((u-p)/q)`. It lies in `[u,u+3]`. Since consecutive starts differ by
at least q, the rounded requests are distinct and increasing, with gaps that
are positive multiples of four.

For `a<=5`, a new block has `r=max(0,a-2)<=3<q`. A gap of four continues a
block. Any larger rounded gap is at least eight, exceeding or equalling
`r+p+2<=7`, and permits a reset. The last block has `r<q` and can terminate
permanently. Thus every plan generated here is feasible for `w>=4,a<=5`,
regardless of N or the finite slack bound G. This is a theorem about these
separated windows, not a guarantee for arbitrary overlapping windows of width q.

For example, `W_1=W_2={2,3,4,5}` has only the one reference tick 2 and cannot
be served twice by an output selector. The general selector test remains the
existence of distinct increasing reference ticks, not width alone.

## Verification and execution plan

Own source: `scripts/102_isa_r10_exact_share.py`; tests:
`tests/test_isa_r10_exact_share.py`. Existing implementations and outputs remain
unchanged. The full run waits for root protocol/source freeze and writes only
new CSV/JSON under `results/isa_review_r10/exact_share/`.

Bounded validation has two separately labelled parts:

1. Enumerate every acceptance sequence through a scalar supervisor for all
   two-target problems with `p=0..2,q=1..3,a=0..4,w=1..3`, inter-target gap
   `q+{0,1,2}`, and initial offset `{0,1,2}`: 1,215 cases. Compare exact
   permanent-quiescence existence against the reduced state model. The
   largest horizon is 11. This oracle does not invoke the block theorem.
2. Enumerate all three-target gap sequences from `q+{0,1,2}` for
   `p=0..2,q=1..3,a=0..6,w=1..3`: 1,701 comparisons with the existing compiler.
   This verifies compatibility with the released implementation, not another
   independent mathematical proof.

Unit checks compare grouped counts with direct gap-sequence enumeration on
smaller models, test the rounding construction, invalid parameters and the
explicit resource-limit status. Development smoke uses only the five review
cells at N=6, not the full N=12 model; it is labelled separately.

Before any full calculation, the fixed full-cell order places the five review
cells first: `(a,w)=(4,1),(5,4),(6,4),(6,8),(6,1)`, followed by the remaining
age/width grid in increasing order. Budgets are 120 seconds per cell, 900 seconds
for the complete run, and 200,000 live grouped vectors. A limit produces an
explicit unresolved row with no probability; the runner must never substitute
Monte Carlo or infer zero from failure to finish. There is no analytic shortcut
substituted for any DP cell in the planned 104-cell output. Store grouped-state
counts per layer, exact masses, resource status and elapsed times.

Outputs: `exact_probabilities.csv`, `state_layers.csv`, `validation.json`,
`manifest.json`, and `summary.json`. Source hashes, versions, command and source
revision accompany the run. Exact values describe only this declared synthetic
probability model; they are not estimated frequencies of industrial timing
requirements or field prevalence. The review's quoted exact percentages are
comparison targets, not assertions used to construct the counts.
