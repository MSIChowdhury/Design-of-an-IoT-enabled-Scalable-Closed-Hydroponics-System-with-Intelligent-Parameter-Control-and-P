# R13 evidence extraction and exact selector probability

## Prospective scope and execution gate

Specified on 2026-12-23 before the full run. This stream reads the saved Mycodo
traces and R9 selector counts and computes exact finite probabilities. It does
not rerun Mycodo, its database fixture, the R9/R10 experiments, or the manuscript
figures. Script `110_isa_r13_evidence.py`, its focused tests and this prospective
method must be committed before the full run. The parent agent records that
freeze and authorizes execution. Human proof and code approval remain blank.

The full output directory is `results/isa_review_r13/evidence/` and must not
already exist. An optional `--smoke` run requires a separate explicit development
directory, runs a smaller labelled selector grid and performs no Mycodo
extraction. Focused tests exercise small synthetic fixtures; they are not added
to the full numerical verification counts.

## 1. Original age, stored-row age and policy thresholds

Read `results/mycodo_study/controller/{recorded_clock.csv,requests.csv.gz,
queries.csv.gz,controller_errors.csv.gz}`. For each of the seven recorded-clock
arms, join every request attempt to its nonempty dosing query by
`(case_id,time,row_id)`, with `caller=dose`. Duplicate joins fail. Missing-query
exceptions are retained separately; they do not generate request attempts.
The actual query `max_age` is the threshold, rather than an inference from an
arm label. Cross-check the expected settings: 299 s for `verification_short`
and `origin_short`, and 360 s for the other five recorded arms. The extraction
requires positive integer thresholds; Mycodo's configuration-zero fallback
and fractional-duration truncation are outside this seven-arm comparison.

Check every recorded age against its defining timestamps:

- `source_age = time - raw_time`: original value acquisition A.
- `stored_age = time - timestamp`: time used by the database age query.
- `max_input_age = time - min(raw_time, validation_raw_time)`: oldest A/B input.

Verification copies A rather than averaging in this study; A defines value
identity and age. B's provenance remains visible. Check positive stored age,
stored age at most the actual query limit, and publication availability before
the request. These are inclusive expiry/exclusive query-time semantics.

Classify each attempt into four separate strata: admitted or blocked, each
through the horizon or in the tail. The horizon comes from `recorded_clock.csv`;
`time <= horizon` includes the boundary. No raw acquisition occurs after the
horizon in the frozen study. For each stratum retain:

- Original age strictly above 360 s and strictly above that arm's query limit.
- Stored-row age strictly above the same two thresholds.
- Maximum original and stored-row age.
- Repeated calls by original identity and by stored-row identity, defined as
  `sum(max(count(identity)-1,0))` within the explicitly named stratum.

The primary comparison uses **admitted calls through the horizon only**.
Stratum counts are not added to form a cross-stratum repeat count, since the
same identity can occur on both sides of the horizon. Tail requests, blocked
attempts and expected source errors are separately reported. Existing request,
age-over-360, repeat, identity-maximum, tail, block and error counts must be
reproduced exactly (1e-9 tolerance only for timestamp subtraction).

These columns distinguish an imposed original-age budget from the actual
stored-row query setting. An original age above 299 s need not violate a
299 s stored-row setting. Neither threshold is a measured chemical-harm limit.
New equal-valued acquisitions retain distinct identities. The once-per-original
rule acts at the output and has stronger authority than a measurement gate.

Outputs: `recorded_age_comparison.csv` (seven primary rows),
`recorded_strata.csv` (28 rows), and compressed `recorded_age_flags.csv.gz`
(classification of every saved recorded-arm output attempt). No new controller
calls are made.

## 2. Schedule comparison from existing traces

Read the 144 rows in `controller/schedule_cases.csv` and the matching request
trace rows. Identify the 72 instances by `(period,phase,age,pattern)`; each must
have exactly one `compiler` and one `fixed_latest` policy with the same
feasibility classification. Map each request time back to its fixed opportunity
index using the saved phase and 300 s period, checking the 1 ms invocation
offset. Reproduce request lists, served/missed/extras and post-horizon counts.

Exact execution requires an executed witness and zero missed/extra requests,
including the expiry tail. Compiler-infeasible rows have no execution; their
empty trace is not an achieved schedule. The expected previous comparison is
48/72 exact compiler executions versus 36/72 fixed-policy executions. On the
common 48 feasible instances, compare 48/48 against 36/48, with 26 extra
fixed-policy requests and no misses. Separately retain the fixed policy's
16 misses and 52 extras on the 24 infeasible instances. Both policies know
the entire target plan; no feedback-superiority claim follows.

