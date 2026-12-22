# R10 equal-lateness comparison: completed results

The added predetermined gate removes the empirical basis for attributing the
primary Figure 9 improvement to supervisor feedback. At the declared primary
64-second allowance, **both the elapsed-time gate and the predetermined gate
serve the same 2,136 of 2,790 targets and generate 13 extras**. At every other
tested allowance, the predetermined gate serves slightly more targets and
generates no more extras. The experiment therefore supports allowance-aware
acceptance on this sparse plan; it does not establish an advantage from the
elapsed gate's state-dependent decisions.

This is a software result on the existing timestamp record, with declared
sustained demand and retrospective timer choices. It neither invalidates the
elapsed gate's conditional mathematical guarantee nor establishes that a fixed
gate has the same guarantee on arbitrary plans and clocks. It does require
removing the causal feedback-advantage interpretation from a later revision.

## Execution and reproduction

The full comparison ran from source freeze `6696945`, after the methods and
tests were committed. It took 2.218681 seconds and completed with exit zero.
All **48 original R9 rows reproduce**, including their lateness summaries.
Adding the fifth policy gives **60 arms**: five policies, six allowances and
two clocks. All 30 nominal-clock arms serve all 2,128 nominal targets without
extras. The recorded clock has a longer duration and 2,790 targets; policy
comparisons keep the target plan fixed within each clock.

Every gate uses `P=32,L=600,A=64` seconds and the same timestamp order. The new
policy accepts the inclusive union `[x_i-P,x_i+lambda]`, without consulting a
supervisor mirror. The unchanged independent supervisor executes its accepted
readings. Both models evaluate timers at samples; no interpolation, synthetic
observations, physical actuation or plant-response simulation is introduced.

Source/methods: [R10_COMPARISON_METHODS.md](R10_COMPARISON_METHODS.md) and
`scripts/101_isa_r10_comparator.py`. The manifest records Python/package
versions, source/input hashes, parameters, source revision and elapsed time.
Focused development checks comprised 14 passing tests and targeted lint;
they did not run the full timestamp comparison before its source freeze.

## All recorded-clock allowances

Each row has 2,790 planned targets. Availability means an observed sample lies
inside the target's lateness window, irrespective of whether persistence and
cooldown permit simultaneous service of all such targets.

| Allowance (s) | Sample-covered targets | Elapsed gate served | Elapsed gate extras | Predetermined served | Predetermined extras | Served only by predetermined |
|---:|---:|---:|---:|---:|---:|---:|
| 16 | 2,113 | 939 | 1,201 | 940 | 1,201 | 1 |
| 32 | 2,151 | 2,066 | 79 | 2,067 | 78 | 1 |
| 48 | 2,154 | 2,133 | 15 | 2,134 | 14 | 1 |
| **64** | **2,155** | **2,136** | **13** | **2,136** | **13** | **0** |
| 96 | 2,163 | 2,150 | 6 | 2,152 | 5 | 2 |
| 128 | 2,173 | 2,154 | 12 | 2,159 | 8 | 5 |

No target is served exclusively by the elapsed gate at any tested allowance.
Its served-target set is a subset of the predetermined gate's set in every
recorded comparison; the sets are equal at 64 seconds. This is stronger than
just equal aggregate counts, but does not mean the request times themselves
are identical. At 64 seconds both have median assigned lateness 18 seconds;
the 95th percentiles are 31 seconds for the elapsed gate and 30.25 seconds for
the predetermined gate.

No post hoc threshold is used to label the small differences significant.
There is one log and one sparse target-plan family. Nor is an allowance chosen
after seeing the outcomes: 64 seconds remains the primary value. Extra counts
are not monotone in allowance because the policy itself changes its acceptance
duration, so wider allowances are not an unconditional design improvement.

## Primary 64-second result and denominator correction

The complete recorded-clock comparison at the predeclared primary allowance is:

| Policy | Requests | Served targets | Missed targets | Extras | Overall service |
|---|---:|---:|---:|---:|---:|
| Index-compiled | 1,652 | 128 | 2,662 | 1,524 | 4.59% |
| Time-compiled | 1,157 | 1,074 | 1,716 | 83 | 38.49% |
| Elapsed-time gate | 2,149 | 2,136 | 654 | 13 | 76.56% |
| Output selector | 251 | 251 | 2,539 | 0 | 9.00% |
| Predetermined equal-lateness gate | 2,149 | 2,136 | 654 | 13 | 76.56% |

For each of the two strongest policies, **2,136/2,790 = 76.5591% overall** and
**2,136/2,155 = 99.1183% among sample-covered targets**. There are 635 targets
without an observed sample inside the allowed window and 19 misses despite
sample availability. Together they account for all 654 missed targets.

The sample-covered denominator is an individual sampling upper bound, not a
joint controller-feasibility optimum. Do not call it the number of jointly
reachable targets or claim that the method achieves 99.1% of the optimal
feasible service. Output selection is limited to its generated reference
requests and is not an unrestricted timing controller.

The old time-compiled comparator expires its source at the nominal second
target in each pair. The fifth policy includes allowed lateness in its
acceptance support. Its successful primary comparison shows why the old
experiment did not isolate feedback from acceptance duration. The old rows
remain useful as fixed design examples, but cannot substantiate the broader
feedback-causality claim.

## The unfavorable 16-second regime

The elapsed gate serves **939/2,790 = 33.6559% overall**, or **939/2,113 =
44.4392% of sample-covered targets**, and generates **1,201 extras**. The
predetermined policy is almost identical: 940 served and 1,201 extras.
Thus a short allowance is unfavorable for both policies on this record.

For the elapsed gate, an accepted source can remain valid after a target's
service deadline; an assigned late request may satisfy its enlarged
`[x_i,x_i+lambda+A]` envelope while counting as an extra under the narrower
service metric. The sufficient lateness guarantee requires the separate
sampling and transition conditions documented in `R10_ELAPSED_THEORY.md`.
The `2*gamma` term explains why a one-interval allowance has no uniform
certificate even for a nominal 16-second bound, but failure of that sufficient
condition alone does not prove a particular request must fail. Local coverage
results should accompany, not be replaced by, this interpretation.

## Saved values and independent aggregation audit

Outputs under `results/isa_review_r10/comparison/`:

- `arm_summary.csv`: all 60 arms, exact denominators, request/service/extra
  counts, conditional and overall rates, lateness summaries, accepted-sample
  counts and acceptance hashes.
- `feedback_fixed_pairs.csv`: all 12 paired comparisons, intersection and
  exclusive service counts, exact gained/lost target identifiers and deltas.
- `target_records.csv.gz`: all **147,540 target rows**, with one-to-one service
  assignment, deadlines, sample availability and finite-window coverage.
- `request_events.csv.gz`: all **108,078 request rows**, with observation index,
  elapsed time, assigned target if any and extra status.
- `manifest.json`, `summary.json`, `failures.json`, `postrun_audit.json`:
  provenance, completion counts, empty mismatch list and audit results.

The post-run audit independently reconstructed every arm count, denominator,
lateness quantile and one-to-one event assignment from the saved detail tables;
it reconstructed all 12 paired target-set differences and checked all nine
source/input hashes. All checks passed. This was an aggregation audit of saved
artifacts, not a rerun of the experiment or an independent physical trial.

For a later Figure 9 revision, add the fifth arm at all six allowances, retain
the 16-second failure regime and display overall and sample-conditional service
separately. A target/request table may be clearer than another diagram for the
64-second comparison. Do not imply that equal primary service validates a
deployed architecture, that feedback is necessary, or that the predetermined
policy is universally superior. Manuscript and figures remain unchanged.
