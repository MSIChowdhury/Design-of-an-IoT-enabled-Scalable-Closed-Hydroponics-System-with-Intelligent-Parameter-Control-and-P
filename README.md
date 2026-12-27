# Hydroponic Sensor Gating and Fault-to-Actuation Analysis

## Overview

This repository supports an ISA Transactions analytical manuscript on the
request and service limits of sensor gating, grounded in an existing low-cost
closed nutrient film technique (NFT) deployment and public logs. The current
ISA draft is [the theory paper](Paper%20Files/main_theory.pdf), with
[editable source](Paper%20Files/main_theory.tex), a
[blinded PDF](Paper%20Files/main_theory_blinded.pdf) and a
[supplement](Paper%20Files/supplement_theory.pdf). Its scope and remaining
submission limitations are stated below.

The companion [fault-to-actuation audit](Paper%20Files/main_audit.pdf), written
for Biosystems Engineering, remains unchanged. It studies flagged readings,
practical safeguards and the locked LiveGate comparison, including its negative
overall result. The AASVR-R manuscript (`main_aasvr.tex`) and the original root
PDF are historical artifacts and should not be submitted as the current paper.

## When Refusing a Sensor Reading Does Not Stop Dosing Requests: Timer Design for Hydroponic Controllers (ISA Transactions manuscript)

Revision `isa-hydroponic-r18` is current. It recolours the figures with one colour per meaning and changes no
result. The previous revision, r17, clarifies the wording of revision r16 (Proposition 5 as a
sufficient condition, the compiled baseline, Table 1). Revision `isa-hydroponic-r16` corrects the chamber result (5,003 requests coincided
with flagged EC readings, mostly zeros, and not all with an EC of exactly zero), the explanation of the
missed second targets and the limits of several statements. Revision `isa-hydroponic-r15` puts the hydroponic dosing problem first: new title,
abstract and introduction, a table of requests caused by unreliable readings in three hydroponic
systems, reordered results and settings for a hydroponic controller. Propositions, proofs and
saved results are unchanged. Revision `isa-finite-age-r14` added small corrections and a checked
bibliography to revision r13, which integrated the R13 follow-up: the
expected O(N+K) WindowGate with its proof, the conditions for the fixed window
gate, exact selector shares and the separate Mycodo age and schedule counts.
Revision `isa-finite-age-r12` added the Mycodo software study to the
article (introduction, Sec. 9 and Fig. 9, supplement Sec. S12), applies the wording
corrections of the revision package and moves the running-time figure to the
supplement. Revision `isa-finite-age-r11` integrated the R10 results into the
article, the supplement (Secs. S10 and S11) and the figures: the feedback claim is
removed, a fixed window gate is added, the shares of realizable plans are exact,
Proposition 5 is repaired and the jitter lemma moved to Sec. S10. The figures are
written by `scripts/89_isa_panel_figures.py`.

The [R13 results-only follow-up](docs/theory/R13_RESULTS.md) completes the
[R12 review plan](docs/theory/R12_REVIEW_ASSESSMENT.md): fixed-window safeguards
and recorded reset coverage, clarified Mycodo age/schedule counts, exact
selector probabilities and a separate expected O(N+K) compiler. Its bounded
checks have no disagreements; all 585 optimization case instances agree, and
640 repository tests pass. All 950 protected files remain unchanged. The
manuscript, figures and existing quadratic compiler remain R12; proposed
edits and figure instructions are saved separately. Human verification and
author declarations remain pending. Release: `isa-review-r13-results`.

The latest computations are the [Mycodo software study](docs/theory/MYCODO_RESULTS.md):
1,050 controller cases, seven arms using the existing 121,244 timestamps,
72 required-schedule instances and 20 real InfluxDB fixtures. The actual pinned
functions show that a freshly published row can still carry an old acquisition:
Verification produces 121 requests at original age above 360 s on the recorded
clock; reducing row age leaves 99, while origin preservation leaves zero in
this test. All 48 compiler-feasible schedules execute exactly, all 20 database
checks pass, and 541 repository tests pass. This is simulated-hardware software
evidence, not a deployed dosing trial. [Values and future figure ideas](docs/theory/MYCODO_FIGURE_INSTRUCTIONS.md)
are saved. Release: `isa-mycodo-software-study`; integrated in revision r12.

