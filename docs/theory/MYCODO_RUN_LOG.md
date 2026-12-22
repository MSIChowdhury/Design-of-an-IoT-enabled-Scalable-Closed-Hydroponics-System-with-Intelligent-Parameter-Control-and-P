# Mycodo study execution record

Task date: 2026-12-22. Starting project revision `952859d`; current manuscript
baseline `isa-finite-age-r11`. This task executes the authorized software plan
without changing the paper, figures, prior results or raw observations.

## Protocol, source and development history

- `d981bd5`: froze `MYCODO_STUDY_PROTOCOL.md`, source fetch/check script107,
  integrity script108 and a fresh **676-file** preservation baseline. Seven
  pinned source/license files were initially checked. An initial retrieval of
  `LICENSE` returned404; the correct upstream filename is `LICENSE.txt`.
- `30356c7`: froze the fixed-opportunity proof, implementation, script105 and
  tests before full verification. Twenty-one tests and lint passed. The
  separately saved support smoke used three integer positions and ten seeded
  cases per contract; it is not included in the full domain counts.
- During controller development, a source-informed stopped example and a
  seven-arm/seven-precision smoke were exercised. Independent source review
  then found that the first harness normalized an empty database result to
  None, while the real helper returns `[None,None]`. The original development
  outputs in `development/controller_smoke/` are retained as superseded smoke
  evidence, **not reported conformance results**. The actual dosing code can
  raise on that sentinel. The upstream outer function controller catches
  exceptions and continues later invocations. The corrected harness must
  preserve the sentinel, record source exceptions and distinguish expected
  missing-value errors from unexpected failures before its full run.
- Three additional pinned framework files were retrieved to establish that
  call/exception chain. `source_manifest_v2.json` checks all ten files; the
  original seven-file manifest remains historical. No original source bytes
  were edited. The full database/application stack and hardware are not mocked
  into a claim of deployment validation.
- `664d78f`: froze the independently audited main harness, script104, database
  runner106, methods, corrected tests and both development smoke histories.
  Thirty controller and seven database tests passed with lint before this
  freeze. The corrected sentinel, expected-exception continuation, unexpected
  exception rethrow and simultaneous-event limitation were reread and recorded
  in `MYCODO_TECHNICAL_AUDIT.md`. No pre-run blocker remained within that scope.
  Historical smoke manifests describe the source when that smoke ran; subsequent
  pre-freeze corrections are not retroactively applied to those records.

## Fixed-opportunity full run

Executed once after `30356c7`:

```bash
docker compose run --rm --user "$(id -u):$(id -g)" \
  -e PYTHONPATH=/workspace:/workspace/src project-shell \
  python scripts/105_mycodo_support.py
```

Stdout: `results/mycodo_study/support_stdout.txt`. Runtime **5.577237 s**.
The two terminal contracts each contain 28,672 exhaustive settings and
326,592 acceptance-word executions / desired schedules. Feasible schedules:
75,240 finite, 56,812 with the supplied quiescent tail. The 200 seeded irregular
cases per contract contain 11,273 acceptance words and 9,404 desired schedules;
feasible counts are414 and365 respectively. All **288 phase/freshness cells**
complete (159 feasible), with **zero mismatches**. These domains overlap and
are not independent physical observations.

The saved-artifact audit checks all three source hashes, the 288 phase rows
and scalar execution of every saved phase witness. It does not rerun the full
experiment. Proof assumptions and human-review limits are in
`MYCODO_FIXED_OPPORTUNITY.md`.

## Real-database full run

Executed once after `664d78f`, **before** the main controller run, using the
isolated-container commands in `MYCODO_DATABASE_METHODS.md`. The server was
InfluxDB v2.7.12, commit `ec9dcde5d6`; the image digest and image ID were
`sha256:b8d940ca9376f85118260f5b6bd236b8a00b1749c3350c5578d4cde8e27f31f2`.
The server had no external network, no exposed host port and tmpfs storage.
The test client joined its network namespace. Disposable credentials were
generated in memory and were not saved. A shell EXIT trap removed the server;
the later Docker inventory found no remaining fixture container.

