# Mycodo function-level technical audit

2026-12-22. This is an AI-assisted internal, read-only review of the controller
harness, runner 104 and their methods/tests, followed by documentation of the
findings. It is not human author verification, external peer review, or a
physical experiment. No full study was run during this audit. The supporting
interval model was authored by this audit agent, so its discussion below is
not an independent review of that proof.

## Material blocker found and corrected before the full run

The first harness returned Python `None` when a measurement query found no
row. The pinned Mycodo release instead returns `[None, None]`, which is truthy.
Its base controller passes this result through unchanged. In the actual dosing
function this reaches a numerical comparison and raises `TypeError`; the
Verification function checks the missing value and returns. Thus the original
adapter hid a real source-level exception, even when the request count was
unchanged.

The relevant original sources at commit
`f243e649c0a846fe83fe94907c7f2c23bdc2c473` were inspected in the local cache:

- [Influx helper, missing-result sentinel, line 437](https://github.com/kizniche/Mycodo/blob/f243e649c0a846fe83fe94907c7f2c23bdc2c473/mycodo/utils/influx.py#L437).
- [Base controller, unchanged delegation, lines 529–530](https://github.com/kizniche/Mycodo/blob/f243e649c0a846fe83fe94907c7f2c23bdc2c473/mycodo/abstract_base_controller.py#L529).
- [Function-controller wrapper, exception logging and continuation, lines 75–77](https://github.com/kizniche/Mycodo/blob/f243e649c0a846fe83fe94907c7f2c23bdc2c473/mycodo/controllers/controller_function.py#L75).

After correction, the harness was reread and confirmed to return `[None,None]`.
Its event runner records the exception type, message, component, time and row
identity. It continues only for a dosing `TypeError` associated with a missing
row or a row whose value is `None`; unexpected exceptions are recorded and
reraised. This narrower exception policy avoids treating unrelated failures as
successful simulations. Continuing subsequent function invocations is supported
by the real outer wrapper, although that wrapper and its polling cadence are
not executed by this function-level experiment. Expiry can therefore prevent
requests through a recorded exception, not necessarily through the function's
intended missing-value warning branch.

The corrected tests explicitly cover missing/None inputs and unexpected errors.
Runner 104 saves `controller_errors.csv.gz` and per-case exception counts.
The original development smoke remains in `development/controller_smoke/`;
the corrected smoke is separately retained in
`development/controller_smoke_corrected/`. The latter saved summary contains
seven policy cases and seven precision cases. These are development checks,
not the full experimental results. **The sentinel blocker is resolved in the
reviewed source.**

## Execution, comparison and boundary checks

The harness imports both complete, unchanged pinned function modules after
checking their hashes, and calls their actual constructors, initialization and
loop methods. Framework services, queries, storage, clock and output threads
are adapters. Consequently the experiment supports claims about these pH
function paths under the stated adapters; it is not execution of the installed
Mycodo stack, electrical output, pump delivery or agronomic response.

Preloaded raw rows remain invisible until their timestamp/availability permits
the query. The query upper endpoint is exclusive; the lower age endpoint is
inclusive. The integer conversion and zero/None long-range fallback are explicit.
Latest-row selection and same-timestamp upsert were checked. Origin-preserving
storage is an experimental adaptation: A's acquisition identity/time, B's
identity/time, derived-row time and publication time are kept separately.

Schedule construction and the fixed latest-source comparator use the same
known source and decision sequences. Both have advance knowledge of the plan;
the comparison is not evidence for an online-information advantage. Explicit
post-horizon query tails are included; finite-horizon counts are distinguished
from later requests. The tail claim depends on refusing future arrivals and
covering the possible expiry period. It does not establish perpetual safety
under arbitrary future input or query timing.

## Exact-coincidence limitation

At a simultaneous Verification and dosing event the harness runs Verification
first. An ordinary derived row stamped at that exact event is excluded by the
query's upper-exclusive endpoint. An origin-preserving row with an older
timestamp can already be visible. Therefore differences at aligned phases
include this declared event/visibility convention, not only source-age effects.
The focused tests cover both exact coincidence and a one-microsecond delay.
The primary dosing-phase-10/Verification-phase-0 case avoids this coincidence;
aligned-phase summaries must not be generalized without that qualification.

## Mathematical and evidential limits

`MYCODO_FIXED_OPPORTUNITY.md` proves a safe-support union criterion for known
query times, empty initialization, common finite age, source-preserving
timestamps and sustained executable same-direction demand. It excludes
persistence, request-relative cooldown and additional output inhibition.
Singleton supports characterize universal realizability in this model. The
abstract zero-age case is deliberately distinct from Mycodo's zero-setting
fallback. This does not reuse the manuscript's cooldown theorem as though it
described the Mycodo loop.

The separate scalar acceptance enumeration and endpoint/irregular-clock tests
check bounded domains; they do not replace proof review, establish novelty or
verify deployment applicability. The human authors must still verify the
mathematics, research interpretation and disclosure. The local database fixture
and full numerical studies are separate work; this audit does not claim their
results. No remaining pre-run source blocker was identified within this scope.
