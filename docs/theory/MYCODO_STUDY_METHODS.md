# Prospective pinned-function Mycodo experiment

Specified before full execution on 2026-12-22. This is a post-review software
follow-up informed by previously read source, not blinded confirmation or a
physical dosing experiment. Freeze these methods, runner104, harness and tests
before full execution. Retain every run; runners refuse an existing output path.
No manuscript, image, historical output or raw observation is changed.

## What executes and what is mocked

The cache contains release v8.20.3 at commit
`f243e649c0a846fe83fe94907c7f2c23bdc2c473`. Whole unmodified `regulate_ph_ec.py`
and `verification.py` modules are imported with hash verification. Their actual
constructors, `initialize()` and `loop()` methods execute. Framework imports,
configuration retrieval, measurement queries/storage, clocks and output threads
are mocked. Thread creation invokes the captured output call synchronously;
there is no pump, daemon, network or volume measurement. Source exceptions are
recorded. This is a function-level test, not an installed-stack trial.

An independent source audit found that missing measurements return the truthy
sentinel `[None,None]`, passed unchanged through `get_last_measurement`.
Verification rejects its None value, but dosing attempts a threshold comparison
and raises TypeError. The actual `controller_function.py` wrapper logs loop
exceptions and continues subsequent invocations. The harness follows that
continuation only for expected missing/None measurement TypeErrors, saves every
exception with its component/time/row identity, and rethrows unexpected errors.
Expiry therefore suppresses output through a recorded exception in this release,
not necessarily the dosing function's intended missing-measurement warning path.

The channel is pH only: source A and B have imposed value5, default pH setpoint,
hysteresis and danger thresholds are retained, EC is disconnected, email is
disabled, output channels are mock devices. Source samples identify distinct
acquisitions even when values remain equal. Under these settings each eligible
decision generates one same-direction request. “Request” is not “bad dose.”

The framework adapter assigns custom-option defaults from the actual module's
`FUNCTION_INFORMATION`, then explicit experimental settings. It does not run
UI validation. The query mock includes the lower timestamp bound and excludes
the upper query time, applies integer-second range conversion and the actual
zero/None long-range fallback. Script106 independently compares this predicate
and the actual query builder against a local InfluxDB fixture. Missing values,
NaN and None are separately tested without sanitizing the controller logic.

Influx point identity is stream/channel/timestamp: writing again at the same
timestamp upserts, rather than creating a new stored row. Keep a separate write
event for every publication. Acquisition ID/time, row ID/timestamp, publication
time, query/decision/request time and both verification-input identities are
saved. Under the unchanged average=False setting the output value is A, so
origin-preserving storage uses A's original time; B's original time and maximum
age of either verification input are also recorded. This is a proposed boundary
adaptation, not the unmodified Verification storage behavior.

## Policies

1. `direct`: raw A goes to the unchanged dosing function, age360s.
2. `withhold`: only the first A/B acquisition is admitted, then all later
   updates are refused. This is an exposure probe, not a fault detector.
3. `verification`: original Verification publications feed dosing, age360s.
4. `verification_short`: same, dosing age299s.
5. `origin`: Verification's acceptance/value rule unchanged, storage adapter
   preserves A's original timestamp, dosing age360s.
6. `origin_short`: origin-preserving storage, dosing age299s.
7. `once_per_raw`: unmodified Verification/dosing, but the output adapter admits
   at most one request per original A identity. Save all attempts and all
   admitted calls; this arm has extra output authority and is not an acceptance
   gate or an implemented firmware safety feature.

## Full matrix: 1,050 cases

Five source histories through horizon1800s: healthy15s (new IDs/equal values),
sparse300s, sparse600s, stopped after the first acquisition at0, and
disagreement after the first acquisition. The last history uses A=5 and B=20
after15s, exceeding the default allowed difference10; it does not identify
which physical sensor would be wrong. All other source values are5.

