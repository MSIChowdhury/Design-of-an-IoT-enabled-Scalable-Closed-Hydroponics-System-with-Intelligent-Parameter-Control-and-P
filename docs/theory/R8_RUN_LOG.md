# R8 execution and preservation log

Date: 2026-12-21. All full computations use the existing Docker image and data.
No paper build, graphics generation, new measurement collection or remote
manuscript update is part of this run.

## Revisions and development

| Revision | Role |
|---|---|
| `440a5d9` | Starting local R7 manuscript and graphics |
| `9f69d50` | R8 protocol and new 535-file protection baseline |
| `5aa3c0a` | Jitter/precision runners, tests, exact proof notes and reduced development artifacts |
| `d892345` | Paired cooldown and restricted-region solver runner, tests and methods |

The protocol links the detailed prospective grid/generator notes. All full
streams begin after their source freeze. They are post-review checks, not an
independent preregistration. Development checks were separate: 37 jitter tests,
six precision tests and 20 controller tests; targeted lint passed. The jitter
smoke output under `development/jitter_smoke/` has 4,440 clock/state comparisons,
240 scalar crosschecks and zero mismatches. Its source predates a metadata-only
addition of the structured full-grid description; its bytes remain intact.

The final controller family uses N in `{6,12,24,48}` rather than the review's
illustrative smaller targets. This was specified before execution because the
strongest case needs two three-request blocks to exercise a genuine restart.
The methods are order-balanced across three repetitions; no repetition is
selected as the headline timing.

## Commands and full runs

Commands were launched in the repository root, with attached sessions and
`pipefail`. Output directories refuse overwrites. To reproduce, choose a new
directory using each runner's `--out` argument, retaining original runs.

```bash
set -o pipefail
docker compose run --rm --user "$(id -u):$(id -g)" \
  -e PYTHONPATH=/workspace:/workspace/src project-shell \
  python scripts/94_isa_r8_jitter.py \
  2>&1 | tee results/isa_review_r8/jitter_stdout.txt
```

Source `5aa3c0a`, exit 0, **4.733495 seconds**. All 1,767,840 clock/state
comparisons, 16,256 unique Boolean/scalar comparisons, 160 timer certificates,
12 boundary cases and saved margin/counterexample checks agree. The tail grid
uses two declared alternating extreme phases, not every possible tail clock.

```bash
set -o pipefail
docker compose run --rm --user "$(id -u):$(id -g)" \
  -e PYTHONPATH=/workspace:/workspace/src project-shell \
  python scripts/96_isa_r8_precision.py \
  2>&1 | tee results/isa_review_r8/precision_stdout.txt
```

Source `5aa3c0a`, exit 0, **1.208662 seconds**. Reclassified the saved
682,500-row compressed grid; no branch disagreement, 30,510 raw terminal cells,
4,904 empty and 25,606 nonempty/pending. All focused counterexample/interface/
zero-cost checks agree. This reads the old grid, not rerunning its oracle.

```bash
set -o pipefail
docker compose run --rm --user "$(id -u):$(id -g)" \
  -e PYTHONPATH=/workspace:/workspace/src project-shell \
  python scripts/95_isa_r8_controller.py \
  2>&1 | tee results/isa_review_r8/controller_stdout.txt
```

Source `d892345`, exit 0, **502.688824 seconds** total, including
**502.372501 seconds** for scaling. The paired clock stage reproduces all six
original 608-second rows, and all nominal-clock arms match the same 2,128
targets. Scaling resolves all **576 calls / 192 unique cases**: 288 feasible,
288 infeasible, zero mismatches and zero unresolved/skipped calls. Both returned
witness types execute correctly. All three planned repetitions are available
for every case; no resource limit was reached.

Jitter and precision runs finished before the controller timing comparison.
No other R8 research runner operated during its timing measurements. The host
is shared, so unrelated system load is not controlled. `environment.json`
records AMD Ryzen 7 9800X3D, 16 logical CPUs/available affinity, Python 3.11.17,
NumPy 1.26.4, pandas 2.2.3, SciPy 1.13.1, pytest 8.3.5 and Ruff 0.11.10. Named
OpenMP/BLAS/HiGHS thread environment overrides were unset. Solver time excluding
build is total minus build, and includes lexicographic orchestration overhead.

## Audit, verification and integrity

The root read the new implementations and proof notes; separate agents audited
the jitter proof and controller encoding/generator read-only. These are
internal AI-assisted reviews. After all full computations, the following
regression command passed **234 tests in 3.89 seconds**, exit 0:

```bash
set -o pipefail
docker compose run --rm --user "$(id -u):$(id -g)" \
  -e PYTHONPATH=/workspace:/workspace/src project-shell \
  python -m pytest -p no:cacheprovider -q \
  tests/test_finite_age_retention.py tests/test_isa_r7_endpoints.py \
  tests/test_isa_r7_controller_demo.py tests/test_finite_age_windows.py \
  tests/test_window_gate.py tests/test_isa_panel_verification.py \
  tests/test_isa_panel_evidence.py tests/test_isa_panel_values.py \
  tests/test_isa_r8_jitter.py tests/test_isa_r8_controller.py \
  tests/test_isa_r8_precision.py \
  2>&1 | tee results/isa_review_r8/tests_stdout.txt
```

Targeted `ruff check --no-cache` passed for scripts 94–97 and the three new
test files (`lint_stdout.txt`). Cache suppression avoids existing root-owned
caches; no dependency or cache ownership was changed.

```bash
set -o pipefail
docker compose run --rm --user "$(id -u):$(id -g)" \
  -e PYTHONPATH=/workspace:/workspace/src project-shell \
  python scripts/97_isa_r8_integrity.py check \
  2>&1 | tee results/isa_review_r8/integrity_stdout.txt
```

Exit 0: all **535 protected files** match their baseline hashes; no added
protected files and no new graphical outputs. A separate standard-library
artifact check recomputed every `source_sha256` entry from the three full-run
manifests (4 jitter, 8 precision, 8 controller inputs), counted exactly three
repetitions for each of 192 cases, and asserted all 576 resolved agreements plus
both feasible-witness checks. The result is `artifact_check.json`.
Author mathematical review and submission declarations remain outstanding.

No failed full run has been deleted or replaced. No old grid, manuscript,
figure, raw observation or frozen source has been intentionally changed.

The completed sources, small numerical artifacts, logs and handoff notes are
released as `isa-review-r8-results`. The original compressed R7 full grid
remains local and Git-ignored under the generated-grid rule; its hash and
reclassification results are preserved. The pre-existing untracked author
files are not included in this release.
