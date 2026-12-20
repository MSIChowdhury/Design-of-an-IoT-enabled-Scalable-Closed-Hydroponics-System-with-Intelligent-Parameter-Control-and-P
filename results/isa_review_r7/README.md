# R7 computational response — paper and graphics unchanged

Start with [the results report](../../docs/theory/R7_RESULTS.md).

| Directory/file | Contents |
|---|---|
| `retention/` | Finite-age minimax formula checks, witnesses, aggregate counts and numerical figure inputs |
| `endpoints/` | Ages through 16, every finite ceiling and successor, classifications and witness verification |
| `controller/` | Independent Boolean MILP comparison, design examples and recorded-clock sensitivity |
| `development/` | Explicitly labelled reduced development checks, not main results |
| `*_stdout.txt` | Full-run and verification console records |
| `protected_baseline.json`, `integrity_check.json` | Protection of the manuscript, graphics, raw data and frozen outputs |
| `artifact_manifest.json` | Saved artifact hashes and sizes, including the local full count grid |

All full runs were source-frozen before execution. See the
[execution log](../../docs/theory/R7_RUN_LOG.md) and per-run manifests for exact
commands, commits, grids, versions and elapsed times. Original output directories
must not be reused; choose a new path to reproduce a run.

`retention/count_grid.csv.gz` contains all 682,500 cells and is saved locally,
not versioned, under the repository's generated-grid rule. The compact reports
and numerical figure-value CSV are versioned. Reproduce the complete grid with
script 90; its saved hash appears in the artifact inventory.

The manuscript and plot/figure changes are **instructions only**:
[correction ledger](../../docs/theory/R7_CORRECTION_LEDGER.md) and
[figure instructions](../../docs/theory/R7_FIGURE_INSTRUCTIONS.md).

Important limits: finite-horizon terminal suffixes may leave requests pending;
the recorded-clock exercise exposes failure of nominal timing guarantees;
requests are not physical doses. No plant model, deployed-interface necessity,
physical benefit or unconditional novelty claim is established.
