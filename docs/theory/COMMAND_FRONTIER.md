# Request schedules attainable by upstream sensor gating

Analytical follow-up to `COMMAND_FRONTIER_PLAN.md`, 2026-12-20. This note uses
mathematical derivations and hand-worked examples only. No simulation, replay,
numerical sweep, fitting, bootstrap, new data or experiment was run.

The broad proposed contribution, a general optimal supervisor under hidden sensor
faults, does not pass the novelty gate: timed enforcement, quantitative
supervision and request-window constraints already have extensive precedents.
The narrower result developed here is an exact characterization of which
phase-aligned request schedules can be produced by a sensor acceptance gate
*before* persistence and cooldown. It yields the service cost of that placement
relative to selecting requests after those timers.

All optimality statements below are restricted to the stated information,
initialization, sustained-demand class, immediate expiry and exact-time service.
They do not establish physical safety or the novelty of a general synthesis
method. Literature priority for this particular specialization remains unresolved.

## 1. Specification and scope

Time is sampled at ticks `k = 0,1,...,T`, with physical interval `Delta > 0`.
Set

\[
p=\lceil P/\Delta\rceil\ge1,\qquad
h=\max\{1,\lceil L/\Delta\rceil\}.
\]

The supervisor starts before tick 0 with no source, no demand and no cooldown.
Maximum age is `A=0`: a refused sample removes the demand at that tick. Accepting
the next sample starts a new demand run. A request is issued as soon as the
demand has persisted for `p` ticks and the previous request is at least `h` ticks
old. Requests do not reset persistence. There is no additional budget, latch,
interlock, gap reset or plant-response model.

The clean analytical class `H` contains **all** reading histories through `T`
whose values remain in one declared admissible, executable-demand region. Values
may change, but every accepted value demands the same action. This is one
sustained demand episode, not a model for the whole deployment. A constant history
is a member. No measured log is assigned a healthy ground-truth label.

The reference accepts every reading. Its requests occur at

\[
q_j=p+jh,\quad j=0,\ldots,n-1,\qquad
n=\begin{cases}0&T<p,\\1+\lfloor(T-p)/h\rfloor&T\ge p.\end{cases}
\]

An admissible gate is a deterministic causal acceptance/refusal rule. It can use
the observed readings, tick, declared parameters and its own software state. It
cannot command directly, bypass a timer, know a fault onset, or see a clean
continuation during a fault. Exact-time service with no extra requests requires
its requests on every `h_clean in H` to be a subset of the reference times.
Hereafter the letter `h` in equations denotes the cooldown spacing, not a history.
The number of preserved reference requests is `K`; the service loss is `n-K`.

A freeze after tick `tau >= 0` repeats that tick's reading at ticks
`tau+1,...,tau+delta`, truncated at `T`. Its actual duration `delta` may be any
integer from 1 to the declared design horizon `D >= 1`. The gate never receives
this duration.
The exposure requirement is at most `B` requests during **every** such freeze
for every history in `H`. Equivalently for the attaining construction, the same
limit applies in every `D`-tick portion of a longer freeze. It is not a limit of
`B` requests over the lifetime of an indefinitely frozen sensor.

The onset sample is excluded from freeze exposure. Requiring `p >= 1` makes all
reference requests occur after tick 0; this avoids an unscored startup request.
The `P=0` case is not included in the central theorem. Output is scored only
through the declared horizon, with windows truncated at its boundaries. A
constant observation in a clean world and the same observation in a frozen world
must yield the same gate actions. The construction below is causal and does not
depend on `n`, so its finite-horizon optimality is not obtained by using knowledge
of a future fault or stopping just before a scored request.

## 2. Exact realizability of a reference-request subset

**Theorem 1 (upstream realizability).** A subset of the reference request times
can be produced by an acceptance gate under the specification above if and only
if each gap between consecutive retained requests is either `h` ticks or at
least `p+2` ticks.

