# R10 execution and preservation log

Local task date: 2026-12-21 (America/Chicago). Run manifests use UTC and fall
on 2026-12-22. Baseline: `dba806c`. This is a post-review follow-up with known
earlier results, not preregistration or independent field confirmation.

## Frozen sequence

| Commit | Action before full execution |
|---|---|
| `3a9e016` | Results-only protocol, script 103 and 612-file current-R9 preservation baseline |
| `6696945` | Equal-lateness comparator, exact-probability method/proof, scripts 101/102 and tests |
| `7c3e6d4` | Assigned-target theorem, finite-record coverage, script 100 and tests |

The first two numerical streams ran once after `6696945`; the elapsed coverage
stream ran once after `7c3e6d4`. Full runs completed without failures, resource
timeouts or unresolved probability cells. Output directories refuse overwrite.
Source/input hashes are saved in each stream's manifest.

## Full commands

The actual commands used the workspace UID/GID and project image, with stdout
captured through `tee` and `set -o pipefail`. Run in a fresh output location
when reproducing; the existing directories are preserved evidence.

```bash
docker compose run --rm --user "$(id -u):$(id -g)" \
  -e PYTHONPATH=/workspace:/workspace/src project-shell \
  python scripts/101_isa_r10_comparator.py
docker compose run --rm --user "$(id -u):$(id -g)" \
  -e PYTHONPATH=/workspace:/workspace/src project-shell \
  python scripts/102_isa_r10_exact_share.py
docker compose run --rm --user "$(id -u):$(id -g)" \
  -e PYTHONPATH=/workspace:/workspace/src project-shell \
  python scripts/100_isa_r10_elapsed_checks.py
```

| Stream | UTC start | Elapsed seconds | Completion |
|---|---|---:|---|
| Comparator | 2026-12-22 00:50:11 | 2.218681 | 60 arms; 48 original rows reproduced; zero mismatches |
| Exact model | 2026-12-22 00:50:33 | 0.443438 | 104 exact cells; zero unresolved; validation passed |
| Assigned elapsed gate | 2026-12-22 00:51:45 | 4.750120 | 62,344 synthetic cases and 12 clock arms; zero mismatches |

These are total runner durations, not new comparative algorithm benchmarks.
The exact calculation groups weighted prefixes rather than enumerating every
complete plan. Repeated verification domains are not independent experiments.

Smaller development runs are separately saved in
`results/isa_review_r10/development/`: five exact cells at N=6 and 626 elapsed
cases (576 exhaustive plus 50 seeded, recorded stream skipped). They are not
included in full-run counts. The elapsed smoke source predates the final
output-packaging/proof-wording changes; its historical manifest is retained
rather than rewritten. Before the respective freezes, focused tests passed:
29 comparator/exact tests and 15 elapsed tests.

## Verification and artifact audits

Final targeted regression: **283 passed in 1.71 s** in Docker, with pytest
`-q -p no:cacheprovider`, covering:

```text
tests/test_finite_age_retention.py
tests/test_isa_r7_endpoints.py
tests/test_isa_r7_controller_demo.py
tests/test_finite_age_windows.py
tests/test_window_gate.py
tests/test_isa_panel_verification.py
tests/test_isa_panel_evidence.py
tests/test_isa_panel_values.py
tests/test_isa_r8_jitter.py
tests/test_isa_r8_controller.py
tests/test_isa_r8_precision.py
tests/test_isa_r9_evaluation.py
tests/test_isa_r10_elapsed_checks.py
tests/test_isa_r10_comparator.py
tests/test_isa_r10_exact_share.py
```

Ruff `check --no-cache` passes on scripts 100–103 and the three new test files.
Stdout is retained as `tests_stdout.txt` and `lint_stdout.txt`. Python 3.11.17,
NumPy 1.26.4, pandas 2.2.3, SciPy 1.13.1, pytest 8.3.5 and Ruff 0.11.10 are recorded
in the run/reconciliation manifests. No dependency was added.

Post-run audits read saved artifacts without rerunning experiments:

- Comparator: reconstructed 60 arms, 12 pairs, 147,540 target rows and 108,078
  request events; checked nine source/input hashes.
- Coverage: reconstructed 29,508 target rows, 12 totals and disjoint categories;
  every certified request meets its bound; checked eight source/input hashes.
- Exact: checked 104 integer probabilities and weighted layer totals,
  reconciled R9 Monte Carlo estimates and retained rare-positive cells.
- Solver counts: reconciled 585 case instances and 969 solver calls from saved
  R7/R8/R9 CSVs; saved the source hashes and random-generator shortfalls.

These are internal AI-assisted analytical/software checks, not human approval,
physical experiments or independent journal review. See
`R10_TECHNICAL_AUDIT.md` and the three stream-specific `postrun_audit.json` files.

## Preservation and release

Script 103's final `check` compares current files against the 612-file baseline
at `dba806c`. **All 612 files pass**, with no changed/missing files, added
protected files or forbidden graphical outputs. `integrity_check.json` is the
final preservation record. `final_audit.json` also confirms 27 manifest hash
checks across 18 unique inputs, 13 notes and their 13 local Markdown links,
passing tests/lint and no manuscript or old-result diff.
The task does not run LaTeX, figure generators, historical replay pipelines or
remote manuscript tools. Pre-existing untracked `Au25Contingency.pdf` and
`data/Actual/` are excluded from the change set.

The results release is tagged `isa-review-r10-results`. It is deliberately
separate from the unchanged manuscript tag `isa-finite-age-r9`; the tag is
not a claim that R10 has been integrated into the paper. Completed changes
are committed and pushed to the configured remote under the repository's
standing workflow instruction. The commit/tag references provide the final
source/results identity without changing historical research records.
