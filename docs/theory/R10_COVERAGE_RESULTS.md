# R10 episode assignment and empirical theorem coverage: results

The assignment repair preserves the frozen elapsed gate's numerical behavior.
At the primary 64-second allowance, **1,918 of 2,789 recorded-clock target
transitions are certified by the declared conservative local audit, and all
1,918 are served**. Another **217 transitions are served outside that certified
region**. The first target is served separately, giving
`1918+217+1=2136` served targets overall.

This is not a global sampling guarantee. The largest recorded interval is
**32,295 seconds**, so none of the six tested allowances satisfies the
whole-record `lambda>=2*gamma_global` condition. Local certificates apply only
to their stated segments. They are retrospective, sufficient and conservative,
not necessary feasibility tests or advance forecasts of the next sample.

## Proof repair and verification scope

[R10_ELAPSED_THEORY.md](R10_ELAPSED_THEORY.md) gives the corrected statement and
proof. Each demand episode owns a target index; every resulting request retains
that ownership even after the target deadline passes. Successful service means
the assigned request occurs inside its own target window. At most one request
is assigned to each target when `A<L`.

The review's counterexample is reproduced exactly: at `P=1,L=3,A=1,lambda=5`,
targets 1 and 4 receive episode-assigned requests at 1 and 5. Both requests lie
in the first interval `[1,6]`; interval membership alone cannot express unique
service. The assignment repair changes interpretation, not the frozen code's
acceptance or request trace.

For the lateness bound, the revised proof requires either continuing sampling
with `t_k -> infinity` and the interval bound, or sufficient finite-record
coverage. The numerical audit uses samples bracketing
`[x_(i-1),x_i+lambda]` and the maximum interval across that segment. It includes
intervals crossing the segment endpoints. Previous *assigned* service supplies
e. Current-target service does not determine the segment or gamma. The audit
then checks strict separation and both components of the lateness bound.

Full run: source commit `7c3e6d41280bf53d4232c1530d4be32a8c788a14`, started
2026-12-22 00:51:45 UTC, exit 0, **4.750120 seconds**. The committed runner is
`scripts/100_isa_r10_elapsed_checks.py`, executed in the project Docker shell.
The full domains were specified before execution.

| Check family | Cases | Certified transitions | Result |
|---|---:|---:|---|
| Exhaustive two-target family | 57,344 | 2,790 | All requested checks pass |
| Seeded multiple-target cases | 5,000 | 570 | All requested checks pass |
| Combined synthetic cases | 62,344 | 3,360 | Zero mismatches |
| Nominal/recorded coverage arms | 12 | 17,591 | Zero mismatches; all 12 frozen R9 elapsed-arm counts reproduce |

Every synthetic case checks the instrumented trace against the frozen gate and
an independently executed supervisor, unique episode/request ownership,
request-envelope membership and service for certified transitions. There are
101,853 assigned requests across the synthetic cases. The 12 existing-clock
arms use all 121,244 samples and have 25,672 assigned requests in total; those
are overlapping policy/allowance checks, not independent physical observations.
The bounded checks support the analytical proof but do not replace it.

## Recorded-clock coverage at every allowance

Each row has 2,790 targets and 2,789 transitions. The first target is served
in every arm and is excluded from transition counts. “Uncertified” includes
missing previous service and failed sufficient inequalities; it does not
mean infeasible.

| Allowance (s) | Certified transitions | Served among certified | Uncertified transitions | Served among uncertified | Overall served targets | Extra requests |
|---|---:|---:|---:|---:|---:|---:|
| 16 | 0 | 0 | 2,789 | 938 | 939 | 1,201 |
| 32 | 22 | 22 | 2,767 | 2,043 | 2,066 | 79 |
| 48 | 1,063 | 1,063 | 1,726 | 1,069 | 2,133 | 15 |
| 64 | 1,918 | 1,918 | 871 | 217 | 2,136 | 13 |
| 96 | 1,969 | 1,969 | 820 | 180 | 2,150 | 6 |
| 128 | 1,984 | 1,984 | 805 | 169 | 2,154 | 12 |

