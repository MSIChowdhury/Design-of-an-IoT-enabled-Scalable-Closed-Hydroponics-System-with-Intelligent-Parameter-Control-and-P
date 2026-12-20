# R7 technical and artifact audit

Date: 2026-12-20. **No blocking issue found in the completed computational
package.** This audit checked code, proof notes, saved numerical artifacts and
their reporting. It did not rerun a research experiment, alter a result, or
edit a manuscript or graphical asset.

This is an AI-assisted technical pass, not external peer review or human author
approval. The auditor separately reviewed the retention and controller work,
but also implemented the endpoint checker; that portion is not an independent
implementation audit. Both implementations remain subject to author review.

## Mathematical and implementation checks

- The finite-age retention proof consistently uses the minimax objective,
  sustained demand, exact reference opportunities, positive persistence and
  the finite-horizon contract. Its sliding-window upper bounds and periodic
  or terminal-suffix constructions agree with the released block theorem.
  The suffix branch's possible post-horizon requests are explicitly exposed.
- The quadratic expected-time argument correctly bounds states by block-start
  target and tick. It requires expected hashing, unit-cost integer arithmetic
  and compact interval output. The positive-age gap corollary includes the
  corrected acceptance endpoint `v-a`.
- The independent MILP correctly encodes validity as an OR, maturity as an
  AND, and requests through maturity/cooldown equalities. Window assignment,
  permanent tail through `T+a`, sequential lexicographic minimization and
  unresolved-solver handling match the declared contracts.
- The controller source uses target periods `3q`, avoiding a nominal reference
  phase mismatch. Output selection advances cooldown on generated reference
  requests. Recorded-clock expiry is explicitly evaluated only at observation
  events; this is a declared sensitivity model, not a new irregular-clock
  theorem. CSV fields distinguish selector traces from gate feasibility.

## Numerical artifacts checked against reports

The audit read all 682,500 saved compressed retention rows without recomputing
their optima. Every saved formula, enumerated optimum and witness count agrees.
The branch totals are 175,500 empty/zero-budget, 409,800 nonbinding-budget,
71,594 periodic and 25,606 terminal-suffix cases. **All 25,606 suffix rows record
positive pending requests after T.** This supports the prominent finite-horizon
qualification in the results and figure instructions.

The formula-value file has 2,420 unique rows. Its `p=q=2,D=6,B=2,n=8` counts
at ages 4, 5 and 6 are respectively 6, 4 and 2. The proposed staircase axes,
curve settings and pending-request caveat match these saved values.

Endpoint summaries give 3,480,750 candidate checks per terminal contract and
zero disagreements. Finite ceilings number 13,141 and 14,541, with 127 and 498
above seven. Every finite ceiling and successor was checked; witnesses were
executed through scalar and released elapsed-time supervisors. The reports
correctly avoid treating repeated age checks as independent experiments.

The solver CSV has 312 resolved cases: 180 feasible and 132 infeasible, with
agreement on every row and successful witness execution on every feasible
row. Family counts and the largest-case timing/model-size entries match the
controller report. Timings are single-run, encoding-specific measurements;
scaling cases use `p=2,q=4,a=3`. No general speedup claim is made.

All 60 clock-sensitivity rows satisfy both accounting identities:
requests = exact matches + extras, and targets = exact matches + missing.
Nominal-clock compiled gates and output selectors have no misses or extras.
The negative recorded-clock examples match the saved CSV:

| Compiled gate, age 4 | Targets | Requests | Matches | Missing | Extra |
|---|---:|---:|---:|---:|---:|
| Nominal NFT timer context | 2,128 | 1,420 | 783 | 1,345 | 637 |
| Designed faster timers | 20,208 | 10,292 | 5,561 | 14,647 | 4,731 |

The fixed-age-zero policy's nominal extra counts, 1,063 and 10,103 in the
reported higher-age cases, also match. The reports distinguish these from
schedule infeasibility and do not claim measured-demand or physical validation.

Frozen replay attribution remains consistent: T3 bound rejection gives 259,
immediate expiry gives 242, and the cap loses 69,480 outside matches without
reducing that 242. The ledger percentages are correctly rounded:
`70629/116901=60.4177894%` and `70629/114250=61.8196937%`. It preserves the
2,651 no-request cases and both earlier failed empirical criteria.

## Provenance, reporting and preservation

Endpoint source hashes (5/5) and controller input/source hashes (6/6) match the
current files. Retention has 6/7 current matches: its recorded global protocol
hash intentionally refers to the version at `d0dc637`. Reading that historical
file reproduces its saved SHA-256
`a251ad1e6b71a4a8aa44d80fabc22a35947f7b1a3f5b731f97ef22e4ebb6021d`.
The subsequent protocol change adds only the controller's pre-run `3q` target
period specification. It changes no retention method or domain. The historical
manifest is correctly preserved rather than rewritten.

The combined test log records 171 passes; the lint log records success. An
initial report transcription of controller elapsed time was corrected to
14.587012 seconds, matching the manifest's 14.587011646013707 seconds. The other
reported run times agree with their saved summaries.

The saved integrity report checks 469 protected files with no changed/missing
files, no added protected files and no forbidden graphical outputs. The R7
artifact tree contains no graphics. Figure instructions refer to saved numeric
inputs and distinguish the fixed-policy trace file from aggregate results of
the recompiled policy. Author declarations remain pending, and no statement
claims human approval, established literature priority or ISA acceptance.

No experiments were rerun for this audit; only saved artifacts were read and
their counts, arithmetic and hashes checked. Physical relevance, exhaustive
literature priority and human verification of proofs/code remain open.