Equivalently, encode retained reference requests by a binary word of length `n`.
Every internal run of zeros must have length at least

\[
\ell=\max\left\{1,\left\lceil\frac{p+2}{h}\right\rceil-1\right\}.
\tag{1}
\]

Leading and trailing zero runs are unrestricted. The maximum with one only
records that a nonempty zero run contains at least one zero.

*Proof of necessity.* A retained request at `q` has a mature, currently valid
demand. If the request at `q+h` is skipped, the gate must refuse at least one
sample after `q`; otherwise the demand stays mature and the cooldown permits
the request at `q+h`. The first possible refused tick is `q+1`. Immediate expiry
clears the demand there. A new accepted run starts no earlier than `q+2`, so its
first request is no earlier than `q+p+2`. Thus any nonconsecutive retained gap
must be at least `p+2`. If an internal zero run has length `z`, the retained gap
is `(z+1)h`, which gives (1).

*Proof of sufficiency.* Split the target subset into blocks of consecutive
reference requests. For a block whose first and last times are `u` and `v`,
accept every sample from `u-p` through `v`. Refuse between these acceptance
intervals. The first interval begins at a nonnegative tick. Between two blocks,
the gap condition leaves at least one refused tick after the previous last
request and before the next priming interval. Hence the next demand starts at
`u-p` and first becomes eligible exactly at `u`. The preceding request's
cooldown has elapsed, because `u` is a later reference time. Requests then occur
every `h` ticks through `v`. Refusal immediately after the block prevents any
further request until the next priming interval. This realizes exactly the
chosen subset. The acceptance schedule can be fixed in advance and uses no
fault information. QED.

This theorem concerns input-gate implementability. An arbitrary selector acting
on the already generated reference requests need not satisfy (1). Calling both
objects an interchangeable "gate" would conceal the restriction proved here.

## 3. Exact exposure/service bound

Set

\[
d=\left\lceil\frac{D}{h}\right\rceil.
\tag{2}
\]

A `D`-tick interval contains at most `d` consecutive reference opportunities.
Conversely, any `d` consecutive opportunities fit in such an interval: their
span is `(d-1)h <= D-1`. Choose its first tick to be the first opportunity, so
the freeze onset is one tick earlier and is nonnegative because `p >= 1`.
At the analysis boundaries, extend the request word with zeros. The exposure
condition on a constant history is consequently equivalent to at most `B`
ones in every `d`-position window of that zero-extended word. This also covers
shorter boundary windows and the case `n < d`.

For integers `0 < B < d`, define

\[
m=\max\{d,B+\ell\},\qquad
C_m(n,B)=B\left\lfloor\frac n m\right\rfloor
             +\min\{n\bmod m,B\}.
\tag{3}
\]

**Theorem 2 (attainable service).** Among all causal upstream acceptance gates
satisfying the freeze exposure requirement and exact-time service without extra
requests, the largest guaranteed number of preserved reference requests over
`H` is `C_m(n,B)`. Equivalently, a requirement to miss at most `b` reference
requests is feasible if and only if

\[
n-b\le C_m(n,B).
\tag{4}
\]

If `B=0`, the capacity is zero. If `B>=d`, it is `n`, because the reference
itself satisfies the exposure requirement. If `n=0`, there is no service
obligation and no request.

*Upper bound.* Consider a constant clean history. A freeze leaves its entire
observed history unchanged. Thus every admissible causal policy must satisfy
the exposure requirement on its clean output too. Its binary request word has
at most `B` ones in every `d`-window and, by Theorem 1, internal zero runs of
length at least `ell`.

The first constraint makes every one run at most `B` long. Every window of
`B+ell` positions therefore also contains at most `B` ones. Otherwise the window
would contain at least `B+1` ones from two or more one runs, separated by a
complete run of at least `ell` zeros. Its length would exceed `B+ell`, a
contradiction. Depending on which term defines `m`, one of these two constraints
gives at most `B` ones in every `m`-window. Partition the `n` positions into
full `m`-blocks and a remaining block of length `r < m`. Zero extension bounds
the remainder by `min(r,B)`, giving (3). Because the constant history belongs
to `H`, this bounds the guaranteed service of every admissible policy.

