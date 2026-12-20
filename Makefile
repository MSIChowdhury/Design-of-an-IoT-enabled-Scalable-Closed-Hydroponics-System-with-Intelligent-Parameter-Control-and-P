.PHONY: test smoke prepare evaluate figures manuscript-check paper real all stats paper-sensitivity paper-revision-stats revision-artifacts subset-protocol agronomic optional-evidence reconstruct-actuator-log water-calibration exhaustive-mini exhaustive-grid exhaustive-test exhaustive-aggregate exhaustive-sweep-mini exhaustive-full-attached

PYTHON ?= python
TEX_IMAGE ?= texlive/texlive@sha256:2895fb163c63e5e0276a543b1ca89884cce86cb004b1c5e6b061f5c82709bd73
JOBS ?= 1
EXHAUSTIVE_SHARDS ?= 4096
EXHAUSTIVE_PARALLEL ?= 8
EXHAUSTIVE_SPLITS ?= tune validation test

test:
	$(PYTHON) -m pytest -q

smoke:
	$(PYTHON) scripts/run_all.py --toy

prepare:
	$(PYTHON) scripts/01_validate_data_layout.py
	$(PYTHON) scripts/02_prepare_datasets.py --toy

evaluate:
	$(PYTHON) scripts/04_run_methods.py --toy
	$(PYTHON) scripts/05_inject_faults.py --toy
	$(PYTHON) scripts/06_compute_metrics.py --toy

figures:
	$(PYTHON) scripts/07_make_tables.py --toy
	$(PYTHON) scripts/08_make_figures.py --toy

stats:
	$(PYTHON) scripts/10_run_ablation.py --hydro-exp1
	$(PYTHON) scripts/11_statistical_analysis.py --hydro-exp1

paper-sensitivity:
	$(PYTHON) scripts/17_tuning_sensitivity.py --hydro-exp1
	$(PYTHON) scripts/07_make_tables.py --hydro-exp1
	$(PYTHON) scripts/08_make_figures.py --hydro-exp1

paper-revision-stats:
	$(PYTHON) scripts/06_compute_metrics.py --hydro-exp1
	$(PYTHON) scripts/10_run_ablation.py --hydro-exp1
	$(PYTHON) scripts/11_statistical_analysis.py --hydro-exp1
	$(PYTHON) scripts/16_component_contribution.py --hydro-exp1
	$(PYTHON) scripts/17_tuning_sensitivity.py --hydro-exp1
	$(PYTHON) scripts/35_revision_artifacts.py --hydro-exp1 --jobs $(JOBS)
	$(PYTHON) scripts/07_make_tables.py --hydro-exp1
	$(PYTHON) scripts/08_make_figures.py --hydro-exp1

revision-artifacts:
	$(PYTHON) scripts/35_revision_artifacts.py --hydro-exp1 --jobs $(JOBS)

subset-protocol:
	$(PYTHON) scripts/download_datasets.py --all --profile paper
	$(PYTHON) scripts/12_make_subset_protocol.py --profile paper

agronomic:
	$(PYTHON) scripts/22_prepare_agronomic.py
	$(PYTHON) scripts/23_agronomic_linkage.py
	$(PYTHON) scripts/07_make_tables.py --hydro-exp1
	$(PYTHON) scripts/08_make_figures.py --hydro-exp1

optional-evidence:
	$(PYTHON) scripts/24_prepare_optional_evidence.py --write-templates --hydro-exp1

reconstruct-actuator-log:
	@test -n "$(SOURCE)" || (echo "Set SOURCE=/path/to/controller_export.csv"; exit 1)
	$(PYTHON) scripts/34_reconstruct_actuator_log.py --source "$(SOURCE)" $(if $(ALLOW_COMMANDED_AS_MEASURED),--allow-commanded-as-measured)

water-calibration:
	$(PYTHON) scripts/25_calibrate_water_level.py

exhaustive-mini:
	$(PYTHON) scripts/26_build_exhaustive_fault_grid.py --profile mini
	$(PYTHON) scripts/27_run_exhaustive_benchmark.py --profile mini --split test --methods aasvr_r,aasvr_no_response,no_cusum,lockout_only,cusum_only
	$(PYTHON) scripts/29_aggregate_exhaustive_results.py --profile mini --split test --bootstrap 100

exhaustive-grid:
	$(PYTHON) scripts/26_build_exhaustive_fault_grid.py --profile exhaustive

exhaustive-test:
	$(PYTHON) scripts/27_run_exhaustive_benchmark.py --profile exhaustive --split test

exhaustive-aggregate:
	$(PYTHON) scripts/29_aggregate_exhaustive_results.py --profile exhaustive --split test

exhaustive-sweep-mini:
	$(PYTHON) scripts/28_sweep_aasvr_exhaustive.py --profile mini --split validation --max-settings 16

exhaustive-full-attached:
	env PROFILE=exhaustive SHARDS=$(EXHAUSTIVE_SHARDS) PARALLEL=$(EXHAUSTIVE_PARALLEL) SPLITS="$(EXHAUSTIVE_SPLITS)" scripts/30_launch_exhaustive_benchmark.sh

manuscript-check:
	$(PYTHON) scripts/check_manuscript.py

.PHONY: manuscript-pdf-check manuscript-check-legacy paper-legacy paper-docker audit-results livegate-followup
manuscript-pdf-check:
	$(PYTHON) scripts/check_manuscript.py --require-pdfs

