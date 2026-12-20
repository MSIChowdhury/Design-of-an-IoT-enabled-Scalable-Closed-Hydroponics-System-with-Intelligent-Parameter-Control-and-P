# ISA Transactions cover letter — author-review draft

This draft matches `main_theory.tex`. It has not been sent. Before using it,
the authors must confirm their approval, originality/exclusive-submission
declarations and the journal's submission-form choices. The title page still
needs author-confirmed contributions, funding, acknowledgements and complete
contact details. No statement below substitutes for those confirmations.

Dear Editor,

Please consider “Request-Schedule Realizability through Measurement Gating
before Persistence and Cooldown” for ISA Transactions as an analytical article
within the journal's Analysis scope.

The manuscript asks whether accepting or refusing measurements before fixed
controller timers can reproduce a specified subset of nominal dosing requests.
It derives the exact minimum internal omission run imposed by persistence
restarts. This characterization yields a retained-request bound under a
bounded-duration freeze constraint and a condition for equivalence to selecting
already generated requests.

The contribution is a restricted interface characterization. Timed enforcement,
measurement-interface enforcement, sliding-window budgets and minimum off-time
constraints are established precedents and are explicitly acknowledged. The
result assumes regular sampling, immediate source expiry, empty initialization,
sustained executable demand and exact-time request preservation. It supports
checking compatibility with a specified schedule rather than establishing
physical dosing safety.

The manuscript includes an analytical schedule example and timing substitutions
from an existing NFT deployment and a public chamber dataset. Earlier
hydroponic replays illustrate held sources and the distinction between request
counts and timing matches. They do not evaluate the new periodic construction.
The nominal NFT timings incur no additional placement penalty, and the earlier
negative findings are retained. No new data collection or research experiment
was performed for this revision.

The accompanying supplement preserves the full retrospective protocol, results,
supporting bounds and deployment provenance. The code, the authors' measured
log and the research records are publicly available as described in the
manuscript. AI assistance is disclosed in the article.

Sincerely,

MD Sameer Iqbal Chowdhury, corresponding author

Department of Computer Science, Texas State University, USA

vsj23@txstate.edu
