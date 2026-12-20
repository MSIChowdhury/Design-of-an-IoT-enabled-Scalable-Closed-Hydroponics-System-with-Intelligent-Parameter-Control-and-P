# Recovered controller source

These files are the controller and board code of the NFT system, recovered from the
authors' project archive. They date from experiment 1 (December 2023 to January 2024).
The ThingSpeak write key was removed; nothing else was edited.

| File | Original name | Last modified | Role |
|---|---|---|---|
| `raspberry_pi_controller_2024-01-17.py` | `Final Python Code.py` | 2024-01-17 | Raspberry Pi control loop |
| `raspberry_pi_controller_2024-01-14_draft.py.txt` | `January_14_Rasberry_Pi_Code.py` | 2024-01-14 | Earlier draft. It has a syntax error and its control block is commented out, so it could not run as stored. |
| `sensing_board_nano_2024-01-04.ino` | `January_4_Arduino_Nano_1_Sonar_Water.ino` | 2024-01-06 | Arduino Nano: pH, EC, water temperature |
| `sensing_board_nano_report_version.ino` | `November_7_Arduino_Nano_1_Sonar_Water.ino` | 2024-01-11 | Report version with a 7-sample median |
| `actuation_board_mega_report_version.ino` | `November_7_Python_to_Mega_1.ino` | 2024-01-11 | Arduino Mega: CO2, air temperature, humidity, relays |

## What the 17 January control loop does

- It doses on a single reading. There is no range check and no persistence check.
- pH: acid pulse of 0.3 s above 6.5, base pulse of 0.8 s below 5.5, only while EC is above 1000 uS/cm, then a 20-minute wait.
- EC: nutrient B for 1.2 s and nutrient A for 2.8 s below 950 uS/cm, then a 20-minute wait. No water is added, so EC is only raised.
- Water chiller: on above 18 C, off at 16 C. Air cooler: on above 20 C, off at 16 C. No wait.
- CO2 is not controlled in this version.
- A water temperature outside 0 to 50 C is replaced by 21 before logging and control.
- The Nano keeps the previous pH when a reading does not start with a digit, and a failed EC read parses as 0.

## Relation to the published log

The published 30-day log is from experiment 2 (27 February to 28 March 2024), six weeks
after this source. The authors confirm that experiment 2 ran the thresholds reported in
the manuscripts (pH 5.8 to 6.5, EC 1000 to 1500 uS/cm with nutrient and water dosing, a
10-minute wait), so the thresholds in this January source are an earlier version. The
control structure is the same: each reading is compared with its band as it arrives. The
log contains 39 isolated water-temperature readings of exactly 21.0 between neighbours
more than 1 C away, which matches the substitution above.

## Sensitivity: the earlier January thresholds replayed on the log (post hoc)

This is not what ran in experiment 2. It shows how the result moves under the earlier
thresholds.

`make firmware-audit` (`scripts/82_firmware_rule_audit.py`) writes
`results/tables/firmware_rule_audit.csv`. A command is flagged when its reading is
outside the physical range, at a declared bound, or a heuristic spike, as in the audit.

| Rule | Channel | Commands | Flagged | Share |
|---|---|---|---|---|
| 17 Jan source | pH | 257 | 114 (78 out of range, 27 at bound, 9 spikes) | 44% |
| 17 Jan source | EC | 6 | 6 (2 at bound, 4 spikes) | 100% |
| 17 Jan source + range and 32 s persistence | pH | 64 | 0 | 0% |
| 17 Jan source + range and 32 s persistence | EC | 0 | 0 | -- |
| 14 Jan draft | pH | 446 | 134 | 30% |
| 14 Jan draft | EC | 7 | 7 | 100% |
| 14 Jan draft + range and 32 s persistence | pH | 197 | 0 | 0% |

For comparison, the audit's assumed naive rule (10-minute wait, pH band 5.8 to 6.5) gave
655 pH commands with 125 flagged (19%), and 535 EC commands with 6 flagged. Most of those
EC commands lower EC above 1500 uS/cm, which the documented controller cannot do.

The chiller and air cooler switch on 4 and 1 times under the 17 January thresholds,
because both temperatures stay above the switch-on level almost all the time. One chiller
switch-on follows a substituted 21.0 reading. The draft CO2 rule (on below 2000 ppm, off
at 2100 ppm) switches on 15,124 times, 384 of them from flagged readings; it was
commented out in the source.

Limits: the replay is open loop (doses do not
change later readings), and each logged row is taken as one controller reading.
