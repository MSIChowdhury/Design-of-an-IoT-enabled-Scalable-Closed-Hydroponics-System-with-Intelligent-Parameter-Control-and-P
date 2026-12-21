# R8 statement precision and interface capability

This is a separate correction/proof note and prospective check specification.
No manuscript, figure, old source or frozen result is changed. The current
manuscript baseline is `440a5d9`, following integration of `isa-finite-age-r7`.
The statements below are AI-assisted and remain subject to human author review.

## 1. A canonical acceptance endpoint is not necessary

For `0<=a<=p`, the construction accepts `[b-p,v-a]` and ends demand exactly at
the final block request `v`. This is a sufficient canonical witness. Later
acceptance endpoints can also work if their validity tail neither creates an
unlisted request nor prevents the required reset before a later block.

With `p=2,q=4,a=1,T=8,U=[2]`, accepting `[0,1]`, `[0,2]`, or `[0,4]` produces
exactly `[2]`; accepting `[0,5]` also produces a request at 6. The next allowed
request is at 6, so validity ending at 2, 3 or 5 creates no additional request.
The current software already constructs a valid canonical witness; no change
to the compiler is required.

Future replacement for the necessity sentence after Proposition 2:

> In this construction, the acceptance interval ends at v-a, so demand ends at
> v. A later endpoint is also possible when the inter-block and terminal
> conditions permit the additional source validity.

## 2. Trailing zeros and short terminal runs

Let the final retained run have length `ell` and first/last requests `b,v`.
For `ell<r_min`, `a>=p+ell*q`, hence the source at `b-p` stays valid through
`b+ell*q=v+q`. The next request at `v+q` is therefore forced. A finite-horizon
schedule can contain such a short final run only when `v` is the final
reference opportunity and `v+q>T`.

Future replacement for the unrestricted-zero-runs sentence:

> Leading zero runs are unrestricted. For a nonempty request word, trailing
> zeros are unrestricted when the final retained run has length at least
> r_min. A shorter final run must end at the last reference opportunity. The
> empty request word remains feasible.

Focused examples use `p=q=1,a=2,T=3`, with reference requests `[1,2,3]`.
`[1,2]` permits a trailing zero and permanent quiescence; `[2]` is infeasible
because request 3 cannot be avoided; `[3]` is feasible through T but forces a
request after T and fails permanent quiescence.

## 3. Reconcile the terminal-branch counts without rerunning retention

In the original grid, the raw branch conditions `0<B<d` and `B<r_min` reduce to

`B>0, D>B*q, a>=p+B*q`.

For fixed `p`, the number of `(q,a,D,B)` combinations satisfying these
inequalities is

`sum_(q=1..5) sum_(B>=1) max(10-p-B*q,0) max(13-B*q,0)`.

Only positive factors contribute; the original finite B range is respected
automatically by these bounds. For `p=1..5`, the counts are respectively
659, 520, 396, 278 and 181, totalling 2,034. There are 15 horizons per tuple,
so the raw branch contains `15*2034=30,510` settings. The empty cases have
`T<p`, giving `659+2*520+3*396+4*278+5*181=4,904`. Thus the nonempty branch has
`30,510-4,904=25,606` settings.

The R7 runner labels `T<p` as empty before testing the terminal branch. Its
25,606 count is correct. Script 96 reads the existing compressed CSV, checks
every saved branch label against the predicates, and aggregates this breakdown
by p. It does not rerun the 682,500 retention experiments.

Future wording for the verification paragraph:

> There were 25,606 nonempty terminal-service settings. In every such setting,
> the constructed optimal witness left at least one request pending beyond T,
> even when all later readings were refused. A further 4,904 settings satisfied
> the terminal-branch inequalities but had no reference opportunity.

This empirical statement concerns the saved witnesses. The structural argument
above additionally establishes a pending request for any nonempty admissible
word on the constant history in this branch. It should not be casually restated
as a pointwise assertion about every history of every optimal adaptive gate.

## 4. State all conditions for zero placement cost

Under `p>=1`, the finite-horizon exact-reference retention problem, and
`0<B<d`, the placement cost is zero **at every horizon** if and only if

`B>=r_min, rho<=d-B, h<=d`.

If `B>=r_min`, the two latter inequalities are equivalent to `m=d`, so the two
capacity formulas are identical for every n. If either fails, `m>=d+1`; at
`n=d+1`, output selection retains `B+1` requests and measurement gating retains
only B. If `B<r_min`, the gate count is at most B and the same `n=d+1` comparison
again proves nonzero cost. This establishes both directions.

Equality at a particular horizon can still occur when the displayed condition
fails. In particular, at `n=1` both interfaces retain the single request. Keep
the asymptotic expression `n*B*(1/d-1/m)` restricted to the recurring branch
`B>=r_min`; the terminal-only branch has bounded service and zero service
density, so its asymptotic loss density is `B/d`.

Script 96 checks four parameter families, each at `n=1` and `n=d+1`:

