# Engineering decisions supported by the existing evidence

Prepared 2026-12-22. This is a proposed design guide and evidence mapping,
not a new experiment or an implemented controller modification. The paper
and the completed Mycodo study use different timing models. Identify the model
before using a formula or recommending a parameter setting.

## 1. Start with the interface contract

| Required fact | Main paper model | Mycodo software case | Consequence |
|---|---|---|---|
| Decision clock | Regular ticks, or the separately defined sample-evaluated elapsed-time extension | Phase-anchored function invocations | A nominal Mycodo period is not a request-reset cooldown |
| Measurement handling | Last accepted source retained through inclusive age a | Latest eligible stored row, lower-inclusive and query-time-exclusive range | Query endpoints and publication visibility must be specified |
| Persistence | Fixed p elapsed intervals after demand starts | No corresponding persistence stage in the tested pH path | Do not substitute Mycodo values into Proposition 1 |
| Request timing state | A generated request sets the next eligible tick to k+q | The loop advances its schedule independently of whether a request occurred | Delayed calls can be closer than one nominal period |
| Expiry timestamp | Original acceptance tick | Stored timestamp, which Verification can refresh | Row freshness and original-acquisition freshness can differ |
| Intervention | Accept/refuse the arriving reading only | Direct/withhold arms; additional storage and output adapters in other arms | Origin preservation and once-per-identity output suppression exceed acceptance-only authority |
| Demand and initialization | One sustained executable direction, no initial source | Imposed pH demand, empty storage | No arbitrary changing-demand or field-fault guarantee follows |
| Terminal requirement | Explicit finite horizon or permanent quiescence | Finite observations plus a supplied no-new-acquisition tail | State what happens after T before reporting an exact schedule |

Evidence: `Paper Files/main_theory.tex`, `def:supervisor`, `def:realization`
and `prop:elapsed`; `docs/theory/MYCODO_STUDY_METHODS.md` and
`MYCODO_FIXED_OPPORTUNITY.md`. The main model excludes extra inhibitors,
value rewriting and request-triggered persistence resets. The real function
study excludes physical delivery, EC arbitration and the full installed daemon.

## 2. Decision table for an engineer

| Question | Action supported by the existing analysis | Evidence | Boundary on the recommendation |
|---|---|---|---|
| Can the regular-clock gate realize every timer-compatible plan? | Check q ≥ max{p,a}+1 | Corollary `cor:timerboundary` | Both startup and cooldown compatibility, empty initialization, sustained demand and terminal contract remain required |
| Is this particular plan feasible when that universal condition fails? | Apply the block criterion or run WindowGate on its allowed ticks | `prop:held`, `prop:windows`; existing certificate implementation | The universal condition failing does not make every plan infeasible |
| Can smaller expiry repair the plan? | Use its admissible-age result and require a nonempty admissible-age set | `cor:repair` | Some timing gaps are impossible at every age; do not prescribe age reduction universally |
| Can an accessible output selector replace the gate? | Verify distinct increasing generated reference requests inside the target windows | `def:window`; supplement `tab:design` | It cannot manufacture off-reference requests; overlapping windows need an assignment check |
| How many reference-time requests can be guaranteed under an exposure budget? | Apply the finite-horizon maximin count for p ≥ 1 | `def:retention`, `prop:service` | This does not give arbitrary-window optimization or a pointwise bound on every changing history |
| Does a window schedule satisfy a request budget? | Check u_(i+B)−u_i ≥ D for its ordered requests | `eq:windowbudget` | Failure of this chosen schedule does not exclude other schedules in the windows |
| Can a nominal gate be used on irregular samples? | Check the sufficient jitter conditions, or use an elapsed-time policy with its complete conditions | Supplement S10; `prop:elapsed` | Nominal/median spacing cannot replace a certified maximum gap; samples must continue through the service interval |
| Does the downstream age limit constrain the original information? | Identify whether storage preserves acquisition time or creates publication time | Mycodo Tables M1–M2 | The measured contrast is under imposed pH demand and aligned A/B acquisitions |
| Is one use per original acquisition required? | Specify identity as a separate contract, and identify an interface with authority to enforce it | Mycodo once-per-raw comparator | This comparator has output authority, can remove wanted requests, and does not itself impose a freshness bound |
| Is shorter expiry sufficient for one use of a row? | For known actual opportunity times, compare age with their minimum spacing | Fixed-opportunity proof and delayed-loop counterexample | Age below nominal period is insufficient, and preventing row reuse does not prevent raw-source reuse through republishing |
| Can withholding realize a Mycodo schedule on a known clock? | Cover desired decisions using only source supports contained in that desired set | Fixed-opportunity safe-support criterion | The complete plan/arrival times are known; unknown future clocks and rewritten timestamps require separate treatment |
| Does expiry produce graceful no-output behavior? | Inspect the missing-value and exception path as part of integration | Actual `[None,None]` sentinel and saved TypeErrors | The tested release can suppress requests through an exception, so the study does not certify graceful failure |

