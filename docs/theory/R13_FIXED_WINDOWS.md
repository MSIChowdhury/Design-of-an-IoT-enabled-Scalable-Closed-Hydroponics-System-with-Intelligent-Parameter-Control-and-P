# R13 fixed-window safeguards and sequence equivalence

2026-12-23. Prospective proof and verification protocol, specified before the
full run. This is AI-assisted mathematical/software work; human author review
and approval remain blank. No manuscript, figure, prior result or physical
observation is changed. Source and this protocol must be committed before the
full script109 run. Development checks are stored separately.

## Model, ownership and the two conclusions

Samples `t_k` are strictly increasing. Timers `P>=0`, `A>=0`, `L>A`, and
allowance `lambda>=0` are finite. There is one sustained executable demand,
empty initialization and no other inhibitor. At each sample the supervisor
first accepts/rejects the new source, then tests inclusive validity, resets
persistence if demand is absent, and requests when persistence and cooldown
permit. Cooldown advances only on a request; rejecting a reading does not
reset it. Expiry between samples is not an asynchronous state transition.

The fixed gate accepts precisely the inclusive union of
`[x_i-P, x_i+lambda]`, for strictly increasing target times. The elapsed gate
is the existing `elapsed_time_gate` implementation, with the episode ownership
definition repaired in R10. An episode starts at the first accepted sample
after a sample with absent demand. Its request keeps that episode's target
owner even after the target's deadline. A request can be uniquely assigned
yet late; uniqueness does not mean service or zero experimental extras.

Write `o_i=x_i-P`, `c_i=x_i+lambda`, and `z_i=c_i+A`. The proposed safeguards
are `lambda+A<L` and, between every pair of targets, an observed sample in the
**open** interval `(z_i,o_(i+1))`. Such a sample refuses a new reading and
finds every source from window i expired. Equality at either endpoint cannot
be substituted: validity at age A is inclusive, while acceptance at the next
window opening precedes the expiry test.

## Result 1: global safeguards give equal request sequences

Under the model above and all these safeguards, each gate has at most one
request associated with each target; any such request lies in `[x_i,z_i]`.
The gates generate identical request sample indices, including any late
requests, on the supplied clock. Masks and retained source times need not be
identical. The statement does not promise a request for every target or a
request by its deadline. For a finite clock it compares observed requests;
permanent quiescence additionally requires refusing subsequent arrivals and
observing/analytically covering the last possible expiry, not silently ending
the record before a possible late request.

Proof. The reset samples imply `z_i<o_(i+1)`, so acceptance windows and their
possible request envelopes are separated. Initially both states are empty.
At the first accepted sample in window i, both gates have cleared demand and
the same effective cooldown state, initially inactive. Until their first
request, or the end of acceptance if no request has occurred, both accept
exactly the same samples and follow the same supervisor recurrence. A demand
beginning at `s>=o_i` cannot request before `s+P>=x_i`; its source after the
last possible acceptance expires by `z_i`. If its first request is r, then
`r>=x_i` and `r+L>x_i+lambda+A=z_i`. The fixed gate's continued acceptance
therefore cannot produce a second request before source expiry. The elapsed
gate also produces at most one because `A<L`. If a request occurs only after
the deadline, both gates have already stopped accepting and still issue the
same late request. If none occurs, their sequences are both empty there.
At the stipulated reset sample both demand states are cleared, and their
last-request times agree. This proves the induction to the next window.
The same argument covers zero persistence/age and a window without samples.

This is an analytical argument requiring human checking, not a claim that the
reviewer's unprovided prototype or bounded tests alone establishes the result.

## Result 2: conservative local certificate after earlier divergence

For a target i, require the same model and `lambda+A<L`. Either i is first
with empty initialization, or its preceding open reset interval contains a
sample that actually clears demand for **both** gates. Require the next
window to start after `z_i` (or no next window). At that reset, require equal
last-request times, **or** require both running cooldowns to end by `o_i`.
Then the request subsequences in `[o_i,z_i]` agree and contain at most one
request. Any request is in `[x_i,z_i]`. A finite empirical certificate for
the complete interval additionally requires a sample at or after `z_i`.

