# Fixed-opportunity source validity: proof and verification protocol

2026-12-22. This note provides the small mathematical bridge for the Mycodo
software study. It does not change the manuscript or the existing cooldown
theorem. It is AI-assisted analytical work requiring human author verification;
the interval-coverage observation is not claimed as new theory by itself.

## Model and event order

Let D=(d_0,...,d_(m-1)) be a finite, strictly increasing sequence of actual
controller query/decision times. Requests are evaluated only at these times.
Every accepted source imposes the same sustained, executable demand. There is
no persistence, request-relative cooldown, additional output inhibitor or
initial stored source. Each source i has a timestamp s_i and an availability
time b_i>=s_i. Source timestamps are distinct and increasing; arrival order
need not be. Once accepted and available, a source remains stored; refusing
later updates does not delete it. All sources have one common finite age A>=0.

At query d, the database returns the latest eligible accepted source timestamp.
The ideal Flux-style eligibility predicate is

`s_i < d <= s_i+A` and `b_i <= d`.

The lower range boundary is inclusive and the query-time upper boundary is
exclusive. Equality b_i=d assumes the row is visible before that query; when
event ordering differs, supply an appropriately later availability time. This
models value validity at query time, not physical pump start or delivered volume.
Clock offsets and transport/write delay must be represented in the timestamps
and availability inputs before applying the result.

The abstract A=0 model has no eligible source because its interval is empty.
It is **not** Mycodo's configuration value zero: the actual helper's falsy
`past_sec` branch uses a long fallback query range. No A=0 configuration
recommendation follows from this analysis.

## Exact support criterion

Define the decision-index support of source i as

`C_i = {j : s_i < d_j <= s_i+A and b_i <= d_j}`.

For any acceptance subset I, the resulting request set is exactly
`U(I)=union_(i in I) C_i`.

Proof: at each decision, a request occurs if at least one accepted source is
eligible. If the latest visible accepted timestamp is too old, every earlier
timestamp is also too old because the expiry A is common. If one is eligible,
the latest eligible value has the stipulated same-direction demand. Thus the
query's choice of a latest row does not change this Boolean existence test.
No request occurs outside the union, and every decision in it produces one.

For a desired index set U, call a source safe if C_i is contained in U. Then

`U is realizable iff union_(i: C_i subset U) C_i = U`.

Necessity: a source covering any unwanted decision cannot be accepted in a
witness for U. Therefore a witness uses safe sources only, and they must cover
every member of U. Sufficiency: accept all safe sources with nonempty support.
Their union equals U and the preceding identity gives the required requests.
The construction is not an acceptance-minimization or optimal-control policy.

Every subset of D is realizable if and only if every decision j has some
source with singleton support `{j}`. Necessity follows by requesting only j.
For sufficiency, accept one singleton-support witness for each desired j.

For a finite-horizon contract, D includes the evaluated decisions only. This
does not establish quiescence after that horizon. To prohibit later requests,
also include all later controller decisions through the latest possible source
expiry and require zero requests at them. Refuse all further source arrivals.
Nothing can occur from the supplied sources after their last expiry. Unknown
future decision times cannot be certified by silently truncating D.

## Periodic phase and freshness consequences

Suppose neighboring query opportunities are d-H,d,d+H with H>0, there are no
transport/write delays, and the same periodic clock continues. Put delta=d-s.
A source has singleton support at interior opportunity d exactly when

`0 < delta <= H`, `delta <= A`, and `delta+H > A`.

The first condition prevents service at the preceding opportunity; the second
permits service at d; the third excludes the next opportunity. Earlier/later
opportunities then follow by monotonicity. The upper endpoint delta=H is
included in this ideal query convention because s=d-H is excluded by the
previous query's upper boundary. A source strictly between queries instead
has delta<H. A real query offset, availability delay or different insertion
ordering must use the actual support predicate rather than this shortcut.