These are choices under stated requirements. A request reduction is not
automatically an improvement: a held measurement may legitimately justify
several doses, and delivered volume was not measured.

## 3. Three worked decisions using saved results

### A. Freshness concerns the original acquisition

Requirement: requests must use an original acquisition no older than 360 s.
This is an explicit software age contract, not a measured chemical safety limit.
On the transplanted NFT clock, ordinary Verification has 121 violating requests
among 6,835 in-horizon requests. Reducing downstream row age to 299 s leaves
99 among 6,813. Both origin-preserving configurations have zero such requests,
with 6,714 and 6,684 total requests respectively.

Supported decision: preserve and check the relevant acquisition timestamp
when this is the required meaning of freshness. Select the simplest interface
that enforces that contract, while retaining the request totals and exception
behavior. The study does not show that every control objective prefers the
lower count, or that changing a production timestamp field is sufficient for
asynchronous multi-input fusion. With average=False the tested output is A;
if freshness must cover all contributing inputs, specify that requirement
separately and retain their provenance.

### B. Exactly one request is desired from a stopped source

At the primary phases, direct input requests twice from the only acquisition.
Verification requests three times, last at 610.001 s. Shortening the age of
its published rows to 299 s still gives two requests. Preserving origin with
age 299 s gives one in this nominal case, but delayed-loop cases can use the
same acquisition twice. A once-per-original output adapter prevents repeats
by construction and has stronger intervention authority.

Supported decision: distinguish a source-age constraint from an identity-use
constraint and use actual invocation spacing. The latter contract cannot
be claimed from a nominal-period argument alone. The recorded-clock
once-per-original arm has no old-source request, but 12 such requests appear
in other saved phase-grid cases. Identity checking alone is not freshness.

### C. A planned fixed-opportunity schedule must have no extras

Of 72 saved timing instances, 48 have feasible support-compiler witnesses.
All 48 execute exactly through the unchanged pH function. A simple policy
accepting the latest source before each target is exact in 36 of those 48.
Across the remaining 12 feasible instances it serves every target but produces
26 extras. Both policies have the same complete plan and acquisition clock.

Supported decision: account for all future decision times supported by each
accepted source, rather than considering only whether it serves the next
target. Report the other 24 cases as infeasible. Even the 15 s acquisition
family has four startup failures among 24 instances, so frequent acquisition
does not remove the empty-initial-state restriction. This comparison is not
evidence that feedback, online adaptation or WindowGate is universally needed.

## 4. Novelty and significance statement for the revision

The central contribution remains the exact attainable-schedule characterization
for the specified gate–retention–persistence–cooldown interface, its constructive
window algorithm and its finite-age maximin retention result. The mathematical
claim is conditional on that interface and its assumptions. Existing enforcement,
supervisory-control and temporal-constraint methods remain relevant prior work.

Mycodo contributes a concrete source-grounded engineering example and a checked
software boundary. It shows how stored-row and original-source contracts can
differ, and why actual scheduling semantics affect simple design remedies.
The support-union argument is an elementary bridge for a different controller,
not a claim to have invented interval coverage. Timestamp preservation is not
claimed as new. No priority or “first” statement is added by this package, and
the earlier literature assessment is not represented as a fresh exhaustive
search.

The defensible practical question is: **given the intervention that is actually
available, which request timings and freshness requirements can it enforce?**
The fixed-firmware gateway supplies a conditional application. The present
evidence does not prove that such restrictions are mandatory in a documented
installation or that the resulting requests improve dosing or crop growth.

## 5. Recommended editorial placement

- Keep the exact block criterion, WindowGate and finite-age retention as the
  main contributions. Keep their proofs and the failed earlier criteria visible.
- Use one short Mycodo case paragraph and one compact table or optional
  provenance timeline to answer the engineering-motivation objection.
- Put full policies, source-query boundaries, expected errors, support model,
  negative controls and figure alternatives in the supplement or repository.
- Preserve the existing fixed-versus-elapsed comparison and its denominators.
  The new case does not reverse the lack of demonstrated feedback superiority.
- Apply the remaining precision corrections before claiming the paper is ready
  for author approval. The checklists separate integration from human verification.

No new data, experiment, code path, production configuration or manuscript
change was made to create this decision guide.
