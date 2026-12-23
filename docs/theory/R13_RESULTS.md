# R13 results-only response to the R12 review

**Status 2026-12-23: integrated as manuscript revision `isa-finite-age-r13` (panel tracker, Section 29). The text below describes the state before that step.**

Completed 2026-12-23. The manuscript remains **R12**. No manuscript, figure,
plot, old numerical result or raw observation was changed. New work was
specified in [the protocol](R13_RUN_PROTOCOL.md), frozen at `0466a52`, and
executed in Docker. This is an AI-assisted research follow-up, not a human
proof approval or a journal decision.

The main new result is a separate **expected O(N+K) WindowGate implementation**
with a proof of its threshold recurrence and lexicographic reconstruction.
The fixed-window safeguards now have explicit proofs and bounded checks;
the recorded-clock analysis quantifies where those safeguards apply. Exact
selector probabilities and clarified Mycodo freshness/schedule values are
saved for a later authorized manuscript revision.

## 1. Completed work and what remains deferred

| Review item | Completed supporting work | Manuscript/submission status |
|---|---|---|
| Fixed-window multiple requests and missing reset | Counterexamples, precise sufficient safeguards, global/local request-equivalence arguments, 60,600 synthetic cases and original-clock coverage | Proposed correction saved; not inserted |
| Mycodo 48 versus 36 exact schedules | Recounted all 144 policy traces / 72 instances; saved main-text paragraph and table instructions | Not inserted |
| Acquisition age, row age and reuse | Seven-arm extraction, both age thresholds, 28 admission/horizon strata and provenance checks | New values saved; no plot changed |
| Exact selector curve | Proof, integer phase DP, exact fractions and 67,890 direct finite checks | CSV and figure instructions saved |
| Interface and backward-pass wording | Precise replacement prose, retaining exact-reference versus unrestricted scope | Not inserted |
| Optional linear compiler | Separate implementation, proof, bounded independent checks, optimization comparisons and repeated runtimes | Existing compiler and Algorithm 1 unchanged |
| Abstract/title refinement | Conditional opening, simulated-Mycodo qualification and proposed “Request” title | Author choice; no text changed |
| Bibliography and repository citation | Three alleged errors already absent from local R12 source/PDF; correction/version note and compact-citation guidance saved | Final exported layout still needs checking after integration |
| Human approval and declarations | New verification checkpoints and factual AI-use draft prepared | Human approvals and author-only fields intentionally blank |

## 2. Fixed-window safeguards and the recorded clock

The proof note [R13_FIXED_WINDOWS.md](R13_FIXED_WINDOWS.md) separates three
claims: at most one request per target episode, equality of request sequences,
and service before a deadline. They are not interchangeable.

With the specified empty initialization, sustained demand and sample-evaluated
semantics, sufficient global safeguards are `lambda+A<L` and a sampled demand
reset in every open interval `(x_i+lambda+A, x_(i+1)-P)`. These yield identical
fixed/elapsed request sequences and at most one request per episode, but can
still yield no request or one late request. The local result additionally
checks equal incoming cooldown state or both cooldowns inactive. A reset of
demand alone does not reset cooldown. Human proof review remains pending.

| Bounded synthetic check | Count | Disagreements |
|---|---:|---:|
| Enumerated two-target cases | 57,600 | 0 |
| Seeded multi-target cases | 3,000 | 0 |
| Cases satisfying all global safeguards, within those domains | 17,306 | 0 |
| Local certificates, within those domains | 42,139 | 0 |
| Explicit counterexamples and boundary examples | 9 | 0 |

Outside the global sufficient region, 18,667 tested cases still had equal
sequences and 24,627 differed. Failed certification is not proof of failure.
These counts overlap; they are not separate physical experiments.

All **24 existing complete request sequences** were reproduced: fixed and
elapsed policies, six lateness values, two clocks. The regular 16 s arm meets
the global safeguards and has identical sequences at every tested allowance.
The recorded arm does not meet all global reset conditions.

| Recorded allowance | Reset-covered transitions / 2,789 | Locally certified targets / 2,790 | Fixed served / extras | Elapsed served / extras |
|---:|---:|---:|---:|---:|
| 16 s | 2,263 | 2,263 | 940 / 1,201 | 939 / 1,201 |
| 32 s | 2,261 | 2,261 | 2,067 / 78 | 2,066 / 79 |
| 48 s | 2,261 | 2,261 | 2,134 / 14 | 2,133 / 15 |
| 64 s | 2,259 | 2,259 | 2,136 / 13 | 2,136 / 13 |
| 96 s | 2,251 | 2,249 | 2,152 / 5 | 2,150 / 6 |
| 128 s | 2,246 | 2,242 | 2,159 / 8 | 2,154 / 12 |

