# R7 results: finite-age retention, endpoint verification and controller demonstration

**Completed computational package; manuscript and all graphics unchanged.**
Result release: `isa-review-r7-results`; manuscript remains `isa-finite-age-r6`.
This responds to the author's pasted updated review of `isa-finite-age-r6`.
The work used existing project data and mathematical/software experiments only.
No new physical measurements, plant fit, delivered-dose evidence or crop trial
were created. Author-only declarations remain blank.

## What is now established within the stated model

1. The candidate finite-age **minimax guaranteed-retention formula** has a
   complete constructive proof note and agrees with independent exhaustive
   acceptance-word enumeration in all 682,500 checked cells.
2. WindowGate's existing implementation admits an expected **O(N+K²)** time
   bound with compact interval output and the stated arithmetic/hash model.
   The adjacent-gap characterization remains exact throughout `0<=a<=p`.
3. Every finite source-age ceiling on the published small schedule grid was
   crossed explicitly. The new check reproduces the review's reported counts.
4. An independent Boolean MILP agrees with WindowGate on feasibility and
   lexicographically earliest schedules in all 312 comparison cases.
5. Recorded-clock sensitivity produces substantial deviations from nominal
   schedules. This negative result remains prominent; it prevents treating
   the regular-clock theorem as field validation on the NFT log.

Proofs and supporting notes:
[retention theorem](R7_RETENTION_THEORY.md),
[algorithm/age analysis](R7_ALGORITHM_AND_AGE.md),
[controller methods](R7_CONTROLLER_METHODS.md),
[controller results](R7_CONTROLLER_RESULTS.md), and
[literature/claim audit](R7_LITERATURE_AND_CLAIMS.md).

## 1. Finite-age guaranteed retention

Source freeze: `d0dc637`. Full run: **11.526153 seconds**, exit 0.

| Check | Instances | Disagreements |
|---|---:|---:|
| Formula versus exact enumerated optimum | 682,500 | 0 |
| Constructed request count | 682,500 | 0 |
| Constructed witness executed by separate scalar supervisor | 682,500 | 0 |
| Witness restricted to reference times | 682,500 | 0 |
| Witness freeze-exposure budget | 682,500 | 0 |
| Two independently written scalar enumerations | 1,500 | 0 |

Grid: `p=1..5,q=1..5,a=0..9,T=0..14,D=1..13,B=0..13`. The enumeration covers
16,383,500 acceptance words across horizons, sharing identical prefixes to
avoid redundant execution. These overlapping checks are not independent
experimental trials. Of the 682,500 cells, 175,500 are empty/zero-budget,
409,800 have a nonbinding exposure budget, 71,594 use the periodic branch and
25,606 use the terminal-suffix branch. Report this composition with the total.

**All 25,606 terminal-suffix cases have requests pending after T.** Their count
is valid for a finite horizon and must not be advertised as a permanent or
indefinite operating guarantee. The full proof states the minimax objective,
the exact reference-time restriction, the excluded onset sample and `p>=1`.

Concrete designed example: `p=q=2,D=6,B=2,n=8` (`T=16`). Ages 4, 5 and 6 give
guaranteed service **6, 4 and 2**, respectively. Age 5 makes the source-age
block-separation constraint bind; age 6 exceeds the budget-compatible minimum
burst size and uses the terminal suffix. These are analytical/software design
settings, not observed controller settings or dose measurements.

Saved: `results/isa_review_r7/retention/count_grid.csv.gz` (all cells),
`parameter_summary.csv` (3,750 aggregates), `verification_summary.csv`,
`summary.json`, `run_metadata.json`, empty mismatch log, and
`retention_plot_values.csv` (2,420 unique numerical rows). No plot was rendered.

## 2. Extended ages and endpoint checks

Source freeze: `23a7794`. Full run: **38.050892 seconds**, exit 0.

Domain: `p=0..4,q=1..5,T=0..11,a=0..16`, both terminal contracts.

| Quantity | Finite horizon | Permanent quiescence |
|---|---:|---:|
| Candidate schedule feasibility checks | 3,480,750 | 3,480,750 |
| Disagreements | 0 | 0 |
| Unique schedules over p,q,T | 204,750 | 204,750 |
| Finite nonnegative maximum ages | 13,141 | 14,541 |
| Finite maximum ages exceeding seven | 127 | 498 |
| Unbounded over all finite ages | 1,700 | 300 |
| Structurally impossible at every age | 189,909 | 189,909 |
| Adjacent-gap corollary checks for a<=p | 614,250 | 614,250 |

Every finite maximum is attainable at `a_max` and unattainable at `a_max+1`.
Every endpoint witness matched both the independent scalar supervisor and the
released elapsed-time routines. The certificate proof, not a finite sweep,
supports unbounded-age conclusions. Age prediction was also compared at every
age; those comparisons reuse the same instances and should not inflate the
headline domain size.

