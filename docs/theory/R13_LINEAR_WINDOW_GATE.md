# R13: a threshold implementation of finite-age WindowGate

Status before full runs: derived and implemented separately; development tests
only. Human proof approval: **pending**. This document does not modify the
manuscript or replace the released quadratic compiler.

## Scope and source

The supplied R12 review suggested a threshold formulation but provided no
prototype source. The recurrence below was derived from the existing block
conditions and implemented independently of the reviewer's claimed prototype.
It supports exactly the existing regular-clock contract: empty initialization,
sustained executable demand, integer `p>=0`, `q>=1`, source age `a>=0`, horizon
`T>=0`, and either finite-horizon or permanent-quiescence termination. One
distinct increasing request is required per ordered finite target window.
Windows may overlap, be empty, contain duplicate ticks, or arrive unsorted.

Implementation: `src/aasvr/linear_window_gate.py`. The previous
`src/aasvr/finite_age_windows.py` is unchanged and remains the reference
compiler. Validation helpers and the existing compact interval constructor
are reused. No installed controller, physical process or irregular sampling
claim is added by this algorithm.

## Threshold state and recurrence

After serving target `i`, let `t` be the latest request and `b` the current
block's first request. Its minimum possible demand end is

\[
E=\max\{t,b-p+a\}\ge t,\qquad c=\max\{0,a-p\}.
\]

A newly started block at `s` has end `s+c`. For a feasible prefix, future
choices depend on `(t,E)` alone. A next request `s` is possible in precisely
one of two ways:

1. Continuation: `s=t+q`, with next end `max(s,E)`.
2. Restart: `s>t+q` and `E<=min(t+q-1,s-p-2)`, with next end `s+c`.

These are the released block conditions, expressed without retaining `b`.
The restart condition both suppresses the unlisted request at `t+q` and
leaves a sampled invalid tick before persistence begins for the next block.

Define `H_i(t)` as the greatest end `E` from which the remaining windows and
terminal condition can be satisfied. An absent entry means no `E>=t` works.
The value may be infinity. The suffix acceptance set is exactly
`t <= E <= H_i(t)`; it is a threshold even for abstract states not reachable
from initialization. This stronger property simplifies induction.

At the final target:

\[
H_N(t)=
\begin{cases}
\infty,&\text{finite horizon and }t+q>T,\\
t+q-1,&\text{otherwise.}
\end{cases}
\]

For a preceding layer, let

\[
F_{i+1}=\{s\in W_{i+1}:s+c\le H_{i+1}(s)\},
\qquad M=\max F_{i+1}
\]

when the set is nonempty. The continuation bound is `H_(i+1)(t+q)` if
that dictionary entry exists. The restart bound is

\[
\min\{t+q-1,M-p-2\}
\]

if `F_(i+1)` is nonempty and `M>t+q`. Take the maximum of the available
bounds, and discard the result if it is less than `t`.

### Proof of the recurrence

The terminal formula is the exact condition that no later request is obliged
inside the chosen terminal contract. Suppose the suffix threshold invariant
holds at layer `i+1`. For continuation at `s=t+q`, suffix viability is
`max(s,E)<=H_(i+1)(s)`. A retained entry already has `H_(i+1)(s)>=s`, so this
reduces to `E<=H_(i+1)(s)`.

For a restart, the next block is viable exactly when `s` belongs to
`F_(i+1)`. Its admissible incoming ends satisfy
`E<=min(t+q-1,s-p-2)`, provided `s>t+q`. This bound is nondecreasing in `s`.
Thus, if any restart is available, the largest fresh-viable tick `M` gives
the largest bound and contains every other restart's admissible-end interval.
The union with the continuation interval is also an interval starting at `t`.
Taking the maximum bound and discarding values below `t` proves the invariant
at layer `i`. Backward induction proves suffix feasibility for every layer.

Initialization starts a block at `t>=p` with `E=t+c`. Therefore the problem
is feasible exactly when some `t` in the first layer satisfies
`t>=p` and `t+c<=H_1(t)`. No windows means no requests; an empty window is
infeasible, but every supplied window is still validated before returning.

### Lexicographic reconstruction

Select the least feasible initial tick. Given the actual current `(t,E)`,
scan the next layer and select its least tick satisfying either the
continuation or restart conditions above and that layer's threshold. Such a
tick exists by the recurrence. Update `E` to `max(s,E)` or `s+c` respectively.
By induction, each selected tick is the smallest one admitting a full
continuation of the already selected prefix. Hence the resulting schedule is
lexicographically least among all feasible schedules. The existing block
constructor then supplies compact inclusive acceptance intervals.