The [separate revision package](docs/theory/ISA_REVISION_PACKAGE/README.md)
turns that completed evidence into proposed replacement text, an engineering
decision guide, six numerical tables with eight compact CSV extracts, a
claim/evidence audit, a reviewer-response draft, three optional figure captions
and an author-verification worksheet. It also corrects remaining overgeneralized
lateness, selector and interpretation wording. Revision r12 uses it in shorter
form. No new experiment was made for this package; human
approval and author declarations remain pending.

The [R10 results-only response](docs/theory/R10_RESULTS.md) underlies revision r11.
Those computations changed no paper or image; revision r11 did that.
The fair comparison changes the interpretation: a predetermined gate with the
same lateness allowance serves the same 2,136 of 2,790 targets as the elapsed
gate at 64 seconds, with 13 extras each. This is 76.56% overall and 99.12%
among sample-covered targets; the data do not demonstrate a feedback advantage.
The package also contains repaired target-assignment/sampling arguments,
62,344 synthetic checks, local theorem coverage (1,918 certified transitions,
all served), and exact probabilities for all 104 synthetic-model cells.
[Correction instructions](docs/theory/R10_CORRECTION_LEDGER.md),
[figure ideas and data paths](docs/theory/R10_FIGURE_INSTRUCTIONS.md) and
[the run log](docs/theory/R10_RUN_LOG.md) are the basis of revision r11.
Human proof approval and author declarations remain outstanding. Release:
`isa-review-r10-results`; numerical artifacts: `results/isa_review_r10/`.

The [R8 results-only response](docs/theory/R8_RESULTS.md) addresses the supplied
third-round review. The paired cooldown test changes recorded-clock agreement
from 783/2,128 at 608 seconds to 903/2,128 at 600 seconds, while extras rise
from 637 to 749. All 1,767,840 jitter-conformance checks and 576 restricted-region
solver comparisons agree with their models; 234 regression tests pass.
Revision `isa-finite-age-r9` rebuilt the evaluation around three
new software experiments ([protocol](docs/theory/R9_EVALUATION_PROTOCOL.md),
[results](docs/theory/R9_RESULTS.md), `scripts/98`--`99`, `results/isa_eval_r9*/`) and added an
elapsed-time gate (`src/aasvr/elapsed_gate.py`). Revision `isa-finite-age-r8` integrated these results into the manuscript, its
clock figure and supplement Sec. S10 (jitter lemma, interface table, paired
cooldowns, restricted-region solver comparison). The edits follow the
[correction ledger](docs/theory/R8_CORRECTION_LEDGER.md) and
[figure instructions](docs/theory/R8_FIGURE_INSTRUCTIONS.md); commands are in
the [run log](docs/theory/R8_RUN_LOG.md). This does not establish physical benefit.

The separate [r7 computational response](docs/theory/R7_RESULTS.md) is complete:
finite-age guaranteed retention (682,500 checked cells), source-age endpoints
(3,480,750 schedules per terminal contract), and 312 independent MILP comparisons
all agree with the stated software models. Recorded-clock sensitivity remains
negative. Revision `isa-finite-age-r7` integrates these results into the
manuscript and its figures; the edits follow the [correction ledger](docs/theory/R7_CORRECTION_LEDGER.md) and
[figure instructions](docs/theory/R7_FIGURE_INSTRUCTIONS.md). Numerical artifacts
are under `results/isa_review_r7/`, with source-frozen commands and limitations
in [the run log](docs/theory/R7_RUN_LOG.md).

