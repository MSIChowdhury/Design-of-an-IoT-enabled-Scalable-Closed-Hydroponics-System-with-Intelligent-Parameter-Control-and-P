# What the R10 findings mean for the work

Saved at the author's request on 2026-12-21, following the results-only R10
release. This is an interpretation of existing results, not a new experiment
or manuscript revision.

**One claim is weakened; the core research contribution remains supported.**

- **The central mathematics remains supported.** The exact scheduling
  conditions, WindowGate algorithm and finite-age retention results are not
  contradicted by the new comparator. Bounded computational checks support
  them; human verification of the proofs remains outstanding.
- **An empirical feedback advantage is not established.** At the primary
  64-second allowance, a predetermined gate and the elapsed-time gate serve
  the same 2,136 of 2,790 targets (76.56%), with 13 extra requests each and
  identical served-target sets. The manuscript should no longer attribute
  that improvement specifically to feedback.
- **This is not universal equivalence.** Equal performance concerns the
  tested recorded clock and sparse target plan. It does not prove that the
  fixed gate and elapsed gate behave identically on arbitrary schedules or
  have the same mathematical guarantees.
- **The practical message becomes more precise.** The work helps engineers
  determine what an acceptance-only measurement interface can achieve and
  recognize when a simpler predetermined gate is sufficient. The elapsed
  gate remains a constructive method with a qualified timing guarantee,
  without demonstrated superiority in this experiment.

Our assessment is that the paper needs narrower positioning, not abandonment
of its mathematical framework. Engineering significance remains the main
publication risk: the authors must explain why the restricted interface is
useful in a credible application. These findings do not guarantee ISA
acceptance or unquestionable novelty.

The manuscript and images remain unchanged. Human proof approval, author
declarations and evidence of physical dosing benefit remain outstanding.
Detailed evidence and future edits are in [R10_RESULTS.md](R10_RESULTS.md)
and [R10_CORRECTION_LEDGER.md](R10_CORRECTION_LEDGER.md).