The following table partitions the uncertified transitions. Every interval is
bracketed in this dataset, so there are **zero insufficient-record-coverage
cases**. A separate focused truncated-record test establishes why that
assumption is nevertheless necessary in the theorem.

| Allowance (s) | Previous target unserved | Served despite previous unserved | Previous served, inequalities fail | Served despite failed inequalities |
|---|---:|---:|---:|---:|
| 16 | 1,850 | 499 | 939 | 439 |
| 32 | 723 | 162 | 2,044 | 1,881 |
| 48 | 657 | 104 | 1,069 | 965 |
| 64 | 654 | 105 | 217 | 112 |
| 96 | 640 | 103 | 180 | 77 |
| 128 | 636 | 105 | 169 | 64 |

At 64 seconds, all 217 previously-served transitions that fail certification
have `2*gamma_local>64`. Of these, 82 also fail strict separation and 119 also
fail the cooldown component of the lateness bound. These flags overlap and
must not be added. Full conditional failure-flag counts for all allowances
are saved in `elapsed/postrun_audit.json`.

At 16 seconds the bound certifies no recorded transition, while the gate still
serves 939 targets and produces 1,201 extras. This is a measured software failure
regime for this clock and policy. It is consistent with the bound's two-sample
allowance requirement, but failure of a sufficient bound alone is not a proof
that an irregular-clock schedule is impossible or that every gate must fail.

## Nominal-clock control and non-necessity

The nominal clock has 2,128 targets, 2,127 transitions and a 16-second maximum
interval. Every target is served with zero extras at every tested allowance.
At allowance 16, **none** of its 2,127 transitions is certified, because the
bound requires at least 32 seconds. At allowances 32 through 128, all 2,127
transitions are certified and served.

Thus the nominal 16-second case is a direct counterexample to interpreting
certificate failure as service failure. It also shows why successful outcomes
outside the sufficient region must be reported rather than discarded.

## Saved artifacts and independent aggregation audit

Under `results/isa_review_r10/elapsed/`:

- `recorded_target_coverage.csv.gz`: all 29,508 target/arm rows, with assigned
  request times, previous service, gamma, mu, inequalities and failure reasons.
- `recorded_coverage_summary.csv`: all 12 arm totals and the global-gamma contrast.
- `recorded_coverage_categories.csv`: disjoint category and service counts.
- `precision_examples.json`: overlap, finite-record and selector counterexamples.
- `synthetic_failures.json`, `recorded_failures.json`: both empty.
- `manifest.json`, `summary.json`: source/input hashes, domain identity and results.
- `postrun_audit.json`: reconstructed category and service totals, every certified
  target checked against its bound, and all eight input/source hashes verified.

The post-run audit only reads saved artifacts; it does not rerun the experiment.
Its 29,508 rows agree with every reported arm/category total. The source and
old results remain unchanged. The smaller development smoke run remains
separate and is not counted as part of the full grid.

## Later manuscript and figure instructions

Replace Proposition 5's interval-based uniqueness wording with episode
assignment and add continuing/finite sampling coverage to the lateness result.
Report the 64-second local counts alongside the overall/sample-covered service
rates from the matched-lateness comparison. A small table of certified versus
uncertified service by allowance is more useful than claiming a global 64-second
guarantee. Retain the unfavorable 16-second outcome and the nominal control
showing non-necessity. Future recommendation 6 should state all prerequisites
before invoking the bound.

The proof note also saves the overlapping-selector correction, `0<B<d` and
`n>0` qualifications, and the `A=a=0` / `P=0` jitter exceptions. No manuscript,
plot or figure was altered. Human author review and declarations remain
outstanding; neither these checks nor the corrected theorem establishes
physical dosing benefit.
