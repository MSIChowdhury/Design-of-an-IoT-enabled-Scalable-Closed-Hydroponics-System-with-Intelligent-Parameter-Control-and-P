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

Full commands, source revision, result paths and outcomes are appended after
execution. Each computational runner also saves machine-readable run metadata.
