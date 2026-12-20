# R6 literature verification and later manuscript actions

Checked 2026-12-20 against the panel's Section 6. This is a bounded source audit,
not an exhaustive priority search. No bibliography, manuscript, figure or plot
was changed. DOI records were fetched from Crossref where available; publisher
pages, author-hosted texts and institutional records were used to distinguish
verified content from bibliographic existence. Summaries below are deliberately
limited to what was actually read.

## 1. Seven panel suggestions

### L1 — Pinisetty et al., 2017

**Record:** Srinivas Pinisetty, Partha S. Roop, Steven Smyth, Nathan Allen,
Stavros Tripakis and Reinhard von Hanxleden, *Runtime Enforcement of
Cyber-Physical Systems*, ACM Transactions on Embedded Computing Systems
16(5s), article 178, 1–25. DOI: [10.1145/3126500](https://doi.org/10.1145/3126500).
The [Aalto record](https://research.aalto.fi/en/publications/runtime-enforcement-of-cyber-physical-systems/)
confirms the final venue and article number; the author manuscript contains
placeholder publication metadata, so do not copy its bibliography header.

**Read:** [author-hosted manuscript](https://rtsys.informatik.uni-kiel.de/~biblio/downloads/papers/tecs17emsoft.pdf),
abstract, architecture, Section 3 definitions/remarks and enforceability
statement; Section 4 introduction. The proofs were not independently verified.

**Supports:** synchronous bidirectional input/output editing and established
soundness, transparency and enforceability concepts. **Does not support:**
calling our acceptance-only schedule compiler the first input enforcer, or
equating its contracts with theirs. Their model forbids delaying, inserting
or suppressing clock-step events; it edits values instantaneously.

**Later action:** add to Related Work and the input-enforcement comparison row.
Describe refusal as withholding a fresh source/altering validity at an existing
tick, not deleting that tick. Contrast editing authority and terminal semantics.

### L2 — Brandin and Wonham, 1994

**Record:** B. A. Brandin and W. M. Wonham, *Supervisory control of timed
discrete-event systems*, IEEE Transactions on Automatic Control 39(2),
329–342. DOI: [10.1109/9.272327](https://doi.org/10.1109/9.272327).
Crossref and [Wonham's publication list, J66](https://www.control.utoronto.ca/~wonham/Publications.html)
agree on title, authors, year, volume and pages.

**Read:** bibliographic records and the abstract on the
[author-uploaded ResearchGate page](https://www.researchgate.net/publication/3021645_Supervisory_control_of_timed_discrete-event_systems).
The original publisher page was robot-blocked; the full paper was not read.

**Supports at abstract level:** timed extension of supervisory control,
controllability, maximally permissive supervision and forcible events that
preempt clock ticks. **Does not establish:** that our output-only prescribed
schedule is literally the controllability problem for the singleton language
`{U}`, or that a particular fixed-point computation has been eliminated.

**Later action:** add a timed-supervision comparison row and paragraph. Before
claiming formal equivalence, supply the input/output alphabet, request projection,
uncontrollable clock progression, prefix semantics and terminal convention.
Otherwise describe the relationship as conceptual and leave the encoding open.

### L3 — Adnan, Izadi and Chen, 2011

**Record:** Naseeb Ahmed Adnan, Iman Izadi and Tongwen Chen, *On expected
detection delays for alarm systems with deadbands and delay-timers*, Journal
of Process Control 21(9), 1318–1331. DOI:
[10.1016/j.jprocont.2011.06.019](https://doi.org/10.1016/j.jprocont.2011.06.019).
Crossref agrees with the publisher record.

**Read:** [publisher abstract, introduction and accessible section excerpts](https://www.sciencedirect.com/science/article/pii/S0959152411001296),
including on-delay terminology and design objectives; not the complete paper.

**Supports:** analytical detection-delay treatment using Markov processes and
design tradeoffs among detection delay, false alarms and missed alarms.
**Does not support:** describing alarm-timer design as merely replay tuning,
or claiming that the dosing schedule theorem improves alarm performance.

**Later action:** expand the alarm-timer row and vocabulary paragraph. Distinguish
statistical alarm-quality objectives from exact request-language realizability.
Keep the difference between elapsed persistence intervals and consecutive
sample counts explicit when comparing timer conventions.

### L4 — Wang et al., 2016

**Record:** Jiandong Wang, Fan Yang, Tongwen Chen and Sirish L. Shah, *An
Overview of Industrial Alarm Systems: Main Causes for Alarm Overloading,
Research Status, and Open Problems*, IEEE Transactions on Automation Science
and Engineering 13(2), 1045–1061. DOI:
[10.1109/TASE.2015.2464234](https://doi.org/10.1109/TASE.2015.2464234).
The author-hosted publisher PDF prints the DOI and issue metadata. Crossref
returned HTTP 429 in this pass, so its record was not counted as retrieved.

**Read:** [publisher PDF hosted by an author](https://www.ece.ualberta.ca/~tchen/papers/WangJD_YangF_TASE_2016April.pdf),
abstract and selected alarm-processing/design passages, especially pp. 1052
and 1056; not every page or cited source.

**Supports:** the established role of filters, deadbands and delay timers,
and the distinction between alarm configuration and broader process context.
**Does not establish:** dosing-controller timer semantics or a deployed
acceptance-only interface matching this project.

**Later action:** use as framing for the alarm-management comparison, not as
a substitute for a controller manual or as evidence of a binding application.

### L5 — Schenato, 2009

**Record:** Luca Schenato, *To Zero or to Hold Control Inputs With Lossy
Links?*, IEEE Transactions on Automatic Control 54(5), 1093–1099. DOI:
[10.1109/TAC.2008.2010999](https://doi.org/10.1109/TAC.2008.2010999).
Crossref confirms the 2009 issue despite the DOI's 2008 component.

**Read:** [author-hosted journal manuscript](https://automatica.dei.unipd.it/old/tl_files/utenti/lucaschenato/Papers/Journal/TAC09_To_hold_or_to_zero.pdf),
abstract and opening motivation. Later page extraction intermittently failed;
the full derivations were not inspected. Do not substitute its differently
titled 2007 conference predecessor without labelling that version.

**Supports:** established zero-versus-hold compensation for lost controller-to-
actuator packets and comparison under an LQ objective. **Does not support:**
equating actuator-input holding with sensor-reading retention, or declaring
one universally superior.

**Later action:** one Related Work sentence connecting the hold choice while
distinguishing the signal location, stochastic loss and closed-loop objective
from deliberate measurement refusal and exact request schedules here.

### L6 — Bernat, Burns and Llamosí, 2001

**Record:** Guillem Bernat, Alan Burns and Albert Llamosí, *Weakly Hard
Real-Time Systems*, IEEE Transactions on Computers 50(4), 308–321. DOI:
[10.1109/12.919277](https://doi.org/10.1109/12.919277).
The [York group record](https://www.cs.york.ac.uk/rts/publications/Bernat2001.html)
and [White Rose institutional record](https://eprints.whiterose.ac.uk/id/eprint/6199/)
confirm the work and DOI. White Rose misspells the third surname as
“Liamosi”; use the York spelling. Crossref returned HTTP 429 in this pass.

**Read:** institutional abstract and publication metadata, not the full paper.

**Supports:** deterministic constraints on distributions of met/missed deadlines
within invocation windows, with relations between constraint classes.
**Does not establish:** this project's dose-request capacity formula or an
equivalence between missed deadlines and source-expiry request blocks.

**Later action:** add a window-constraint sentence and comparison row, making
the counted event explicit. The project's budget counts requests; this source's
constraints govern deadline outcomes. Avoid claiming generic sliding-window
constraints as a contribution.

### L7 — Lanotte, Merro and Munteanu, preprint 2021; published related work 2023

**Record:** Ruggero Lanotte, Massimo Merro and Andrei Munteanu,
*Runtime Enforcement of Programmable Logic Controllers*,
[arXiv:2105.10668v2](https://arxiv.org/abs/2105.10668v2), 18 November 2021.

**Read:** arXiv abstract. A same-author publication with substantially matching
abstract is verified as *Industrial Control Systems Security via Runtime
Enforcement*, ACM Transactions on Privacy and Security 26(1), article 4,
1–41, 2023, [DOI 10.1145/3546579](https://doi.org/10.1145/3546579).
Crossref records online publication in November 2022 and issue publication in
February 2023; the [Verona repository](https://iris.univr.it/handle/11562/1069246?mode=complete)
confirms the 2023 issue. Its full text is restricted; version-level equivalence
was not established by a full-text comparison.

**Supports:** edit-automaton monitor synthesis for controller networks,
including action correction/suppression/insertion and stated transparency
and soundness properties. **Does not support:** treating this richer authority
as identical to acceptance-only sensor gating.

**Later action:** prefer the verified published work for claims supported by
its abstract; check the full text before detailed theorem comparisons. Cite
the preprint separately only when relying on version-specific content.

## 2. Two relevant ISA Transactions candidates

These are substantive comparison candidates, not a journal-citation quota.
Neither supplies the missing deployed-controller case.

### I1 — Sun, Tan and Chen, 2018

Yongkui Sun, Wen Tan and Tongwen Chen, *A method to remove chattering alarms
using median filters*, ISA Transactions 73, 201–207, 2018.
[DOI 10.1016/j.isatra.2017.12.012](https://doi.org/10.1016/j.isatra.2017.12.012).
Read the [publisher abstract, introduction and section excerpts](https://www.sciencedirect.com/science/article/pii/S0019057817306286);
[PubMed](https://pubmed.ncbi.nlm.nih.gov/29287610/) confirms the 2018 issue
and 2017 online date. An author group's publication list has conflicting
pages; use the publisher's 201–207.

The source supports designing filter windows from process/alarm data and
alarm-duration considerations. It does not establish finite-age request
realizability or physical dosing improvement. Later action: add to the
alarm/filter comparison paragraph as a concrete example of a different
design objective, with no imported performance comparison.

### I2 — Xu et al., 2020

Xiaobin Xu, Xu Weng, Dongling Xu, Haiyang Xu, Yanzhu Hu and Jianning Li,
*Evidence updating with static and dynamical performance analyses for
industrial alarm system design*, ISA Transactions 99, 110–122, 2020.
[DOI 10.1016/j.isatra.2019.09.006](https://doi.org/10.1016/j.isatra.2019.09.006).
Crossref confirms the 2020 issue; the
[Manchester institutional abstract](https://research.manchester.ac.uk/en/publications/evidence-updating-with-static-and-dynamical-performance-analyses-/)
still records its 2019 early-online status. Read that abstract, not the full
paper.

The source supports joint consideration of false/missed alarms and average
alarm delay in parameter design. It does not give the acceptance/timer block
conditions or establish equivalence with a sampling-time scheduling bound.
Later action: a concise sentence showing that the present result targets
reachable request schedules rather than statistical alarm-quality optimization.

## 3. Concrete comparison and remaining work

For a later revision, organize the comparison by **intervention authority,
plant/controller assumptions, property type and delivered result**. The
project's affirmative claim should be its closed-form block conditions,
explicit witnesses, source-age limits and scoped finite-age window synthesis.
Do not imply that the wider frameworks lack exact guarantees or cannot solve
the specialized instance.

The strongest source-driven correction is the distinction between a refusal
and deletion of an event: the regular clock continues in this project, while
a fresh source may be withheld. The formal model, not a loose label such as
“suppression”, must determine the comparison.

No primary source checked here documents a deployed controller with all of:
the required hold/persistence/cooldown semantics, a binding timing requirement,
and a mandatory acceptance-only intervention point. The engineering-significance
objection therefore remains open. Full-text comparison with Brandin–Wonham and
the published Lanotte paper, formal language encoding, and any priority search
are unfinished; they must not be reported as completed by this source audit.

The panel's standards leads (ISA-18.2, IEC 61131-3 and NAMUR NE 43) were not
opened or verified here. Use product-specific public documentation to establish
actual signal-loss behavior, rather than inferring it from a generic fault-level
or timer-block name. No reference was inserted into the manuscript or `.bib`.
