# ISA Transactions cover letter — author-review draft

This draft matches the R16 revision (`isa-hydroponic-r16`) of `main_theory.tex`. It has not been sent.
Author-only contributions, funding, acknowledgement and submission declarations
are intentionally left blank for later author completion. All-author approval,
originality/exclusive-submission declarations and complete contact details must
be confirmed before submission. Remote figure synchronization in Literati is
not verified. No statement below substitutes for those confirmations.

Dear Editor,

Please consider “When Refusing a Sensor Reading Does Not Stop Dosing Requests: Timer Design for Hydroponic Controllers” for ISA Transactions as an analytical article
within the journal's Analysis scope.

A hydroponic controller turns pH and EC readings into dosing requests. Refusing an unreliable
reading is a natural remedy, but the controller can hold an earlier reading and still request a
dose. The manuscript first documents the problem: in one trial of a public chamber,
5,003 of 110,276 logged nutrient requests coincided with an EC reading that we flag as suspect, mostly zeros, and in replays of
injected 30-minute EC freezes our system (ten-minute cooldown) issued three requests per freeze
and the chamber (no cooldown) 179. It then asks which request schedules a gate can realize by
accepting or refusing readings. The central result is exact: with regular sampling, sustained
demand and an empty initial state, every schedule that the timers allow is realizable if and only
if the cooldown exceeds both the persistence and the age limit of the held reading, in ticks. The
discussion turns the results into settings for a hydroponic controller.

The same criterion gives the largest source age that admits a given schedule.
WindowGate decides, at any finite source age, whether every ordered request
window can be met without extra requests, and returns the lexicographically
earliest feasible schedule in expected O(N+K) time for N windows with K allowed ticks. A closed form gives the
largest request count that a gate can guarantee under bounded-duration freezes
at any finite source age, over a finite horizon. The reference implementation
was compared with a separately written tick-by-tick simulator on bounded domains
(1,638,000 schedules under each terminal contract, 682,500 count settings) and
with a Boolean integer program on 585 window problems, with no disagreement.
These checks verify software behavior and are not empirical plant validation.

The evaluation asks when the restriction matters. Over all gap sequences of a
synthetic plan generator with windows of four ticks, every plan is realizable up
to a source age of five ticks and 1.5% at six ticks. A depth-first search that
stores no states suffices on easy plans, but it did not finish within 30 s on six
of 48 plans with an obstruction in the middle, on which WindowGate took less than
0.3 ms.

The contribution is a restricted interface characterization. Timed enforcement,
temporal constraint networks, measurement-interface enforcement, sliding-window
budgets and minimum off-time constraints are established precedents and are
explicitly acknowledged. The exact characterization assumes regular sampling, a declared
finite source age, empty initialization and sustained executable demand. The request
targets and their windows are prescribed before execution. The construction
tests compatibility with that contract; it is not a general scheduling
optimizer or a physical dosing-safety guarantee. The project archives establish
neither a need for exact dose timing nor an immutable acceptance-only interface.

The article reports that the regular-clock assumption fails on our log, on which
acceptance intervals for exact times lose most targets. A fixed gate that accepts
readings through an allowed lateness of 64 s serves 2,136 of all 2,790 targets, or
of the 2,155 targets that have a sample in time, with 13 extra requests. A gate
that also tracks the state of the controller serves the same targets, so the test
shows no advantage of the tracking. We state when the two gates issue the same
requests, and a lateness bound that holds under further conditions. The demand in this test was declared and not measured. A
bounded search of vendor documentation found no deployed controller on which the
restriction binds.

The held-reading mechanism does occur in existing software. We executed the
unmodified pH dosing code of the open-source controller Mycodo in simulated time.
One reading causes two requests although every later reading is withheld. When
the software stores a reading again with a new time, an age limit does not exclude
old readings: 121 of 6,835 requests on our recorded timestamps use a reading older
than 360 s, 99 remain with a shorter limit, and none remain when the original time
is kept. A separate criterion for its fixed dosing times identified 48 of 72
schedules as feasible, and the code realized all 48, against 36 for a policy that
accepts the latest reading. Mycodo doses at fixed times and is open to modification, so this case
supports the motivation and is not a test of the central result. Under the NFT replay settings, cooldown is long
enough to remove any additional upstream restriction at the tested source ages;
the chamber settings illustrate a forced burst after one accepted source.
These are conditional design calculations, not demonstrated deployment
benefits. Existing injected-freeze replays illustrate held sources, request
counts and timing matches; they do not evaluate the new constructions.
Both failed predictions remain explicit. The EC identification model met the
predefined improvement criterion in zero of eight cells, although one cell
slightly improved over Hold. No new data collection, plant simulation or
physical experiment was performed for this revision; the new computations are
software verification, the Mycodo code execution and a timing audit of the
existing logs.

[Authors: confirm the status before sending.] A companion manuscript by the same authors audits
how often faulty readings cause commands at several sites. It uses the same log of our system and
the same public chamber. The logged zero-EC requests of the chamber appear in both manuscripts,
here as motivation. The propositions, WindowGate, the clock experiment and the Mycodo study are
not part of the companion manuscript.

The accompanying supplement preserves the full retrospective protocol, results,
supporting bounds and deployment provenance. The code, the authors' measured
log and the research records are publicly available as described in the
manuscript. AI assistance is disclosed in the article.

Sincerely,

MD Sameer Iqbal Chowdhury, corresponding author

Department of Computer Science, Texas State University, USA

vsj23@txstate.edu