The ISA-targeted manuscript is *When Refusing a Sensor Reading Does Not Stop Dosing Requests: Timer Design for Hydroponic Controllers* (titled *Which Dosing Schedules Can a Measurement Gate Realize?* from r11 to r14 and *Request-Schedule Realizability under Measurement Gating, Source Expiry and Dosing Timers* up to r9). Revision `isa-finite-age-r7` adds the r7 results (finite-age guaranteed request count, expected O(N+K^2) WindowGate bound, the gap rule for source ages up to the persistence, the integer-program comparison and the negative recorded-clock result, with a redrawn count figure and a clock-sensitivity figure). Revision `isa-finite-age-r6` integrated the r6 results into the article: zero persistence and two terminal contracts, the largest admissible source age, finite-age WindowGate, exhaustive software verification, the sampling audit of the logs, nine added references and five analytical figures (`scripts/89_isa_panel_figures.py` writes them from `results/isa_panel_r6/analytical/` and `results/isa_review_r7/`). No new physical experiment was run. Earlier revisions remain available: `isa-source-expiry-r5` (finite-age block characterization), `isa-request-windows-r4` (presentation), `isa-request-windows-r3` (zero-age windows), `isa-request-frontier-r2` (reviewed article), `isa-request-frontier-r1` (count derivation), and `isa-theory-r2`.

| Item | Location |
|---|---|
| Manuscript, blinded copy, supplement, title page | `Paper Files/main_theory.pdf`, `main_theory_blinded.pdf`, `supplement_theory.pdf`, `title_page_theory.pdf` |
| Finite-age proofs and scope | `docs/theory/HELD_SOURCE_CANDIDATE.md`, `R7_RETENTION_THEORY.md`, `R7_ALGORITHM_AND_AGE.md`; R8 precision/jitter notes |
| Historical immediate-expiry proofs | `docs/theory/REQUEST_WINDOWS.md`, `docs/theory/COMMAND_FRONTIER.md` |
| Mycodo software study, values and future figures | `docs/theory/MYCODO_RESULTS.md`, `MYCODO_RUN_LOG.md`, `MYCODO_FIGURE_INSTRUCTIONS.md`; `results/mycodo_study/` |
| Latest results-only review response and future edits | `docs/theory/R10_RESULTS.md`, `R10_CORRECTION_LEDGER.md`, `R10_FIGURE_INSTRUCTIONS.md`, `R10_AUTHOR_REVIEW.md` |
| Earlier review response and claim audit | `docs/theory/R7_RESULTS.md`, `R7_LITERATURE_AND_CLAIMS.md`, `R8_CORRECTION_LEDGER.md` |
| Reference software and functional tests | `src/aasvr/finite_age_windows.py`, `finite_age_retention.py`; corresponding tests under `tests/` |
| Author-review cover letter and upload bundle | `Paper Files/cover_letter_theory.md`; `Paper Files/literati_upload_r5.zip` (local package, not a verified remote upload) |
| Earlier propositions and implementation | `docs/theory/THEORY.md` (historical), article/supplement (corrected), `src/aasvr/gate_theory.py`, `tests/test_gate_theory.py` |
| Stage 1: protocol, results, scripts | `docs/theory/PROTOCOL.md`, `docs/theory/RESULTS.md`, `scripts/77_gate_theory.py` to `scripts/79_gate_theory_report.py`, `results/theory/` |
| Stage 2: protocol, results, scripts | `docs/theory/PROTOCOL_V2.md`, `docs/theory/RESULTS_V2.md`, `scripts/80_gate_replay.py`, `scripts/81_gate_replay_report.py`, `results/theory_v2/` |
| Exploratory follow-up after review | `docs/theory/RESULTS_V2_FOLLOWUP.md`, `scripts/83_gate_replay_followup.py`, `scripts/84_gate_replay_followup_report.py`, `results/theory_v2_followup/` |
| Tables and figures of the manuscript | `Paper Files/tables_theory/`, `Paper Files/figure/theory/` |
| Controller source of the system | `Code Files/Controller Firmware/` |

`make paper-theory` builds the PDFs without running research analyses. The
chamber and greenhouse data are third-party and are not redistributed;
`docs/multisite/` documents their sources. `make gate-theory` reruns historical
research analyses. Report script 84 also bootstraps, and script 81 regenerates
tables that received later corrections. The current Mycodo study authorization
covers its separate software results and documentation; it does not authorize
overwriting these frozen artifacts or rebuilding the paper and graphics.

