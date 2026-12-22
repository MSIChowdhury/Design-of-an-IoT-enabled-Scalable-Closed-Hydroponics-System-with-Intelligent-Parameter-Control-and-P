# R10 elapsed-time gate: assignment, finite sampling coverage and precision

This is a separate AI-assisted proof/correction and verification-method note.
It does not modify the R9 manuscript, its images, the frozen gate or old results.
Human author verification remains outstanding; code checks do not supply it.

## 1. Service needs an explicit assignment

For increasing target times `x_i`, label each demand episode with the target
index active when its first accepted sample starts that episode. A request
belongs to that episode's target, even if the target has since been dropped
because its lateness expired. Target i is served exactly when its assigned
request occurs in `[x_i,x_i+lambda]`. A later request in
`(x_i+lambda,x_i+lambda+A]` is a late request assigned to i, not successful
service and not reassigned to another target merely because windows overlap.

This is different from raw membership in a target window. With unit samples,
`P=1,L=3,A=1,targets=[1,4],lambda=5`, requests occur at 1 and 5. Both lie in
the first window `[1,6]`, but their episode owners are respectively targets
1 and 2. Thus the literal R9 interval-membership definition cannot justify
its uniqueness claim. The assignment repairs the claim without changing the
gate's acceptance decisions or request times.

For comparisons between arbitrary policies, an increasing one-to-one matching
may be used as a separate performance metric. It must not be confused with
the elapsed gate's causal episode ownership. The R9 recorded windows are
separated far enough that its counts agree with episode-based service; script
100 checks this by reproducing the frozen service and request counts.

## 2. Corrected request-envelope statement and proof

Assume finite nonnegative persistence P, source age A and allowance lambda,
`A<L`, empty initialization, strictly increasing observations, sustained
executable demand and the sample-evaluated update order of the existing
implementation. Assign requests to episode targets as above. Then every
request assigned to i is in `[x_i,x_i+lambda+A]`, and each target has at most
one assigned request. The statement also holds on a finite observation record;
it does not promise that a target receives any request.

An episode for i starts at an accepted sample `s>=x_i-P`. A request requires
elapsed persistence, so its time is at least `s+P>=x_i`. Every acceptance for
that episode is at or before `x_i+lambda`; with inclusive expiry, its last
possible request is no later than `x_i+lambda+A`. After a request at r the
target pointer either advances or has already advanced. No more acceptance
is possible for that old episode. Its source expires by `r+A<r+L`, preventing
a second request before cooldown ends. A new episode can begin only after a
sample has cleared the old demand. The target pointer never moves backwards,
so neither a served nor a dropped target can acquire a second episode.

This proof includes `P=0`, `A=0`, overlapping windows and late requests after
the pointer has moved. No nonoverlap assumption is needed for assigned
uniqueness. Nor does it claim that each interval contains only one request.

## 3. Corrected lateness statement

Assume target `i-1` was served by its assigned episode request at
`r=x_(i-1)+e`, where `0<=e<=lambda`. Let `gap=x_i-x_(i-1)`. Suppose a
continuing, strictly increasing observation sequence is unbounded in elapsed
time, and relevant consecutive intervals from `x_(i-1)` onward are at most
gamma. If

`gap > P+A+gamma+e`

and

`lambda >= mu = max(2gamma, e+L+gamma-gap)`,

then target i is served by its assigned episode with lateness at most mu.
An infinite sequence with positive intervals is not by itself enough: bounded
time accumulation must be excluded, for example by `t_k -> infinity`.

For a finite record a sufficient replacement is a sample at or before
`x_(i-1)` and a sample at or after `x_i+lambda`, with every intervening
consecutive interval at most gamma. Requiring coverage through the deadline
is conservative; coverage through the required service bound can suffice.
The stronger deadline-bracketing version avoids a circular empirical rule
whose interval is chosen using the service outcome being tested.

Proof: no reading is accepted for the preceding episode after r. The open
interval `(r+A, x_i-P)` has length exceeding gamma and contains an observed
sample. No current-target acceptance can occur before `x_i-P`, and the
preceding source is invalid at this clearing sample. The first observation
at or after `x_i-P` starts the current episode no later than
`x_i-P+gamma`. Its maturity time is at most `x_i+gamma`; the next observation
is at most another gamma later. The previous cooldown threshold is `r+L`,
whose next observation occurs by `r+L+gamma`. At the first observation after
both thresholds, time is at most `max(x_i+2gamma,r+L+gamma)=x_i+mu`.
The gate continues accepting for i through that time because `mu<=lambda`.
Thus expiry cannot break the episode, the target is not skipped, and the
request is assigned to i. With `P=0`, the first accepted observation already
has mature demand, so this same conservative bound remains valid.

