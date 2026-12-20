# R7 software controller demonstration: results and limits

The frozen runner was executed once from commit
`aae917aaf4de445e80df67783427d69ebd0f17c0` and exited 0. Its recorded elapsed time
was 14.587011646 seconds. Source hashes, versions, platform and command are in
`results/isa_review_r7/controller/manifest.json`; the complete console log is
`results/isa_review_r7/controller_stdout.txt`. No manuscript or graphic changed.

## Independent constraint solver

All 312 planned window problems were resolved: 180 feasible and 132 infeasible.
There were zero feasibility or lexicographic disagreements with WindowGate,
zero witness execution disagreements, and no solver timeouts or skipped cases.
Both terminal contracts were checked. Detailed inputs, schedules and acceptance
decisions are preserved in `solver_cases.json`; `solver_comparison.csv` contains
timing and model-size measurements.

| Family | Cases per contract | Finite feasible | Permanent feasible |
|---|---:|---:|---:|
| Fixed cases |12|7|6|
| Seeded cases |120|75|68|
| Scaling cases |24|12|12|

The direct Boolean MILP independently models tick transitions, not the block
inequalities. This is stronger independence than passing the same inequalities
to a different optimizer. It is one straightforward encoding in one general
solver, not an optimized benchmark of all available synthesis approaches.

For the largest feasible scaling instance (`N=32,K=256`), recorded results were:

| Contract | WindowGate, seconds | MILP, seconds | Binary variables | Constraints | Sparse matrix bytes |
|---|---:|---:|---:|---:|---:|
| Finite |0.001064|2.417509|1060|3058|104912|
| Permanent |0.001057|3.513353|1072|3103|106292|

These are single-run descriptive measurements. MILP times include encoding and
all sequential lexicographic solves. Matrix storage excludes solver working
memory, and neither it nor the timing establishes a universal complexity or
speed advantage. The analytical bound is proved separately.

## Concrete design consequences

`design_cases.csv` and `design_traces.csv` give 17 case/contract rows and 157
tick-level trace rows. Three useful examples are:

1. With `p=2,q=4,T=20`, the schedule `[2,8,12,16]` is infeasible at age 6 and
   feasible at age 4. Its exact maximum admissible age is 4 under either terminal
   contract. The certificate identifies an unlisted-request and reset failure
   at age 6. Reducing age is a concrete repair here.
2. With `p=3,q=1`, `[3,5]` is infeasible at every nonnegative age. Reducing age
   cannot repair the persistence reset gap. With `p=2,q=1`, the output selector
   can retain `[2,4,8]`, while an acceptance gate cannot generate that exact
   schedule. Suppressed reference requests still advance its cooldown.
3. With `p=2,q=1,a=4,T=2`, one acceptance at 0 produces requests at 2, 3, 4. The
   requested schedule `[2]` satisfies the finite contract, but fails permanent
   quiescence. The saved trace includes the two requests after the horizon.

These examples establish conditional software design decisions. None supplies
a missing deployed requirement, measured relay state, dose volume or crop gain.

## Recorded timestamps: a negative robustness finding

All 121244 original NFT timestamps were retained in original order, with no
invalid, duplicate or backward timestamps. The recorded span was 2544419 seconds;
the paired regular 16-second span was 1939888 seconds. The resulting 604531-second
difference reflects the accumulated nonuniform intervals and gaps. It is not
an estimated sensor-clock drift or communication latency.

All 30 nominal-clock policy arms are retained, including the fixed-policy
failures; the age-specific compiled gates and output selectors match every
declared target on that nominal clock. The complete paired design has 60 arms.

| Nominal-clock scenario | Target count | Fixed age-zero gate at larger age: extra requests | Recompiled gate: extra requests |
|---|---:|---:|---:|
| NFT timers, age 38 or 42 |2128|1063|0|
| Faster design, age 4 or 6 |20208|10103|0|

Crossing the universal boundary does not make every schedule infeasible. These
particular two-request blocks remain feasible after recompilation, even beyond
the universal boundary. A fixed age-zero policy can nevertheless generate
additional requests when used unchanged with a longer hold age.

The irregular-clock outcomes do **not** validate the regular-clock theorem:

| Age-specific compiled gate on recorded timestamps | Targets | Requests | Exact row matches | Missing targets | Extra requests |
|---|---:|---:|---:|---:|---:|
| NFT timers, age 4 |2128|1420|783|1345|637|
| Faster design, age 4 |20208|10292|5561|14647|4731|

All counts use exact observation-index matching. They are not wall-time
deadline guarantees. For example, the NFT output selector matches only 59 of
2128 target indices on the recorded clock because its elapsed-time reference
requests drift from the prescribed nominal index lattice. This should not be
used to claim that the gate is inherently better than output inhibition: the
comparator and target contracts were fixed to expose clock sensitivity, and
neither controller was redesigned for the irregular clock.

The test input is declared sustained demand. Only the timestamps are measured;
sensor values, fault onsets, plant state, actuator execution and delivered
volumes do not enter this demonstration. The irregular model evaluates expiry
at sample events, with no asynchronous expiry event between observations.
Different event semantics can change the result.

## Saved inputs for future figures

No figure was generated. `design_traces.csv` supplies the finite/permanent
terminal example; `solver_comparison.csv` supplies runtime/model-size panels;
`timestamp_sensitivity.csv` supplies all 60 clock/policy arms; and
`timestamp_trace_first500.csv` supplies 10000 predefined trace rows. Every future
caption must state which time model, interface and terminal contract it shows.
In particular, keep negative recorded-clock results visible and keep fixed
policy failure separate from schedule infeasibility.