The [finite-age proof](docs/theory/HELD_SOURCE_CANDIDATE.md) gives an exact
request-block condition, an acceptance-interval construction and the boundary
`q >= max(p,a)+1`, where `a=floor(A/Delta)`. Two schedules with the same gap
multiset can differ in feasibility because a retained source forces a request.
The result assumes regular sampling, empty initialization and sustained demand.
The historical [window algorithm](docs/theory/REQUEST_WINDOWS.md) and
[count bound](docs/theory/COMMAND_FRONTIER.md) treated immediate expiry.
Positive-age window selection is now implemented in
`src/aasvr/finite_age_windows.py`, and finite-horizon exact-reference retention
in `src/aasvr/finite_age_retention.py`. Joint window-and-budget optimization is
not solved. Equal maximum counts do not imply equal feasible schedule sets.

The compiler and count implementation have functional and exhaustive bounded
checks, documented in the revision-specific run logs. They have not been
deployed; R7 and R8 use recorded timestamps with declared sustained demand for
software sensitivity checks. The NFT nominal settings remain in the region
without additional schedule restrictions. The chamber's positive source age
is an analytical replay setting, not a documented installed expiry mechanism.
These substitutions and worked examples do not establish physical benefit,
crop deadlines or immutable hardware.

Run only the focused software checks, without research pipelines:

```bash
docker compose run --rm project-shell pytest -q -p no:cacheprovider tests/test_window_gate.py
```

Example API usage:

```python
from aasvr.finite_age_windows import realize_requests, window_gate

realize_requests(2, 4, 20, [2, 6, 12, 16], age=6)  # [(0, 0), (10, 10)]
realize_requests(2, 4, 20, [2, 8, 12, 16], age=6)  # None: forced request at 6
window_gate(2, 1, 11, [{2}, {3}, {7}, {9, 10, 11}])
# ([2, 3, 7, 11], [(0, 3), (5, 7), (9, 11)])
```

The [publication-focused review](docs/theory/ISA_PUBLICATION_REVIEW.md) of
`isa-request-frontier-r1` led to the [completed structural revision](docs/theory/ISA_REVISION_R2.md).
That revision led with realizability and stated exact-time service as an
analytical compatibility contract, not a demonstrated crop requirement. The
retrospective framework and full results are preserved in supplement S6–S8.
All six review findings are addressed, but journal-level significance remains
an editorial question. The package is an author-review draft, not submitted or
declared submission-ready. Full author contact details, CRediT, funding,
acknowledgements and submission declarations remain to be confirmed.

The subsequent [full ISA-style referee review](docs/theory/FULL_ISA_REFEREE_REVIEW_R2.md)
assesses the fixed `isa-request-frontier-r2` package. Its mathematics and
evidence passes recommend minor corrections within their remits, while the
publication-level recommendation is **reject the current regular article**
because a consequential engineering use of the exact-time contract remains
unestablished. It records specific correctable statements and distinguishes
them from that significance limitation. This is an internal AI-assisted
assessment, not a journal decision. Its fixed revision remains available.

The [R3 response](docs/theory/ISA_REVISION_R3.md) records the earlier corrections.
The [R5 response](docs/theory/ISA_REVISION_R5.md) maps all six issue groups
in the author's quoted review to the finite-age extension, software, corrected
evidence statements and remaining limits. Author-only fields are intentionally
blank at the author's request. The WindowGate name is retained. Later R6
integration records document Literati synchronization; R8 does not inspect or
change that remote copy. Local and remotely reviewed versions should be
reconciled before the next paper edit. No new physical measurements have been
collected and no submission has been made. Priority and ISA-level significance
remain review questions.

## Authors

- MD Sameer Iqbal Chowdhury (corresponding author, vsj23@txstate.edu) - Department of Computer Science, Texas State University, USA
- Mikdam-Al-Maad Ronoue - Department of Robotics and Mechatronics Engineering, University of Dhaka, Bangladesh

