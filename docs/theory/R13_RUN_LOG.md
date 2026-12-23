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

### Source freeze: `0466a52`

All three runners, the separate linear compiler, prospective proof/method
notes and focused tests were committed and pushed before their full runs.
Root review read the new recurrence/reconstruction, fixed-window induction,
selector proof and extraction contracts; no blocking issue was identified.
These are internal AI-assisted reviews, not human mathematical approval.

- Linear stream: 41 focused tests; development smoke with 808 exhaustive and
  200 seeded problems per contract, 80 larger cases per contract, 32 archived
  optimization cases and four fresh solves; zero mismatches.
- Fixed-window stream: 23 focused tests; development smoke with 818 synthetic
  cases, 122 satisfying the global hypotheses, 433 local certificates and
  nine explicit examples; zero mismatches.
- Evidence stream: 35 focused tests; no separate development full extraction.
- Focused Ruff checks passed with `--no-cache`. An initial cache-enabled lint
  invocation encountered existing root-owned cache files; no-cache execution
  avoids modifying them. Tests use `-p no:cacheprovider` where needed.
- CSV files use standard CRLF terminators from the existing writer. The
  staged whitespace check treats CR as an end-of-line marker; this does not
  modify saved values or rewrite development evidence.

The paired runtime stage starts before the other full streams. Other project
computations remain paused until that stage completes; the machine is not a
dedicated benchmark host, so external scheduling/noise remains a limitation.

### Full runs from `0466a52`

Each command used the same Docker invocation prefix as the snapshot above.
Stdout is saved beside the corresponding directory under `results/isa_review_r13/`.

| Command inside project-shell | Full-run result | Duration |
|---|---|---:|
| `python scripts/111_isa_r13_linear.py` | Zero mismatches; all 288 paired timing cases/2,880 calls; 181,944 exhaustive, 20,000 seeded and 4,000 larger cases per contract; 504 archived plus 81 fresh solved optimization cases | 62.77 s |
| `python scripts/110_isa_r13_evidence.py` | Zero mismatches; 8 exact cells, 67,890 direct evaluations, 7 recorded arms and 144 schedule policy rows extracted | 1.22 s |
| `python scripts/109_isa_r13_fixed_windows.py` | Zero mismatches; 60,600 synthetic cases, 9 explicit examples, all 24 saved sequences reproduced and coverage extracted | 9.19 s |

The other full streams started after script111 printed `timing stage complete
2880 calls`. No source change or full-run retry was needed. The 47.89 s timing
stage preceded parallel verification/extraction. Per-stream manifests record
the frozen commit, inputs and environment. Proof-note result sections were
appended afterward; their prospective content remains available at the freeze.

### Final verification and deterministic post-run summaries

```bash
docker compose run --rm -T --user "$(id -u):$(id -g)" \
  -e PYTHONPATH=/workspace:/workspace/src project-shell \
  python -m pytest -q -p no:cacheprovider

docker compose run --rm -T --user "$(id -u):$(id -g)" \
  -e PYTHONPATH=/workspace:/workspace/src project-shell \
  ruff check --no-cache scripts/109_isa_r13_fixed_windows.py \
  scripts/110_isa_r13_evidence.py scripts/111_isa_r13_linear.py \
  scripts/112_isa_r13_integrity.py src/aasvr/linear_window_gate.py \
  tests/test_isa_r13_fixed_windows.py tests/test_isa_r13_evidence.py \
  tests/test_linear_window_gate.py

docker compose run --rm -T --user "$(id -u):$(id -g)" \
  -e PYTHONPATH=/workspace:/workspace/src project-shell \
  python scripts/112_isa_r13_integrity.py check
```

Results: **640 passed**, 14 existing dependency deprecation warnings, focused
lint passed; all **950 protected files** unchanged, no added protected files
and no forbidden graphical output. Logs are saved as `tests_stdout.txt`,
`lint_stdout.txt` and `integrity_stdout.txt`.

Post-run summaries only regroup existing output rows: timing family medians,
certificate outcomes and the primary differing request. No controller or
algorithm was rerun for these. Their derivations are described in the owned
result notes. The root audit independently recalculated age/reuse summaries
from old request traces, checked exact rational probabilities, reaggregated
the target-level coverage and all raw timing repetitions, and checked 34
recorded source/input hashes. For notes with appended results, the hash is
compared with the prospective version in the frozen commit. The audit and
package versions are in `validation_summary.json`.

The final documentation check verifies all 28 local links in the R13 notes,
independently reaggregates the 12 certificate-outcome rows and confirms the
51 s primary difference. `documentation_checks.json` records that no source,
test, raw-data or paper file changed after the source freeze. Release tag:
`isa-review-r13-results`.

No full Mycodo or database study was rerun; the only new optimizer runs were
the 81 declared R9 case reconstructions. No physical data, paper, image,
historical result or remote manuscript changed. Human approval remains blank.
