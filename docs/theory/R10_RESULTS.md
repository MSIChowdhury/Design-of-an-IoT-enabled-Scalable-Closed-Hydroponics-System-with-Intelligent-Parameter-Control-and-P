# R10 results-only response to the review of R9

For a plain-language explanation of what these findings mean for the paper,
see [R10_INTERPRETATION.md](R10_INTERPRETATION.md).

**The additional experiment does not support an empirical advantage from
feedback.** At the primary 64-second allowance, the predetermined gate and
elapsed-time gate serve the same 2,136 targets and produce 13 extra requests.
The manuscript's causal interpretation must change in a later revision.
The regular-clock theory remains intact, and the repaired elapsed-time result
provides a conditional guarantee rather than evidence that feedback is needed
for this recorded plan.

The requested software analyses are complete. No manuscript, image, old result,
raw observation or installed controller was changed. No new physical experiment
was conducted. Author-only declarations remain blank; human proof approval
cannot be supplied by these AI-assisted checks.

## 1. Fair comparison using the same lateness allowance

The new fixed policy accepts every sample in the inclusive union
`[x_i-P,x_i+lambda]`. It uses the same timestamps, targets, sustained-demand
assumption and `P=32,L=600,A=64` seconds as the elapsed gate. All 48 original
R9 comparison rows reproduce; adding the fixed policy yields 60 arms.

| Allowed lateness (s) | Elapsed gate served | Elapsed gate extras | Fixed gate served | Fixed gate extras |
|---:|---:|---:|---:|---:|
| 16 | 939 | 1,201 | 940 | 1,201 |
| 32 | 2,066 | 79 | 2,067 | 78 |
| 48 | 2,133 | 15 | 2,134 | 14 |
| **64** | **2,136** | **13** | **2,136** | **13** |
| 96 | 2,150 | 6 | 2,152 | 5 |
| 128 | 2,154 | 12 | 2,159 | 8 |

All rows have 2,790 recorded-clock targets. At 64 seconds the served-target
sets are identical, although request times need not be. At the other tested
allowances the fixed policy serves slightly more targets with no more extras.
This is a result for one recorded clock and one sparse plan family, not a
universal dominance theorem.

The primary rate is **2,136/2,790 = 76.56% overall**. The conditional rate is
**2,136/2,155 = 99.12% among targets with an observed sample inside the window**.
There are 635 targets without a sample and 19 covered-but-missed targets.
Individual sample coverage is only an upper bound; it is not a proof that
all covered targets are jointly feasible. At 16 seconds both policies perform
poorly, with about 940 served and 1,201 extras. Keep this unfavorable result.

See [comparison results](R10_COMPARISON_RESULTS.md), including all five policies,
paired target identities, lateness summaries and the short-allowance explanation.

## 2. Repaired elapsed-time statement and empirical coverage

The corrected statement assigns each demand episode and its request to one
target. A request lying in two overlapping windows does not count as two
services. The lateness bound also requires continuing sampling or sufficient
finite-record coverage through the guaranteed service time.

The new runner checks 57,344 exhaustive and 5,000 seeded synthetic cases:
**62,344 cases, zero mismatches**, including 3,360 certified transitions.
Instrumented decisions agree with the frozen gate and the independent
downstream supervisor. All 12 existing elapsed-gate clock/allowance totals
also reproduce.

At 64 seconds, of the 2,789 transitions between recorded-clock targets:

| Classification | Transitions | Served current target |
|---|---:|---:|
| Certified by the conservative local bound | 1,918 | 1,918 |
| Previous target unserved | 654 | 105 |
| Previous served, sufficient inequalities fail | 217 | 112 |
| **Total** | **2,789** | **2,135** |

The first target is served separately, giving 2,136 overall. Thus 217
transitions succeed outside certification. All needed segments are bracketed
by observations in this experiment. The largest whole-record interval is
32,295 seconds: no global small-gap certificate applies. These are retrospective
local sufficient checks, not predictions of future sampling or necessary
feasibility conditions. On the nominal clock, all targets succeed even at
16 seconds although none of its transitions meets this sufficient bound.

See the [corrected proof and edge cases](R10_ELAPSED_THEORY.md) and
[coverage results](R10_COVERAGE_RESULTS.md). Human author verification remains
outstanding.

## 3. Exact probabilities replace Monte Carlo uncertainty about the model

All 104 cells for `p=2,q=4,N=12,G=8`, widths 1–8 and ages 0–12 were solved
exactly by grouping identical reachable state sets. Each cell counts the
**31,381,059,609 equally weighted gap sequences** in the specified generator;
this is an exact dynamic program, not a brute-force execution of 31 billion
individual plans. The initial offset only translates a feasible construction.

| Width | Age | Feasible gap sequences | Exact percentage |
|---:|---:|---:|---:|
| 1 | 4 | 10,009,462,320 | 31.8965084% |
| 4 | 5 | 31,381,059,609 | 100% |
| 4 | 6 | 455,874,704 | 1.4527065% |
| 8 | 6 | 19,569,662,208 | 62.3613812% |
| 1 | 6 | 113,993 | 0.0003632541% |

All five quoted review probabilities reproduce to their stated precision.
There are no unresolved cells. The runner passes 1,215 scalar-oracle cases
and 1,701 compiler comparisons. The exact results also reveal 23 cells whose
true probability is positive despite observing zero successes in 1,000 R9
draws. No new synthetic draws were needed.

The saved rounding proof explains 100% feasibility for this generator when
width is at least four and age is at most five. Its separated-start assumption
does not hold for arbitrary overlapping windows.
See [exact proof/method](R10_EXACT_FEASIBILITY.md) and
[exact results](R10_EXACT_RESULTS.md).

## 4. What the later paper revision should do

Preserve the central realizability, WindowGate and finite-age retention
contributions. Replace the feedback-superiority conclusion with the matched
comparison above. Present the elapsed-time gate as a constructive conditional
result and measured software implementation. Explain the fixed-firmware
measurement-proxy scenario as a proposed application, without implying it
was installed or mandatory in the NFT deployment.

The [correction ledger](R10_CORRECTION_LEDGER.md) maps every supplied concern
to evidence and precise future action. The [figure instructions](R10_FIGURE_INSTRUCTIONS.md)
specify data files, columns and captions; no graphics were made.
The [author-review and disclosure record](R10_AUTHOR_REVIEW.md) preserves
the remaining human decisions and bounded literature checks.

Supporting evidence is in `results/isa_review_r10/`, with compressed target
and request details, source/input hashes, exact integer counts, empty mismatch
files and saved-artifact audits. [R10_RUN_LOG.md](R10_RUN_LOG.md) records the
source freezes, commands, tests and preservation checks.

Final verification passes: **283 regression tests**, targeted lint, all source
and input hashes, and **all 612 protected files unchanged**. No graphical
outputs were created. Release: `isa-review-r10-results`.

These results support a more defensible ISA submission after author review
and the deliberately deferred paper edits. They do not guarantee novelty,
acceptance, a deployed interface constraint or physical dosing benefit.