Saved under `results/isa_review_r7/endpoints/`: full finite-endpoint rows,
parameter/age aggregates, classifications, category counts, manifest, summary
and empty mismatch log. Earlier R6 outputs and their age-0..7 scope are intact.

## 3. Independent controller and general solver

Source freeze: `aae917a`. Combined solver/design/timestamp run:
**14.587012 seconds**, exit 0 (full precision in the manifest).

The direct Boolean MILP models acceptance, source validity, persistence and
cooldown at each tick. It does not use block inequalities or WindowGate to
decide feasibility. Ordered assignments and repeated lexicographic objectives
enforce the same window and terminal contracts.

All **312** comparisons resolved: **180 feasible**, **132 infeasible**,
**zero disagreements**, **zero timeouts**. Every feasible MILP witness executed
correctly through the independent elapsed-time supervisor. Cases comprise 24
fixed, 240 seeded and 48 scaling comparisons, each counting terminal contracts
separately. Development tests additionally checked the encoding against full
acceptance enumeration on seven small instances under both contracts.

For the largest feasible spaced-window examples (`N=32,K=256`), the recorded
WindowGate times were approximately **1.06 ms**; MILP end-to-end times were
approximately **2.42 s** finite and **3.51 s** permanent. These are single-run
measurements on one encoding, including sequential lexicographic solves. They
are not replicated speedup estimates or a ranking of general synthesis tools.
The scaling families fix `p=2,q=4,a=3`; the broader seeded cases cover other
ages and regimes. Matrix storage diagnostics are not peak process memory.

The saved design cases show a precise source-age repair (age 6 rejected,
maximum admissible age 4), failures that age reduction cannot repair, a
finite-horizon request with a forced post-horizon tail, and a schedule realizable
by output selection but not by measurement gating.

## 4. Recorded-clock sensitivity: the negative result

All **121,244** existing NFT timestamps were used in original order. They were
strictly increasing. The measured elapsed span is 2,544,419 s; a paired 16 s
nominal clock spans 1,939,888 s. Sustained executable demand was a declared
software input; measured sensor values were not treated as ground truth or
replayed as closed-loop plant behavior.

Sixty arms compare two clock conventions, three interface/policy choices and
ten scenario/age combinations. Repeating target periods were fixed to `3q`
before execution, so the nominal target schedules are subsets of the common
accept-all reference schedule. All nominal age-specific compiled gates and
output selectors meet their chosen targets exactly.

For nominal NFT timer settings `p=2,q=38,a=4`, the compiled gate meets all
**2,128** nominal-clock targets. On recorded timestamps, it produces **1,420**
requests: **783** match the target observation indices, **1,345** targets are
missed and **637** requests are extra. Matching observation indices is not an
absolute wall-time deadline guarantee. This is sensitivity to the clock model,
not a failure of the regular-clock theorem.

Keeping an age-zero gate unchanged at a counterfactual NFT age 38 produces
**1,063 extra nominal-clock requests**; recompiling for that age removes those
extras on the nominal clock. The fast-timer age-4 example similarly has
**10,103 extra requests** under the fixed age-zero gate and none after nominal
recompilation. The original NFT replay ages 0..4 remain in the unrestricted
region; none of these examples proves a mandatory deployed acceptance-only
interface or physical dosing benefit.

Saved under `results/isa_review_r7/controller/`: complete solver cases,
comparison CSV, 17 design rows, 157 design trace rows, 60 sensitivity rows,
10,000 prespecified short-trace rows, manifest and summary. No plots exist.

## 5. Verification, corrections and remaining work

Combined focused/regression suite: **171 tests passed**, with targeted lint
passing. The suite includes the previous finite-age/window and R6 verification,
evidence and value tests alongside all new tests. Commands and source freezes
are in `R7_RUN_LOG.md`; manuscript/figure protection is checked separately by
script 93. Its final report confirms **469/469 protected files byte-identical**,
with no added protected files or graphical outputs.

[Correction ledger](R7_CORRECTION_LEDGER.md) records all mathematical,
attribution, denominator, timing-rounding and editorial changes for later use.
[Figure instructions](R7_FIGURE_INSTRUCTIONS.md) map saved numerical values to
proposed changes without generating graphics.

The source documents a stronger, coherent result, but this does not guarantee
priority or publication. Human author review of proofs/code is still required.
There is no new evidence of physical execution, delivered volume, crop benefit
or a deployed mandatory acceptance-only interface. Those concerns remain open.
The failed 67/84 loss-transfer criterion and EC 0/8 identification result remain
unchanged. The manuscript, its graphical assets, declarations and remote mirror
still require a separate authorized integration step.
