# Full ISA Transactions-style referee review

**Reviewed:** 2026-12-20. **Fixed version:** commit `4dd68a9`, tag
`isa-request-frontier-r2`.

**Manuscript:** *Request-Schedule Realizability through Measurement Gating
before Persistence and Cooldown*.

**Package:** [author article](../../Paper%20Files/main_theory.pdf), 14 pages;
[blinded article](../../Paper%20Files/main_theory_blinded.pdf), 14 pages;
[supplement](../../Paper%20Files/supplement_theory.pdf), 30 pages; title page,
highlights, cover-letter draft and relevant research records. Page references
below use the author article and supplement. Source line numbers refer to the
fixed commit above.

This is an internal AI-assisted review, not a journal decision or a report by
appointed ISA reviewers. Three separate review passes received different
briefs and assessed the current work without first reading the previous
review verdicts. The coordinating reviewer checked the findings against the
manuscript, selected code/results and journal sources. These are separate
analytical passes, not three statistically independent human expert opinions.

**Editorial recommendation: reject the current regular-article submission.**

The central mathematics appears correct under its declared assumptions, and
the evidence is largely reported responsibly. The decisive weakness is the
case for a substantial, practice-relevant contribution. The manuscript proves
a precise compatibility result but does not establish a consequential
engineering requirement for its exact-time contract. Its own NFT timing
substitution has zero placement penalty, and the existing replay results
concern different policies and endpoints. Those are disclosed limitations,
not concealed defects, but disclosure alone does not establish significance.

This recommendation does not mean the work is worthless or mathematically
invalid. It means that I would not recommend acceptance of this version as a
regular ISA article. A Technical Note may be more proportionate to the core,
provided its practical purpose and residual novelty are established. A change
of article type is not an acceptance guarantee.

**Basis in the journal's criteria.**