With H=300 and A=360, an isolated request therefore needs an available source
with `60 < delta <= 300` in the ideal convention. A source exactly 60 s old
still supports the next request. A freshness requirement delta<=F with F<=60
precludes an isolated request. F>60 alone is not sufficient on a sparse sampled
clock: a source in the admissible interval must actually exist. No such F has
been established as a deployed Mycodo requirement; the F sweep is a declared
sensitivity only.

For a source first used at age delta>0, with delta<=A and continued periodic
opportunities, its number of requests beginning with that first use is

`1 + floor((A-delta)/H)`.

This counts the initial request too. Under ideal H-separated queries, A<H
ensures at most one use of a stored source. For irregular decision times the
sufficient replacement is A less than their minimum actual separation. The
nominal period alone is insufficient: queries599 and600, source598 andA299
permit two requests. Repeated verification outputs have distinct publication
timestamps, so this stored-source bound does not bound requests per original
raw acquisition unless provenance and expiry preserve that acquisition's time.

## Implementation and prospective bounded checks

`src/aasvr/fixed_opportunity.py` exposes:

- `request_supports(source_times, decision_times, age, available_times=None)`:
  a tuple of decision-index tuples, using binary searches for interval bounds.
- `realize_fixed_requests(source_times, decision_times, desired_indices, age,
  available_times=None)`: accepted source indices or None for infeasibility.
- `singleton_sources(...)`: one singleton source per decision, or None.

Inputs must be finite real times, with increasing distinct source/decision
sequences, nonnegative finite age and aligned availability times no earlier
than their sources. No old compiler, model or output is changed. Only the
main study runner is expected to call this helper for schedule conformance.

Script105 specifies these domains **before its full run**:

1. Integer-time exhaustive domain: source and finite-horizon decision sets
   independently range over every subset of `{0,1,2,3,4,5}`, with A=0..6 and
   availability equal to source time. For each setting, independently execute
   every acceptance subset through a scalar latest-row query model, and check
   every desired decision subset against the support compiler and its witness.
   This gives **28,672 settings, 326,592 acceptance-word executions and
   326,592 desired schedules per terminal contract**. The quiescent contract
   adds all query times6..12, requires no requests there and refuses future
   inputs. This covers expiry through the last possible age endpoint11 and
   one later query. The two contracts overlap; do not call them independent data.
2. Irregular/arrival domain: **200 cases**, seed20261222. Choose0..8 distinct
   source times from `{0,...,39}/4`, and0..8 distinct decisions from
   `{0,...,47}/4`; choose each availability delay from `{0,...,16}/4` and age
   from the same set. Enumerate all acceptance and desired subsets. For
   quiescence append quarter-second decisions after the finite horizon through
   the last source expiry plus one later observation. Future inputs are refused.
3. **288 phase/freshness cells**: acquisition intervals15,60,300,600 s;
   four phases0,1,interval/2,interval-1 per interval; A299,300,360; imposed
   F30,60,61,75,300,360 s. Seek only request600 among query times300..1800
   spaced by300. Candidate sources arrive below1200 s, filtered by the imposed
   freshness at600. Check scalar witness execution and the endpoint-aware
   isolated-source formula. The posthorizon query tail covers all expiries.

Full outputs go to `results/mycodo_study/support/` and refuse an existing output
directory. Save manifest/source hashes, summary counters, all288 phase values
and every mismatch. A development `--smoke` profile uses three integer positions
(256settings/864acceptance words/864desired schedules per contract), ten seeded
cases and the same small phase table. It is labelled separately and not added
to the full verification count.

Focused tests check the inclusive/exclusive endpoints, explicit availability,
out-of-order arrivals, terminal extras, healthy frequent-sampling singleton
witnesses, short actual spacing, empty contracts and malformed inputs.
Full execution waits for the root agent's protocol/source freeze. Numerical
agreement supports but does not replace the proof or human author review.
