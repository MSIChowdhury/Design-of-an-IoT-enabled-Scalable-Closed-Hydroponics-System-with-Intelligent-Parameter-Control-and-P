# Bounded search for a documented binding controller

2026-12-20. This addresses panel T01/T02/T15. No manuscript or bibliography was
edited. This search does **not** establish a deployed acceptance-only controller
whose measurement-expiry, persistence and cooldown semantics exactly match the
finite-age theorem in its restricted region. Significance remains open.

## Acceptance criteria

A strong binding example needs all of: (1) an identifiable deployed/commercial
controller, (2) a documented restriction to measurement acceptance/refusal for the
proposed intervention, (3) the relevant measurement-hold expiry, persistence and
request-lockout semantics, and (4) settings or a required timing contract for which
the theorem changes a design decision. Merely finding “hold last value” or a dose
limit is insufficient. An output hold is not automatically a measurement hold.

## Sources inspected

| Primary source | What was checked | Consequence for this paper |
|---|---|---|
| [Bluelab, Lockouts Explained](https://support.bluelab.com/hc/en-us/articles/360000117416-lockouts-explained), full short page | An ineffective-control stop after 15 doses without the specified directional response; low-conductivity lockout below 0.2 EC. | Supports practical inhibits already acknowledged. Does not specify the theorem's finite measurement-expiry setting or an acceptance-only intervention constraint. |
| [Bluelab, Dosing Inhibits](https://support.bluelab.com/intellidose-dosing-inhibits), full short page | Probe/module failures and value limits can inhibit dosing; an hourly count lockout is available. | The extra inhibits differ from the no-other-inhibitor model. It does not establish a binding case for the theorem. |
| [Xylem/Evoqua, Rivo I Controller electronics-module manual](https://amp.xylem.com/m/262fcc15eab8d505/original/Rivo-I-Controller-Manual-Electronics-Module.pdf), Issue 02-0724, targeted output configuration, printed p.80 | Communication-fault stop behaviour can retain the mA output. | Output retention is not evidence of a retained sensor reading feeding the analysed persistence/lockout cascade. No matching timing contract established. |
| [Emerson, Fisher FIELDVUE DPC2K manual](https://www.emerson.com/is/content/emerson/en/final-control/flow-controls/documents/instruction-manual-fisher-fieldvue-dpc2k-digital-process-controller.pdf), retrieved version September 2026, description and fault-state passages | A continuous PID controller with fault-state output-hold behaviour. | Different output/controller semantics. Do not cite as a measurement-gate binding example. Search snippets showed an older date; the opened PDF gives September 2026. |
| `Code Files/Controller Firmware/README.md`, recovered NFT source provenance | Single-reading control; January source predates experiment 2; authors confirmed later thresholds/lockout. | Source does not establish deployed persistence or the replay's finite source-age contract; users own firmware, so acceptance-only necessity is unproved. |
| `docs/theory/PROTOCOL_V2.md`, frozen replay definition | NFT P=32s, L=600s, A=64s; chamber two-step persistence, no cooldown, four-step age, and the {0,1,2,4}-step age grid. | Chamber positive-age obstruction is an analytical substitution of an authors' replay choice, not a deployed expiry setting. |

## Search scope and limits

Two targeted queries were used: `dosing controller sensor communication failure
"hold last" timeout` and `dosing controller manual "hold" "mixing time" sensor
error`, plus the two already-cited Bluelab pages. Search results for other manuals
were not treated as checked sources. The large manuals were inspected only for
relevant description/hold passages, not cover-to-cover. No vendor was contacted,
no hardware inspected, and no paid literature index searched.

The bounded search does not prove that no suitable controller exists. The current
revision should preserve the distinction between practical motivation, hypothetical
design contracts and documented deployed semantics. New mathematical/software
results do not close this independent application-significance requirement.