## Supervisors

- Dr. Lafifa Jamal - Department of Robotics and Mechatronics Engineering, University of Dhaka, Bangladesh
- Dr. Md Asaduzzaman - Department of Agriculture and Food Technology, Kyoto University of Advanced Sciences

## Current Research Focus

1. A fault inventory and executable-command replay of the 30-day experiment-2 sensor log.
2. Explicit separation of impossible values, heuristic spike flags, full-scale readings, and poor temperature regulation.
3. A frozen retrospective LiveGate comparison, with shared downstream control and validation-selected operating points.
4. A separately labelled follow-up with simple run-length and physical-bound rejection baselines, paired day-cluster intervals, and sensor-wise results.
5. Public measured sensor and harvest data, reproducible Docker workflows, and a synthetic stand-in used only for smoke tests.

Historical AASVR and external benchmark workflows remain available below. The
`hydro_exp1` identifiers and `--hydro-exp1` options are retained for compatibility:
the file `Hydroponics Data First Trial.csv` actually contains **experiment 2**
(27 February--28 March 2024), not the first growing season.

## Reproducible Workflow

Run the current audit and follow-up through Docker (the user flag keeps generated
files editable by the workspace owner):

```bash
docker compose run --rm --user "$(id -u):$(id -g)" project-shell python scripts/02_prepare_datasets.py --hydro-exp1
docker compose run --rm --user "$(id -u):$(id -g)" project-shell make audit-results
docker compose run --rm --user "$(id -u):$(id -g)" project-shell make livegate-followup
docker compose run --rm --user "$(id -u):$(id -g)" project-shell make test manuscript-check
make paper-docker
```

`make paper-docker` is a host launcher for the pinned TeX container; it builds
both current PDFs. `make paper` can instead be run inside a TeX-capable container.
After building, run `make manuscript-pdf-check` in a container with Python and
Poppler (`pdftotext`); this strict check requires both PDFs. Source checks report
explicitly when PDF inspection was skipped. `make paper-legacy` builds the
superseded AASVR package only.

The original [LiveGate protocol](docs/livegate/PROTOCOL.md) and
[locked results](docs/livegate/RESULTS.md) remain separate from the
[follow-up protocol](docs/livegate/FOLLOWUP_PROTOCOL.md) and
[follow-up results](docs/livegate/FOLLOWUP_RESULTS.md). No replay establishes
actual actuator execution, avoided physical damage, or a causal crop benefit.

The continuing [research audit](docs/research/STATE.md) records file coverage,
source hashes, literature access, hypotheses, skeptical review, and the
[claim-to-evidence map](docs/research/CLAIMS.md). A separately declared whole-log
timing sensitivity falsified a broad zero-pH-flag prediction: range plus
persistence produced 0--3 flagged pH commands across the complete grid, while
EC remained at zero. The original setting still reproduces exactly. Run:

```bash
docker compose run --rm --user "$(id -u):$(id -g)" project-shell python scripts/71_research_inventory.py
docker compose run --rm --user "$(id -u):$(id -g)" project-shell python scripts/72_reproduce_audit.py
docker compose run --rm --user "$(id -u):$(id -g)" project-shell python scripts/73_audit_sensitivity.py --stage pilot
docker compose run --rm --user "$(id -u):$(id -g)" project-shell python scripts/73_audit_sensitivity.py --stage full
docker compose run --rm --user "$(id -u):$(id -g)" project-shell python scripts/74_profile_research_assets.py
docker compose run --rm --user "$(id -u):$(id -g)" -e OMP_NUM_THREADS=1 -e OPENBLAS_NUM_THREADS=1 -e MKL_NUM_THREADS=1 project-shell python scripts/75_reproduce_controlled.py
```

These are retrospective reproduction and robustness checks. The alternative
local `data/Actual/feeds.csv` contains the same observations after timestamp and
header normalization and supplies no independent validation. The research goal
remains active until its remaining inspection and evidence requirements pass.

