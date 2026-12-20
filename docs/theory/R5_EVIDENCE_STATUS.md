# Evidence, implementation and author-material audit for R5

Prepared 2026-12-20 against the current r4 manuscript at `efedaa8`
(`isa-request-windows-r4`). This checks the review quoted by the author
against the LaTeX, extracted text of the built PDF, existing protocol/results
documents and selected source code. It does not re-evaluate measured data.

## Corrections to the quoted review

| Quoted point | What the current record supports |
|---|---|
| Persistence means “p consecutive readings” | Here `p=ceil(P/Delta)` counts elapsed sampling intervals. If demand begins at tick `s`, its first request is no earlier than `s+p`, requiring `p+1` accepted samples at zero source age. For example, `p=2` needs samples at `s,s+1,s+2`. Cooldown `q` is the request separation in ticks. The prose should not silently switch to a p-sample run convention. |
| The paper has “checks against our 30-day log and public datasets” | The retrospective analyses use the existing logs; they do not evaluate the new schedule compiler. The current PDF explicitly separates these roles in Section 8 and its claim/evidence table. The record spans 29.4 days, conventionally described as the 30-day deployment, with 121,244 observations. |
| 114,250 of 116,901 cases show why the new algorithm matters | These are existing injected-freeze replay cases outside a sufficient source-expiry deadline condition, aggregated across policies and traces. They establish that particular replay outcome, not deployment prevalence, independent trials, physical damage or superiority of WindowGate. They do not test the new construction. |
| Every one of those requesting cases involved held readings | Incorrect. The stored follow-up divides the 114,250 requesting cases into 43,621 using newly accepted repeats only, 23,626 held-only, and 47,003 involving both. Held readings were involved in 70,629 cases, 60.4% of the 116,901 cases outside the deadline condition. |
| The EC model “beat the baseline in 0 of 8 cells” | Too broad. Zero of eight cells met the predefined primary criterion: at least 20% lower 30-minute RMSE than Hold **and** RMSE below drift-only. Line 2, T4 slightly improves on Hold: 9.2495 versus 9.3105, with drift-only 9.3102. The NO-GO stands, but it does not prove every model is unidentifiable. |
| The profile prediction missed its criterion | Correct: 67 of 84 pairs were within 0.05, while at least 68 were needed for 80%. It must remain a rejected prediction. The adjacent-block fixed-cap comparison does not establish an adaptive retuning benefit. |
| NFT settings provide weak motivation for a placement penalty | Correct for the specified A=0 model. `p=2,q=38` permits every startup- and cooldown-compatible prescribed schedule. This is a valid boundary/compatibility result, not evidence of an improvement. The positive persistence was introduced in replay; it was not installed in the original single-reading controller. |
| The constructions have no implementation | Correct at r4. A minimal reference implementation and focused correctness tests were added during this task, as described below. This closes only the software-artifact gap, not deployment or physical validation. |

Evidence locators:

- Current article PDF pp. 17–18 gives the held-source counts, their interpretation,
  profile-transfer failure and corrected EC identification statement.
- `docs/theory/RESULTS_V2_FOLLOWUP.md`, “What the 97.7 % measures,” gives the
  site/source decomposition and states that this follow-up is exploratory.
- `docs/theory/RESULTS.md` records the 67/84 failure against the fixed criterion.
- `docs/multisite/IDENTIFICATION_PROTOCOL.md` defines the primary 30-minute
  threshold and notes earlier outcome exposure. The numerical counterexample
  is the line-2/T4/30 row in
  `results/multisite/identification_validation_EC.csv`.
- `src/aasvr/reanalysis.py:authorize` accumulates elapsed persistence, not a
  counter of accepted readings. `docs/theory/PROTOCOL_V2.md` and the article
  give NFT replay parameters; its historical phrase “two samples” for chamber
  persistence should be read with the actual elapsed-time implementation.

## Two local issues introduced by the r4 presentation

1. Algorithm 1 accesses `W_N`, `R_N` and `R_1` without an empty-target guard,
   although Proposition 2 states that no targets is feasible. Add an explicit
   empty-schedule/empty-acceptance return before these accesses, or state a
   nonempty-input precondition and handle empty input outside the algorithm.
   The reference implementation below handles it explicitly.
2. Figure 1 says a refusal clears demand and that every refusal rebuilds
   persistence. That is correct for the central `A=0` model, but the preceding
   application description permits a positive maximum age. Qualify the diagram
   text/caption with immediate source expiry (`A=0`). A refused new reading
   does not immediately clear a still-valid held source.

These are finite presentation/algorithm-domain corrections, not grounds for
changing any frozen replay output.

## Minimal reference implementation and verification

Added `src/aasvr/window_gate.py` with two public functions:

`window_gate(p, q, T, windows)`

It implements the existing A=0 backward/forward construction, returning either
`None` for infeasibility or `(request_ticks, inclusive_acceptance_intervals)`.
No targets returns `([], [])`, meaning refuse all samples. The implementation
validates positive integer p/q, nonnegative integer T, and finite integer tick
collections inside the horizon. Target windows must form an ordered finite
sequence. Boolean and noninteger timing inputs are rejected. It uses only
the standard library and stores intervals rather than a full acceptance array.

`realize_requests(p, q, T, requests, age=0)`

After the finite-age derivation was separately checked by the coordinating
agents, this second function implements its canonical-block conditions. It
returns inclusive acceptance intervals or `None`, with an empty list for no
requests. It validates finite integer source age and strictly increasing request
ticks inside the horizon. It explicitly tests the terminal held-source tail;
an obligation after the evaluation horizon is not counted as an in-horizon
request. The zero-age window solver calls it for acceptance-interval compilation,
so the construction is not duplicated.

