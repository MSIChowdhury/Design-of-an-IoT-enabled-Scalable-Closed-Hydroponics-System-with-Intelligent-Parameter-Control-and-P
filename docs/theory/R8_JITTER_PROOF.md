# R8 bounded-jitter sample-index equivalence

This is an AI-assisted proof and verification-method note, not a manuscript
edit or a claim of physical validation. The proposed inequalities came from
the user's third-round review; the proof and boundary treatment below were
independently reconstructed against the existing sample-evaluated supervisor.
Human author review remains necessary before publication.

## 1. Statement and scope

Let observation times be strictly increasing, with every interval satisfying

`Delta-epsilon <= t_(k+1)-t_k <= Delta+epsilon`,

where `Delta>0` and `0<=epsilon<Delta`. Use common acceptance decisions at
corresponding observation indices, empty initial state, sustained executable
demand, acceptance before source-age evaluation, inclusive source age, and
timers evaluated only at observations. Requests reset cooldown, not persistence
or source age. Persistence accumulates during cooldown. A refusal alone resets
neither timer; an invalid source clears the demand episode.

For physical timers `P,L,A>=0`, define

`p=ceil(P/Delta), q=max(1,ceil(L/Delta)), a=floor(A/Delta)`.

For `P>0`, require

`(p-1)(Delta+epsilon) < P <= p(Delta-epsilon)`.

For `L>0`, require

`(q-1)(Delta+epsilon) < L <= q(Delta-epsilon)`.

Require in all cases

`a(Delta+epsilon) <= A < (a+1)(Delta-epsilon)`.

Then the integer-clock and elapsed-time supervisors have the same validity,
persistence-maturity and cooldown-permission predicates, demand-start indices
and request indices at every observation. This holds for every common
acceptance word and every observation clock satisfying the interval bounds.

For `P=0`, use `p=0` and omit the persistence inequality. For `L=0`, use `q=1`
and omit the cooldown inequality; there is at most one request per observation.
For `a=0`, the age inequality is `0<=A<Delta-epsilon`.

This is a sufficient equivalence certificate. Its failure does not imply that
a particular schedule or observed clock fails. Nor does it establish that all
conditions are necessary for equality of the output requests alone: timer
differences may be masked by absent demand or another inactive predicate.

## 2. Proof

Across `n` observation intervals, elapsed time lies between
`n(Delta-epsilon)` and `n(Delta+epsilon)`.

If the most recent accepted source is `n` observations old, then for `n<=a`
its elapsed age is at most `a(Delta+epsilon)<=A`. For `n>=a+1`, it is at least
`(a+1)(Delta-epsilon)>A`. Thus the source is valid exactly at integer ages
through `a`. If no source exists, both models are invalid. Since the common
acceptance decision updates the source before this test, the models have the
same source index and validity at each step.

Consequently, their demand episodes start and reset at the same observation
indices. For positive persistence, elapsed time since an episode began is
strictly less than `P` for every `n<=p-1`, and at least `P` for every `n>=p`.
Maturity is therefore identical. With zero persistence, valid demand is mature
at its starting observation in both models.

Initially neither model has an active cooldown. Inductively, suppose previous
request indices agree. After the most recent request, positive cooldown remains
active at every separation `n<=q-1` and is over at every `n>=q`. With zero
cooldown, the next distinct observation is already permitted in both models.
Thus the request predicates agree and the induction continues.

For a finite-horizon contract, apply this through the final observation index.
For permanent quiescence with all post-horizon acceptances refused, the interval
bounds must also hold through the source-expiry tail. After `a+1` additional
observations no source remains valid, so no later request can occur. A finite
prefix of measured intervals alone cannot certify that unobserved tail.

## 3. What the result does not preserve

It preserves observation indices, not exact wall-clock request dates. Over many
intervals, bounded interval jitter can accumulate; there is no horizon-independent
bound on clock phase implicit in the statement.