The controlled rerun reproduced all 11 comparison CSVs while preserving the
locked artifacts. The audit's legacy comparator is an approximate sensing-gate
proxy: it omits the original alpha actuation bands and estimates unavailable
parameters. Applying the documented pH/EC cooldown to cooling and CO2 is a
shared replay assumption. These counts do not recover verified firmware commands.

To run the broader historical pipeline:

```bash
docker compose run --rm project-shell make real
```

Prepare absence-safe templates and status tables for the remaining deployment
evidence limitations:

```bash
docker compose run --rm project-shell make optional-evidence
docker compose run --rm project-shell make water-calibration
docker compose run --rm project-shell make revision-artifacts JOBS=8
```

These commands define the future actuator-state log, independent reference
measurement, and water-level calibration schemas. If the optional local CSV files
are absent, they write explicit status outputs and leave the current benchmark
unchanged.
The revision-artifacts target also writes the historical manuscript's evidence-status
table and AASVR-R replay operating-tradeoff table/figure. Actuator conclusions
remain replay-only unless an independent command/state export is supplied through
the optional evidence schema.

If controller, relay, dashboard, or ThingSpeak exports contain real actuator
command/state records, normalize them before running optional-evidence:

```bash
docker compose run --rm project-shell make reconstruct-actuator-log SOURCE=/path/to/controller_export.csv
docker compose run --rm project-shell make optional-evidence
```

The reconstruction utility requires timestamp, actuator identity, commanded
state, measured or relay-observed state, target sensor, and expected process
direction. It is intentionally not a threshold-crossing detector; commands
should not be inferred from the hydroponic sensor values being evaluated.

Generate the external benchmark acquisition notes and subset protocol without downloading large archives:

```bash
docker compose run --rm project-shell make subset-protocol
```

The locally available hydroponic feed is expected at:

```text
data/raw/hydroponic/Hydroponics Data First Trial.csv
```

Optional local evidence files can be added next to the feed as
`actuator_state_log.csv`, `reference_measurements.csv`, and
`water_level_calibration.csv`.

The measured hydroponic log and author-approved harvest sheets are tracked and
public in this repository. Large generated outputs and raw third-party benchmark
files remain ignored; place external files under their configured
`data/raw/<dataset>/` directories. The [synthetic stand-in](data/standin/README.md)
is for code-level smoke tests only and is never used for reported results.

Run the exhaustive hydroponic stress-test protocol in shards. The `mini` profile
is a smoke test; the `exhaustive` profile defines the historical full factorial
stress-test protocol, which is not the current audit paper's evidence base:

```bash
docker compose run --rm project-shell make exhaustive-mini
docker compose run --rm project-shell make exhaustive-grid
docker compose run --rm project-shell python scripts/27_run_exhaustive_benchmark.py \
  --profile exhaustive --split test --shard-index 0 --shard-count 32
docker compose run --rm project-shell python scripts/29_aggregate_exhaustive_results.py \
  --profile exhaustive --split test
docker compose run --rm project-shell make exhaustive-full-attached EXHAUSTIVE_SHARDS=4096 EXHAUSTIVE_PARALLEL=8
```

The exhaustive profile spans the six primary hydroponic sensors, fourteen fault
classes, four magnitude levels, eight durations, and 50 disjoint insertion
windows per cell for each tune/validation/test split. It produces 403,200
trial descriptors before method expansion and is intentionally shardable so it
can run on a workstation or cluster without changing the protocol.

Large public archives are not downloaded by default. The historical external-benchmark workflow uses the `paper` profile, which documents fixed subset rules for cross-domain validation. These external results are not part of the current audit paper. SKAB is compact enough to clone directly; MetroPT-3 is manageable but still downloaded only when requested. Full TEP/WUR archive download remains an explicit opt-in through `scripts/download_datasets.py --profile full --download`.

## Historical AASVR and External Benchmarks