The local-target denominator includes the first target, initialized empty.
At 64 s, 2,258 later targets plus the first are certified; 530 reset intervals
have no sample. The 2,259 certificates include **2,129 timely requests, 10 late
requests and 120 empty outcomes**, directly demonstrating that equality does
not promise timely service. All observed envelopes in these arms end within the available
record, but that does not guarantee samples inside them or future sampling.
The 1,918 earlier Proposition 5 certificates concern timely service and are
a different analysis; they must not be added to the new equality certificates.

At 64 s, both gates generate 2,149 requests, of which **2,148 occur at the
same samples**. The remaining request occurs at 1,749,251 s for the fixed
gate and 1,749,302 s for the elapsed gate, a 51 s difference. Thus equal served
targets and equal extra counts do not mean identical observed schedules.
The affected target is index 1,918 (zero-based), at 1,749,248 s; a 3,651 s
sampling gap leaves its preceding reset interval empty. The next target has
reset samples but different still-active cooldowns, so the local certificate
correctly declines to certify it even though both observed subsequences are empty.

Values: [sequence summary](../../results/isa_review_r13/fixed_windows/sequence_summary.csv),
[target/reset records](../../results/isa_review_r13/fixed_windows/target_reset_coverage.csv.gz),
[certificate outcomes](../../results/isa_review_r13/fixed_windows/certificate_outcomes.csv),
[primary timing difference](../../results/isa_review_r13/fixed_windows/primary_sequence_difference.json),
[explicit examples](../../results/isa_review_r13/fixed_windows/counterexamples.json).

## 3. Mycodo freshness and schedule evidence

The extraction rechecked **40,613 saved output attempts**, separating admitted
requests, blocked attempts and tails. It did not rerun the Mycodo functions or
database. Every request was joined to its actual dosing-query threshold;
old summaries and source hashes were reproduced.

| Policy | Admitted requests in horizon | Repeated acquisition / row | Original age >360 s | Original age >policy value | Stored age >configured limit |
|---|---:|---:|---:|---:|---:|
| Direct, 360 s | 6,721 | 30 / 30 | 0 | 0 | 0 |
| Withhold, 360 s | 2 | 1 / 1 | 0 | 0 | 0 |
| Verification, 360 s | 6,835 | 141 / 22 | 121 | 121 | 0 |
| Verification, 299 s | 6,813 | 119 / 0 | 99 | **129** | 0 |
| Preserve origin, 360 s | 6,714 | 20 / 20 | 0 | 0 | 0 |
| Preserve origin, 299 s | 6,684 | 0 / 0 | 0 | 0 | 0 |
| Once per acquisition, 360 s | 6,694 | 0 / 0 | 0 | 0 | 0 |

The new 129 count evaluates original acquisition age above 299 s. It is not
a violation of Verification's configured stored-row age filter: all stored
rows met that filter. Shorter-age Verification reached original age 609.001 s
while its maximum stored-row age was 250 s. Timestamp provenance is the
engineering issue. Acquisition reuse is not itself an expiry violation;
preserving origin and enforcing single use are different policies.

The schedule trace audit reconfirmed **48/48** feasible schedules executed
exactly by the criterion, versus **36/48** for the latest-reading baseline.
The other 12 feasible baseline cases produced **26 extras and no misses**.
On the separate 24 infeasible cases, the compiler did not execute; the baseline
had 16 misses and 52 extras. Both policies know the plan and arrivals in advance.
This is the separate fixed-opportunity criterion, not direct validation of
Proposition 1's cooldown model or physical delivered doses.

Values: [age comparison](../../results/isa_review_r13/evidence/recorded_age_comparison.csv),
[all strata](../../results/isa_review_r13/evidence/recorded_strata.csv),
[schedule comparison](../../results/isa_review_r13/evidence/schedule_comparison.csv).
Methods, proof and extraction details: [R13_EVIDENCE.md](R13_EVIDENCE.md).

## 4. Exact selector feasibility