ISA includes measurement interfaces, scheduling and discrete-event control.
It seeks a connection between theoretical grounding and credible practical
demonstration. Its Analysis category accommodates mathematical work tied to
an application or methodology, with practical implications and credible
examples. Thus, a hardware experiment is not a blanket requirement for this
paper. Nevertheless, a useful analytical example must support the claimed
engineering contribution. Technical Notes retain the journal's scope test.
[Official ISA scope and categories](https://www.isa.org/transactions).

The official author guide was consulted as well. The judgments below apply
those stated criteria; the qualitative assessment is ours, not an official
ISA scoring rubric or an estimated acceptance probability.
[Guide for Authors](https://www.sciencedirect.com/journal/isa-transactions/publish/guide-for-authors).

| Review perspective | Recommendation within that remit | Main conclusion |
|---|---|---|
| Reviewer 1: mathematics and controller semantics | Minor revision | Both central propositions survive; local statements and domains require correction. |
| Reviewer 2: evidence, claims and reproducibility | Minor revision | Main stored counts agree, but four interpretations/provenance statements need repair. |
| Reviewer 3: originality and engineering significance | Reject as a regular article | A potentially distinct specialization is not yet shown to solve a consequential practical problem. |
| Coordinating editorial assessment | Reject the current regular article | Correctness and traceability do not by themselves settle significance. |

The first two recommendations address their assigned technical dimensions.
They are not votes that override the publication-level concern in the third.

**Reviewer 1: mathematical correctness and scope**

The strongest result is Proposition 1. It identifies the request subsets that
can be produced through acceptance before fixed persistence and cooldown.
The constructive proof is short and clear. Proposition 2 then counts the
requests attainable under the additional exposure constraint. Simplicity is
a strength here; a short proof is not evidence of triviality by itself.

The following parts were checked analytically:

- After a request at tick `v`, skipping the next nominal request requires a
  refusal. Immediate expiry makes the earliest next demand start `v+2`, so
  its persistence cannot mature before `v+p+2`. Accepting from `u-p` through
  each retained block supplies the converse construction.
- A duration-`D` freeze contains at most `d=ceil(D/q)` nominal opportunities.
  The onset convention and `p>=1` cover the first request, and zero extension
  handles short prefixes and suffixes.
- On a constant observation history, the exposure requirement also restricts
  clean requests. The window bound and minimum internal zero-run jointly
  imply the `m=max(d,B+rho)` bound, including its finite-horizon remainder.
- The periodic word `1^B 0^(m-B)` attains the bound and can be implemented by
  a predetermined causal acceptance schedule. It does not need future sensor
  values, fault onset or the scoring horizon.
- The cases `n=0`, `B=0`, `B>=d`, `q=1`, long cooldown and finite prefixes are
  consistent. Positive persistence is material, rather than a cosmetic
  assumption that can simply be dropped.
- The difference of capacities, equality condition, fixed-cap upper bound
  and distinction between rolling and lifetime exposure are consistent. The
  worked six-versus-eight schedule and NFT/chamber substitutions are correct.

No finding below invalidates the central propositions. Regular sampling,
immediate expiry, empty initialization, sustained demand and exact-time
service are restrictive assumptions, but they are stated explicitly.

**R1.1 — Equal optimal counts do not imply equivalent schedule sets.**

Location: article abstract, p.1, `main_theory.tex:52`; Discussion, p.11,
`main_theory.tex:252`.

The abstract's reference to equivalence and the statement that the budget
forces omissions long enough for persistence can be read more strongly than
the theorem. Equation (3) establishes equality of maximum retained-request
counts for every horizon. It does not establish equality of feasible request
schedules, even among schedules attaining that maximum.

A hand-checkable counterexample is:

\[
p=2,\quad q=1,\quad \rho=3,\quad d=5,\quad B=2,\quad n=8.
\]

Here `rho=d-B`, so both interfaces have maximum count `C_5(8,2)=4`.

| Request word | Retained ticks | Count | Realizable upstream? |
|---|---|---|---|
| `11000101` | 2, 3, 7, 9 | 4 | No: the gap 7 to 9 is 2, below `p+2=4`. |
| `11000110` | 2, 3, 7, 8 | 4 | Yes: gaps are 1, 4 and 1. |

Both words satisfy every five-position budget. The budget therefore does not
force every internal omitted run to satisfy the upstream restriction.

Required correction: say **equality of maximum retained-request counts**.
Explain that the condition allows an output-optimal periodic word whose
omission runs meet the restart restriction. Preserve the realizability test
for any particular target word. This is a local statement correction, not a
new result or a reason to discard the theorem.

**R1.2 — The supplementary exact no-request condition loses the duration term.**

Location: supplement S7.2, p.21, `supplement_theory.tex:462`. Compare S3,
Proposition S2, p.8, source lines 156–166.

S7.2 calls

\[
c-1+\lfloor A/\Delta\rfloor<\lceil P/\Delta\rceil
\]

the exact condition without restricting the freeze duration. For
`Delta=1, P=2, c=3, A=0, D=1`, a new demand has only one frozen repeat. No
request occurs during the freeze, although the stated inequality is false
(`2<2`). The exact finite-duration condition already present in S3 is

\[
\min\{D,c-1+\lfloor A/\Delta\rfloor\}<\lceil P/\Delta\rceil.
\]

Required correction: retain `D`, or restore the sufficiently-long-freeze
qualification. The central request-service theorem is unaffected. No replay
is needed to correct this inconsistency.

**R1.3 — State the parameter domain of the exploratory excitation formula.**

Location: supplement S2, p.7, Proposition S1, source lines 119–126.

The asserted minimum number of doses/windows assumes positive noise
deviation and error targets giving `K>0`. Without that domain, squaring the
condition `sqrt(n)>=K` does not preserve the claimed minimum when `K` is
negative. For example, two error targets of 0.9 make the formula's `K`
negative and can give a negative purported minimum burst.

Required correction: state `varsigma>0`, `0<epsilon_1,epsilon_2<1`, and
`epsilon_1+epsilon_2<1`. The reported 5% calculations satisfy these
conditions already. This is a domain omission in a supporting proposition.

**R1.4 — Clarify what the constructive causality claim covers.**

Location: article Sections 3–4, pp.4–6.

The schedule can be prescribed in advance and acceptance can start `p`
ticks before a retained request. This is causal with respect to observed
sensor values. It is not a theorem that an upstream gate can reproduce an
arbitrary downstream selector whose keep decision is revealed only at the
request time. State that distinction briefly. No new algorithm is required.

**Reviewer 2: evidence, reporting and reproducibility**

The manuscript now distinguishes analytical proof, software replay and
physical evidence. Table 2 is useful. The unavailable actuator/reference
evidence, unverified chamber pH rule, historical firmware version, shared
apparatus and overlapping replay segments are disclosed. The periodic gate
is explicitly unevaluated. These are appropriate boundaries, not grounds
to accuse the paper of claiming a field validation it does not claim.

Stored CSVs and existing table fragments support the main numerical examples:

| Claim checked | Existing result | Assessment |
|---|---|---|
| Command-bound episodes | 1,356 + 802 + 716 = 2,874; zero violations | Consistent |
| Deadline condition | 16,359 cases, zero requesting cases | Consistent |
| Outside deadline condition | 114,250 requesting cases among 116,901 | Consistent |
| Source split | 43,621 new repeats only; 23,626 held only; 47,003 both | Consistent; held total 70,629 (60.4%) |
| T3 bound rejection, zero age | 242 inside / 102,806 outside windows | Consistent |
| T3 adding cap two | 242 inside / 33,326 outside windows | Consistent |
| NFT pH matching | 398 reference / 370 policy requests; 75.4%, 73.4%, 66.3% unmatched at 1, 2, 4 intervals | Supports the count/matching distinction |
| Profile transfer criterion | 67/84 within tolerance, required 68 | Correctly rejected |
| Value-dependent cap criterion | 7/13 channels; 1/5 NFT channels | Consistent with stored comparison |

These are checks of stored outputs and their interpretation, not a fresh
execution or independent validation. The public commit sequence supports
staged protocol/result provenance; it cannot independently prove how many
times the authors executed a script.

**R2.1 — Failure of the required improvement is not absence of any improvement.**

Location: article Section 6.3, p.10, `main_theory.tex:246`; supplement S8,
p.29, `supplement_theory.tex:540`.

The text says the EC response model did not improve over Hold in any of the
eight units. In line 2, trial T4, at the primary 30-minute horizon, stored
RMSE is **9.2495 versus 9.3105**, with ratio **0.993448**. Table S3 already
prints 0.99. The sources are
`results/multisite/identification_validation_EC.csv:12` and
`results/theory/e5_excitation.csv`.

The frozen criterion required at least a 20% RMSE improvement over Hold and
performance below drift-only in at least six of eight cells. **Zero cells
met that criterion**, so the NO-GO decision remains valid. Correct the claim
to that threshold-specific statement. The old identification-results note
also uses overly broad wording; preserve its provenance and add a dated
clarification rather than silently changing frozen numerical outputs.

This is a factual reporting correction. It neither validates the simulator
nor turns the identification study into a positive finding.

**R2.2 — Disclose the context-comparison preprocessing and narrow its inference.**

Location: supplement S8, p.29, `supplement_theory.tex:536`; methodology in
S8. Code: `scripts/77_gate_theory.py:112–119` and `185–205`.

The conclusion that recent variability added nothing to run length is too
broad. E6 tests 36 window-range/change-count settings. In addition,
`eval_values` removes nonfinite/flagged positions, and the context comparison
uses the concatenated values without original timestamps. Neighboring values
can therefore cross removed observations or gaps. The separate profile
calculations retain interruptions; this finding concerns E6 specifically.

Required correction: disclose the concatenated unflagged subsequences and
state that the **tested heuristics did not improve on the frontier under
that comparison**. This does not establish that chronological context has
no additional information in the original records. Existing numbers may be
retained with this qualification; a rerun is not required for that narrower
claim.

**R2.3 — The rolling analysis did not test an adaptive retuning controller.**

Location: supplement S8, p.29, `supplement_theory.tex:540`. Code:
`scripts/80_gate_replay.py:233–248`.

F4 compares losses for the same fixed caps between adjacent equal-duration
blocks. It does not execute a retuned controller or compare adaptive and fixed
policies on common evaluation windows. The 309/336 and 67/84 results also use
different temporal partitions.

Required correction: describe the better agreement of adjacent-block profile
predictions. It may motivate updating profiles, but it does not demonstrate
that retuning reduces controller error. No new result needs to be computed.

**R2.4 — Say that earlier outcomes had been inspected, not only that logs existed.**

Location: article Section 6.1, p.9, `main_theory.tex:236`; supplement S8,
source line 489; compare `docs/theory/PROTOCOL.md:10–15` and the V2 protocol.

The protocols disclose prior access to aggregate command counts, flag
fractions, replay counts, benchmark coverages and identification outputs.
The manuscript's statement that logs already existed or were available does
not fully convey that exposure.

Required correction: state explicitly that the logs and earlier aggregate
outcomes had already been examined, while the specified calculations and
criteria were frozen before their respective runs. The manuscript does not
claim prospective trials, so this is a transparency repair rather than
evidence of invalid inference or misconduct.

All four evidence corrections can be made using existing materials, without
changing numerical outputs or running another experiment.

**Reviewer 3: originality and engineering significance**

The possible new element is the derivation of the minimum omission run from
the measurement interface's timer semantics. It is reasonable to distinguish
that result from general runtime enforcement, direct output throttling and
window-limited binary sequences. The search did not establish that an earlier
paper already states the exact proposition. It also did not establish
exhaustive priority.

| Closest source | Established content | Residual distinction and access |
|---|---|---|
| [Falcone et al., 2016](https://doi.org/10.1016/j.scico.2016.02.008) | Timed enforcement through suppression and delay | The submitted gate is acceptance-only before specified timers. The journal abstract was accessible; complete-text exclusion of an earlier equivalent theorem was not possible. |
| [Bloem et al., 2020](https://arxiv.org/pdf/2006.16688), Sections 3–5, Definitions 14–16 | Timed pre/post shields, correctness and interference/recovery guarantees | A pre-shield offers permitted actions, rather than only refusing sensor values. Full text inspected; the submitted timer-to-omission mapping was not identified. |
| [Pearce et al., Smart I/O, 2020](https://doi.org/10.1109/TII.2019.2945520), associated [toolchain](https://github.com/PRETgroup/easy-rte) | Enforcement at PLC I/O, including an interface between plant and controller | The broad architecture is prior art. Abstract/toolchain support this comparison; original article full text remained unavailable. |
| [Shankar et al., TIME 2023](https://drops.dagstuhl.de/storage/00lipics/lipics-vol278-time2023/LIPIcs.TIME.2023.6/LIPIcs.TIME.2023.6.pdf), Appendix A.2, Definition 17 and Proposition 18 | Bounded-memory enforcement with output-plus-buffer retention and delay guarantees under compatibility | Their constraint is finite buffering and delay is available; this paper restricts timing and the intervention interface. Full text inspected. |
| [Stark et al., 2023](https://www.dfki.de/fileadmin/user_upload/import/14492_franek_ma_thesis_ASTRA_paper.pdf), Section 3.2, Eqs. (8)–(9); [2024](https://eurognc.ceas.org/archive/EuroGNC2024/pdf/CEAS-GNC-2024-013.pdf), Section 3.3, Eqs. (13)–(14) | Joint sliding activation limits and minimum off-time on binary inputs | Closest direct antecedent for the combined constraints. Their off-time is imposed on actuator inputs; the submitted restriction is derived from measurement acceptance. Both full texts inspected. |
| [Qin, Yaakobi and Siegel, journal 2013](https://arxiv.org/pdf/1207.4530), Definition 3 | Window-weight-limited binary sequences | The window constraint is known. Their capacity is information rate; this paper counts retained requests. Full preprint inspected. |

These distinctions support a narrow candidate contribution. They do not
justify claiming a new general theory of fault-tolerant control, enforcement
or request-window optimization. The current article largely avoids those
broader claims, which is a strength.

**R3.1 — A consequential exact-time compatibility requirement is missing.**

Locations: article Sections 1, 3 and 7, pp.1–4 and 10–11.

The paper explicitly states that its deployment and archived controller do
not establish the requirement for exact request timing. It also does not
establish why binary upstream acceptance is the only available intervention
in a relevant application. The result therefore answers a stipulated
compatibility question, but its practical stakes are not demonstrated.

An adequate response would identify a documented integration requirement or
existing application where the nominal timing contract matters, state what
is fixed and what can be changed, and explain the consequence of failing the
realizability test. This could come from existing documentation. Do not
invent an immutable controller or claim shifted doses are biologically
inferior. Without such support, this remains a substantive publication
limitation rather than a wording defect.

**R3.2 — The examples do not establish a consequential use of the new result.**

Location: article Section 5, pp.7–8.

NFT has `p=2, q=38, rho=1`, so its analytical substitution incurs no extra
placement penalty. This is a valid and useful boundary case. However, the
paper does not show a design decision made possible by that equality. The
chamber substitution permits a penalty only for tight budgets; the record
does not establish a meaningful requirement for those budgets. The positive
six-versus-eight example uses illustrative parameters.

A positive measured penalty is not mandatory. A consequential zero-penalty
decision could also demonstrate value. What is missing is the connection
from the calculation to an engineering requirement and decision. More
historical replay counts would not automatically provide it.

**R3.3 — The older replay cannot establish the new contract's usefulness.**

Locations: article Section 6 and supplement S4/S6–S8.

Held-source behavior concerns positive age and other features excluded from
the central result. The matching example allows timing tolerance, while the
theorem prohibits displacement and extra requests. These observations
justify distinguishing endpoints, but do not show why exact-time retention
is the right engineering endpoint for the application.

The manuscript discloses this distinction. Consequently, this is a limit on
its publication case, not an accusation of false validation. A 30-page
supplement containing other evaluations cannot substitute for a direct
application argument for the principal result.

**R3.4 — The scale of the residual contribution remains uncertain.**

Locations: article Sections 2 and 4.

Once the minimum omitted-run restriction is derived, the counting argument
uses established binary constraints. The exact mapping is a plausible
specialization, but a regular paper needs sufficient originality and value
from that specialization. More citations or more limitations will not create
that value.

A focused assumptions/capabilities comparison would make the claim easier
to judge, especially against Stark and timed-enforcement work. To materially
change the significance assessment, the paper would need either a supported
application of the present result or a meaningful analytical extension toward
an application-relevant contract. The latter is new research, not a routine
revision, and is not requested or performed in this review.

**Presentation and submission comments**

The main argument is readable, the interface diagram and worked schedule are
useful, and the claim/evidence table is appropriately explicit. The full
supplement preserves the provenance but contains multiple research strands;
its relevance to the main theorem should remain easy to identify. Keep the
distinction between a request keep-word and the measurement-acceptance word
explicit. Also define service capacity consistently to avoid confusion with
coding capacity.

The guide specifies a blinded manuscript up to 30 pages in 12-point Times
Roman, an abstract up to 125 words, and three to five highlights up to 85
characters each. The current article is 14 pages, its abstract has 114 words,
and its five highlights meet the length limit. These checks do not certify
every submission-form requirement. The title page still lacks confirmed
CRediT roles, funding/acknowledgements and complete author contact details.
Confirm the work-location and present-address affiliations rather than
inferring them from the historical deployment or current employment.
[Guide for Authors](https://www.sciencedirect.com/journal/isa-transactions/publish/guide-for-authors).

**What can be resolved without new experiments**

| Action | Existing material sufficient? | What it resolves |
|---|---|---|
| Correct capacity-versus-schedule equivalence, finite duration and excitation domains | Yes | R1.1–R1.3; central proofs remain intact |
| Clarify prescribed-schedule causality | Yes | R1.4; prevents a stronger online-emulation reading |
| Correct identification threshold wording | Yes, frozen protocol and CSVs | R2.1; NO-GO remains |
| Disclose E6 concatenation and limit the context claim | Yes, existing source | R2.2; preserve reported results with narrower scope |
| Limit the retuning interpretation and disclose prior outcome inspection | Yes, existing code/protocols | R2.3–R2.4 |
| Add precise prior-work comparisons | Partly; two full-text gaps remain | Makes residual novelty assessable, not guaranteed |
| Establish an existing engineering requirement for the contract | Only if authentic documentation supports it | Main significance issue; no such requirement was established in this review |
| Demonstrate physical benefit or evaluate the new periodic gate | No, not from the current reported evidence alone | Outside this review and the no-new-experiments constraint |
| Complete author declarations/contact details | Requires author facts | Administrative readiness only |

The first five actions are finite corrections, not a plan for additional
experiments. They would improve scientific accuracy but would not, by
themselves, change the editorial recommendation. If no supported application
case can be made with existing material, consider a narrower publication
format or venue rather than repeatedly relabeling the same evidence.

**Review coverage and limits**

The current article and supplement were read; the main proof package,
relevant frozen protocols/results, selected result CSVs and implementation
paths were checked. The article's rendered pages and relevant supplementary
figures/tables were inspected. The review did not execute research pipelines,
rerun tests or bootstrap results, collect data, implement the periodic gate,
inspect every raw observation, verify physical hardware, or perform an
exhaustive plagiarism/retraction/priority audit. Mathematical checking was
analytical, not machine-verified proof certification.

The literature search was targeted. Full text was unavailable for Falcone
2016 and Pearce 2020 through the routes checked. Official-guide access varied
between review passes, but one pass read the complete current guide and the
coordinating reviewer read the official ISA scope. No acceptance probability
is inferred from the review or from published-paper examples.

The manuscript, supplement, bibliography, code and numerical results remain
unchanged by this review. The findings refer to one fixed version. No editor
was contacted and no submission was made.