*Attainment.* Retain the periodic word

\[
(1^B\,0^{m-B})^{\infty}
\tag{5}
\]

and use the first `n` positions for evaluation. Its internal zero runs have
length `m-B >= ell`, so Theorem 1 constructs an upstream gate. Every `m`-window
of the infinite periodic word has exactly `B` ones, and every window of length
`d <= m` has at most `B`. Zero extension of a finite prefix cannot increase
that count. The prefix has exactly (3) retained requests. For every history in
`H`, the same acceptance schedule produces the same requests, because each
accepted sample has the same executable demand. Frozen histories also remain
in that demand region. The construction thus attains the bound uniformly,
without detecting a fault, estimating a distribution or knowing an onset. Its
period does not depend on the evaluation horizon. This proves (4). QED.

The rule can be described without a new implementation. The first reference
request of active block `j` is `u_j = p + j*m*h`; its last is
`v_j = u_j + (B-1)h`. Accept during ticks `[u_j-p,v_j]` and refuse between
these intervals. Their separation leaves at least one refused tick by (1).
The supervisor continues to enforce its original persistence and cooldown.

## 4. The service cost of placing the gate upstream

For comparison, when `0 < B < d`, an unrestricted selector of already generated
reference requests has capacity

\[
C_d(n,B)=B\lfloor n/d\rfloor+\min\{n\bmod d,B\}.
\tag{6}
\]

Partitioning the reference opportunities into `d`-windows proves its upper
bound; the word `(1^B 0^{d-B})` repeated attains it. This is a standard
window-weight constraint, not a new general scheduling result.

This comparator is an output-selection benchmark: the nominal reference
generator retains its clock even when a request is suppressed. It is not a
claim that adding a downstream filter leaves an actual plant or another
implementation's cooldown semantics unchanged.

**Corollary 2.1 (placement cost).** For `0 < B < d`, the exact difference in guaranteed service
between output selection and upstream acceptance is

\[
\Pi(n)=C_d(n,B)-C_{\max(d,B+\ell)}(n,B)\ge0.
\tag{7}
\]

There is no placement penalty for any horizon when

\[
\ell\le d-B,
\quad\text{equivalently}\quad p+2\le h(d-B+1).
\tag{8}
\]

If this condition fails, a strict finite-horizon penalty exists, for example
at `n=d+1`. The asymptotic preserved fraction is `B/(B+ell)` upstream rather
than `B/d`. Equation (7), not a blanket strict inequality, describes a particular
finite horizon: some finite horizons can have zero penalty even in this regime.

*Proof.* Theorems 1 and 2 and (6) give (7). When (8) holds, `m=d`. When it
fails, the integral value `m=B+ell` is at least `d+1`: at `n=d+1`, (6) gives
`B+1` and (3) gives `B`. Dividing the capacity formulas by `n` and taking the
limit gives the stated fractions. QED.

**Corollary 2.2 (limitation of a fixed run cap).** For `0 < B < d`, every fixed
run-cap policy that is admissible on the full class has guaranteed service at
most `min(n,B)`. On its constant member it accepts only a prefix, so its
requests form a prefix of the reference. A prefix longer than `B` violates a
`d`-window bound. The periodic construction guarantees more than `B` once
`n >= m+1`.

This is an upper bound for fixed caps, not an assertion that `B` is attainable
uniformly over `H` by a fixed cap. A cap chosen on an initially empty constant
run can exceed the exposure budget if a different value starts a raw run during
an already mature demand. Fixed caps can also shift request times when readings
change. Neither complication affects the upper bound or the attaining periodic
construction.

