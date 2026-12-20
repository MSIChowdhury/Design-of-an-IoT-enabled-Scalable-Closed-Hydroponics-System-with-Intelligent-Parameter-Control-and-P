# R7 figure and plot instructions — no graphics created or changed

All existing graphics, TikZ sources and PDFs are protected. This file describes
future work only. Numerical inputs live under `results/isa_review_r7/`; older
inputs remain under their frozen paths. Do not run script 89 or a paper build
as part of this package.

## Existing main figures

| Existing source | Later action |
|---|---|
| `Paper Files/figures/fig-interface.tex` | Correct the held-source label to “valid through age a,” covering sampled ticks k through k+a. Show acceptance, validity, persistence and generated-request cooldown as distinct stages. If adding an output-selector branch, label that suppressed requests still advance the reference cooldown. Avoid equating refusal with resetting every timer. |
| `Paper Files/figures/fig-timing.tex` | Retain the block example. If space permits, add a terminal inset from `controller/design_traces.csv`, case `terminal`, showing requests after T with a shaded out-of-evaluation region. The finite schedule is feasible through T but not permanently quiescent. Clearly separate accepted ticks from requests. |
| `Paper Files/figures/fig-region.tex` | Keep the exact universal boundary and provenance labels. Add the region `0<=a<=p` where the adjacent-gap rule remains exact. Do not imply every schedule is infeasible above the universal boundary. Distinguish a schedule-specific age limit from the universal age limit. Use saved design-case certificates for examples. |
| `Paper Files/figures/fig-windows.tex` | Keep the finite-age window example and lexicographic output. Caption must name the terminal contract and compact acceptance intervals. Add solver agreement in accompanying text/table rather than decorating the diagram with a generic “validated” badge. |
| `Paper Files/figures/fig-staircase.tex` | Extend or replace with the finite-age retention comparison below. Keep the old immediate-expiry curves identifiable as a special case. Do not silently replace old figure inputs while retaining an old caption. |
| `Paper Files/figures/fig-photo.tex` | No numerical correction required. Any later space-saving replacement is an editorial choice, not part of this work. The photograph supplies deployment context, not evidence that the new gate was installed. |

## A. Finite-age retained-service staircase — highest-priority numerical plot

Input: `retention/retention_plot_values.csv` (2,420 unique rows). Columns include
`p,q,age,T,D,B,n,service,output_service,branch`. Every row is a formula evaluation,
not a measured average or random-trial estimate.

Use a two-panel plot:

1. At `p=q=2,D=6,B=2`, plot retained count versus `n`, with separate curves for
   `a=0,2,4,5,6` and the output-selector capacity. Highlight the saved `n=8`
   counts: ages 4, 5 and 6 give 6, 4 and 2 requests. Explain the age term's
   effect on block separation and the transition to the terminal-suffix branch.
2. Show the corresponding placement loss `output_service-service`, with the
   finite-horizon qualifier. It may oscillate as n changes; do not fit or label
   it as strictly monotone. Use steps at integer n, not smoothed curves.

The `a=6` branch uses known horizon information and can leave requests pending
after T. State this in the caption and visually distinguish that branch from
periodic operation. Error bars are inappropriate for exact formula values.
Other saved families are sensitivity examples, not independent replications.

## B. Controller design decision — preferred engineering illustration

Inputs: `controller/design_cases.csv` and `controller/design_traces.csv`.
Use a compact table plus paired timing panels rather than a large collection
of unrelated scenarios. The cases support:

- `age_failure` versus `age_repair`: the same desired schedule at a rejected
  age and at its admissible limit.
- `terminal`: identical horizon requests, with pending outputs after T exposed.
- `placement`: an output-selector schedule that measurement gating cannot
  realize. Read `execution_interface` and `gate_feasible` separately: a selector
  trace is not a successful gate witness.
- `startup`, `cooldown`, `reset_gap`: failures that source-age reduction cannot
  repair; a short diagnostic table is clearer than three extra plots.

Panels should show desired ticks, acceptance intervals and emitted requests.
Use consistent ticks and inclusive endpoints. Mark all parameters as designed
software contracts; do not attach these request timelines to a fabricated pH
or EC curve. Caption the empty initialization, sustained demand and terminal
contract. If converting to seconds, state the chosen sampling interval.

## C. Independent solver comparison — numerical efficiency and agreement

Input: `controller/solver_comparison.csv`, with detailed inputs/witnesses in
`controller/solver_cases.json`.

For scaling cases only, plot total supplied window entries `K` against elapsed
seconds for WindowGate and the direct Boolean MILP. Facet by terminal contract
and window family; distinguish width and N. Use log axes only for positive
measured times. Report MILP build time and solve/lexicographic time separately
in a table or stacked companion panel. A single measurement per case does not
support confidence intervals or a stable speedup estimate.

Include infeasible and unresolved cases; time limits are censored observations,
not zero time or infeasibility. Do not fit a quadratic curve to claim a measured
complexity proof. The quadratic bound has an analytical proof. The scaling
families use `p=2,q=4,a=3`; they do not establish performance across all restricted
finite-age regimes. Sparse matrix storage is not peak RAM. State SciPy version,
encoding, hardware context and the sequential lexicographic objective.

## D. Nominal versus recorded clocks — sensitivity, not theorem validation

Inputs: `controller/timestamp_sensitivity.csv` and
`controller/timestamp_trace_first500.csv`. The first 500 observations were
chosen before execution. The CSV provides timestamps and declared-demand
software outputs, not simulated sensor measurements.

Show nominal and recorded-clock rows for the same acceptance policy on paired
axes. Keep `fixed_age_zero_gate`, `age_specific_compiled_gate` and
`output_selector` separate. The short trace CSV depicts the fixed age-zero
policy; do not label its events as those of the recompiled policy. Aggregate
counts for all policies are in the sensitivity CSV.

A companion count plot may compare exact observation-index matches, missed
targets and extra requests across ages. Label nominal NFT timers separately
from the designed fast timers and high-age counterfactuals. The target periods
are multiples of q, ensuring a common nominal reference schedule. Above-boundary
parameters can still admit the specific chosen schedule.

Recorded-minus-nominal offsets are **clock offsets**, not controller latency.
No matching-index result establishes an absolute wall-clock deadline. Validity
was evaluated only at observations; the exercise does not reconstruct unseen
requests or asynchronous source expiry between samples. No statistical error
bars or closed-loop benefit claim is appropriate.

## E. Verification coverage — prefer a table

Inputs: `endpoints/verification_summary.csv`, `endpoints/age_classification.csv`,
`endpoints/finite_endpoints.csv`, and `retention/verification_summary.csv`.
Report domains, contracts, candidate counts, finite ceilings above seven,
endpoint witness checks and mismatches. Repeated ages, schedules and witness
checks are overlapping tests, not independent experimental trials. A “millions
of tests passed” plot would add little engineering meaning.

## Historical plots and submission assets

Keep earlier replay, failure-prediction, EC identification, sensor-fault and
agronomic figures unchanged. If later reusing a T3 panel, distinguish bound
rejection (259) from bound rejection with immediate expiry (242); use the
correction ledger for labels and denominators. Never remove negative findings
because the new software results pass.

Plan replacements within the manuscript's existing page allowance before
rendering. Manuscript integration, caption edits, graphical generation, PDF
inspection and Literati uploads are explicitly deferred. This package contains
values and instructions only.
