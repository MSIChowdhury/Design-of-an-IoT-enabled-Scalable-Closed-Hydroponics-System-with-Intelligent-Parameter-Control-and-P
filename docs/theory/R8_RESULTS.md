# R8 results-only response

Date: 2026-12-21. The work addresses the supplied third-round review using
existing data and software. **The manuscript, plots and figures are unchanged.**

## Main findings

The paired cooldown test changes the quantitative interpretation of Figure 7.
The same compiled gate matches **903/2,128 targets (42.43%) at 600 seconds**,
compared with **783/2,128 (36.80%) at 608 seconds**. Extras also rise, from
637 to 749. Thus the difference must be reported, while the broad negative
finding remains: most intended indices are still missed. All six original
608-second rows reproduce exactly, and all six nominal-clock arms match every
target. This is software sensitivity under declared sustained demand, not
measured-demand or physical dosing validation.

The completed analytical checks establish the following:

- The proposed sampling-jitter condition is sufficient for equality of
  observation-index supervisor behavior under its explicit assumptions.
  **1,767,840** clock/acceptance/tail comparisons and **16,256** Boolean-versus-
  scalar request checks had **zero disagreements**. There are also 12 exact
  strict/inclusive boundary checks. These overlapping finite checks support
  the proof; they are not independent physical experiments.
- Both NFT timer configurations have **zero positive uniform certificate
  margin**. A separately labelled interior example, `P24,L600,A72` seconds at
  a 16-second nominal interval, admits `epsilon<=4/19` seconds while retaining
  `(p,q,a)=(2,38,4)`. This changes physical requirements and is not a deployment
  recommendation.
- Reclassification of the saved R7 grid confirms **30,510** settings satisfying
  the raw terminal inequalities: **4,904** empty and **25,606** nonempty. Every
  saved optimal witness in the nonempty branch has pending requests after T.
  All **682,500 saved branch labels** agree with the separate predicates. This
  is not another retention-oracle sweep.
- Focused execution confirms that the canonical acceptance endpoint is not
  uniquely necessary, short final runs restrict trailing zeros, and the
  zero-placement-cost condition needs all three inequalities and the phrase
  **at every horizon**. Output inhibition works only for reference subsets;
  concrete cases show that gating and output selection have incomparable
  capabilities for arbitrary schedules.

## Paired recorded-clock outcomes

All rows use the same 121,244 timestamps, `P=32,A=64` seconds and 2,128 nominal
target indices. Each gate's acceptance vector is unchanged between cooldowns.

| Policy | Cooldown (s) | Total requests | Matched | Missed | Extra | Target agreement |
|---|---:|---:|---:|---:|---:|---:|
| Fixed age-zero witness | 600 | 2,141 | 1,022 | 1,106 | 1,119 | 48.03% |
| Fixed age-zero witness | 608 | 2,141 | 886 | 1,242 | 1,255 | 41.64% |
| Age-specific compiled witness | 600 | 1,652 | 903 | 1,225 | 749 | 42.43% |
| Age-specific compiled witness | 608 | 1,420 | 783 | 1,345 | 637 | 36.80% |
| Output selector | 600 | 60 | 60 | 2,068 | 0 | 2.82% |
| Output selector | 608 | 59 | 59 | 2,069 | 0 | 2.77% |

For the compiled witness, switching from 608 to 600 seconds gains 196 target
indices and loses 76, a net gain of 120 (**5.6391 percentage points**). The
request sets also change: 343 requests occur only at 600 seconds and 111 only
at 608. The selector's low agreement reflects its available reference indices
and their phase relative to the nominal target set; it does not establish
general superiority of gating. The full paired event sets are saved, not only
aggregate counts. No statistical or materiality threshold was chosen after
seeing the results.

## Restricted-region solver results

All **192 distinct problems** resolved in all three repetitions: **576/576
comparisons**, comprising 288 feasible and 288 infeasible calls, with **zero
disagreements or unresolved calls**. Both algorithms' feasible witnesses
reproduce their schedules under independent elapsed-time execution, including
the required terminal tail. All intended family labels agree.

This includes the unrestricted baseline and all three restrictive settings,
multiple request blocks, increasing nested widths and both terminal contracts.
The scaling stage took 502.372501 seconds. Per-case medians/ranges and full
case definitions are saved; detailed interpretation is in
[the controller results](R8_CONTROLLER_RESULTS.md). No universal speed claim is
inferred from these designed instances and this single MILP encoding.

## Final verification

All **234 relevant regression tests** passed and targeted lint passed.
The preservation check confirms **535 protected files are byte-identical**,
with no newly added protected files or graphical outputs. The three full-run
manifests' source/input hashes still match, and a separate artifact check
confirms three resolved repetitions per solver case and both witness checks.
See `results/isa_review_r8/{integrity_check,artifact_check}.json` and the raw logs.

## Evidence and revision handoff

| Record | Purpose |
|---|---|
| [Run protocol](R8_RUN_PROTOCOL.md) and [run log](R8_RUN_LOG.md) | Fixed questions, grids, source freezes, exact commands and outcomes |
| [Jitter proof](R8_JITTER_PROOF.md) | Sufficient result, exact margins, zero timers, tail and interpretation limits |
| [Precision/interface note](R8_PRECISION_AND_INTERFACES.md) | Corrected statements, independent examples and proposed engineering architecture |
| [Controller methods](R8_CONTROLLER_METHODS.md) and [results](R8_CONTROLLER_RESULTS.md) | Paired 600/608 runs and restricted-region benchmark design/results |
| [Correction ledger](R8_CORRECTION_LEDGER.md) | Every requested future paper change, without applying it |
| [Figure instructions](R8_FIGURE_INSTRUCTIONS.md) | Exact numerical files, encodings, captions and cautions; no graphics generated |
| [Disclosure/version record](R8_DISCLOSURE_AND_VERSION.md) | Current references already correct; local PDF/version reconciliation; unfinished AI-disclosure templates |
| [Technical audit](R8_TECHNICAL_AUDIT.md) | Independent internal implementation/proof checks and limits |

Numerical results live under `results/isa_review_r8/{jitter,precision,controller}`.
Every stream records its source revision and input/source hashes. The original
R7 results and their negative findings remain intact. The proposed architecture
is conditional; a mandatory deployed interface and physical dosing benefit
remain unestablished. Author-only fields remain blank as instructed.
