# Gate-limit theory, second protocol: controller-output replay

Declared 2026-12-19 and committed with `scripts/80_gate_replay.py`, the
simulator `gate_theory.supervise` and their tests before the script has been
run on any measured log. A `--smoke` run on synthetic records was used during
development. No new data are collected. This protocol answers a pre-submission
review of `Paper Files/main_theory.tex`.

## Why a second protocol

The first protocol (`PROTOCOL.md`) counted commands by the reading that
supplied the held value. Three defects follow.

1. A reading that is refused does not stop the held value from authorizing a
   dose until the held value expires. A held unflagged value is not a fault
   episode, so the first protocol could not see this.
2. The episodes change with the gate, so two gates were not compared on the
   same events.
3. Flagged readings were called faulty and unflagged readings healthy without
   a reference.

## What has already been seen

Everything in `RESULTS.md`, including run-length profiles, source-attributed
command counts and the frontier. Not yet computed: any command count on fixed
external windows, any replay with an injected freeze on a measured trace, any
policy with a maximum age other than the site value, a latched alarm, a
value-dependent cap, a lockout, an interlock, and total commands under these
policies. This is retrospective evidence, not an untouched holdout.

## Terms

- Field readings are **flagged** or **unflagged** (`flags()` of `scripts/74`).
  **Healthy** and **frozen** are used only for injected freezes, where the
  state is known by construction.
- **Accepting a reading** is the gate's decision. **Authorizing a dose** is
  the supervisor's decision on the last accepted reading (the source), which
  stays valid through a maximum age `A` (valid at age equal to `A`).
- Sites, rules, flags, gap rule and site timing are those of `PROTOCOL.md`:
  S0 has `P` = 32 s, `L` = 600 s, `A` = 64 s, step 16 s; S1 has `P` = two
  samples, `L` = 0, `A` = four samples, step about 10 s.

## Policies (all rows are replayed on identical inputs)

| Family | Settings |
|---|---|
| naive | every finite reading, no persistence |
| timers | range check, `P`, `L`, site `A` (the reference controller) |
| bound | timers with bound rejection |
| cap | bound + run cap `c` in {1, 2, 3, 4, 8, 16, 64}, hold age `A` in {0, 1, 2, 4} steps |
| latch | bound + cap `c` in {2, 4, 8, 16}, `A` = 0, alarm latched when a run exceeds `c`, cleared after 3 accepted readings |
| value cap | bound + a cap per reading value, equal to the 0.5, 0.9, 0.99 or 1.0 quantile of the run lengths seen at that value in the first 40 % of the record (overall quantile for unseen values), `A` in {0, 4} steps |
| lockout | timers, no demand when the source is below half the low setpoint (EC only) |
| budget | timers with a tumbling hourly budget: 1, 2 (S0); 10, 50, 200 (S1) |
| interlock | timers, stop after 3 or 15 commands without a change of the source value |

`A` = 0 is immediate inhibition. The budget and the interlock use command
history and are reported separately from the gates.

## Analyses

**F1, field replay on fixed windows.** A window is the set of samples within
`R = P + A_site + one step` after any flagged reading (the flagged reading
included). Windows depend on the raw record only. For each series and policy
report: all commands, commands inside windows, those whose source was flagged,
those whose source was an unflagged held reading (age above zero), and
commands outside windows. Service outside windows is the share of the timers
commands outside windows that the policy matches one-to-one in the same
direction within four steps. Also report the unflagged readings the policy
refuses, on the whole record and on the last 60 %. For S1, report how often
the naive replay equals the logged request in the same row. Descriptive.

**F2, injected freezes.** Onsets are drawn in the last 60 % of each ruled
series, where a segment of 128 context samples, the longest freeze and the
recovery contains only unflagged in-range readings and no gap. Two samples per
series with a fixed seed: up to 150 onsets whose frozen value demands an
executable action ("demand") and up to 300 uniform onsets ("uniform"). The
freeze repeats the reading at the onset for 60, 300 or 1800 s and the recorded
readings then resume. The recovery is the larger of the cooldown and eight
steps. Each segment is replayed from its first sample with empty controller
state, once clean and once per duration, under every policy.

Scores at the controller output, over the freeze and the recovery, against the
timers policy on the clean segment: commands matched one-to-one in the same
direction within four steps, **extra** commands (unmatched), **missed**
commands, **wrong-direction** commands (an extra command within four steps of
an opposite reference command), delay of matched commands, commands inside the
freeze, and accepted frozen repeats. The clean replay of each policy is scored
the same way to give its service loss without a fault. The plant does not
respond to replayed doses, so these are counts of what the controller would
have requested, not of closed-loop effects.

**F3 to F6, descriptive.** F3: deterministic (0-1 knapsack) and randomized
frontiers for 30-sample freezes on the 14 cells. F4: rolling transfer of the
healthy loss between five consecutive time blocks. F5: sampling and gap
statistics of the S0 log, and a series inventory. F6: one annotated trace of
the longest flagged EC run in chamber trial T3.

## Hypotheses fixed in advance

**H1 (Proposition 5, deadline).** For the cap family, no command inside a
freeze is later than the time of the last accepted repeat predicted from the
run length at the onset, `min(c - r, D)` samples after the onset (or `r - c`
samples before it if `r > c`), plus `A`. *Prediction:* zero violations.

**H2 (timing rule).** Take the demand onsets at which the frozen value starts
a new demand under the policy (run length one, different demand at the
previous sample). If the deadline of H1 is earlier than the onset plus `P`,
no command occurs inside the freeze. *Prediction:* zero violations among at
least 100 such cases. *Also reported:* the share of the complementary cases
(deadline not earlier than onset plus `P`) with at least one command inside
the freeze, which is the held-value dosing that the first protocol missed.

**H3 (value-dependent cap).** For each of the 13 ruled cells, on uniform
onsets and 1800 s freezes, compare the accepted frozen repeats of the value
cap at quantile 0.99 with the global caps (`A` = 0) interpolated at the same
loss of unflagged readings on the last 60 %. A cell improves if the value cap
accepts at least one reading fewer. *Prediction:* at least 7 of 13 cells
improve. This prediction can fail.

Everything else in this protocol is descriptive. Failed predictions are
reported as failures. Analyses added after the run are labelled exploratory.

## What this protocol cannot show

No reference probe, no relay log and no delivered volume exist for S0, and
none can be collected. An injected freeze is exact for a sensor that repeats
its last value, and says nothing about drift, bias or a wrong but moving
reading. The unflagged recorded readings stand in for the true quantity.