The superseded AASVR-R manuscript used the synthetic-fault benchmark of the same
experiment-2 log, under historical `hydro_exp1` filenames. Its results remain in
`results/tables/` and `Paper Files/main_aasvr.tex` for reproducibility. Current
audit inputs are `results/tables/deployment_audit.csv`, the locked
`results/metrics/livegate/` outputs, and the separate
`results/metrics/livegate_followup/` outputs.

These results are synthetic-fault benchmark results, not agronomic causality
claims. Crop-yield and dashboard material are retained only as deployment context.
The optional agronomic linkage pipeline uses the per-plant harvest sheet at
`data/raw/hydroponic/Agronomic Data.csv`; for a normalized replacement, generate the template with
`python scripts/22_prepare_agronomic.py --write-template` or copy
`configs/templates/agronomic_harvest_template.csv`.

The current public external benchmark path also supports the HAI `21.03/test1` paper subset. Native HAI attack labels are timestamp-level, so the headline HAI table uses a timestamp-level multivariate score: a timestamp is flagged when at least 30% of sensor streams reject/alert. In the latest local run, AASVR had the highest HAI balanced accuracy among implemented methods, but the result should be framed as cross-domain stress testing rather than a dominance claim.

The SKAB public process-loop benchmark is now supported as the primary easy-access external dataset. Native SKAB labels are also timestamp-level, so the same 30% multivariate aggregation rule is used for the headline comparison. In the latest local run, AASVR had the highest SKAB balanced accuracy among implemented methods, with high recall and a high false-positive rate that should be discussed as a sensitivity/specificity tradeoff.

For native timestamp-label datasets, the pipeline also reports an aggregation-threshold sensitivity analysis. The fixed 30% rule remains the headline protocol, while the sensitivity table shows how recall, specificity, false-positive rate, and balanced accuracy change when the required fraction of rejecting/alerting sensor streams is varied.

## Acknowledgements

We gratefully acknowledge the financial support provided
by the ICT Division under the Ministry of Communications
and Information Technology, People's Republic of Bangladesh. This research was fully funded
under the ICT Innovation Fund arranged by the ICT Division.

### Retrospective authorization reanalysis

A separate compact benchmark uses temporally disjoint source windows, a fixed
surrogate-reference controller, event matching, elapsed-time lockouts, explicit
estimate age, validation-selected coverage targets, and source-day clustered
uncertainty. It includes all six primary channels and audits legacy AASVR-R
recovery without replacing the historical manuscript tables.

```bash
docker compose run --rm -T project-shell make replay-reanalysis
```

See [the protocol](docs/reanalysis/PROTOCOL.md) for metric definitions, controls,
selection rules, limitations, and output paths.

### Decision-preserving telemetry feasibility

The separate telemetry study compares full, periodic, send-on-change,
threshold-plus-heartbeat, edge-command-event, and controller-state-snapshot
reporting. It uses complete chronological validation/evaluation blocks, causal
16-second controller ticks, simulated network impairments, common freshness and
cooldown contracts, locked selection constraints, and a measured two-process
UDP loopback probe.

```bash
docker compose run --rm -T project-shell make telemetry-feasibility
```

See [protocol](docs/telemetry/PROTOCOL.md) and [results](docs/telemetry/RESULTS.md).
Communication fidelity does not imply measured plant-control improvement.

### Reliable command-event delivery

The follow-up adds bounded retries, original command expiry, cancellation revisions,
idempotent output, and impaired receipt ACKs. It compares variants without ACKs
or cancellation using the original coverage/error requirements and counts traffic
in both directions. Existing telemetry results are preserved.

```bash
docker compose run --rm -T project-shell make reliable-events
```

See [protocol](docs/reliable_events/PROTOCOL.md) and
[results](docs/reliable_events/RESULTS.md). This is retrospective computational
fidelity evidence, not a measured actuator-response or physical safety claim.

### Frozen command-delivery challenge

Run the fixed candidate against same-receiver plain repetition and an acknowledged
variant, using new network seeds, outage phases, correlated loss, clock offsets,
and restart challenges. The launcher also executes historical windows through
real UDP sockets in two separate Docker containers with a delay/loss relay:

