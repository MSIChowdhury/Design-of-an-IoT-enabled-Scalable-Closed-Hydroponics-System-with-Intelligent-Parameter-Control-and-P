# R6 execution log

Baseline manuscript/source revision: `18533af`; initial protocol: `af16ce4`.
No manuscript or graphical outputs are permitted. Runs use the existing Docker
image `hydroponics-project:latest`, image ID
`sha256:0beee60dad4765551d222e1b52aa23621a9d7939adcb6a25488acfa76a56a02c`.
All commands use the workspace UID/GID through Compose.

## Development validation before source freeze

Command (run from repository root):

```bash
docker compose run --rm --user "$(id -u):$(id -g)" project-shell \
  python -m pytest -q -p no:cacheprovider \
  tests/test_finite_age_windows.py tests/test_isa_panel_verification.py \
  tests/test_isa_panel_evidence.py tests/test_isa_panel_values.py tests/test_window_gate.py
```

Observed: **108 passed in 0.48s**, exit 0. This includes the 45 legacy tests.
The independent-oracle unit tests check concrete terminal and budget examples;
they are distinct from the full finite-domain run below.

Targeted `python -m ruff check --no-cache` on the new compiler, scripts 85--88
and their four test files: **All checks passed**, exit 0. Cache flags avoid
pre-existing root-owned cache directories; no cache permission repair was needed.

## Full runs

Source and methods were committed/pushed as `b90f61e` before these runs. The
integrity snapshot completed before any full run and saved 409 protected
tracked-file hashes to `results/isa_panel_r6/protected_baseline.json`.

```bash
docker compose run --rm --user "$(id -u):$(id -g)" project-shell \
  python scripts/88_isa_panel_integrity.py snapshot

set -o pipefail
docker compose run --rm --user "$(id -u):$(id -g)" project-shell \
  python scripts/85_isa_panel_verification.py \
  2>&1 | tee results/isa_panel_r6/verification_stdout.txt

docker compose run --rm --user "$(id -u):$(id -g)" \
  -e PYTHONPATH=/workspace:/workspace/src project-shell \
  python scripts/86_isa_panel_evidence.py \
  2>&1 | tee results/isa_panel_r6/evidence_stdout.txt

docker compose run --rm --user "$(id -u):$(id -g)" project-shell \
  python scripts/87_isa_panel_values.py \
  | tee results/isa_panel_r6/analytical_stdout.txt
```

The snapshot invocation used UID for both components; this checkout's UID and
primary GID coincide. The reproduced command above uses the usual UID/GID form.
All full runs exited 0. Script85 recorded 44.6045 seconds and zero mismatches;
script87 recorded 0.0455 seconds and produced formula/example values only.
Script86 did **not** instrument elapsed time; its manifest records completion
UTC and source versions. This is a metadata omission relative to the protocol,
not a measured runtime, and no speed claim should be inferred from tool polls.
The full result counts and scope are in `R6_RESULTS.md`.

## Provenance correction and retained failed launch

An internal read-only audit found a chamber source-anchor error in the new
provenance table, not a numerical error. Source commit `53f90b3` corrects the
anchor and adds the cited documents to the evidence hash manifest. The original
`evidence/` directory is retained. A separate `evidence_v2/` contains the correction.

The first corrected-export launch omitted the documented `PYTHONPATH` setting:

```bash
docker compose run --rm --user "$(id -u):$(id -g)" project-shell \
  python scripts/86_isa_panel_evidence.py --out results/isa_panel_r6/evidence_v2
```

It exited 1 at import with `ModuleNotFoundError: No module named 'scripts'`, before
reading data or creating the result directory. Its stdout file
`evidence_v2_stdout.txt` is empty; stderr was visible in the tool result rather
than captured by that launch. The error and command are retained here. No method,
threshold or result was changed to resolve it. The corrected command was:

```bash
set -o pipefail
docker compose run --rm --user "$(id -u):$(id -g)" \
  -e PYTHONPATH=/workspace:/workspace/src project-shell \
  python scripts/86_isa_panel_evidence.py --out results/isa_panel_r6/evidence_v2 \
  2>&1 | tee results/isa_panel_r6/evidence_v2_success_stdout.txt
```

This completed with exit 0. A Docker comparison verified seven CSVs byte-for-byte
and verified that the eighth differs only in the chamber's `source` field, with
every numerical/interpretation field unchanged. The check is saved in
`results/isa_panel_r6/evidence_correction_check.json`. Raw values and old results
were never edited. The timing of this observational rerun was not instrumented.

## Final integrity

```bash
docker compose run --rm --user "$(id -u):$(id -g)" project-shell \
  python scripts/88_isa_panel_integrity.py check
```

The saved `integrity_check.json` is the authoritative final result. The check
covers the baseline's tracked files and rejects graphical/manuscript outputs
under the new result directory. No LaTeX build was run, because the author
explicitly requested no paper changes. The new docs describe future edits only.

Observed final outcome: **409 files unchanged, zero forbidden outputs, pass**.
A further Docker check confirmed that every local link in the R6 documents
resolves, the five original panel reports remain verbatim, the verification and
analytical source hashes still match their executed versions, and every source
hash in the corrected evidence manifest matches. Targeted lint passed again
after the provenance-only correction. `git diff --check` passed.

For independent reproduction use fresh destinations (`--out` for scripts85/86,
`--output` for87); the completed directories intentionally refuse overwriting.
