# Mycodo software study: authorization and frozen protocol

2026-12-22. Starting project revision: `952859d`, following the source
assessment. The manuscript is revision `isa-finite-age-r11`. The author has
authorized the complete software study described in
`MYCODO_ASSESSMENT_AND_PLAN.md`. No additional approval is needed for these
local, simulated-hardware runs. New physical data collection, manuscript and
image changes remain outside scope. Author declarations remain blank.

## Scope and preservation

Use pinned Mycodo v8.20.3 commit
`f243e649c0a846fe83fe94907c7f2c23bdc2c473`. The original controller and
Verification function modules run without source edits, behind explicit
clock/database/output mocks. Record every mocked boundary. Fetch the code and
license into an ignored cache with script107 and verify hashes before use.
No real pump, GPIO, controller installation or external service is involved.

New research outputs go to `results/mycodo_study/`, methods/proofs/results
to `docs/theory/MYCODO_*.md`, and separate scripts104–108 plus focused tests.
Script108 records a fresh R11 protection baseline; the older R10 baseline is
not reused against the subsequently edited R11 paper. Preserve prior results,
raw observations and the pre-existing untracked `Au25Contingency.pdf` and
`data/Actual/`. Do not build LaTeX, run graphics generators or update Literati.

Commit this protocol, then commit each numerical runner with its detailed
domain before the full run. Development tests/smokes are allowed and labelled
separately. Full result directories refuse overwrite; failures, exclusions and
unexpected results must be retained. This is a post-review study informed by
the source audit, not preregistration or independent field confirmation.

## Questions and decisions fixed before execution

1. Can the unmodified controller reproduce the source-derived held-reading
   examples, and does its actual scheduling expose qualifications to the
   ideal period-based argument?
2. Does Verification extend the influence of the same original acquisition
   by publishing fresh database rows, and does shorter downstream age fix
   stored-row reuse without necessarily fixing original-source reuse?
3. What changes when original acquisition timestamps are preserved, or when
   a diagnostic comparator has stronger invalidation/output authority?
4. Do healthy frequent sampling and new equal-valued acquisitions remove
   apparent obstructions? Retain these negative controls.
5. Can a small fixed-opportunity interval criterion correctly predict requests
   under its stated assumptions, including boundary and post-horizon cases?

No hypothesis requires a proposed gate to win. A simple policy sufficient for
the tested contract is a reportable result. Request reductions alone are not
physical benefit and repeated requests are not inherently erroneous.

## Three numerical streams

**Controller functions (script104).** The detailed methods specify every
policy, grid and event order before the run. Include original direct inputs,
withholding, built-in Verification, shorter positive expiry, origin-preserving
Verification and a diagnostic once-per-source/invalidation comparator with
its stronger authority identified. Include the fixed-policy schedule control.
Test healthy15s acquisition, sparse sampling, stopped updates, agreeing stopped
sources, disagreement, fresh equal-valued readings, phase offsets, expiry
boundaries, exact loop-time equality and delayed execution. The existing NFT
clock is a transplanted irregular-arrival stress trace, not a Mycodo field log.

Save original IDs/times, stored-row IDs/publication times, query/decision/request
times, request counts per identity, source ages, contract violations, service,
misses/extras where a plan exists, and requests after the horizon. Label all
imposed freshness/schedule requirements as analytical sensitivity contracts.
Source timestamp preservation changes the interface and must not be relabelled
as acceptance-only control. Query/exception/pump mocks limit the validation
claim to the tested functions and boundaries, not the entire deployed stack.

**Fixed-opportunity criterion (script105).** Independently enumerate accepted
source subsets on a bounded domain and compare achievable request subsets
against the safe-support union condition. Separate ideal zero-age mathematics
from the actual Mycodo zero-range API behavior. Check arbitrary decision clocks,
arrival timing, finite versus supplied-tail contracts, singleton witnesses and
the isolated-request/freshness condition. Detailed domain and counts belong
in the committed proof/method note. This is a small engineering bridge, not a
claim to have invented interval coverage.

**Database conformance (script106).** Compare the actual pinned query helper's
generated Flux and a local InfluxDB2 instance against the mock. Include lower
boundary inclusion, stop-time exclusion, latest selection, equal-valued new
records and the zero-age fallback. Pin the image identity and save queries,
responses and versions. Use only synthetic fixtures, an ephemeral database
and private access; no credentials are stored in the repository. Remove the
task's container/volume afterward. If the real database cannot run, preserve
the failure and narrow the claim rather than silently declaring conformance.

## Reporting and stopping

Full runs require source hashes and their frozen git revision in manifests.
Any changed-source rerun gets a new directory and explanation. Do not modify
the previous paper's successful/failed results or reinterpret transplanted
timestamps as a measured Mycodo deployment. A source-equivalent harness and
database fixture still do not validate physical dosing, full daemon concurrency
or human proof review. A configured default is not evidence of its prevalence.

Save a consolidated report, raw numerical values and future figure/table
instructions without rendering them. Include all policy outcomes and whether
the practical-significance gap is narrowed, genuinely closed, or still open.
Record test/lint, source audits and protected-file results; commit and push
the completed change set under the standing repository workflow.
