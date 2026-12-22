# Mycodo finding: assessment, related systems and proposed next study

2026-12-22. Read-only follow-up to `BINDING_CASE_MYCODO.md`, requested by the
author as the new “MyCode” finding. The project note identifies Mycodo. Current
paper baseline is `isa-finite-age-r11`; no manuscript, image, existing result
or controller was changed. This document contains source findings and a
prospective plan, **not newly executed controller results**.

## What this changes for the paper

Mycodo is a stronger practical lead than another hypothetical controller. It
provides public dosing code and a built-in measurement-verification stage that
can be composed upstream of it. The most useful question is whether rejecting
updates, refreshing timestamps or shortening expiry actually limits requests
driven by one original acquisition.

This helps establish relevance of retained measurements. It does not show that
Mycodo implements our request-relative cooldown model, that acceptance-only
intervention is mandatory, or that our gate improves physical dosing. The R10
finding remains: a fixed gate matches the elapsed gate's primary recorded-clock
performance. This case should explain a concrete interface problem, not rescue
an unsupported feedback-superiority claim.

## Source identity and findings

The checked release is **v8.20.3**, tag commit
`f243e649c0a846fe83fe94907c7f2c23bdc2c473`. The published release record identifies
2026-12-18. The three source hashes recorded in the original project note match
the retrieved files. The current development branch has moved to a different
Mycodo 9 layout, so a future study must use the pinned release, not `master`.
See [release](https://github.com/kizniche/Mycodo/releases/tag/v8.20.3).

| Finding | Engineering consequence | Evidence |
|---|---|---|
| Dosing defaults: 300 s period, 360 s maximum stored-reading age; eligible loops can reuse a reading without a new-source check | Under ideal loop timing, one reading can generate two output requests after later updates stop | [Pinned dosing function](https://github.com/kizniche/Mycodo/blob/f243e649c0a846fe83fe94907c7f2c23bdc2c473/mycodo/functions/regulate_ph_ec.py#L699) |
| Loop advances a phase-anchored schedule and skips missed slots | Actual evaluations need not be exactly 300 s apart; this is not cooldown restarted by a request | Same dosing source |
| Ordinary Input model defaults to 15 s; modules can override it | Healthy frequent acquisition is a necessary control case; defaults do not establish universal schedule obstruction | [Input model](https://github.com/kizniche/Mycodo/blob/f243e649c0a846fe83fe94907c7f2c23bdc2c473/mycodo/databases/models/input.py#L25), [creation logic](https://github.com/kizniche/Mycodo/blob/f243e649c0a846fe83fe94907c7f2c23bdc2c473/mycodo/mycodo_flask/utils/utils_input.py#L166) |
| Verification periodically compares cached measurements and writes a derived value without carrying their original timestamps | Agreement between old values can create newly timestamped downstream entries | [Verification](https://github.com/kizniche/Mycodo/blob/f243e649c0a846fe83fe94907c7f2c23bdc2c473/mycodo/functions/verification.py#L167) |
| Storage normally assigns current time; zero `past_sec` takes the fallback long-range query branch | Track original acquisition separately from publication; do not map mathematical immediate expiry to a configuration value of zero | [Storage/query helper](https://github.com/kizniche/Mycodo/blob/f243e649c0a846fe83fe94907c7f2c23bdc2c473/mycodo/utils/influx.py#L107) |

The query uses Flux `range(start:-A s)`: the lower boundary is included and
the stop time is excluded. Thus a record exactly A seconds old is eligible
in the ideal query-time interpretation, while a record exactly at query time
requires careful insertion/visibility ordering. These are database semantics,
not the paper's sample-update convention. [Flux specification](https://docs.influxdata.com/flux/v0/stdlib/universe/range/)

The author's [hydroponic build](https://kylegabriel.com/projects/2020/06/automated-hydroponic-system-build.html)
documents Mycodo operating pH/EC regulation with peristaltic pumps. It provides
physical application context. It does not establish the exact v8.20.3 defaults,
Verification-to-dosing composition, source-dropout behavior or restrictive
intervention rights in that installation. Do not describe the proposed fault
scenario as an observed incident.

## Corrections and limits to the first project note

1. **Count output requests, not measured doses.** Reusing a value may be intended
   controller behavior; it is undesirable only relative to an explicit timing,
   source-age or fault contract. No delivered-volume outcome has been measured.
2. **“Age below 300 s prevents reuse” requires timing assumptions.** It holds for
   one stored row at ideal 300 s-separated evaluations. Late execution followed
   by the next nominal slot can shorten actual spacing. A robust rule needs a
   lower bound on actual decision separation or an explicit source-identity rule.
3. **Stored-row identity differs from raw-acquisition identity.** Reducing
   downstream age may prevent reuse of one derived row while Verification still
   creates multiple rows from the same raw acquisition. Test both identities.
4. **The approximate 720 s influence is an ideal composition argument.** Two
   360 s age budgets can permit a raw acquisition to influence downstream
   decisions for approximately their sum under synchronized clocks and negligible
   delays. Three nominal dosing opportunities are possible in suitable phases.
   Processing/write delay, query time and clock differences must be explicit;
   this is neither a measured result nor an unconditional wall-clock bound.
5. **Zero is not immediate expiry in the actual query helper.** Whether the UI
   rejects zero was not established. Test its actual behavior before any advice
   about configuration; do not recommend setting the option to zero.
6. **The restriction can disappear with available intermediate samples.** For
   ideal 300 s slots and a 360 s expiry, a source more than 60 and less than
   300 seconds old at the desired slot can support only that slot. Healthy
   15 s sampling usually supplies such opportunities. A demand for a source
   no older than 60 s changes this conclusion, but no such installed freshness
   requirement has been documented; it must be labelled a sensitivity assumption.

## Similar systems: evidence, not interchangeable models

| System | Relevant behavior | How to use it |
|---|---|---|
| Home Assistant MQTT + Generic Thermostat | MQTT expiry is disabled by default and retained replay can make an old value available again. In pinned thermostat 2026.12.3, unavailable/unknown events return without clearing cached temperature; optional keep-alive invokes control using that state. | A source-backed example of upstream availability differing from downstream cached control state. Repeated ON commands are not equivalent to dose pulses. |
| ESPHome thermostat | Pinned 2026.12.2 stores sensor state and reevaluates it on timers. A sensor timeout may publish NaN or the last value; the thermostat treats NaN as OFF in its action computation. | A contrasting case for withholding versus explicit invalidation. Hysteresis and minimum-on/off rules differ from our theorem. |
| reef-pi | Aquarium automation and dosing builds are documented, but inspected pH polling returns before control on a read error. | Useful negative/context example. Repeated requests from a cached reading were not established; do not count it as replication. |

Sources: [MQTT sensor documentation](https://www.home-assistant.io/integrations/sensor.mqtt/),
[Generic Thermostat documentation](https://www.home-assistant.io/integrations/generic_thermostat/),
[pinned Home Assistant code](https://github.com/home-assistant/core/blob/2026.12.3/homeassistant/components/generic_thermostat/climate.py#L509),
[ESPHome timeout](https://esphome.io/components/sensor/#timeout),
[thermostat documentation](https://esphome.io/components/climate/thermostat/),
[pinned ESPHome code](https://github.com/esphome/esphome/blob/2026.12.2/esphome/components/thermostat/thermostat_climate.cpp),
[reef-pi pH source](https://github.com/reef-pi/reef-pi/blob/master/controller/modules/ph/probe.go),
[reef-pi dosing build](https://learn.adafruit.com/reef-pi-guide-5-dosing-controller).
The reef-pi URL is a moving branch and would need pinning before execution.
None of these controllers was executed in this investigation.

## What can be done using existing data and software only

### Priority 1: one source-faithful Mycodo demonstration

Freeze a prospective protocol and pin source/license/hashes before running.
Execute the **unmodified dosing and Verification functions** in a Docker harness
with deterministic time, database responses and captured output calls. Keep
all pumps and network services mocked. First compare the query mock against a
small local InfluxDB boundary fixture; otherwise describe results as a function
test, not verification of the full database/application stack.

Record acquisition ID/time, verification input IDs, publication time,
database query time, actual decision time and output-request time. Preserve
the release's query boundaries, update order, exception paths and scheduling.
Do not replace the controller with our own simulator and call that validation
of Mycodo.

### Priority 2: fair policies and scenarios

| Arm | Purpose / intervention authority |
|---|---|
| Direct source, original defaults | Baseline retained-reading behavior |
| Withholding subsequent updates | The acceptance-only authority studied by the paper |
| Built-in Verification, original downstream defaults | Test composed age and timestamp refresh |
| Same Verification with shorter positive downstream age | Test whether a simple configuration fixes stored-row reuse but leaves original-source reuse |
| Origin-preserving Verification | Carry original timestamp/provenance, with the same acceptance/value rule; distinguish this interface change from refusal alone |
| Explicit invalidation or once-per-source output rule | Diagnostic upper-authority comparator only; not evidence of what acceptance-only gating can achieve |

Keep the simple fixed gate as a comparator wherever the experiment asks about
schedule service. Do not remove it because it matched the elapsed gate in R10.

Required scenarios: healthy 15 s acquisition, deliberately sparse acquisition,
stopped updates after an off-target reading, two stopped but agreeing sources,
disagreement, and genuinely new equal-valued readings as a negative control.
Vary acquisition/verification/controller phases; include values around the
300/360 s boundaries and delayed loop execution. Equal values with new source
identities are not automatically a frozen sensor. A plausible sustained demand
can be imposed in software but must not be presented as measured plant truth.

Use the existing NFT timestamps as an additional irregular-arrival stress
trace, labelled transplanted timing rather than an observed Mycodo deployment.
No new crop data or data-identified dosing model is necessary. The earlier
0/8 dose-response result still rules out claiming a validated physical simulator.

Save every run and mismatch. Primary outputs should be requests per stored row
and per original acquisition, original-source age at each request, requests
after a declared freshness budget, target service/misses/extras, and requests
after the evaluation horizon. The last quantity distinguishes finite-horizon
agreement from permanent quiescence. No simulated crop/yield benefit is needed.

### Priority 3: the smallest mathematical bridge

Investigate a short **fixed-opportunity validity result**, not another large
optimization framework. Under empty state, sustained same-direction demand,
fixed expiry, preserved source times, no persistence/extra lockout and known
decision times D, an available source s has ideal support

`C(s) = {d in D : s < d <= s+A}`.

The candidate exact criterion is that desired U is realizable if and only if
the union of all supports wholly contained in U equals U. Accepting safe
sources realizes the union; any source covering an unwanted decision cannot
be accepted. This elementary interval argument could supply an independent
oracle for the real-code tests. It requires formal review and correct modeling
of arrival/query ordering; it is not a claimed novel theorem at this stage.
Quiescence must include post-horizon decisions through expiry. Timestamp
rewriting requires a different support model and cannot silently use this one.

This is preferable to substituting p=0,q=1,a=1 into a theorem whose cooldown
resets after requests. Any isolated-request/freshness trade-off must state
whether freshness is a documented requirement or an imposed sensitivity.

## Novelty and a stopping rule

Preserving age/provenance is not a new discovery. The established
[Age of Information survey](https://arxiv.org/abs/2007.08564) treats freshness
relative to source generation, and
[OPC UA source-timestamp semantics](https://reference.opcfoundation.org/specs/OPC-10000-4/7.11.3)
preserve timestamps through servers while distinguishing source from server
time. OPC UA source time can describe a value/status change rather than every
physical acquisition, so it is not automatically a sensor-sampling clock.

The defensible contribution would be **exact request consequences under a
stated interface, demonstrated using real controller code, and a verified
design rule for that interface**. One Mycodo study plus the compact comparison
above is enough; three new platform benchmarks or another crop trial would
expand the paper without resolving the main question more directly.

Proceed toward paper integration only if the harness reproduces the source
semantics, the mathematical oracle matches within its declared scope, and a
consequential example survives healthy-sampling and simple-policy controls.
If a shorter expiry or timestamp-preserving rule is sufficient, report that
result rather than inventing a need for WindowGate. If no realistic binding
scenario remains, use Mycodo as motivation/limitation and retain the paper's
conditional theory scope. Never label software request reductions as measured
safer dosing or crop improvement.

This plan is ready for a separately authorized software run. No new experiment,
third-party installation, manuscript/figure change or human proof approval was
performed here. Real-world prevalence, the exact deployed composition and
physical benefits remain unverified.