A gate that changes its decisions using actual timestamps need not produce the
same acceptance word on the two clocks. The theorem applies directly to the
precompiled index-based constructions, or conditionally when decisions agree.
It does not extend to arbitrary clock-adaptive gates without an additional
argument. It also does not cover asynchronous expiry, background controller
ticks, changed demand directions, delivered-action cooldown or nonempty state.

## 4. Exact margin and boundary conventions

For positive persistence, the bounds on epsilon are

- `epsilon <= Delta-P/p`;
- when `p>1`, `epsilon < P/(p-1)-Delta`.

Positive cooldown gives the analogous bounds with `L,q`. Source age gives

- when `a>0`, `epsilon <= A/a-Delta`;
- `epsilon < Delta-A/(a+1)`.

Also require `epsilon<Delta`. The minimum of these upper bounds is the
certificate's supremum. It is included only if every active bound at that
minimum is non-strict. `uniform_margin` preserves this endpoint type using
exact rational arithmetic. It is the margin of this certificate, not a general
robust-control optimum.

For NFT parameters `Delta=16,p=2,q=38,a=4`:

| Timer setting | Margin from that timer alone |
|---|---|
| `P=32` | zero |
| `A=64` | zero |
| `L=600` | `epsilon<=8/38=4/19` seconds |
| `L=608` | zero |

Both complete NFT configurations therefore have zero positive certificate
margin. Their recorded-clock outcomes can nevertheless differ; this does not
replace the paired 600/608-second experiment.

Indeed, for any `0<epsilon<16`, accepting all readings with the first two
intervals equal to `16-epsilon` gives only `32-2epsilon<32` seconds at observation
2. The elapsed-time supervisor cannot produce the nominal startup request
there. This is a constructive counterexample to an all-clock positive-jitter
guarantee for the original startup target. It does not assert failure for every
irregular trace or explain the previously observed mismatch count.

As a **hypothetical design example only**, `P=24,L=600,A=72,Delta=16` retains
`(p,q,a)=(2,38,4)` and permits `0<=epsilon<=4/19` seconds. At epsilon0.2 seconds,
all three inequalities hold. These timers change engineering requirements;
they are not an authorized or validated replacement for deployment settings.
The certificate does not cover the NFT log's large sampling gaps.

## 5. Prospective verification protocol

See `R8_RUN_PROTOCOL.md`. No measured sensor values enter this check.
Full timer grid: `Delta=16,p=0..3,q=1..4,a=0..3`, with
`P=0` for p0 and otherwise `16p-8`, `L=16q-8`, `A=16a+8`.
Additionally use `L=0` for all q1 combinations. This gives80 configurations.

For epsilon0 and1/4 seconds, and horizons `T=0..6`, enumerate every acceptance
word and every fast/slow interval word through T. Deduplicate the identical
extremes when epsilon0. Append `a+1` refused observations with both alternating
extreme-interval phases (one phase when epsilon0), so the post-horizon tail is
also exercised. This gives **1,767,840 clock/acceptance/tail comparisons** and
1,120 aggregate configuration/epsilon/horizon rows. The prefix interval words
are exhaustive; the tail phases are the two declared stress patterns, not an
exhaustive enumeration of every tail clock.

The independent tick model constructs validity as an OR over recent acceptance
bits, maturity as an AND of consecutive valid bits, and cooldown permission as
the absence of recent requests. The elapsed model separately stores timestamps
of the source, episode start and last request. Both return predicate and request
bitmasks. Quarter-second scaling makes execution integer-exact. The Boolean
request oracle is also checked against script85's released scalar recurrence
for each unique `(p,q,a,T,acceptance word)`.

Focused tests and saved examples cover strict/inclusive endpoints, zero timers,
zero age, the NFT startup counterexample, the exact positive-margin example,
and a clock that still agrees despite failing the uniform certificate.

The runner refuses an existing output directory and records commits, source
hashes, rational parameter values, counts, mismatches and elapsed time. Outputs
are CSV/JSON only. Repeated clocks, words and states are overlapping software
checks, not independent empirical experiments or a substitute for the proof.