```bash
scripts/48_run_delivery_challenge.sh
```

Settings are frozen before execution; the existing sensor periods remain
retrospectively reused. See the [protocol](docs/delivery_challenge/PROTOCOL.md)
and [generated results](docs/delivery_challenge/RESULTS.md). Outputs are written
to `results/metrics/delivery_challenge/` and `results/figures/delivery_challenge/`.
The launcher removes its own receiver container when finished.
Read the [assessment](docs/delivery_challenge/ASSESSMENT.md) for the publication
implications, including restart/clock failures that coverage metrics alone miss.

### Durable recovery-contract version

Run a separate recovery-aware receiver with durable output reservations,
clock-uncertainty checks, fresh-evidence recovery, and explicit blocking of
unknown execution outcomes:

```bash
docker compose run --rm -T project-shell make recovery-contract
```

This runs a three-policy historical comparison on new fault schedules, actual
SIGKILL/reopen tests against disk-backed SQLite journals, and a generated report.
See the [contract and assumptions](docs/recovery_contract/PROTOCOL.md) and
[results](docs/recovery_contract/RESULTS.md). Structural correctness is reported
separately from lost availability and additional heartbeat traffic. No physical
exactly-once guarantee or automatic reset of uncertain execution is claimed.
The [assessment](docs/recovery_contract/ASSESSMENT.md) explains the substantial
availability/traffic costs and the failure outside the declared clock bound.

### Timing feasibility and component isolation

Run the fixed-clock component ablations and deadline-aware output scheduling
study, including per-command admissible intervals and missed-command explanations:

```bash
docker compose run --rm -T project-shell make timing-feasibility
```

The study preserves 16-second sensing and packet intake, varies assumed clock
bounds explicitly, and selects no deployment setting. See the
[protocol](docs/timing_feasibility/PROTOCOL.md) and
[results](docs/timing_feasibility/RESULTS.md). Compressed command ledgers, paired
intervals, selected timelines, and the empirical frontier are generated under
`results/metrics/timing_feasibility/` and `results/figures/timing_feasibility/`.
Clock bounds remain sensitivity assumptions until independently measured.
Read the [assessment](docs/timing_feasibility/ASSESSMENT.md) for the isolated
persistence cost, recovered scheduling opportunities, and remaining infeasibility.

### Instrumented local execution with a mock actuator

Run the local, three-container timing and actual process-crash experiment, then
replay its measured traces through five fixed receiver/scheduling candidates:

```bash
scripts/58_run_instrumented_execution.sh
```

The host launcher executes all collection and analysis inside Docker and removes
its own containers afterward. See the [frozen protocol](docs/instrumented_execution/PROTOCOL.md)
and [results](docs/instrumented_execution/RESULTS.md). Raw timing records, journals,
source-day intervals, and replay command ledgers remain local under
`results/metrics/instrumented_execution/`. Independent mock-output lookup distinguishes
lost acknowledgments from absent recorded effects; unresolved outcomes remain blocked.
Same-host clocks and short repeated traces do not establish independent-device clock
accuracy, worst-case timing, physical actuation, or closed-loop safety.

### Bounded reconciliation after uncertain execution

Use the existing instrumented-execution measurements to compare the blocking
receiver with terminal-evidence recovery, without retuning the controller:

```bash
scripts/62_run_reconciliation.sh
```

Run the instrumented-execution launcher first if its local measurements are absent.
The reconciliation launcher freezes inputs, runs real UDP and process-kill cases
inside Docker, reproduces every prior baseline row, and evaluates available,
delayed, unavailable, mismatched, and contradictory lookup evidence. Read the
[contract](docs/reconciliation/PROTOCOL.md) and [results](docs/reconciliation/RESULTS.md).
The mock supports permanent cancellation tombstones so a delayed old command
cannot execute after cancellation. Not-found or exhausted lookup attempts never
restore authority; confirmed completion preserves cooldown and requires new
measurement evidence. Physical actuators must provide a defensible execution/fencing
interface before this software contract can be claimed for deployed pumps.
