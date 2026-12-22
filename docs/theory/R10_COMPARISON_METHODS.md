# R10 matched-lateness gate comparison — prospective methods

This is a post-review software follow-up using the existing timestamp log. It
adds the requested predetermined gate without changing the R9 source, outputs,
manuscript or figures. The full run follows a source/protocol commit. Development
tests use small constructed clocks, not the full recorded log.

## Fixed inputs and policies

Reuse all 121,244 NFT timestamps in their original order, with no sorting,
interpolation or gap repair. Compare the original regular `16*k` control clock
with the recorded elapsed clock. Each clock retains R9's own complete wall-time
target plan through its final observed time:

`U = {16*(2+114*j),16*(40+114*j): j>=0} intersect[0,t_last]`.

The nominal and recorded clock have different durations and therefore different
target counts; comparisons of policies are paired within a clock. Use empty
initialization, declared sustained demand, `P=32,L=600,A=64` seconds, and the six
unchanged lateness allowances `{16,32,48,64,96,128}` seconds. The primary allowance
remains 64 seconds. There is no tuned acceptance threshold or post hoc choice of
the most favorable allowance.

Run all four frozen policies: index-compiled gate, time-compiled gate,
elapsed-time gate, and output selector. The fifth policy accepts exactly the
samples in the inclusive predetermined union

`union_i [x_i-P,x_i+allowance]`.

It uses the same target plan and allowed lateness as the elapsed-time gate,
but neither reads nor updates a supervisor mirror. Its decisions depend only
on the declared plan, allowance and current timestamp. The unchanged independent
sample-evaluated supervisor in script 92 executes every acceptance-based arm.
The output selector suppresses reference requests; the accept-all reference
cooldown advances even when requests are suppressed.

This produces **60 arms** (two clocks, six allowances and five policies), of
which 48 must reproduce the existing R9 summary, including lateness quantiles.
Every nominal-clock arm must serve all nominal targets without extras. Acceptance
masks are hashed, and all request events and target-level metrics are saved.

## Assignment, denominators and paired outcomes

Preserve R9's chronological one-to-one matching: visit targets in order and
assign the earliest still-unused request inside each closed lateness window.
Requests before that target or left unused are extras. The target windows in
this experiment are disjoint, but the implementation and focused tests retain
one-to-one behavior even for overlapping windows. This evaluation assignment
does not replace the episode assignment used to repair Proposition 5.

For every arm report planned targets, served targets, total requests, extras,
overall service fraction, sample-covered targets, sample coverage fraction,
service among sample-covered targets, missed targets despite coverage, targets
without a sample, and median/95th-percentile lateness of assigned requests.
Sample coverage means at least one recorded sample in `[x,x+allowance]`; it is
only an upper bound based on individual sampling availability, not evidence
that all covered targets can be jointly served under persistence and cooldown.

Also record whether each entire lateness window lies inside the observed log.
Execution stops at the shared final recorded observation: this finite record
does not certify unobserved future sampling or the absence of post-record
requests. No artificial samples are appended to the recorded comparison.

Pair the elapsed-time and predetermined policies at each clock/allowance.
Save the targets served by both, each alone and neither; overall-rate
differences; extra-request differences; and the full gained/lost target lists.
There is no significance test or data-dependent materiality cutoff. If the
fixed gate matches or exceeds feedback service, report it directly. If service
and extras trade off, report both rather than selecting an unstated objective.

## Focused tests and outputs

The review's shifted-clock example is checked before the full run: with times
`0,16,33,49,...`, targets 32 and640, and allowance64, the old `[0,576]` gate
emits only33, while `[0,640]` and fixed per-target intervals emit33 and641.
Other tests cover inclusive interval endpoints, one-to-one overlapping-window
matching, sample availability without service, and nominal target reproduction
for all six allowances.

Runner: `scripts/101_isa_r10_comparator.py`; tests:
`tests/test_isa_r10_comparator.py`. New outputs, without overwrites:
`results/isa_review_r10/comparison/arm_summary.csv`, `feedback_fixed_pairs.csv`,
`target_records.csv.gz`, `request_events.csv.gz`, `manifest.json`,
`failures.json` and `summary.json`. The manifest preserves source/input hashes,
commit, parameters, command, versions and elapsed time. Compressed detail tables
contain all target/request rows, not a selected trace.

No physical dosing benefit, feedback causality beyond this matched policy
comparison, real fault-detection quality or industrial deployment is inferred.
All outcomes inform later text/figure instructions; no image is generated.
