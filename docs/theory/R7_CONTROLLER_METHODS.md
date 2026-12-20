# R7 controller demonstration and independent constraint comparison

This is a computational follow-up using existing recorded timestamps and
declared design scenarios. It creates no plant model, synthetic measurement
trajectory, crop experiment, figures or manuscript changes. The sensor values
are not replayed: sustained executable demand is an explicit test input, as in
the theorem. Outcomes are requests, not relay states or delivered doses.

## Independent models

`scripts/92_isa_r7_controller_demo.py` implements two independent models.
Neither model uses the block inequalities to generate its outputs.

1. A sample-evaluated elapsed-time supervisor stores the most recent accepted
   observation time, the start of uninterrupted valid demand and the next
   permitted request time. Acceptance precedes inclusive age evaluation;
   invalidity resets persistence; requests reset only cooldown. On a regular
   integer clock this is the stated supervisor. On an irregular clock it is a
   sensitivity convention: validity is evaluated at observations, with no
   asynchronous expiry, interpolation, or reconstructed hidden requests between
   observations. A new accepted observation can preserve the observed demand
   across a long gap. Other timer/expiry event conventions may differ.
2. A general mixed-integer linear feasibility model uses SciPy/HiGHS. Binary
   variables represent acceptance, validity, mature demand and requests at
   every tick. Validity is the OR of acceptances in the preceding `a+1` ticks;
   maturity is the AND of the preceding `p+1` valid ticks, with maturity zero
   before tick `p`. A request is mature demand AND absence of requests in the
   preceding `q-1` ticks. Linear Boolean constraints implement these equalities.
   Assignment binaries choose exactly one tick per window, enforce target
   ordering, and equate the entire request sequence to chosen target ticks.
   Finite contracts stop at `T`. Permanent contracts refuse acceptance after
   `T` and prohibit further requests through `T+a`, after which no source can
   remain valid. Sequential objective solves minimize each target tick while
   fixing earlier chosen ticks, giving the same lexicographic objective as
   WindowGate. No block theorem or source-age certificate appears in the MILP.

MILP witnesses are executed through the independent elapsed-time supervisor.
Focused tests compare the MILP against complete acceptance enumeration on
seven small instances under both terminal contracts. This verifies the
encoding separately from its comparison with WindowGate.

## Fixed comparison protocol

Seed: `20261221`. All cases use both terminal contracts.

- Twelve fixed cases: empty targets, empty window, a greedy trap, overlapping
  windows, startup failure, cooldown failure, an age-irreparable reset gap,
  successful age repair, failed age setting, a finite-age flexible window,
  terminal-contract difference, and nominal NFT timer values.
- 120 seeded cases: `p=0..4`, `q=1..5`, `a=0..9`, `T=3..19`. Half use random
  windows with up to four targets and up to five ticks per window. Half use
  the independently generated accept-all finite request schedule, with two
  random distractor ticks per window; these are known feasible under the
  finite contract. Permanent feasibility is determined independently.
- Scaling: target counts `N in {4,8,16,32}`, window widths `{2,4,8}`, and two
  families. Spaced windows start at `2+6i`; overlap windows all start at2.
  Parameters are `p=2,q=4,a=3,T=2+6(N-1)+width+4`. This gives24 window families,
  or48 terminal-contract cases. Total planned comparisons: **312**.

Each case has a60-second total MILP budget, including construction and all
lexicographic passes. After three unresolved scaling cases, remaining scaling
cases are recorded as not run under the resource cap. Infeasibility is a
resolved result; time limits and errors are not infeasibility and not agreement.
No case or timeout is dropped from the report. Report feasibility, exact
lexicographic agreement, witness agreement, solver status, and compile/solve
time separately. Matrix nonzeros, binary variables, constraints and sparse
matrix storage are size diagnostics; sparse storage is not peak process memory.
These particular instances do not establish universal runtime superiority.

## Recorded-clock sensitivity protocol

Read all timestamps in the public experiment-2 CSV in their original order.
Reject invalid, duplicate or backward timestamps rather than silently sorting
or repairing them. Pair the recorded elapsed times with `16*k` seconds for the
same observation indices. Timers are `16*p`, `16*q`, `16*a` seconds, so the
nominal NFT cooldown is the quantized608seconds, not the original600seconds.

Two declared repeating target contracts retain the requests at `base+p` and
`base+p+q`, truncating at the last available index:

| Scenario | p | q | Period in indices | Source ages in ticks |
|---|---:|---:|---:|---|
| Nominal NFT timer context |2|38|114|0,4,37,38,42|
| Designed faster-timer example |2|4|12|0,2,3,4,6|

Before execution, these periods were set to `3q` so both retained targets per
period are reference-request opportunities. This removes an unrelated phase
misalignment from the placement comparison. The runner asserts that both the
age-specific compiled gate and output selector reproduce every target on the
nominal clock; failures stop the run and are retained in its manifest.

These deadlines and source ages are hypothetical design choices. No installed
gate or observed crop requirement is claimed. In particular, the historical
NFT replay ages0..4 lie inside the unrestricted region. Crossing the universal
boundary does not imply that every specific schedule is impossible.

Three policies are compared on both clocks:

- The same fixed acceptance intervals compiled at age zero, exposing the
  effect of holding sources longer without redesigning the acceptance policy.
- The acceptance intervals recompiled for the specified age whenever the
  specific nominal contract is feasible. Nominal-clock agreement demonstrates
  the construction; recorded-clock divergence describes its sensitivity.
- An output selector that retains nominal target indices only when the
  accept-all reference actually generates a request there. Suppressed requests
  still advance the reference cooldown. This is the stated output-placement
  comparator, not delivered-action cooldown.

Save total requests, exact observation-index matches, missing targets and
extra requests. Matching indices under irregular sampling is not a guarantee
of absolute wall-time deadlines. Save the recorded-minus-nominal clock offset
at requests separately. The first500 observations, chosen before the run, give
tabular trace inputs for possible later diagrams. No diagram is generated.

The fixed examples separately expose forced requests after the finite horizon,
the difference between universal and schedule-specific age limits, and
structural failures that reducing source age cannot repair.
`design_cases.csv` identifies the execution interface separately from
`gate_feasible`: placement rows contain output-selector events and a gate
infeasibility certificate, not a witness for an infeasible measurement gate.

## Output and reproducibility

All full outputs go into the new `results/isa_review_r7/controller/` directory.
The runner refuses an existing output directory. CSV/JSON contain cases,
statuses, schedules, acceptance decisions, traces, source hashes, package
versions, source commit and elapsed time. This is a post-review computational
demonstration, not new independent field validation or proof for all integers.
The manuscript, figures, existing results and raw data remain unchanged.
The manifest is written before execution and finalized on success or failure.