**Hand-worked illustration, not an experiment.** Let `p=2`, `h=1`, `D=d=5`,
`B=3`, and `n=12`. Reference requests occur at ticks 2 through 13. Then
`ell=3`, `m=6`, and the exact upstream capacity is six requests. Retain
`111000111000`, requesting at 2, 3, 4, 8, 9 and 10. Accept ticks 0 through 4,
refuse tick 5, accept 6 through 10 and refuse 11. Ticks 6 and 7 rebuild
persistence. The periodic construction next accepts 12 and 13 to prepare the
request at 14, which lies beyond this example's service horizon. Every five
ticks contain at most three requests.

Unrestricted output selection can retain eight of the twelve requests, for
example `111001110011`. That word skips tick 5 and 6 but requests again at 7:
the gap from the retained tick 4 is three, below `p+2=4`. It cannot be realized
by upstream acceptance. Thus the example separates the placement cost (eight
versus six) from the fixed-cap upper bound (at most three). No measured-data
performance claim follows from these numbers.

**Applicability to the existing settings.** Substituting the nominal NFT replay
parameters gives `p=2`, `h=38`, `ell=1`, and no placement penalty for any
`0<B<d`. The chamber setting gives `p=2`, `h=1`, `ell=3`, so a penalty arises
only when `d-B<3`. These are algebraic substitutions, not new replays. The
six-versus-eight example is not a measured performance claim for either site.

## 5. A lifetime freeze cap is a different problem

**Proposition 3 (indefinite-freeze obstruction).** If the exposure requirement
counts all requests in a freeze that can span the entire scored request horizon,
then guaranteed exact service on `H` is at most `B`, regardless of timer state
awareness. On a constant history, such a freeze changes no observation, so the
clean and frozen request lists are identical. The lifetime request bound applies
to the clean requests as well.

The periodic rule does not satisfy a finite lifetime cap on an indefinitely
frozen sensor: it continues to request at a bounded rate. The separation from
fixed caps is therefore specific to a declared window-exposure contract. A cap
that eventually stops all requests supplies a stronger long-freeze restriction
and pays for it in service. Changing between these contracts after seeing a
favorable result would invalidate the comparison.

## 6. When sample inclusion does and does not order requests

The following supporting statements explain why an accepted-sample frontier
cannot be relabeled a request-service frontier.

**Lemma 4 (eligible-time ordering).** Suppose two supervisors have the same
sampling clock, cooldown and initial cooldown-release time, with no budget,
latch or interlock. Let their persistence-eligible sample sets satisfy
`E_1 subseteq E_2`. Their greedy cooldown schedules satisfy
`v_(2,j) <= v_(1,j)` whenever the `j`-th request of supervisor 1 exists.
Consequently their total request counts are ordered on every prefix.

*Proof.* The first eligible request for supervisor 1 is an admissible candidate
for supervisor 2. If `v_(2,j) <= v_(1,j)`, the next request of supervisor 1 is
at least `L` after `v_(1,j)` and hence at least `L` after `v_(2,j)`. It belongs
to `E_2`, so supervisor 2 requests no later. Induction proves the claim. QED.

With `A=0`, nested acceptance masks on the same readings give nested eligible
sets: every same-direction demand suffix surviving the restrictive mask also
survives the permissive one. Common exogenous gap resets preserve this argument.
Request-time inclusion follows if `L=0`, but generally not if `L>0`.

Ordinary positive run caps have an additional property. With fixed caps
`1 <= c_1 <= c_2`, ages `A_1 <= A_2`, empty common initialization, identical
raw-run/gap rules and the same **time-invariant predicate of the reading value**
for other acceptance checks, both gates accept the first sample of each
admissible raw run. Their latest accepted source values are the same, and the
restrictive source timestamp is no newer. Valid demand under the restrictive
gate therefore implies the same valid demand under the permissive gate. The
eligible-set argument again proves prefix-total ordering. Holding does not by
itself destroy this property for ordinary nested positive caps.