### Complexity, including input handling

Let `N` be the number of windows and `K` the number of supplied ticks,
counting duplicates. Validating and deduplicating finite collections into
hash sets costs expected `O(N+K)`. No sorting is needed. Each backward layer
scans the next layer once to find `M`, then its own ticks once. Each layer is
scanned only a constant number of times. Forward reconstruction scans each
layer once, and constructing intervals costs `O(N)`. Total expected time and
space are `O(N+K)` under unit-cost integer arithmetic and expected constant-
time hashing. Very large integer bit lengths and adversarial hash collisions
are outside that operation-count bound. Compact output is essential: one
interval may describe arbitrarily many accepted ticks.

Zero persistence, overlapping windows, and both terminal contracts require
no special unproved substitution: they use the same transition and terminal
conditions. An existing test uses `p=10^400` and `K=1` without expanding its
acceptance interval.

## Prospective verification and runtime protocol

Source and protocol are to be committed before the full run. Development
smokes are separately labelled and retained. The runner refuses to overwrite
its output directory and records source/input hashes, commit, Python version,
command and platform. Mismatches are saved, never filtered from reports.

1. **Exhaustive windows:** reproduce script 85's `p=0..2, q=1..3, a=0..3,
   T=0..3, N=0..3`, with every subset of ticks at each window. This is 181,944
   problems per terminal contract. Compare the new complete result with the
   unchanged quadratic compiler, compare its selected schedule with exhaustive
   scalar acceptance-word enumeration, and simulate every feasible witness.
2. **Seeded small windows:** reproduce the same script's seed 20261220 and
   20,000 problems per contract (`p=0..4,q=1..5,a=0..7,T=0..11,N<=5`), with
   the same independent acceptance-word oracle and witness simulation.
3. **Larger windows:** seed 20261223, 4,000 instances under both contracts,
   horizons 20–150, the four reviewed timer configurations plus randomly
   selected settings including `p=0`. Alternate windows containing a scalar-
   generated finite-horizon schedule with arbitrary unsorted finite windows.
   Compare complete outputs and simulate each new witness. These comparisons
   use the quadratic compiler as the scheduling oracle, not a new exhaustive
   large-domain search.
4. **Independent optimization evidence:** compare against the saved 312 R7
   integer-program solutions and one repeat of each of 192 distinct R8
   restricted-region cases. Reconstruct the 81 R9 selected cases from its
   frozen generator/seed and verify their saved identifiers. Since R9 saved
   statuses but not complete solver request lists, rerun its existing HiGHS
   formulation for those 81 cases, with 30 s per solve and 180 s total solve
   budget. Report unresolved cases explicitly. Do not count the R8 timing
   repetitions as distinct problems. This is 585 case instances, not a claim
   of global deduplication across the three historical designs.
5. **Paired runtime:** use all 192 R8 cases, plus continuous-block and late-
   obstruction families for each of `(2,4,3),(2,4,6),(5,2,3),(2,1,4)`, target
   counts 12,48,192, widths 4,16 and both contracts: 288 cases. Warm both APIs,
   perform five repetitions, alternate method order, and report raw times,
   median/min/max and complete-output agreement. Both APIs include validation,
   normalization and compact witness construction. Record feasible and
   infeasible cases separately. A 180 s soft total budget stops further timed
   repetitions; already running bounded calls finish and unmeasured cases are
   reported. This is not a hard per-call timeout or a universal speed claim.

The root agent coordinates the full timing run while other project computations
are idle. The development smoke uses smaller counts and two repetitions, so
its timings are not publication results. No plot or manuscript output exists
in this runner. A proof plus bounded independent checks supports this new
implementation; neither AI-agent checks nor successful tests constitute human
author approval of the mathematical result.

## Run records and results

Full execution pending the committed method freeze. Results will be appended
below without rewriting this prospective protocol.

### Completed execution, 2026-12-23

The source/prospective-method freeze was committed at `0466a52` before the full
run. The root agent separately inspected the recurrence, proof and source;
this is AI-agent review, not human approval. The 41 focused tests and lint
passed. A separately retained development smoke passed 808 exhaustive and
200 seeded problems per contract, 80 larger instances per contract, 32 archived
solver cases and four fresh HiGHS cases. An initial lint invocation could not
write the pre-existing root-owned cache; rerunning with `--no-cache` passed.

Full command (inside the project Docker service):

```text
python scripts/111_isa_r13_linear.py
```

The full run completed in 62.77 s and returned success. Its source hashes and
environment are in `results/isa_review_r13/linear/run_metadata.json`; stdout
is saved in `results/isa_review_r13/linear_stdout.txt`. The recorded hash of
this note is the pre-results version at the method freeze, not this later
append-only results section.

| Comparison | Finite horizon | Permanent quiescence | Disagreements |
|---|---:|---:|---:|
| Exhaustive window problems, quadratic and independent acceptance-word oracle | 181,944 | 181,944 | 0 |
| Seeded small window problems, quadratic and independent acceptance-word oracle | 20,000 | 20,000 | 0 |
| Larger problems, unchanged quadratic compiler | 4,000 | 4,000 | 0 |

Every feasible returned witness was executed by the scalar supervisor. The
quadratic comparisons check the complete result, including the selected
lexicographic schedule and compact interval witness. The acceptance-word
oracle checks feasibility and lexicographic selection independently of either
compiler. These domains overlap; their check counts are not a count of unique
physical trials or disjoint mathematical cases.

All **585 optimization case instances** agreed in lexicographic schedule:
312 saved R7 cases (180 feasible), 192 saved R8 cases (96 feasible), and 81
reconstructed R9 cases (31 feasible). All 81 fresh R9 HiGHS solves completed;
no solve was skipped or unresolved. The 504 earlier optimization solutions
were compared from their hash-recorded saved artifacts, not rerun. The R9
selection was reconstructed from its frozen RNG and checked against the saved
case identifiers; full request lists were obtained from the fresh solver.

### Paired runtime results, including unfavorable cases

All 288 cases completed five repetitions for each compiler, yielding 2,880
timed calls. The timing stage took 47.89 s; no budget exclusions occurred.
The parent paused the other new full computations until this stage completed.
These are machine-specific timings, not hardware-controller execution times.

| Family | Cases | New compiler faster by median | Median of paired speedups | Range of paired speedups |
|---|---:|---:|---:|---:|
| Continuous feasible blocks | 48 | 48 | 18.18× | 1.23–362.37× |
| Late infeasibility | 48 | 48 | 19.21× | 1.52–535.33× |
| Separated feasible blocks | 96 | 96 | 1.61× | 1.02–4.23× |
| Pinned infeasibility | 96 | 72 | 1.29× | 0.90–3.03× |

Speedup is the old compiler's median divided by the new compiler's median.
The new compiler was faster on 264/288 cases; the old compiler was faster
on 24 small pinned-obstruction cases. The worst ratio was 0.899, corresponding
to 10.34 microseconds for the new compiler versus 9.30 microseconds for the
old. Do not claim uniform runtime improvement.

At the largest feasible input size (`N=192`, width 16, `K=3072`), the new
compiler took 1.60–1.82 ms versus 398–619 ms for the old compiler across the
four timer configurations and both terminal contracts. These cases include
the age-restricted configurations, not solely the universal-realizability
region. The formal operation-count bound is the asymptotic result; these
finite timings illustrate it rather than proving it.

### Saved artifacts and future use

- `summary.json` and empty `mismatches.jsonl`: full category counts and zero
  recorded disagreement.
- `larger_cases.csv`: 8,000 contract-specific rows with feasibility and sizes.
- `archived_solver_checks.csv`: 504 archived optimization comparisons.
- `r9_solver_cases.json`: 81 reconstructed inputs and complete fresh solver
  solutions/statuses.
- `timing_repeats.csv`, `timing_summary.csv`: all raw repetitions and case
  medians/minima/maxima, including unfavorable cases.
- `timing_family_summary.csv`: deterministic grouping of the case-summary
  CSV by family and feasibility; created after the frozen full run without
  rerunning either compiler.

For a later approved figure, use `K` versus median execution time with four
timer configurations, separate feasible/infeasible families, and min/max
whiskers. Include the small-case slowdown or show the paired ratio over all
cases. No graph was created here. A future text change can replace the
quadratic bound only if the threshold algorithm and proof are also integrated;
changing the bound attached to the unchanged Algorithm 1 would be incorrect.

This is a model-specific algorithmic strengthening, not a claim of priority
over all scheduling or enforcement methods. No manuscript, figure, old result,
raw data or reference compiler changed. Human proof and code approval remains
pending, and these checks do not establish physical dosing benefit.
