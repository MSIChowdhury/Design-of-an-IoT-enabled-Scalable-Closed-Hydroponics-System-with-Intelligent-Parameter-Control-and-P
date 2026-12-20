# Targeted novelty and significance audit after the R4 presentation rewrite

Prepared 2026-12-20 against `efedaa8` / `isa-request-windows-r4`.
This is an internal AI-assisted audit, not external peer review or an exhaustive
priority search. It reads the current article source, the request-window proof
note, and the earlier referee/response records. No manuscript, research code,
data or numerical output was changed for this audit. No experiment was run.

## Assessment

The current contribution is concrete but specialized: an explicit necessary
and sufficient request-gap relation for the stated input-gate/timer interface,
a constructive acceptance schedule, and consequences for prescribed windows
and exact-time counts. The search did not locate a source that states the same
gap formula with the same semantics. That is not proof of priority. The search
did locate further prior art that prevents widening the claim to novel timed
enforcement, uncontrollability, reachability, sample retention or sensor-data
guarding in general.

The `WindowGate` name and a pseudocode rendering do not add mathematical
novelty. An implementation could address software availability, but it would
not establish physical benefit or convert a standard recursion into a new
general algorithm. Novelty cannot honestly be made immune to reviewer
challenge. A defensible paper states the exact residual claim and the closest
antecedents, and demonstrates why its specialization matters.

## Corrections to the supplied review summary

- The article defines `p=ceil(P/Delta)` as elapsed persistence intervals.
  Demand beginning at tick `k` first matures at `k+p`; with zero hold age this
  requires `p+1` consecutive accepted samples, not “p consecutive readings.”
- The 114,250 of 116,901 figure concerns cases in the earlier **injected-freeze
  replay** outside a sufficient timing condition. It is neither a count of
  observed deployment freezes nor a validation of `WindowGate`.
- Zero of eight EC cells met the fixed validation criterion: at least a 20%
  reduction in RMSE versus Hold and improvement over drift-only. One cell
  slightly improved over Hold. “Beat the baseline in 0 of 8” is inaccurate.
- The earlier 67/84 transfer criterion remains failed. Changing its wording
  or contribution category cannot turn it into a successful prediction.
- The source already states that the new constructions were not implemented
  or replayed. Retrospective evidence and pseudocode are different artifacts.
- R4 Fig. 1's explanation that every refusal clears demand should explicitly
  retain its `A=0` restriction; the surrounding domain description also permits
  holding an accepted source until it expires.

## Closest prior work and the boundary it imposes

The following comparisons distinguish capabilities, not merely vocabulary.

