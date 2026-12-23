# R13 results-only run log

The manuscript and graphics remain revision R12. Commands below run from the
repository root. Project commands use Docker with the workspace user's UID/GID
and `PYTHONPATH=/workspace:/workspace/src`. Methods are fixed before each full
stream; development smokes remain separately labelled.

## Protocol and protection

- Starting commit: `2055578` (R12 review assessment).
- Protocol/preservation commit: `dab35b9`.
- Fresh R12 baseline: `results/isa_review_r13/protected_baseline.json`,
  **950 protected files**, including prior source, tests, theory records,
  results, paper/graphics and tracked raw hydroponic inputs.
- Command:

```bash
docker compose run --rm -T --user "$(id -u):$(id -g)" \
  -e PYTHONPATH=/workspace:/workspace/src project-shell \
  python scripts/112_isa_r13_integrity.py snapshot
```

The baseline was created once before the new computations. The pre-existing
untracked personal PDF and `data/Actual/` are outside the task and untouched.
No LaTeX/figure command or remote manuscript operation is part of this run.

## Stream records

Full source-freeze revisions, commands, durations and outcomes will be
appended as each run completes. Hashes and environment details belong to the
per-stream manifests. No historical test count is presented as a new run.
