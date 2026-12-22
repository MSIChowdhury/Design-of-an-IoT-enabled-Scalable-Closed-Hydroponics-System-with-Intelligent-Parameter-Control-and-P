# Mycodo real-database fixture: completed results

**All 20 declared boundary cases pass with zero mismatches.** The pinned
Mycodo query/read helper and the study harness agree on the tested timestamp
selection, visibility and point-identity cases when queries execute against
real InfluxDB 2. This is a query-interface check, not validation of the full
Mycodo application or physical dosing.

The full run began at **2026-12-22 22:21:32 UTC** from source freeze
`664d78f0da02c98da7dba2153e4e43bb207687c8`. Runner elapsed time was
**0.317167 seconds**; this is fixture execution time, not an algorithm benchmark.
The server reports **InfluxDB v2.7.12**, commit `ec9dcde5d6`. Its saved image
digest and image ID both identify
`sha256:b8d940ca9376f85118260f5b6bd236b8a00b1749c3350c5578d4cde8e27f31f2`.

## What was actually executed

The complete unmodified `mycodo/utils/influx.py` file was loaded from pinned
v8.20.3 after its SHA-256 check. Its `read_influxdb_single`, `query_string` and
`query_flux` functions ran. Only imported ORM/settings and client transport
were adapted. The adapter submitted the generated Flux to the actual database
and returned the resulting records in the structure the original reader expects.

The adapter prepended a deterministic `option now` to each query. It did not
rewrite the selection filters, age range or `last()` operator. All original
and executed query strings are saved. Database fixture inputs were synthetic;
no actual hydroponic observations, physical outputs or production services
were involved.

## Observed distinctions

| Check | Observed result |
|---|---|
| Age exactly 360 s | Selected; the lower time boundary is inclusive |
| Age 360 s plus 1 microsecond | Excluded |
| Source exactly at query time | Excluded; stop is exclusive |
| Source 1 microsecond before query time | Selected |
| Out-of-order writes | Greatest eligible timestamp selected, not the last insertion |
| Equal values from different acquisition times | More recent timestamp selected; equal numbers do not imply repeated acquisition |
| All expired or no records | Original reader returns `[None, None]` |
| Positive shorter age, 299 s | Exact lower boundary included; 1 microsecond older excluded |
| Configured age 0 or None | A 720 s-old reading is returned through the `-99999d` fallback; these settings do not mean immediate expiry |
| Age 299.9 s | Helper truncates the query duration to 299 s; a 299.5 s-old record is excluded |
| Same series and timestamp written twice | Later value overwrites the point; it is not a second distinct stored row |
| Delayed publication not yet inserted | No visible reading returned |
| Original timestamp 800 s old | Excluded at a 360 s age limit |
| Same original acquisition republished 30 s ago | Selected: the database only sees the publication timestamp |

The final two cases deliberately retain raw-origin metadata outside the
database. They demonstrate a distinction in query semantics, not database
knowledge of the measurement's actual age. Extra raw-ID tags were not inserted
because they would alter series grouping and the behavior of `last()`.

The empty result is materially relevant to the controller harness. Returning
`[None, None]` is not the same as returning `None`; downstream code may handle
these differently. This fixture does **not** establish graceful expiry handling
by the dosing function. That behavior, including any exceptions, belongs in
the actual-function study and must not be silently corrected by the mock.

## Saved artifacts and post-run audit

Artifacts are under `results/mycodo_study/database/`:

- `boundary_checks.csv`: all 20 predicted and actual timestamp/value pairs.
- `fixtures.json`: every synthetic input and provenance field.
- `queries.json`: all 20 generated/executed Flux query pairs.
- `manifest.json`: source freeze, image identity and four source/method hashes.
- `database_health.json`, `summary.json`, `failures.json`: server version,
  completion counts and the empty mismatch list.

A subsequent read-only audit independently rebuilt the expected selection
from saved inputs using timestamp comparisons, visibility and point upserts.
All 20 saved actual outputs agree. It also checked all 20 query contexts and
all four current source/method hashes. No experiment was rerun and no frozen
output was changed. A Docker inventory check found no remaining Mycodo Influx
fixture container; the cached official image remains available for reproduction.
This was an internal AI-assisted artifact audit, not independent human review.

The fixture does not cover InfluxDB 1.x, asynchronous write latency, concurrent
production writers, clock disagreement, ORM/application startup, original client
authentication or hardware. The enclosing study should claim source-faithful
function execution with a checked query mock, not full-stack deployment
validation. Methods and exact commands are in
[MYCODO_DATABASE_METHODS.md](MYCODO_DATABASE_METHODS.md).