manuscript-check-legacy:
	$(PYTHON) scripts/check_manuscript.py --legacy

paper:
	cd "Paper Files" && latexmk -pdf -interaction=nonstopmode -halt-on-error main_audit.tex
	cd "Paper Files" && latexmk -pdf -interaction=nonstopmode -halt-on-error main_audit_blinded.tex
	chmod ug+rw,o+r "Paper Files/main_audit.pdf" "Paper Files/main_audit_blinded.pdf"

# Host launcher: preserve workspace ownership when LaTeX creates files.
paper-theory:
	cd "Paper Files/figure/theory/diagrams" && for f in system_overview fault_episodes stuck_or_flat hold_timeline; do pdflatex -interaction=nonstopmode -halt-on-error $$f.tex; done
	cd "Paper Files" && latexmk -pdf -interaction=nonstopmode -halt-on-error main_theory.tex
	cd "Paper Files" && latexmk -pdf -interaction=nonstopmode -halt-on-error main_theory_blinded.tex
	cd "Paper Files" && latexmk -pdf -interaction=nonstopmode -halt-on-error supplement_theory.tex
	cd "Paper Files" && latexmk -pdf -interaction=nonstopmode -halt-on-error title_page_theory.tex

paper-docker:
	docker run --rm --user $(shell id -u):$(shell id -g) -v "$(CURDIR):/workspace" -w /workspace $(TEX_IMAGE) make paper

# Historical AASVR-R package, retained for reproducibility, not submission.
paper-legacy:
	cd "Paper Files" && latexmk -pdf -interaction=nonstopmode -halt-on-error main_aasvr.tex
	cd "Paper Files" && latexmk -pdf -interaction=nonstopmode -halt-on-error main_aasvr_blinded.tex

audit-results:
	$(PYTHON) scripts/64_real_fault_characterization.py
	OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 $(PYTHON) scripts/68_deployment_audit.py
	$(PYTHON) scripts/69_audit_paper_figures.py

gate-theory:
	$(PYTHON) scripts/78_gate_theory_mc.py
	$(PYTHON) scripts/77_gate_theory.py
	$(PYTHON) scripts/80_gate_replay.py
	$(PYTHON) scripts/79_gate_theory_report.py
	$(PYTHON) scripts/81_gate_replay_report.py
	$(PYTHON) scripts/83_gate_replay_followup.py
	$(PYTHON) scripts/84_gate_replay_followup_report.py

livegate-followup:
	OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 $(PYTHON) scripts/70_livegate_followup.py

real:
	$(PYTHON) scripts/run_all.py --available-real

all: test smoke manuscript-check

.PHONY: standin standin-smoke fault-characterization coverage-curves
standin:
	$(PYTHON) scripts/63_make_synthetic_standin.py

# Runs the reanalysis protocol on the public synthetic stand-in; numbers are not results.
standin-smoke:
	AASVR_REANALYSIS_SOURCE=data/standin/hydro_standin.csv.gz AASVR_REANALYSIS_CONFIG=configs/experiments/reanalysis_standin_smoke.yaml AASVR_REANALYSIS_OUT=results/metrics/standin_smoke AASVR_REANALYSIS_FIG=results/figures/standin_smoke OMP_NUM_THREADS=1 $(PYTHON) scripts/38_replay_reanalysis.py

fault-characterization:
	$(PYTHON) scripts/64_real_fault_characterization.py

coverage-curves:
	AASVR_REANALYSIS_CONFIG=configs/experiments/reanalysis_extended.yaml AASVR_REANALYSIS_OUT=results/metrics/reanalysis_extended AASVR_REANALYSIS_FIG=results/figures/reanalysis_extended AASVR_REANALYSIS_METHODS=persistence_only,hampel,cusum,lof,kalman,ewma,moving_median,glr,aasvr_measurement,aasvr_hold_only,aasvr_no_cusum OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 $(PYTHON) scripts/38_replay_reanalysis.py
	$(PYTHON) scripts/65_coverage_curves.py

.PHONY: livegate
livegate:
	OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 $(PYTHON) scripts/66_livegate_benchmark.py

.PHONY: replay-reanalysis
replay-reanalysis:
	OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 $(PYTHON) scripts/38_replay_reanalysis.py
	$(PYTHON) scripts/40_reanalysis_diagnostics.py
	$(PYTHON) scripts/39_report_reanalysis.py

.PHONY: telemetry-feasibility
telemetry-feasibility:
	OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 $(PYTHON) scripts/41_telemetry_feasibility.py
	$(PYTHON) scripts/42_report_telemetry.py

.PHONY: reliable-events
reliable-events:
	@test -f results/metrics/telemetry/evaluation_day_clusters.csv || $(MAKE) telemetry-feasibility
	OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 $(PYTHON) scripts/43_reliable_event_benchmark.py
	$(PYTHON) scripts/44_report_reliable_events.py

.PHONY: recovery-contract
recovery-contract:
	OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 $(PYTHON) scripts/49_recovery_contract_benchmark.py
	$(PYTHON) scripts/50_recovery_crash_probe.py
	$(PYTHON) scripts/51_report_recovery_contract.py

.PHONY: timing-feasibility
timing-feasibility:
	OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 $(PYTHON) scripts/52_timing_feasibility.py
	$(PYTHON) scripts/53_report_timing_feasibility.py

firmware-audit:
	$(PYTHON) scripts/82_firmware_rule_audit.py