Cross all histories with dosing phases{0,10,60,75,299}s, Verification
phases{0,15,59}s, two dosing invocation patterns and seven policies. Ordinary
invocations occur1ms after each nominal slot. The second pattern delays the
first dosing invocation by299s, retaining the next nominal call. It tests
short actual spacing under phase-anchored scheduling. Default dosing period300s
and Verification period60s are retained. Nominal source/event equalities are
handled by the query's exclusive stop bound, not artificial epsilon matching.

Run through3000s with no new acquisitions after1800s. Verification and dosing
continue, exposing post-horizon requests. The1200s tail exceeds the positive
age budgets in these cases; it is not an infinite-horizon proof or valid tail
for the separate zero-age fallback case.

Primary outcomes: request attempts/admitted calls, counts through1800s and
after it, requests per stored row and original A acquisition, repeated counts,
original-source age at each request, and requests using a source older than
the declared360s budget. That budget labels the software contract, not measured
chemical harm. Save publication/query/request detail and both input ages.

## Recorded timestamp stress: seven arms

Use all121,244 existing NFT timestamps in their original strictly increasing
order, translated to start at0. Do not use measured pH values: impose the same
sustained demand/equal new source values. Execute all seven policies at dosing
phase10s and Verification phase0, nominal invocation+1ms. Stop acquisitions
at the last recorded timestamp and continue functions for1200s. This transplants
an observed arrival clock into the software model; it is not a Mycodo field
deployment or reconstruction of the NFT controller.

## Schedule comparison: 144 cases

Acquisition periods{15,300,600}s, dosing phases{0,10,75}s, ages{299,300,360,361}s,
and two required patterns through1800s: repeated110 and alternating isolated
requests. Use actual decision times through3000s to forbid post-horizon extras.

Compare two predetermined acceptance policies: the independent fixed-opportunity
compiler chooses sources whose supports avoid unwanted decisions; `fixed_latest`
accepts the latest available source before each desired target. Both use the
same observations and desired times. Full plan knowledge is allowed equally.
Execute every available witness through the real Mycodo loop and compare exact
request indices. Infeasible compiler cases are saved, not silently treated as
successful empty schedules; the simple fixed policy still executes. This is
not a comparison against R10's different persistence/cooldown supervisor.

There are72 instances and two policies each, hence144 rows. The primary check
is zero compiler-witness disagreements with real function execution. A fixed
policy's mismatch is an observed comparator outcome, not a failed theorem.

## Precision cases and development checks

Seven separately saved precision cases cover source ages359.999,360,360.001s,
same source/query timestamp, age0 fallback, exact timer equality followed by a
call1ms later, and a late decision at599 followed by600 using source598 with
age299. Exact timer equality is special: the real while-loop does not advance
its schedule at equality, so another immediate invocation can issue a second
request. This is tested explicitly rather than concealed by nominal offsets.

Focused tests additionally cover missing input, None, NaN, disagreement,
upsert identity, healthy equal-valued new acquisitions, invalid configurations,
and per-source suppression. Four focused tests compare simultaneous publication
and query with a one-microsecond query delay for default/origin storage. At equal
times the newly timestamped row is excluded but an older origin timestamp can
be eligible. The primary phase10/Verification phase0 avoids this tie and must
be reported separately from aggregate phase comparisons.

A development smoke profile runs seven stopped
cases plus the seven precision cases, omitting the recorded and full schedule
grids. Development output remains separately labelled and is not added to full
run counts. The source-informed stopped example was also exercised interactively
during harness development before this freeze; it is a development check.
The first saved smoke used an incorrect None missing-row sentinel. It remains
preserved as a pre-correction development artifact; a separately named corrected
smoke records the actual `[None,None]` behavior and exceptions. Neither is part
of the full-run counts.

## Interpretation limits

Simpler configuration or origin preservation may suffice. Report that outcome
without claiming WindowGate or feedback is necessary. A lower age does not
by itself enforce one request per raw identity through republishing. A once-per-
identity output rule has stronger authority. Timing jitter, asynchronous DB
visibility, clock synchronization, multi-channel priority, physical pump behavior,
UI configuration validation and real sensor fault truth remain outside the
main function model. No physical benefit or human proof approval follows.