| Source and access | Established result relevant here | Residual distinction or consequence |
|---|---|---|
| [Falcone et al., 2016, DOI 10.1016/j.scico.2016.02.008](https://doi.org/10.1016/j.scico.2016.02.008); [accepted manuscript](https://hal.science/hal-01281727/document), full-text comparison recorded in R3 | Timed suppression/delay, constrained output behavior and reachability-based enforcement. | The article's acceptance-only interface induces a particular timer relation. Neither timed correction nor backward reachability is new. |
| [Renard et al., 2019, DOI 10.1017/S0960129517000123](https://doi.org/10.1017/S0960129517000123); [author manuscript](https://www.labri.fr/perso/rollet/divers/mscs19.pdf), Sections 3–4 and the Section 4.3 example inspected | Sound, compliant and optimal enforcement with events that cannot be delayed or intercepted. The timed example combines authorization, lock changes and waits before writes. | Uncontrollable events and safe release conditions are established. A held-source extension must identify a more specific formula or obstruction. Publisher metadata: online 2017; journal 29(1), 169–214, 2019. |
| [Bloem et al., 2020](https://arxiv.org/pdf/2006.16688), Sections 1–2 and earlier full-text comparison | Timed pre/post shields, all safe choices, minimal interference and recovery guarantees. | A pre-shield offering safe actions is broader than accepting/refusing measurements before fixed timers. The difference is intervention authority, not absence of exact formal guarantees in prior work. |
| [Dechter, Meiri and Pearl, 1991](https://doi.org/10.1016/0004-3702(91)90006-6); [author PDF](https://ics.uci.edu/~dechter/publications/r10.pdf), pp.64–65 checked in R3 | Unary windows and disjunctive differences between event times. | The current window recursion uses the derived predecessor relation. Temporal-window feasibility itself is established. |
| [Stark et al., 2024](https://eurognc.ceas.org/archive/EuroGNC2024/pdf/CEAS-GNC-2024-013.pdf), Section 3.3, Eqs.13–14, checked in the full R2 review | Combined sliding activation limits and minimum off-time for binary inputs. | These constraint types are prior art. The residual claim is deriving them from the upstream timer interface and solving that specialization. |
| [Pearce et al., 2020, DOI 10.1109/TII.2019.2945520](https://doi.org/10.1109/TII.2019.2945520); metadata, abstract and associated toolchain, original full text still unavailable | Smart I/O enforcement between the physical process and controller. | The measurement-interface architecture cannot be claimed new. The inaccessible original text remains a priority-search limitation. |
| [Hristozov et al., 2022, DOI 10.15439/2022F12](https://annals-csis.org/proceedings/2022/drp/12.html); [open five-page paper](https://annals-csis.org/proceedings/2022/drp/pdf/12.pdf) | Detached data guards inspect and correct sensor/controller data. | Additional confirmation that guarding data before control is established; it does not by itself establish the manuscript's particular schedule theorem. |
| [Sarwar et al., 2026, arXiv:2606.12022](https://arxiv.org/abs/2606.12022); [full text](https://arxiv.org/pdf/2606.12022), Section 4, Algorithm 1, Definition 8 and case-study setup inspected | A preprint framework combines hybrid-system monitoring and reachability with suppression, delay, insertion and continued prior behavior. | Adding time evolution, held behavior or a generic reachability algorithm alone is insufficient novelty. This is a preprint, not a verified journal publication. Its intervention authority differs from the acceptance-only controller here. |

The current comparison should therefore never say that earlier enforcement
methods are merely heuristic or tuned by replay. Several provide exact formal
guarantees, constructive synthesis and implementations. A legitimate contrast
is an explicit closed-form description for a restricted interface versus
general model-based synthesis, with no unmeasured speed or superiority claim.

## Would positive hold age or irregular sampling be substantive?

They would close a real mismatch between the central theorem and the existing
replay. For positive age, rejection need not clear demand, so requests can
continue on a held source. With irregular times, integer sample distances do
not determine elapsed persistence or expiry. Both are more than a cosmetic
renaming of `WindowGate`.

However, adding these features is not automatically a publishable contribution.
Generic timed automata already represent clocks, expiry and uncontrollable
transitions. At the initial R4 audit stage, the strongest candidate was a **controller-specific exact
realizability or unavoidable-request theorem** with explicit assumptions,
boundary cases and an acceptance-word construction, followed by an explanation
of which timer/expiry integration decision it changes. It should recover the
current zero-age theorem as a special case and expose a case where that theorem
is inapplicable. The later finite-age proposal and independent check are
recorded in the addendum below; this initial assessment does not establish
the novelty or correctness of every possible extension.

Three requirements separate a meaningful extension from another relabeling:

1. State what the new result decides that the current result cannot decide.
   A finite-age feasibility boundary or exact irreducible request tail is a
   candidate; “we also support timestamps” is insufficient.
2. Show its consequence under a documented integration setting, or explicitly
   label it an analytical design example. Do not invent a crop deadline,
   immutable controller or required request budget to make the theorem useful.
3. Compare the result with the general timed-enforcement formulation at the
   level of assumptions, intervention authority and output contract. Explain
   the analytical simplification; do not imply general tools lack guarantees.

The NFT setting `p=2,q=38` remains a legitimate zero-additional-restriction
case for the current theorem. A hold-age extension does not resolve this
motivation simply by finding a penalty at an invented age. Likewise, the
existing injected-freeze counts cannot supply the missing crop deadline or
physical benefit. A documented zero-penalty integration decision may be useful,
but current records have not established its practical stakes.

## Finite-age addendum and recommended claim

During this audit the coordinating agent supplied a proposed finite-age
criterion for independent mathematical checking. Let `a=floor(A/Delta)` and
partition the desired schedule into maximal `q`-spaced blocks `[u_j,v_j]`.
Set `s_j=u_j-p` and `E_j=max(v_j,s_j+a)`. The proposed criterion requires
`u_1>=p`, each nonfinal
`E_j<=min(v_j+q-1,u_(j+1)-p-2)`, and
`min(E_last,T)<v_last+q`. The proposed witness accepts every tick in
`[s_j,E_j-a]`. Its claimed all-schedule boundary is
`q>=max(p,a)+1`, for equivalence to startup/cooldown compatibility over all
horizons. This audit found no mathematical error under the original constant
demand-region, regular-clock, empty-state and inclusive-age semantics.
The checks also require finite nonnegative integer `a`, positive integer
`p,q`, strictly increasing target ticks within a finite horizon, and no
additional inhibits. The empty request list is realized by refusing all
samples. For a nonempty list every request must satisfy cooldown spacing;
that basic condition is understood in addition to the block inequalities.

The independent check is analytical: a block's first request begins exactly
`p` ticks after its responsible demand episode starts, because a block after
the first has an interblock gap exceeding cooldown. That start's source cannot
expire before `s_j+a`. Together with the last request this gives the ending
lower bound `E_j`. Avoiding the next nominal request and leaving an invalid
tick before the next persistence interval give the two inequalities. The
canonical acceptance interval realizes demand through `E_j` and no further.
The terminal condition accounts for horizon truncation. The equivalence
boundary follows from singleton blocks and interblock gaps of `q+1`.

This candidate adds an explicit block-length/terminal restriction and an
age-dependent schedule boundary to the zero-age result. That is a concrete
analytical extension, not just a generic reachability implementation. It
still requires the main proof and assumptions to be checked as integrated,
and this audit neither establishes exhaustive priority nor converts the
NFT regime into a positive-penalty case. At `p=2,q=38,a=4`, the proposed
boundary is satisfied.

The subsequent working-copy source check covered
`src/aasvr/window_gate.py` and `tests/test_window_gate.py`. The finite-age
implementation explicitly checks startup and cooldown, forms maximal blocks,
checks the two nonfinal bounds and the horizon-truncated final bound, and
returns the canonical acceptance intervals. The zero-age window routine
reuses that compiler. No substantive discrepancy with the proposed theorem was
found. The tests include conformance with the existing hold/source supervisor,
forced-burst failures, horizon truncation and invalid-input cases. This was a
source review only; this audit did not execute the tests or claim hardware
validation.

For the R4 zero-age package, a defensible claim was:

> For a fixed acceptance-only interface with immediate source expiry, we derive
> an explicit necessary and sufficient request-gap condition and construct the
> measurement acceptance schedule. This specializes timed enforcement and
> temporal constraints to the stated persistence/cooldown semantics, yielding
> exact prescribed-window feasibility and exact-time request-count limits.

This states a result rather than an unverified priority claim. If a verified
finite-age result is added, replace the restricted assumptions and name the
additional decision it enables. Do not retain the old claim and attach
“general,” “first” or “unquestionable” as adjectives.

If the analytical extension supplies no independently checkable new result
and no supported decision beyond the current special case, stop adding formal
machinery merely to make the manuscript appear stronger. A compact specialized
analytical contribution may merit a narrower article format or venue, but ISA
Transactions acceptance cannot be concluded from this audit.

The software-implementation gap is separable: deterministic conformance tests
can establish that code implements a specified construction if such checks are
within the authorized scope. They do not constitute a bench experiment or
demonstrate closed-loop benefit, and must not be reported as new empirical
validation. The authors' no-new-experiments constraint must remain explicit.

## Search coverage

Targeted web queries included measurement/input gating before timers;
persistence, cooldown and inter-dose timing; sample-and-hold and finite-age
enforcement; timed enforcement with uncontrollable events; shields; temporal
constraints; and sensor-data guards. Search results were used to locate primary
papers, not treated as proof that missing work does not exist. The new sources
above were checked at the indicated access level. The earlier R2/R3 source
comparisons were reused where stated. There was no exhaustive citation-graph,
patent, retraction or plagiarism audit, and no reviewer or editor was contacted.