| Family | p | q | a | D | B | Condition tested |
|---|---:|---:|---:|---:|---:|---|
| All conditions met | 2 | 1 | 0 | 5 | 2 | All-horizons equality |
| Only burst condition fails | 1 | 1 | 2 | 10 | 1 | B<r_min |
| Only reset condition fails | 2 | 1 | 0 | 3 | 2 | rho>d-B |
| Only source separation fails | 2 | 2 | 5 | 6 | 2 | h>d |

For these eight finite problems, the gate optimum comes from exhaustive scalar
acceptance enumeration and the output optimum from exhaustive reference-subset
enumeration. Maximum horizon is 11, so these are small focused checks. The
all-horizons claim rests on the proof, not extrapolation from these cases.

## 5. Output inhibition is not a universal fallback

With the fixed accept-all reference, an output selector can realize U exactly
if and only if `U` is a subset of the reference requests R. It may remove a
generated request but cannot insert or move one. Generated reference requests
advance cooldown whether or not they are delivered. A controller whose
cooldown depends on delivered actions has different semantics.

The two intervention interfaces have incomparable capabilities for arbitrary
prescribed schedules:

| Capability | Parameters and desired U | Explanation |
|---|---|---|
| Both | p2,q4,a1,T8; U=[2,6] | U is a reference subset and has a gate witness. |
| Gate only | p2,q4,a4,T20; U=[2,8,12,16] | Gating can restart demand and shift request timing. R=[2,6,10,14,18] lacks 8,12,16. |
| Selector only | p2,q1,a0,T10; U=[2,4,8] | All desired requests occur in R, but the gate cannot realize the reset gap from 2 to 4. |
| Neither | p5,q2,a0,T8; U=[5,8] | The gap is too short to reset persistence and tick 8 is absent from R=[5,7]. The reset obstruction already exists at age zero, so increasing age cannot repair it. |

Script 96 independently executes the gate witnesses and the accept-all reference
using the scalar supervisor. The two negative gate cases are checked by complete
acceptance enumeration at their small horizons. It does not enumerate all
acceptance words for the longer positive gate-only case: executing its witness
is sufficient to establish existence.

## 6. Future engineering decision procedure

1. State the intervention rights, update order, clock model, initialization,
   demand restriction and terminal contract before applying any theorem.
2. For the regular-clock model, compute the integer timers and check the
   universal boundary or the particular request/window contract.
3. If the schedule is infeasible and a nonnegative admissible age exists,
   reduce age to the certified limit only if the engineering application allows
   this change. Otherwise revise windows/timers or change intervention rights.
4. Pure output inhibition is sufficient only when the desired schedule is a
   subset of the generated reference requests. For a schedule outside that
   set, it cannot supply missing timings; an interface with timing authority
   or revised requirements is needed.
5. Apply Proposition 4 only to finite-horizon, exact-reference-time retention
   with `p>=1` and the specified exposure convention. For arbitrary windows,
   a budget failure of the earliest chosen schedule does not prove that every
   possible window assignment fails the budget.
6. Check timer/clock robustness separately. An absence of a sufficient jitter
   margin is not an infeasibility proof, and recorded-timestamp sensitivity is
   not physical dosing validation.

A plausible **proposed** context is a measurement-conditioning proxy connected
to a fixed controller whose firmware and output interface are inaccessible.
The proxy may accept or withhold measurement updates but cannot cancel a held
source or directly command an actuator. Before claiming applicability, document
that the receiver actually holds the last value with the stated expiry, that
withholding does not trigger an additional inhibit or watchdog behavior, and
that its timer semantics match the model. This is an architecture example,
not a newly discovered commercial deployment or a demonstrated crop benefit.
Where output inhibition is available and U is a reference subset, this paper
does not establish a reason to prefer measurement gating.

The proposed proxy has the following intervention rights. These must be checked
against an actual installation before applying the example to it.

| Quantity or action | Required knowledge / permitted authority |
|---|---|
| Accept or withhold the current measurement update | The proxy can make this decision at each sampling event. |
| Sampling times and acceptance history | The proxy observes the times and can keep its own software state. The theorem's initialization must still match the receiver's state. |
| Source expiry, persistence and cooldown | Their semantics and values must be known. They may be fixed inside the receiver; the proxy is not assumed to be able to alter them. Age/timer repair is available only when configuration authority exists. |
| Actuator commands, generated-request suppression or direct timing changes | Unavailable to the proxy in this architecture. If available, analyze the actual added rights rather than silently treating them as acceptance-only. |

## 7. Reproducibility and scope

Own runner: `scripts/96_isa_r8_precision.py`; focused tests:
`tests/test_isa_r8_precision.py`; future outputs:
`results/isa_review_r8/precision/`. The runner requires the already saved R7
compressed grid and refuses a preexisting output directory. It records source
and input hashes, source revision, command, category counts, mismatches and
elapsed time. Missing grid data causes an explicit error, not an automatic
reanalysis. The full result is recorded only after source freeze and execution.

No physical data, manuscript, diagram or plot is generated. These corrections
and checks sharpen interpretation; they do not independently establish a
deployed engineering requirement or publication priority.