Outputs: `schedule_comparison.csv` and `schedule_trace_checks.csv`.

## 3. Exact selector probability for the saved base generator

The saved generator (`scripts/98_isa_r9_evaluation.py`) fixes
`p=2,q=4,N=12,G=8`, draws independent uniform slacks `X_0,...,X_11` from
`{0,...,8}`, and constructs starts
`u_i = p + sum_(j=0)^i X_j + i*q`, for `i=0,...,11`.
Window width w means the integer set `[u_i,u_i+w-1]`, not a radius.
An output selector must choose one distinct increasing tick per window from
the unchanged reference sequence `{p+j*q : j>=0}`; it cannot create a request
or change the reference controller's state.

For `1<=w<=4`, let `R_i=(u_i-p) mod 4`. A window contains a reference tick
exactly when `(-R_i) mod 4 < w`. There are w acceptable residues, including
zero. Because consecutive starts are separated by at least four ticks, their
earliest reference ticks are distinct; thus per-window membership suffices.

Modulo four, a uniform slack has counts `(3,2,2,2)` among its nine values.
Given any acceptable current residue, the next residue equals it for three
slacks and equals each other residue for two. Exactly `3+2*(w-1)=2w+1`
slacks therefore remain in the acceptable set. The initial state before the
first slack is zero and follows the same rule. Iterated conditional probability
gives

`Pr(selector feasible) = [min(1,(2w+1)/9)]^12`.

This argument does not assert independent window phases. Widths at least four
contain a reference tick, with distinct selections by the start separation, so
their probability is one. The result is independent of source age because this
comparator selects from the accept-all reference. It is generator-specific,
not a formula for arbitrary windows or other `(q,G)` families.

There are `9^12 = 282429536481` equally weighted slack vectors. The existing
gate calculation uses `9^11` because the initial offset can be translated away
for the acceptance-gate feasibility problem. That translation moves phase
relative to the fixed reference and does not preserve selector feasibility.
For example, width one at initial offsets zero and one gives opposite
selector answers. The selector must retain all 12 slacks.

### Independent computational checks specified before execution

1. For each width 1–8, an integer dynamic program tracks feasible prefix counts
   for each of four residues through all 12 slacks. It explicitly loops over
   the nine possible slack values and tests residue membership; it does not
   use the closed form. Save exact integer numerator/denominator, reduced
   rational, decimal probability and percent, plus 96 layer records. Compare
   the resulting fraction with the formula. Compare the existing Monte Carlo
   selector counts across all 13 duplicated age rows; do not draw new samples.
   The saved counts for widths 1–4 are 0, 0, 42 and 1000 out of 1000.
2. Direct absolute-time enumeration for base lengths N=1–4 and widths 1–8:
   **32 cells and 59,040 slack-vector/window evaluations**. Construct every
   target window, enumerate the reference ticks up to its end, and greedily
   match distinct increasing ticks. This oracle shares neither phase DP nor
   closed form. Check its count against both methods.
3. Generic DP check for `q=1..5,G=0..4,N=1..3,w=1..6`, with p=2:
   **450 cells and 8,850 absolute-time evaluations**. This checks narrow/wide
   windows, deterministic slacks, nonuniform residue laws and different timer
   periods. The base closed form is not applied to this generic grid.

Together, the direct grids give **482 cells and 67,890 evaluations**. These
are bounded verification domains, not independent physical observations.
The full 12-target calculation counts `9^12` vectors analytically by aggregation;
it does not individually enumerate that population. The direct oracle is a
separate implementation of the same specification, not independent authorship.

Outputs: `selector_exact.csv`, `selector_layers.csv`,
`selector_direct_checks.csv`. Small focused tests also cover empty sequences,
translation, invalid inputs, strict age boundaries, ambiguous/incorrect query
joins, blocked/tail separation and original-versus-stored identity counts.

## Provenance and acceptance criteria

The runner records commit, Python version, source/test hashes and all consumed
result hashes. The immutable prospective prefix of this document, before the
results marker, is hashed and copied to `methods_at_run.md`; later results
text does not change that frozen method record. Input hashes are rechecked
after completion. Existing files must remain byte-identical. Any mismatch or
unexpected exception fails the run and writes `failure.json`; partial outputs
are retained and never silently overwritten. Success requires zero mismatches
in every specified domain and exact reproduction of the named historical
counts. New summary counts are labelled extraction/calculation, not reruns.

Human mathematical verification: ______
Human source/trace verification: ______

<!-- RESULTS -->

## Results

Full execution pending the committed source freeze. No full extraction or
verification result is claimed here yet.