Neither function jointly synthesizes rolling-budget-feasible schedules or
accepts changing demand, irregular clocks, unknown state or new hardware
semantics. Window selection remains restricted to A=0; finite age is supported
only for already prescribed request schedules. There is no CLI, configuration,
registry entry or external dependency. There were no existing callers to
preserve or migrate. Imports are direct, as in the neighboring analytical modules.

Added `tests/test_window_gate.py`. The tests use the manuscript's greedy-choice
counterexample, fixed-horizon lateness example and NFT timer values, plus empty,
overlapping and invalid input cases. Successful acceptance intervals are passed
to the **existing** `reanalysis.authorize` supervisor on a fixed constant demand;
the finite-age cases first use the existing `hold_estimate` function to determine
source validity. Tests require exactly the target requests and no extras. The
finite-age fixtures include the equal-gap-multiset distinction, a chamber forced
burst, terminal-horizon truncation and the NFT age-four case. This checks the
compiler against an existing independent implementation of timer semantics,
rather than merely copying its gap formula into the assertion.

Commands completed:

```bash
docker compose run --rm --user "$(id -u):$(id -g)" project-shell pytest -q -p no:cacheprovider tests/test_window_gate.py
docker compose run --rm --user "$(id -u):$(id -g)" project-shell ruff check --no-cache src/aasvr/window_gate.py tests/test_window_gate.py
```

Final result: **45 focused tests passed**, and targeted lint passed, without
warnings when caches were disabled. The earlier A=0-only run passed 23 tests
but emitted cache-permission warnings; the initial lint invocation also hit
cache ownership. The final invocations avoid those caches. No project-wide test suite,
existing Monte Carlo test, benchmark, grid, performance metric, fitted model,
raw-log replay or research output generator was run.

These are software functional checks, not a new empirical research study or
hardware demonstration. The main paper can state that a tested reference
implementation exists once this change is integrated, while still stating that
it has not been deployed or evaluated for physical dosing benefit. The test
counts are a verification record, not a new research result.

The software tests check the deterministic implementations against existing
timer semantics on fixed examples. They neither prove the new theorem nor
establish physical usefulness or literature priority. Any later implementation
edit requires appropriate functional verification.

## Existing author information and the instruction to leave blanks

The author's latest instruction is to keep author-only details/declarations
blank. The following is therefore an inventory for later author completion,
**not permission to populate those fields now**.

| Item | Existing support and remaining limit |
|---|---|
| Funding/financial acknowledgement | README lines 262–267 names ICT Division support through the ICT Innovation Fund, People's Republic of Bangladesh. `git blame` attributes it to an author commit, `16de2053`, dated 2024-08-31. The historical root paper independently repeats it on PDF p.29, printed lines 752–757. It is inaccurate to say the project contains no funding information. No grant identifier or sponsor-role statement was found. The original system project's funding should not automatically be attributed to every later analytical activity. Leave the current author field blank as instructed. |
| CRediT roles | The README lists authors and supervisors, but no current author-approved role mapping was found. A supervisor label does not establish a complete CRediT assignment. Leave blank. |
| Corresponding author | The current title page identifies MD Sameer Iqbal Chowdhury and `vsj23@txstate.edu`. These details were already author-directed in the project log. Do not manufacture missing postal addresses or other authors' email addresses. |
| Affiliation history | The current title page gives Texas State, University of Dhaka and Kyoto University of Advanced Sciences. The record does not resolve every work-location versus present-address question. Do not infer it from employment or the site of the original experiment. |
| Competing interest and AI disclosure | The current manuscript already contains both statements. Their presence is a document fact, not a fresh certification from every author. Follow the new instruction when handling author-only declarations. |
| All-author approval, exclusivity and related submissions | No current confirmation found. The cover letter remains an unsent author-review draft. Leave confirmation fields blank. |
| WindowGate name | Already used in r4 pseudocode and prose. It is an editorial algorithm label, not evidence of novelty. No explicit author confirmation was located beyond the request to address all issues. Root can retain it provisionally or use a descriptive label without claiming author approval. |

## Literati and uploadable figure material

Repository searches found the r4 change-log statement that the manuscript was
mirrored in the author's Literati project. They did **not** find a project URL,
project identifier, upload receipt or verified remote file list. No browser or
external application was accessed in this subtask. Therefore figure-upload
completion cannot be asserted from repository evidence alone.

For the current main article:

- Figure 1 is inline TikZ in `Paper Files/main_theory.tex`; there is no external
  image dependency for that figure.
- Figure 2 is `Paper Files/figure/fullsystemactual.JPG`, which already exists.
- The main source requires `Paper Files/audit_references.bib`; the blinded
  wrapper inputs the main source. Retain relative paths when synchronizing.

The supplement additionally uses the existing `figure/theory/` PDFs, its four
diagram PDFs under `figure/theory/diagrams/`, and `tables_theory/` LaTeX fragments.
Its `includegraphics`/`input` statements are the authoritative dependency list.
These should be uploaded if the supplement source is to compile remotely;
uploading its built PDF alone has no such source dependency. A remote manifest
or build result is needed to verify synchronization.

## Remaining publication boundary

Keeping failed hypotheses, correcting the baseline statement, documenting
source semantics and supplying a reference implementation improve the paper's
accuracy and reproducibility. They do not establish a novel physical control
benefit, a required crop deadline, or superiority to existing timed enforcement.
Any stronger analytical result needs its own proof and precise prior-art check.
Nothing in this audit makes novelty immune to challenge or settles ISA-level
significance.

Only this note, the reference implementation and its focused test file were
written in this subtask. No manuscript, author field, frozen result or remote
project was changed. Private `Raw Files/` and untracked `data/Actual/` were not
opened.