Three hand-worked boundaries are useful:

- With ticks 0 through 5, `P=1`, `L=3`, `A=0` and readings `(a,a,a,a,b,b)`,
  where both distinct values demand the same action, cap 2 requests at 1 and 5.
  A cap of at least 4 requests at 1 and 4. Totals agree, but exact matching and
  counts in the interior window containing only tick 5 differ.
- With ticks 0 through 2, `P=1`, `L=0`, `A=2`, a demanding value at 0 and
  neutral values at 1 and 2, accepting everything yields no request. Accepting
  only tick 0 yields requests at 1 and 2 from its held value. Arbitrary nested
  masks can thus reverse total counts when their source values differ.
- A freeze sampled at 0, 1, 2, 10, 11 and 12, with cap 3, `A=0`, `P=2`,
  `L=5` and gap limit 3, permits requests at 2 and 12. A gap rearms the cap;
  the first run's deadline is not a lifetime freeze deadline.

These are elementary structural results and counterexamples, not independent
experiments or the main originality claim.

## 7. Evidence and literature boundaries

The proof assumes immediate expiry, a regular clock, an initially empty
supervisor, one sustained demand direction, no rearming gap, and exact-time
reference service without extras. It does not characterize positive hold age,
changing demand direction, unknown initial state, arbitrary gaps, positive
matching tolerance, recovery after demand leaves this region, or delivered
volume. Those extensions are not solved here.

Existing results motivate these boundaries rather than validate the new rule:
`field_windows.tex` shows the T3 comparison; `matching_tolerance.tex` shows that
large mismatches can accompany small count changes; `request_split.tex` separates
held sources from newly accepted repeats. The periodic gate has not been
implemented or empirically evaluated. The measured logs do not identify a
healthy-process law or the biological value of a reference request.

The existing script initializes each replay segment from empty state with 128
context samples. That is not a proof of recovered full-record timer phase.
The firmware archive contains different revisions and failure behaviors, not a
verified version-matched experiment-2 build. Message/source timestamps also do
not establish sensor correctness. These facts remain limitations rather than
inputs that the proofs can infer.

The focused novelty comparison found the following relevant precedents:

