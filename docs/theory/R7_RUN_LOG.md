# R7 execution and verification log

Date: 2026-12-20. The full research runs below were executed once each after
their corresponding source freeze. No physical data collection or paper build
was run. Long commands stayed attached to persistent exec sessions, with shell
`pipefail` so a failing runner could not be hidden by `tee`.

## Source and protocol sequence

| Commit | Role |
|---|---|
| `009f9fa` | Baseline 30-page r6 manuscript, unchanged by this package |
| `b207ffa` | R7 computational protocol and 469-file protection baseline |
| `23a7794` | Extended-age/endpoint source, tests and quadratic-bound note |
| `d0dc637` | Finite-age retention source, tests and constructive proof |
| `aae917a` | Independent controller/MILP source, tests and detailed protocol |

The controller case count was specified as 12 fixed cases per contract before
its source freeze (24 fixed total, 240 seeded, 48 scaling). Before execution,
target periods were aligned to `3q` so the nominal output selector and gate
share a reference schedule. This was a design-review refinement, not tuning
after observing results. The source and protocol versions used by each runner
are identified by its commit and recorded file hashes. Older manifests remain
unchanged when later unrelated methods were committed.

Specifically, the retention manifest hashes the protocol at `d0dc637`.
The current protocol later gained the controller-only `3q` period clarification
at `aae917a`. Its retention grid and rules did not change. Reproduce that
manifest's protocol hash from the recorded source commit, not the later working
copy; no run or manifest was replaced to hide this version difference.

## Full runs

The commands were run in the repository root. The common prefix preserves
workspace ownership and uses the existing Docker image:

```bash
set -o pipefail
docker compose run --rm --user "$(id -u):$(id -g)" \
  -e PYTHONPATH=/workspace:/workspace/src project-shell \
  python scripts/91_isa_r7_endpoints.py \
  2>&1 | tee results/isa_review_r7/endpoints_stdout.txt
```

Exit **0**, 38.050892 seconds measured inside the runner, source `23a7794`.
3,480,750 schedule comparisons per contract; zero mismatches. Every finite
maximum age was tested at the ceiling and its successor.

```bash
set -o pipefail
docker compose run --rm --user "$(id -u):$(id -g)" \
  -e PYTHONPATH=/workspace:/workspace/src project-shell \
  python scripts/90_isa_r7_retention.py \
  2>&1 | tee results/isa_review_r7/retention_stdout.txt
```

Exit **0**, 11.526153 seconds, source `d0dc637`. All 682,500 formula cells and
constructive witnesses agreed with independent enumeration. Both the endpoint
and retention runs had finished before starting the solver timing comparison.

```bash
set -o pipefail
docker compose run --rm --user "$(id -u):$(id -g)" \
  -e PYTHONPATH=/workspace:/workspace/src project-shell \
  python scripts/92_isa_r7_controller_demo.py \
  2>&1 | tee results/isa_review_r7/controller_stdout.txt
```

Exit **0**, 14.587012 seconds, source `aae917a`. All 312 solver comparisons
resolved with no disagreement. The timestamp sensitivity used all 121,244
original timestamps and produced 60 arms. No benchmark repetition was used to
select favorable runtime measurements.

All runners refuse to reuse their output directories. Reproduction should use
an alternate output path: scripts 90/91 accept `--out`; script 92 accepts
`--output`. Keep original outputs and failed attempts if any, rather than
deleting them to permit a rerun.

## Development checks and final regression

- Retention: 25 focused tests; reduced development grid 1,792 formula cells,
  96 scalar crosschecks, zero mismatches, 0.0404 seconds. Saved under
  `results/isa_review_r7/development/retention_smoke/`.
- Endpoints: 17 new tests plus 48 existing finite-age tests passed. Reduced
  development grid: 11,340 candidates per contract, 189/327 finite ceilings,
  zero mismatches, approximately 0.12417 seconds. Saved under
  `results/isa_review_r7/development/endpoints_smoke/`.
- Controller: 21 focused tests, including seven independently enumerated
  small MILP instances under both contracts. They were rerun after the
  pre-execution reference-period/manifest/CSV-label refinements.
- Initial ordinary Ruff calls encountered a preexisting root-owned cache
  permission error. `--no-cache` passed; no cache ownership or paper permissions
  were modified. No numerical failure was hidden by this workaround.

Final combined regression command:

```bash
set -o pipefail
docker compose run --rm --user "$(id -u):$(id -g)" \
  -e PYTHONPATH=/workspace:/workspace/src project-shell \
  python -m pytest -p no:cacheprovider -q \
  tests/test_finite_age_retention.py tests/test_isa_r7_endpoints.py \
  tests/test_isa_r7_controller_demo.py tests/test_finite_age_windows.py \
  tests/test_window_gate.py tests/test_isa_panel_verification.py \
  tests/test_isa_panel_evidence.py tests/test_isa_panel_values.py \
  2>&1 | tee results/isa_review_r7/tests_stdout.txt
```

**171 passed in 0.57 s, exit 0.** Tests cover the new components and relevant
existing compiler, oracle, evidence and numerical-export behavior.

```bash
set -o pipefail
docker compose run --rm --user "$(id -u):$(id -g)" project-shell \
  ruff check --no-cache \
  src/aasvr/finite_age_retention.py src/aasvr/finite_age_windows.py \
  scripts/90_isa_r7_retention.py scripts/91_isa_r7_endpoints.py \
  scripts/92_isa_r7_controller_demo.py scripts/93_isa_r7_integrity.py \
  tests/test_finite_age_retention.py tests/test_isa_r7_endpoints.py \
  tests/test_isa_r7_controller_demo.py \
  2>&1 | tee results/isa_review_r7/lint_stdout.txt
```

**All checks passed, exit 0.** No further test broadening was needed after the
unchanged implementation and new components passed the focused regression.

The source/documentation Git whitespace check passes. Generated CSVs retain
the standard writer's CRLF endings, and captured Docker stdout retains its
original trailing spaces. They were excluded from that style-only check;
raw result bytes and their artifact hashes were not normalized after execution.

## Integrity and reproducibility

The baseline was recorded before new runs with:

```bash
docker compose run --rm --user "$(id -u):$(id -g)" project-shell \
  python scripts/93_isa_r7_integrity.py snapshot
```

The final check uses the same command with `check`. Its machine-readable report
is `results/isa_review_r7/integrity_check.json`. It compares 469 protected
tracked files, including manuscripts, graphics, raw hydroponic data, old
research results, the r6 package and old analysis scripts, and rejects graphical
outputs under the new result directory. No LaTeX build, plot generator or
Literati edit was executed.

Final integrity result: **469/469 protected files byte-identical**, no added
protected files and no forbidden graphical output, exit 0. The current paper
and all its existing figures remain exactly as they were before this task.

The full 682,500-row compressed count grid is saved locally and reproducible
from script 90; it is excluded from Git in accordance with the repository's
generated-grid rule. Compact results, proof/source, manifests and instructions
are versioned. An artifact hash inventory identifies the saved files, including
that local grid. The user-owned untracked PDF and `data/Actual/` remain untouched.

The completed source, compact results and handoff are released under tag
`isa-review-r7-results`. This is a computational result release, not a new
manuscript revision or submission.