For the saved base generator only, the proof and independently implemented
phase DP establish `[min(1,(2w+1)/9)]^12`. The selector retains the initial
phase and counts `9^12 = 282,429,536,481` equally weighted slack vectors;
the gate's existing `9^11` reduction is a different calculation.

| Width in ticks | Exact feasible vectors / 282,429,536,481 | Exact probability, rounded percent |
|---:|---:|---:|
| 1 | 531,441 | 0.000188168% |
| 2 | 244,140,625 | 0.086443022% |
| 3 | 13,841,287,201 | 4.900793088% |
| 4–8 | 282,429,536,481 | 100% |

All eight exact cells and 96 DP layers agree with the formula. Direct
absolute-time reference-tick matching checked 482 finite parameter cells,
covering 67,890 slack-vector/window evaluations, with zero disagreements.
No new Monte Carlo sample was drawn. The saved observations 0/1,000 at
widths 1 and 2 remain observations, not proof of zero probability.

Values: [exact selector table](../../results/isa_review_r13/evidence/selector_exact.csv),
[direct checks](../../results/isa_review_r13/evidence/selector_direct_checks.csv).

## 5. Separate linear WindowGate implementation

[The proof and results](R13_LINEAR_WINDOW_GATE.md) derive a largest viable
end threshold for each latest request tick. Restart feasibility can use the
largest fresh-viable next tick; reconstruction separately chooses the smallest
viable tick to retain lexicographic optimality. No sorting is required.

The resulting implementation has **expected O(N+K) time and space**, including
validation, deduplication and compact interval output, under unit-cost integer
arithmetic and expected constant-time hashing. This is not a bit-complexity
or adversarial-hashing claim. The existing quadratic compiler is unchanged.

| Comparison | Cases per terminal contract | Disagreements |
|---|---:|---:|
| Exhaustive windows: quadratic compiler and scalar acceptance-word oracle | 181,944 | 0 |
| Seeded small windows: both oracles | 20,000 | 0 |
| Larger windows: quadratic compiler and scalar witness execution | 4,000 | 0 |

All **585 optimization case instances** agreed: 504 saved solutions plus
81 reconstructed R9 cases solved afresh by the existing HiGHS formulation.
All 81 fresh solves resolved. Comparisons include selected lexicographic
schedules and compact witnesses; finite-domain counts can overlap.

All 288 runtime cases completed five paired repetitions (2,880 timed calls).
The new compiler was faster by median in **264/288**. The 24 slower cases
are small pinned obstructions and remain in the results. At the largest
feasible cases (`N=192,K=3072`), it took **1.60–1.82 ms**, versus **398–619 ms**
for the old compiler across four configurations and both contracts. Timings
are machine-specific; the formal recurrence justifies the complexity claim.

Values: [raw timing repeats](../../results/isa_review_r13/linear/timing_repeats.csv),
[case summaries](../../results/isa_review_r13/linear/timing_summary.csv),
[fresh optimization cases](../../results/isa_review_r13/linear/r9_solver_cases.json).
Code: [separate compiler](../../src/aasvr/linear_window_gate.py).
Do not change the complexity bound attached to the old Algorithm 1 without
also integrating the new algorithm and proof. No “first” or universal
priority claim follows from this implementation.

## 6. Verification, preservation and remaining author work

- **640 tests passed**, with 14 existing dependency deprecation warnings;
  focused lint passed. Commands are in [R13_RUN_LOG.md](R13_RUN_LOG.md).
- The root post-run audit rechecked 34 source/input hashes, all seven age/reuse
  summaries directly from the saved requests, exact fractions, 12 clock
  coverage arms and all 2,880 timing observations. See
  [validation_summary.json](../../results/isa_review_r13/validation_summary.json).
- All **950 protected files are unchanged** and no forbidden graphical output
  was found: [integrity record](../../results/isa_review_r13/integrity_check.json).
- [Proposed corrections and figure/table instructions](R13_REVISION_NOTES.md)
  are saved separately. No image, plot or manuscript was created or updated.
- [Human verification and disclosure worksheet](R13_AUTHOR_VERIFICATION.md)
  remains blank where author action is required. Internal derivations,
  agent reviews and numerical checks do not substitute for that approval.

No new physical observations, deployed-controller validation or measured
dosing benefit are established. The next manuscript action, when authorized,
is a focused integration of selected checked results followed by author review
and a final exported-artifact check—not an automatic submission.
