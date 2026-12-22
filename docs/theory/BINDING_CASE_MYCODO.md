# Candidate real-controller case: Mycodo pH/EC dosing

2026-12-22 follow-up: [source assessment and proposed software study](MYCODO_ASSESSMENT_AND_PLAN.md).
It qualifies the timing and 720-second arguments below, distinguishes raw
acquisition from republished-row age, and records the query helper's zero-age
behavior. The original source-reading record is retained here.

2026-12-21. Follow-up to [R6_BINDING_CASE_SEARCH.md](R6_BINDING_CASE_SEARCH.md), which covered commercial
manuals only. Source reading only: **nothing was run**, and no manuscript, figure or result changed.

## Finding

Mycodo is open-source environmental control software for the Raspberry Pi. Its built-in function
"Regulate pH and Electrical Conductivity" can, with its default settings, dose twice on one stored reading.

| Setting or behaviour | Value in v8.20.3 | Where (`mycodo/functions/regulate_ph_ec.py`) |
|---|---|---|
| Loop period | 300 s | lines 177-179 |
| pH and EC maximum age | 360 s each | lines 217-219 and 239-241 |
| Amount per pH dose | 2.0, duration in seconds by default | lines 273-287 |
| Reading used | latest stored reading within the maximum age | lines 717-720 and 736-739 |
| No reading young enough | no dose from that channel, warning | lines 726-731 and 763-766 |
| Persistence, dose lockout, check that the reading is new | none found in the loop | lines 699-958 |

A reading aged at most 60 s at one loop is at most 360 s old at the next. If no newer reading is stored and
the value is out of range, both loops dose. An older reading is used once.
Setting the maximum age below the period limits each stored reading to one loop.

The file is byte-identical in the v8.16.0 and v8.20.3 downloads.

## What this does and does not support

**Supported by the source:** a distributed hydroponic dosing function whose default hold outlives its dosing
period, so refusing later readings does not always stop the next dose. The design rule "maximum age below
period" follows directly.

**Not supported: that Corollary 1 applies unchanged.** Mycodo doses at fixed loop times. The paper's cooldown
starts at the previous request. If every decision and reading is aligned with the loop (one tick = 300 s), then
`p=0`, `q=1`, `a=1`, the condition `q >= max(p,a)+1` fails and `r_min=2`. With readings between loops, however, a gate
can accept one taken after the previous loop and more than 60 s before the next. That reading serves exactly
one loop. If such a reading exists in every period, **every set of loop times is realizable**, and the
restriction disappears at the price of dosing on a reading 60 to 300 s old. It therefore binds only when
readings are sparse or aligned with the loop, or when the gate must use a reading at most 60 s old.
This is a short hand argument; it is not in the paper and has not been checked by the authors.

## The built-in "Verification" function

`mycodo/functions/verification.py` stores Measurement A only when it agrees with Measurement B (defaults:
period 60 s, maximum ages 360 s). It is a real example of a measurement gate placed before a controller.
It differs from the paper's gate because it does not pass on the source time: the value is stored through
`add_measurements_influxdb` with a new timestamp (`mycodo/utils/influx.py`, lines 144-146 and 172).

- If the sensors disagree, storage stops and the last stored value can still dose twice.
- If both raw sensors stop while their last values agree, the two age limits add up. A raw reading can be used
  for about 720 s, which covers up to three dosing loops.

## Status against the R6 acceptance criteria

| Criterion | Status |
|---|---|
| 1. Identifiable deployed or commercial controller | Partly: identifiable and distributed; no specific installation documented |
| 2. Intervention restricted to accepting or refusing readings | Partly: Verification works this way, but users can edit the code and settings |
| 3. Expiry, persistence and lockout semantics | Expiry and period confirmed; fixed loop, no persistence or lockout |
| 4. The theorem changes a design decision | Partly: the age-below-period rule does; the full theorem needs a fixed-loop version |

The case **narrows but does not close** the "no installed controller" gap. It says nothing about dosing benefit.

## Options for the two open gaps

- **A. Software test.** Run the unmodified dosing function with simulated time and pumps; count requests per
  stored reading over loop phase and sampling interval, before and after setting the maximum age below 300 s.
  Needs a protocol frozen first and a fixed-loop version of the theorem. Requires author approval.
- **B. Bench test.** Tank, pump and pH or EC probe, no plants. Freeze or disconnect the probe and compare no
  gate, simple refusal, the corrected age setting and WindowGate; weigh the dosed liquid and repeat. This is the
  realistic way to measure a dosing effect. It is new data collection, which the authors currently exclude.
- **C. Crop trial.** More than this paper needs.
- A benefit simulated from the existing logs is not advised: the identified dose response failed (0 of 8 cells).

Recommendation: A first, then B if the authors allow it. With A alone, claim fewer unwanted requests, not better dosing.

## Not checked

Default input sampling intervals; how many users keep the defaults; behaviour on real hardware; loop timing jitter.

## Sources (read 2026-12-21, not copied into this repository)

Base: `https://raw.githubusercontent.com/kizniche/Mycodo/v8.20.3/mycodo/`

| File | SHA-256 |
|---|---|
| `functions/regulate_ph_ec.py` | `e639456aa6a94f990ca997dce7872d27d227ef73e65a7e869deab2b2e69edc19` |
| `functions/verification.py` | `d0334fc47d53da7e1d634681d3991aa962def52143daa7433d5e812537fe541c` |
| `utils/influx.py` | `284c45027306ba006b542ebfa623cfae74db267869e0ab7568bbb1e213ab7970` |
