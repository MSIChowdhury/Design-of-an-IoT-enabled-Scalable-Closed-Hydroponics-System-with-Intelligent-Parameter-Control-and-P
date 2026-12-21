# R8 numerical figure handoff — no figures created or altered

The existing manuscript and graphics remain untouched. These are optional
instructions for a later authorized revision. Use the saved CSV/JSON directly;
do not redraw values by eye or reinterpret request indices as delivered doses.

## 1. Correct and extend the existing clock-sensitivity figure

Purpose: distinguish quantization choice from the larger failure of nominal
index schedules on recorded timestamps.

Inputs: `results/isa_review_r8/controller/cooldown_arms.csv`,
`cooldown_pairs.csv`, `cooldown_request_events.csv`. Keep the prior fast-timer
panel from R7 clearly labelled as its original tick-equivalent demonstration;
R8's paired physical-cooldown run uses only NFT `q=38`.

Suggested two panels:

- Nominal versus recorded clock, with separate markers for 600 and 608 seconds
  for each of the three policies. Plot `exact_row_matches/requested_targets`
  as a percentage; show the common denominator 2,128. Use the complete 12-arm
  table, including the low-agreement output selector. Its nominal target
  indices and elapsed-time reference may differ in phase; this is not a fair
  claim of universal gate superiority.
- Paired change from 608 to 600: display gained and lost target counts and
  `agreement_delta_percentage_points` from `cooldown_pairs.csv`. Show extra
  requests separately. Matched/missed targets partition the target set; extras
  do not belong in the same 100%-stacked bar. If using event ticks, select a
  trace by a declared rule (for example the first differing event), not the
  most visually dramatic section.

Caption requirements: `P=32,A=64` seconds; two cooldowns; 16-second nominal
sampling; original timestamps without sorting, interpolation or gap repair;
declared sustained demand and empty state; common acceptance masks; exact
observation-index matching. Write the full two-target-per-period formula
`union_j {p+3jq,p+(3j+1)q} intersect[0,T]` or label the pattern `110`.
Every request value is software output, not an observed relay activation.
Retain the negative finding even if the paired difference is small.

## 2. A compact jitter-margin panel or table

Purpose: show the engineering meaning of placing physical thresholds on or
inside integer-clock boundaries. A table may be clearer than another figure.

Inputs: `results/isa_review_r8/jitter/margin_examples.csv`,
`boundary_cases.csv`, `counterexamples.json`; equations and endpoint types in
`docs/theory/R8_JITTER_PROOF.md`.

Compare `(P,L,A)=(32,600,64)`, `(32,608,64)` and the explicitly hypothetical
`(24,600,72)` at `Delta=16`. The first two have zero positive certificate
margin; the third admits `epsilon<=4/19` seconds. Display open/closed endpoints
correctly. A short numerical timeline may use the saved startup witness
times `[0,15.75,31.5]` versus `[0,16,32]`: the former cannot meet persistence
32 seconds at observation 2.

Caption: this is a **sufficient sample-index equivalence certificate**, not a
characterization of arbitrary irregular-clock feasibility. The hypothetical
timer adjustment changes physical requirements and is not a field recommendation.
No inference that every clock outside the certificate fails is allowed.

## 3. Restricted-region computational scaling in the supplement

Purpose: demonstrate computational behavior where source-age or reset
restrictions matter, with controls for window width and horizon.

Inputs: `results/isa_review_r8/controller/restricted_solver_repeats.csv`,
`restricted_solver_summary.csv`, `restricted_cases.json` and
`restricted_solver_solutions.json`.

Facet by `(p,q,a)` and terminal contract; distinguish feasible and infeasible
families. Use N or K on the horizontal axis, time on a logarithmic vertical
axis, width as a separate line or facet. Show the three individual repetitions
and median/range rather than an unsupported confidence interval. Plot gate
and MILP total times; a supporting panel may separate model-build and remaining
solver time. Do not treat model sparse-matrix bytes as peak process memory.

Show resolved repetitions out of three. Any timeout/not-run status must remain
visible, with no zero-time replacement. Windows are nested and T is fixed
across widths within each configuration/N/family/contract. N changes both
the number of targets and the horizon; label that dependency. These designed
families and one solver encoding do not establish universal complexity in
practice or superiority over all synthesis tools. The theoretical complexity
bound is a separate analytical result.

## 4. Replace the universal-fallback impression with an interface table

Input: `results/isa_review_r8/precision/interface_capabilities.csv`.
Use the four rows both/gate-only/selector-only/neither from the executed
examples. A small table should suffice; a new diagram is unnecessary.

List desired requests, accept-all reference, gate feasibility and selector
feasibility. State that generated reference requests advance cooldown even
when the output selector suppresses delivery. The proposed measurement proxy
has acceptance authority but no assumed firmware or actuator authority.
Neither an installed commercial architecture nor physical benefit is shown.

## 5. Precision values for existing displays

- `precision/acceptance_endpoints.csv`: acceptance intervals `[0,1]`, `[0,2]`
  and `[0,4]` all realize `[2]` for `p2,q4,a1,T8`; `[0,5]` also requests at6.
  Use as a text counterexample, not a new main-paper figure.
- `precision/trailing_zeros.csv`: distinguish a short terminal run from a
  sufficiently long final run; include the terminal contract explicitly.
- `precision/terminal_classification.csv`: 30,510 raw terminal-inequality
  settings, 4,904 empty, 25,606 nonempty/pending. This belongs in a verification
  table or sentence. It is reclassification of saved results, not a new sweep.
- `precision/zero_placement_cost.csv`: preserve the distinction between zero
  loss at a particular horizon and the three-part all-horizons condition.

Do not alter the system photograph, imply a new physical experiment, hide the
earlier failed predictions or recreate any plot until the author authorizes
paper/figure work. Keep full numerical inputs and scripts with the release.