Finite records without this continuation do not inherit the conclusion.
For example, samples `[0,1,2,3]`, targets `[1,10]`, `P1,L3,A1,lambda2` have
unit prefix intervals and a served first target. The arithmetic conditions
at gamma1 hold, but there is no observation at which to serve target10.

## 4. Prospective empirical coverage analysis

Use the frozen R9 plan and timers on both its nominal and recorded clocks,
at allowances `{16,32,48,64,96,128}` seconds. Trace episode assignment without
changing any decisions. Confirm equality with both the frozen gate and the
independent elapsed-time supervisor; reproduce all 12 R9 elapsed-arm counts.

For each transition, define gamma as the maximum observed consecutive
interval in the bracketing sample segment from `x_(i-1)` through
`x_i+lambda`. Include the intervals crossing either endpoint. A bracket
must exist at both ends. Compute gamma before consulting current-target
service. Use previous assigned service to obtain e and evaluate both
displayed inequalities. This is a conservative **retrospective local
certificate**, not an advance bound on future sampling and not a necessary
condition for joint feasibility.

Save target-level rows with episode service, previous service/lateness,
gap, endpoint coverage, gamma, mu, both inequalities, certification and all
failure reasons. Mutually exclusive categories are first target (not a
transition), no previous assigned service, insufficient finite-record
coverage, failed sufficient inequalities, and certified transition. Save
served counts within every category, including successes outside the
guaranteed region. Additional flags retain overlapping failure reasons;
their totals must not be added as if disjoint. Transition totals are N-1,
and the first target is reported separately.

Also report the maximum interval across each complete clock and whether
`lambda>=2gamma_global`. The 338 intervals above32 seconds already preclude
a whole-record 64-second certificate. Local certificates may still apply to
some transitions. Sample availability alone is a looser individual upper
bound, not proof of simultaneous service under persistence and cooldown.

## 5. Prospective bounded verification

Script100 instruments the frozen state recurrence, while independent
execution of its accepted mask uses script92's supervisor. No mathematical
condition is used to alter gate decisions.

Exhaustive two-target family: `P,A=0..3`, `L=A+{1,3}`, `lambda=0..6`,
`x1=P+offset` for offset0/1, target gap1..8. The first four sampling intervals
range independently over `{1,3}`, followed by unit intervals through at
least `x2+lambda+A+L+3`. This is **57,344 cases**. All prefix clocks are
enumerated within that family; arbitrary infinite clocks are not enumerated.

Add **5,000** cases with seed20261224: `P,A=0..10`, `L=A+1..20`,
`lambda=0..20`, 2..8 targets with independent increments1..30 (first offset
also1..30), first20 sampling intervals1..10, then a unit tail through the
last target plus lambda+A+L+3. Check output equality, unique episode/request
assignment, request-envelope membership and service whenever the conservative
finite certificate holds. Counts overlap and do not replace the proofs.

Focused tests cover the review's overlap example, finite-record truncation,
late old-episode requests after target dropping, certificate failure with
successful service, zero timers, invalid inputs and the selector counterexample.
Full runs wait for committed protocol/source; development smoke excludes the
recorded-clock analysis. Outputs are numerical CSV/JSON only and refuse an
existing output directory.

## 6. Other precision corrections for the future paper

- Restrict the simplified `a<=p` count expression to `0<B<d`. Zero or
  nonbinding budgets use their separate branches.
- State `n>0` before describing a nonempty forced terminal burst; an empty
  horizon has no retained request and no forced tail from that witness.
- `A=a*Delta` gives zero positive source-age certificate margin when `a>0`.
  At `A=a=0`, source expiry is immediate and admits every `epsilon<Delta`
  for that predicate. Similarly, `P=p*Delta` requires `P>0` for the
  persistence zero-margin assertion. With P=0, omit the persistence inequalities.
- Failure of the jitter lemma alone does not prove that all compiled gates
  fail. An empty acceptance sequence, for example, still generates no request.
- Windows each containing q ticks need not contain *distinct increasing*
  reference ticks. With `p2,q4`, duplicate windows `{2,3,4,5}` contain only
  the same reference tick2. Require an increasing reference assignment (the
  existing selector test does this). For the R9 generator, window starts
  differ by at least q, so rounding each start up to the reference lattice
  yields distinct increasing reference ticks when width>=q. Keep that
  generator-specific conclusion separate from arbitrary overlapping windows.

Future recommendation6 should require verified sampling/continuation and
target-transition assumptions before quoting the lateness guarantee. Otherwise
report an empirical result outside the guaranteed region. These corrections
are saved instructions only; author review, declarations and physical
validation remain open.
