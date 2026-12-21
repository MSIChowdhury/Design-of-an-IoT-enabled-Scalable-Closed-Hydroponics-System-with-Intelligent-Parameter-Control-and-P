# R8 paired cooldown sensitivity and restricted-region solver protocol

This prospective computational follow-up preserves every R7 output and source.
It produces CSV/JSON and no manuscript, graphic or new physical measurement.
The implementation reuses the frozen scalar elapsed-time supervisor and direct
Boolean MILP from script 92, so its input/output semantics remain unchanged.
All timers and source expiry are evaluated at observation times; this is not
an asynchronous source-expiry implementation.

## Paired cooldown experiment

Use all 121,244 original NFT timestamps, rejecting invalid or nonincreasing
times without sorting, interpolation or repair. Pair recorded timestamps with
the nominal `16*k` clock. Hold `P=32 s`, `A=64 s`, empty initialization and
declared sustained demand fixed. Compare `L=600 s` and `L=608 s` separately.
Both map to `q=38` on the nominal clock; their irregular-clock behavior can
differ. The source-age and persistence settings are retrospective design
choices, not newly established installed-controller settings.

The exact target indices are

`U = union_j {p+3*j*q, p+(3*j+1)*q} intersect [0,T]`, with `p=2,q=38`.

This is the repeating reference-opportunity word `110`, containing 2,128
targets for this log. There are two requests per period, not one. The two
acceptance vectors are compiled at nominal age zero and nominal age four.
Within each cooldown pair those vectors, target indices, timestamp order and
all other inputs remain identical; saved hashes check the acceptance vectors.
Both gate executions use physical expiry `A=64 s`. The output selector keeps
the same target-index selection rule; its accept-all reference is regenerated
under each elapsed cooldown, and suppressed requests still advance cooldown.

The grid has 12 arms: two clocks, two cooldowns and three policies (fixed
age-zero gate, age-specific compiled gate, output selector). Require exact
reproduction of all six frozen R7 age-four rows for L=608. On the nominal
clock, require both cooldowns and all policies to reproduce the target list.
Save requests, matches, misses, extras, gained/lost target sets, differences
in request sets and agreement changes in percentage points. No retrospective
materiality cutoff or significance test is applied to this deterministic log.
Matching indices is not an absolute-time deadline or a physical benefit.

## Restricted solver instances

Use four `(p,q,a)` configurations:

- `(2,4,3)`: unrestricted baseline;
- `(2,4,6)`: source-age minimum-burst restriction;
- `(5,2,3)`: persistence/reset-spacing restriction;
- `(2,1,4)`: stronger source-retention restriction.

Use `N in {6,12,24,48}` and window widths `{2,4,8}`, two instance families and
both terminal contracts: **192 unique problems**. Six is the smallest common
target count supporting two permanently terminating three-request blocks in
the strongest configuration; a four-target case cannot contain two blocks
when each must have at least three requests. The baseline is regenerated at
these same target counts, rather than treating old N=4..32 timings as paired.

Every feasible control has N/3 three-request blocks. Its block-start period is
`2q + max(q+1,p+2,a+2) + 8`; request ticks in each block are `b,b+q,b+2q`.
Accept `[b-p,max(b+2q-a,b-p)]` and refuse other samples. An independent
elapsed-time execution checks that this witness generates the control list
and no permanent tail. Every width includes the same control request ticks.
The horizon is `last_control_request + 8 + a + q`, fixed across widths.

In the infeasible family, pin two targets in a middle block (the second block
when N=6). Their gap is `q-1` for the unrestricted baseline and `q+1` for the
restricted configurations. The former violates cooldown; the latter either
omits an unavoidable source-age request or violates the persistence-reset gap.
Other windows still widen. For q=1, move the third window's earliest tick
one position later to avoid making the failure merely duplicate target ticks.
The preceding block remains too far away to merge with the pinned block at
any tested width. Windows are nested as width increases, with unchanged T.
Thus cases probe both genuine multi-block feasible behavior and embedded
obstructions, not only empty windows or startup failures.

## Timing and decision rules

Run three repetitions of all 192 problems (576 planned calls). For each
repetition, shuffle case order with seed `20261222+repeat`; alternate which
method runs first using case-index/repetition parity. Each method gets identical
windows, parameters, terminal contract and lexicographic objective. WindowGate
time excludes witness verification. MILP time includes model construction and
all sequential lexicographic solves; build time is also saved separately.
The remaining solve/lexicographic overhead is saved as total minus build time.
Record model size and sparse matrix bytes, not a claim of peak RAM. Do not
instrument WindowGate's timed path with counters that would change its cost.

Limit each MILP call to 30 seconds, with a total scaling budget of 900 seconds.
After three unresolved calls for a configuration, mark its remaining cases as
not run under the configuration cap. Keep every planned row and every status;
timeouts/errors are unresolved, not infeasibility or successful agreement.
Summaries give median/minimum/maximum over resolved repetitions together with
the count resolved out of three, so censoring remains visible.

Check both feasibility and exact lexicographic agreement. Execute every
feasible WindowGate and MILP witness through the independent elapsed-time
supervisor, including the terminal tail when required. Known
family labels must also agree. Focused development tests verify independent
MILP solutions for all four configurations and both families/contracts at
N=6,width=8, as well as nesting and every feasible control witness.

The full run waits for source/protocol commit. Outputs go to a new
`results/isa_review_r8/controller/` directory, with no overwrites, source/input
hashes, command, versions, elapsed time, failures and complete instance records.
These checks demonstrate software behavior under conditional design scenarios;
they do not prove universal solver speed, physical dosing improvement or a
deployed mandatory acceptance-only interface.
