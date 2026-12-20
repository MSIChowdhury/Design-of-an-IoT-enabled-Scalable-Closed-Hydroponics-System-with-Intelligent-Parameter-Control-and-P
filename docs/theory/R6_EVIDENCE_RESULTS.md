# R6 existing-data evidence results

Executed `scripts/86_isa_panel_evidence.py` in Docker after source freeze
`b90f61e`, under `R6_RUN_PROTOCOL.md` and `R6_EVIDENCE_METHODS.md`. The command
completed successfully. No controller replay, fit, plot or manuscript update
was performed. Numerical source tables are in `results/isa_panel_r6/evidence/`;
`manifest.json` records file hashes and software versions, and
`results/isa_panel_r6/evidence_stdout.txt` records the command output.

The subsequent internal audit found that the chamber provenance row also cited
the NFT firmware README. The exporter was corrected at `53f90b3` and rerun into
`results/isa_panel_r6/evidence_v2/`, preserving the original directory. Seven CSVs
are byte-identical and the eighth differs only in the chamber's source anchors;
all numerical values are unchanged. Use `evidence_v2` for future reuse.
`evidence_correction_check.json` records the comparison.

## What was saved

Eight CSVs: 22 raw/sorted clock summaries, 55 fixed interval bins, 222 demand-run
summaries, 11 source-availability rows, 140 chamber parsing rows, seven frozen
result-ledger rows, three parameter-provenance rows and three optional-evidence
status rows. The 222 demand summaries cover five NFT channels and 32 chamber
channels, each with two value filters and three clock-fragment definitions.
Six greenhouse compartments have timing summaries only, because their dosing
rules are not established.

## Sampling result

| Record | Rows | Exactly nominal adjacent intervals | Within 1 s of nominal | Gaps > twice nominal | Positive elapsed interval time in those gaps |
|---|---:|---:|---:|---:|---:|
| NFT, nominal 16 s | 121,244 | 76,543 / 121,243 (63.1319%) | 111,737 / 121,243 (92.1595%) | 338 | 23.4121% |
| Chamber T1, nominal 10 s | 183,581 | 99.3915% | 99.9831% | 18 | 21.1470% |
| Chamber T2, nominal 10 s | 245,577 | 98.7894% | 99.9524% | 69 | 4.5820% |
| Chamber T3, nominal 10 s | 277,844 | 96.0596% | 99.8686% | 16 | 5.3738% |
| Chamber T4, nominal 10 s | 219,823 | 94.9314% | 99.7730% | 12 | 13.2233% |
| Each of six greenhouse compartments, nominal 300 s | 47,809 | 0% | 100% | 0 | 0% |

The NFT span is 2,544,419 s, with median interval 16 s, p95 19 s, p99 26 s
and maximum 32,295 s. There were no invalid, duplicate or backward NFT timestamps.
Chamber T1 contains one duplicate adjacent timestamp; no backward or invalid
parsed timestamps were found. Raw-file-order and sorted-order counts agree.
The greenhouse source encodes time in decimal Excel days, producing intervals
near 299.808/300.672 s rather than exactly 300 s; exact equality is therefore
not a meaningful claim of ideal measurement-clock regularity for that source.

These new >2-interval gap figures must not replace the frozen >120 s / >100 s
figures silently: the thresholds and denominators are explicitly different.

## Sustained-demand result and its important limitation

In the NFT record, **none** of the five controlled channels has an observed
same-direction demand fragment spanning `(p+q)*Delta = 640 s` when every adjacent
interval must be exactly 16 s. The maximum such fragment spans are 96 s for pH
and EC, 128 s for air/water temperature, and 112 s for CO2. This remains zero
under the stricter unflagged-value filter.

The relaxed clock summaries do contain longer runs. For the all-finite values,
the fraction of all 121,244 rows lying inside runs meeting both the sample and
elapsed-span thresholds is:

| Channel | Strict 16 s clock | Within 1 s clock | Positive intervals no greater than 32 s |
|---|---:|---:|---:|
| pH | 0% | 2.5478% | 10.1457% |
| EC | 0% | 5.0526% | 16.0998% |
| Air temperature | 0% | 19.5061% | 96.0262% |
| Water temperature | 0% | 15.9645% | 81.8342% |
| CO2 | 0% | 1.7931% | 6.2131% |

These fractions include the priming rows of qualifying runs; they are not
matured-demand occupancy, requests, healthy-state fractions, or physical dosing
benefits. Thresholds use 41 samples and at least 640 s for the NFT, and four
samples and at least 30 s for the chamber. Runs break at demand changes,
ineligible/missing readings, duplicates and the declared clock break. No gap is
interpolated and no elapsed time after a run's final sample is assigned to it.

**Implication for the future manuscript:** nominal `(p,q,a)` substitutions remain
analytical examples. The real NFT log does not establish that the theorem's exact
clock assumptions apply over long demand episodes. The relaxed counts describe
sampling sensitivity but cannot validate the regular-clock theorem or silently
justify a jitter-robust guarantee. They also do not establish empty initial state,
a mandatory acceptance-only interface or a required request schedule.

## Frozen results reconciled without rerunning them

- Requests during injected freezes outside the old sufficient timing rule:
  **114,250 / 116,901 = 97.7323%**.
- Held sources involved in those cases: **70,629 / 116,901 = 60.4178%**.
- Newly accepted repeats only: **43,621 / 116,901 = 37.3145%**.
- Inside the old sufficient rule: **0 / 16,359** cases with a request.
- Loss-transfer prediction: **67 / 84 = 79.7619%**, below the fixed 80% criterion
  (at least 68 passing pairs). Failure retained.
- EC primary identification criterion: **0 / 8**, so NO-GO retained. **1 / 8**
  has any RMSE improvement versus Hold, a distinct and weaker endpoint. The
  primary criterion requires at least 20 starts, at least 20% reduction versus
  Hold, and an RMSE below the drift baseline; the original global GO rule also
  required sufficient positive-gain lines.

All of these are prior outcomes extracted from frozen CSVs. The new source-age
construction was not evaluated by those experiments. Public chamber pH remains
an unverified rule; aggregate old counts include that replay arm as originally
reported.

## Provenance and absent evidence

The NFT persistence/finite-age settings are replay choices. The 600 s pH/EC
lockout is author-confirmed for experiment 2, whereas the same lockout for
cooling/CO2 is a replay assumption. Chamber `q=1` encodes no cooldown; `a=4`
is a replay source-age choice. These are not all deployed settings.

The optional actuator-state log, independent reference-measurement file and
water-level calibration file are all absent. No physical dose-volume or
closed-loop-effect claim is enabled by this computation. The bounded external
search is recorded separately in `R6_BINDING_CASE_SEARCH.md`; it did not close
panel T01's requirement for a documented binding application.

## Verification performed

The three focused evidence tests passed in Docker and targeted Ruff passed.
After the run, independent direct parsing of the public NFT CSV reproduced the
76,543, 111,737 and 338 interval counts and their 121,243 denominator. All 222
summary rows passed denominator, nested-threshold and elapsed-time consistency
checks. NFT/chamber sample counts agree with the frozen sampling table, and the
freeze ledger agrees with the previously saved JSON totals. No output CSV was
edited by hand.

The future edits remain pending because the user requested results only. No
panel row should be marked manuscript-done on the strength of this report.
