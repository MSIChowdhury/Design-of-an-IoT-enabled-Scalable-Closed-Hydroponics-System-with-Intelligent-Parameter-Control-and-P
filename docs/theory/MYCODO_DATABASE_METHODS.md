# Mycodo real-database boundary check: prospective methods

Date: 2026-12-22. Source/methods must be committed before the full fixture run.
This small fixture checks the database assumptions used by the separate
controller harness. It does not execute the complete Mycodo application,
its ORM, background threads, authentication client or hardware.

## Source and execution boundary

Execute the entire untouched pinned `mycodo/utils/influx.py` module from
v8.20.3, commit `f243e649c0a846fe83fe94907c7f2c23bdc2c473`, after verifying
SHA-256 `284c45027306ba006b542ebfa623cfae74db267869e0ab7568bbb1e213ab7970`.
Run its actual `read_influxdb_single`, `query_string` and `query_flux` functions.
Replace imported ORM/settings and the client transport with a small adapter.
The adapter sends the generated Flux to a real local InfluxDB 2 server and
returns its records in the shape expected by the original reader.

Each query is unchanged except that the adapter prepends
`option now = () => 2024-01-01T12:00:00Z` to fix the fixture clock. Save both
the original generated query and the executed query. The HTTP adapter uses
Python's standard library; it does not add an application dependency.

The server image is the pulled official `influxdb:2.7.12`, pinned as
`influxdb@sha256:b8d940ca9376f85118260f5b6bd236b8a00b1749c3350c5578d4cde8e27f31f2`.
Run it with no external network, no exposed host port and temporary storage.
The project test container joins that server's network namespace to reach its
loopback address. The runner refuses an already configured database, creates
one synthetic bucket, and generates disposable credentials in memory. No
credentials or environment files are saved. Remove the fixture container and
its temporary storage after the run, including on failure.

## Fixed 20-case matrix

All queries select pH, a case-specific device, channel0 and ion concentration.
The default age is360 s unless the case states otherwise.

| Cases | Expected distinction |
|---|---|
| Lower boundary minus/exact/plus1 microsecond | Lower time boundary is inclusive |
| Stop boundary minus/exact/plus1 microsecond | Stop/query-now boundary is exclusive |
| Out-of-order writes | Selection uses timestamp, not insertion order |
| Expired row plus exact boundary row | Last eligible record is selected |
| Two equal values with distinct timestamps/identities | New acquisition is not mistaken for a repeated source |
| All expired; no rows | Original reader returns `[None,None]` |
| Age299 s exact/before lower boundary | Positive shorter-age semantics |
| Age0; ageNone with720 s-old row | Original query falls back to `-99999d`, not immediate expiry |
| Age299.9 s with299.5 s-old row | Actual helper truncates duration to integer seconds |
| Duplicate series/timestamp, later value overwrite | Influx point identity is series plus timestamp, not a new row on every write |
| Publication not yet visible | Only data inserted by the query event is visible |
| Origin-preserved old timestamp; republished old origin | Query age follows the stored timestamp, not external raw-origin metadata |

The twenty cases are fixed in `fixture_cases()` before execution. Metadata
identifiers stay in the saved fixture table; they are not extra Influx tags
that would alter grouping and `last()` behavior. Distinct case devices prevent
cross-case interference. Duplicate points are intentionally written one at a
time and in order. The expected latest row is obtained from the actual study
harness's `latest_row`, after visible point-identity upserts are applied.
Not-yet-visible records are also passed to that helper to test its availability
filter, but are not inserted in the actual database before the query.
Both sides are compared on returned timestamp and value. Identity metadata is
retained for interpreting equal-value cases, not claimed as a database field.

## Commands after source freeze

From the repository root, create an isolated database container, then run the
fixture using the existing project image and workspace UID/GID. The enclosing
shell trap ensures cleanup even if a command fails:

```bash
db_fixture_name="mycodo-influx-fixture-$(id -u)-$$"
trap 'docker rm -fv "$db_fixture_name" >/dev/null 2>&1 || true' EXIT
docker run -d --rm --name "$db_fixture_name" --network none \
  --tmpfs /var/lib/influxdb2 --tmpfs /etc/influxdb2 \
  influxdb@sha256:b8d940ca9376f85118260f5b6bd236b8a00b1749c3350c5578d4cde8e27f31f2
docker run --rm --user "$(id -u):$(id -g)" \
  --network "container:$db_fixture_name" \
  -v "$PWD:/workspace" -w /workspace \
  -e MYCODO_INFLUX_IMAGE_ID="$(docker image inspect influxdb:2.7.12 --format '{{.Id}}')" \
  -e PYTHONPATH=/workspace:/workspace/src hydroponics-project:latest \
  python scripts/106_mycodo_influx_check.py
```

The default output directory `results/mycodo_study/database` refuses overwrite.
Save manifest/source hashes, database health/version, twenty fixture inputs,
every generated/executed query, returned/predicted values, mismatch list and
summary. Exceptions leave a failure record rather than a successful status.
Focused tests exercise query construction and response parsing before freeze;
they do not start the database or execute the full fixture.

Passing this fixture supports the mocked query boundary, filtering, ordering
and point identity for these tested cases. It does not validate asynchronous
write latency, production concurrency, InfluxDB1.x, clock synchronization or
the full Mycodo installation. Those limits must remain in the results report.