Proof. The sampled reset makes both demand states absent. There is no
acceptance before `o_i`; the stated cooldown condition makes their eligibility
tests equivalent throughout the window even if earlier request histories
differ. The preceding proof then applies to their first request, and the
strict expiry/cooldown inequality excludes a second. Separation from the
following window prevents its acceptances from extending this episode.

Local reset coverage alone is insufficient: resetting demand does not reset
cooldown. The local certificate is deliberately conservative (cooldowns are
required inactive already at the opening, not just before a later possible
request). It is retrospective, using observed incoming state, not a predictor
of unknown future sampling. Do not sum it with Proposition5's different
service certificates or call it a target-service guarantee.

## Counterexamples and failures retained

Focused examples will include the supplied multiple-request example
`P1,L2,A1,x5,lambda3`, requests `[5,7,9]` fixed versus `[5]` elapsed;
equality `lambda+A=L` with two fixed requests; reset samples exactly at either
open endpoint; no service and late service despite the global safeguards;
and a later reset after earlier divergent requests whose cooldown states
still differ. Also retain successful equality outside the sufficient region,
so failed certification is not presented as necessary failure.

## Prospective implementation and full domains

New script `scripts/109_isa_r13_fixed_windows.py` reuses the frozen fixed mask,
target generator and matching from script101, the episode trace from script100,
and the published elapsed gate. A separate scalar supervisor recurrence uses
last-request elapsed time, records source/start/cooldown state and executes
both acceptance masks; its requests must also agree with the older independent
script92 supervisor. The fixed mask is independently checked by direct interval
membership on synthetic cases. No published implementation is modified.

Full synthetic enumeration: `P,A=0..2`, `L=A+increment` for increments
`{1,2,4,8}`, `lambda=0..4`, first target `P+offset`, offset `{0,1}`, second
target gap `1..10`. The first four sampling intervals range independently
over `{1,3}` from time0, followed by unit intervals through the last target
plus `lambda+A+L+3`. This is **57,600 cases**, including both satisfied and
violated safeguards. Add **3,000** seeded cases (seed20261223): `P,A=0..6`,
increment `1..12`, allowance `0..10`, 2–6 targets with first offset0–4 and
subsequent gaps1–20; first12 sample gaps1–6 then a unit tail through the same
expiry/cooldown endpoint. Save condition counts, equality/failure counts,
counterexamples outside the sufficient conditions and every actual mismatch.
The grid does not exhaust arbitrary clocks or infinite histories.

Development smoke: `P,A=0..1`, increments `{1,4}`, allowance0–2, offsets0/1,
gaps1–4, two prefix gaps1/3: **768 enumerated +50 seeded =818 cases**. It omits
the recorded-clock extraction and is not merged into full-run counts.

Saved-clock analysis uses both existing clocks (121,244 recorded timestamps
and the separate 16 s nominal arm), the same target plans and six allowances
`{16,32,48,64,96,128}`. Reproduce the complete fixed/elapsed request indices
against R10's saved `comparison/request_events.csv.gz`, not only counts.
For the recorded arm each allowance has **2,790 targets and2,789 reset
transitions**. Save all reset intervals, observed reset counts/first sample,
coverage, incoming cooldown states, local certificates, request-subsequence
equality, deadlines and tail/horizon coverage. Keep first targets separate.
Record whole-sequence equality, common/unique request samples, matched target
sets and metrics. No new sample or observation tail is appended to either
measured/nominal record. The original nominal and recorded horizons differ.

Outputs under `results/isa_review_r13/fixed_windows/`: manifest with hashes,
`summary.json`, synthetic summaries/failures, counterexamples, compressed
target/reset records and request events, paired-sequence summaries and saved
R10 reproduction checks. Runner refuses an existing directory and preserves
failure manifests. Full runs wait for a committed source/protocol freeze.

## Author review

| Item | Human reviewer / date / decision |
|---|---|
| Global and local proofs, strict endpoints and zero timers | |
| Independent supervisor semantics and counterexamples | |
| Saved-clock extraction, coverage and denominator interpretation | |

Human proof approval, physical dosing benefit and real-time deployment remain
unestablished. This note will receive a separately labelled results addendum
after the frozen full run; its prospective domain will be preserved.