| Source and inspected material | What is prior | Distinction of the present result |
|---|---|---|
| [Falcone et al., 2016](https://doi.org/10.1016/j.scico.2016.02.008), full-text enforcement/optimality sections | Online timed suppression/delay with soundness, transparency and an optimality criterion | Acceptance before a fixed persistence/cooldown supervisor has the specific realizability restriction of Theorem 1 |
| [Bloem et al., 2020](https://arxiv.org/pdf/2006.16688), full-text timed-shield definitions and construction | Pre/post-shields, state composition, minimal interference and recovery | A timed pre-shield is not automatically an accept/refuse measurement interface; the claim here is a restricted closed-form characterization |
| [Le Boudec and Thiran, Network Calculus](https://leboudec.github.io/netcal/latex/netCalBook.pdf), arrival-curve and shaping sections | Sliding-interval envelopes, regulators and packetized shaping | A sensor gate changes when requests are generated, whereas an output selector acts on a given request stream |
| [Qin, Yaakobi and Siegel, 2013](https://doi.org/10.1109/TIT.2013.2257916), [author preprint](https://arxiv.org/pdf/1207.4530), Definition 3 | Window-weight-limited binary words and their relation to run-length constraints | The binary constraint itself and the elementary packing argument are not claimed new |
| [Stark et al., binary input constraints](https://www.dfki.de/fileadmin/user_upload/import/14492_franek_ma_thesis_ASTRA_paper.pdf), Section 3.2 | Joint sliding-window activation limits and minimum off-runs in control | The proposed contribution is their exact derivation from this sensor-gate interface and the resulting placement penalty |
| [Ji, Yin and Lafortune, 2021](https://doi.org/10.1016/j.automatica.2020.109359), publisher formulation/introduction | Quantitative partial-observation supervision and information states | This note does not claim those general methods; full-text priority comparison remains incomplete |

No reviewed source was identified as stating exactly Theorems 1 and 2 for this
interface. That search result is not proof of novelty. The strongest defensible
positioning is a scoped implementability/placement result. It is not a new
general theory of optimal supervision, constrained sequences or fault detection.

## 8. Research decision

M1 rejects the broad generic-optimizer framing and permits the narrower
interface-specific analysis. M2 specifies its information, state and endpoints.
M3/M4 yield the realizability theorem, exact service bound, causal construction,
placement penalty and a scoped separation from fixed caps. The unrestricted
lifetime-freeze improvement is ruled out rather than claimed. M5 is complete: two separate AI-assisted mathematical reviews accepted the scoped proofs
after restricting both comparison corollaries to `0 < B < d` and separating
actual freeze duration from the design horizon. They checked realizability,
boundary windows, the causal construction, fixed-cap limitations and lifetime
exposure. These were analytical reviews, not empirical validation. M6 promotes
the result into the article, moves the accepted-reading frontier to supplement
S5, and records the claim/evidence boundaries in S6. Author-supplied CRediT,
funding and acknowledgement statements and a final journal-format check remain
outstanding before submission.

The result is a candidate analytical contribution. No claim of guaranteed ISA
Transactions acceptance, exhaustive novelty verification, physical safety or
new experimental validation is warranted.


## 9. Implementation and evidence preservation

The construction is specified mathematically, not added to the replay software.
The analysis-script edits are display labels only: unsupported "analog" sensor
labels in `scripts/81_gate_replay_report.py` and the matched-request offset labels
in `scripts/84_gate_replay_followup_report.py`. The matching LaTeX table labels
are edited directly. Greedy earliest-eligible matching can pair an exactly
coincident request to an earlier reference, so these offsets must not be called
physical or identified-request delays. No report or result generator was run.
Existing source code, numerical result tables, raw observations and frozen
protocols retain their earlier research semantics. The LaTeX builds and document
checks are packaging verification, not new research experiments.

The author and blinded manuscripts, supplement, title page and highlights are
updated together. `isa-theory-r2` preserves the earlier manuscript; the intended
new revision tag is `isa-request-frontier-r1`. The focused source comparison in
Section 7 remains a qualification on originality, not a declaration that all
possible prior work has been excluded.


## 10. Package verification

The final Docker/LaTeX builds produce a 29-page author manuscript, a 28-page
blinded manuscript with its title retained, a 16-page supplement and a one-page
title page. The abstract contains 116 words, and all five highlights are below
85 characters. Final logs have no undefined references/citations or overfull
boxes. Text checks find no author names, affiliation, email or identifying
repository URL in the blinded PDF. All pages were inspected in contact sheets,
with full-size inspection of the new proofs, worked example, changed labels,
evidence table and front matter.

Document checks confirm that both edited existing tables retain every numeric
token, and AST comparison confirms that report-script edits affect display
strings only. No tracked file under `data/`, `results/`, `configs/` or `src/`
changed. The user-supplied untracked reference PDF and `data/Actual/` were not
staged. PDF ownership and permissions remain suitable for the workspace user.
This verifies the document package, not the physical or empirical validity of
the periodic gate. No submission was made.

## 11. Subsequent timing-window revision (2026-12-20)

This note preserves the earlier exact-reference derivation and package record.
The current manuscript extends schedule realizability to prescribed request
windows, with full derivations in [REQUEST_WINDOWS.md](REQUEST_WINDOWS.md) and
the response in [ISA_REVISION_R3.md](ISA_REVISION_R3.md). Equality of the two
optimal counts in the exact-reference result does not imply equality of their
feasible schedule sets. The current manuscript states this distinction and
gives a counterexample. No empirical result was regenerated for the extension.