Start: 2026-12-22 22:21:32 UTC. **20/20 cases pass, zero mismatches**;
runner elapsed time **0.317167 s**. Stdout: `database_stdout.txt`. Fixtures,
queries, actual/expected values, database health and manifest are in `database/`.
The independent saved-artifact audit rechecked all 20 selections and query
contexts, four hashes and cleanup; see `MYCODO_DATABASE_RESULTS.md`.

## Controller-function full run

Executed once after database conformance passed, with frozen revision `664d78f`:

```bash
docker compose run --rm --user "$(id -u):$(id -g)" \
  -e PYTHONPATH=/workspace:/workspace/src project-shell \
  python scripts/104_mycodo_study.py
```

Stdout: `controller_stdout.txt`; runtime **9.813534 s**. Completed 1,050 matrix
cases, seven precision cases, seven policies using all 121,244 recorded arrival
times, and 144 rows comparing two policies on 72 schedule instances. Exactly
48 instances are compiler-feasible; all 48 witnesses match actual function
execution including the supplied tail. No unexpected exception terminated the
run and the schedule mismatch list is empty.

There are **25,456 expected missing-reading TypeErrors** across all saved
controller streams. These real source behaviors remain in
`controller/controller_errors.csv.gz`; zero model mismatches does not mean
zero controller errors. The earlier incorrect missing-row development mock
was never used for this frozen full run.

The trace audit independently reaggregated all 15,855 summary values across
1,057 matrix/recorded rows, checked all 144 schedule rows and seven precision
cases, read 45,655 request events, 183,185 publication events and 570,381 query
events, and verified all 11 source/input hashes. Original source IDs map to
the recorded timestamps. Details: `controller/postrun_audit.json` and
`MYCODO_CONTROLLER_RESULTS.md`. No research rerun was needed.

## Final checks and release

The complete repository suite ran once after the full studies:

```bash
docker compose run --rm --user "$(id -u):$(id -g)" \
  -e PYTHONPATH=/workspace:/workspace/src project-shell \
  pytest -q -p no:cacheprovider
```

**541 tests passed in 6.19 s**, with 14 existing Matplotlib/Pyparsing deprecation
warnings. Focused Ruff checks of scripts104–108, both new source modules and
their three test files passed using `--no-cache`. Logs are `tests_stdout.txt`
and `lint_stdout.txt`. The full-run source hash audit checks 3 support, 4 database
and 11 controller manifest entries, plus all 10 pinned upstream source/license
files (`validation_summary.json`). No full-run failure record or mathematical/
database mismatch was found. Expected controller exceptions remain explicit.

`python scripts/108_mycodo_integrity.py check` passed: **all 676 protected files
unchanged**, no added protected files and no forbidden graphical outputs. The
baseline is the integrated R11 paper, not the obsolete R10 paper snapshot.
`integrity_check.json` and `integrity_stdout.txt` retain the exact check.

The consolidated report and figure/table instructions received an additional
read-only internal check against saved values; it found no concrete error or
blocker. All such agent checks are AI-assisted, not human author sign-off.

Completed source, methods, small compressed traces, results and documentation
are committed and released as `isa-mycodo-software-study`. No third-party raw
dataset, ignored Mycodo code cache, credential, manuscript or graphic is added.
The author declarations remain blank. The release does not claim complete
application installation, physical benefit or unconditional single-use behavior.

## Reproduction boundary

Every full runner refuses an existing output directory. Reproduce in a fresh
directory with its `--out` argument; preserve the original artifacts. The
controller and database streams have separate methods, source manifests and
stdout records. Source retrieval is script107, with a new `--manifest` path
when rechecking an existing cache. The GPL license remains with the ignored
source cache; the repository records exact hashes and immutable download URLs.

Docker uses the existing `hydroponics-project:latest` image. No Python package
or application dependency was added. The database fixture's official image is
pinned by digest in `MYCODO_DATABASE_METHODS.md`; it runs with no host port or
external network and disposable storage. Source-level timing is simulated;
physical output devices are never contacted.
