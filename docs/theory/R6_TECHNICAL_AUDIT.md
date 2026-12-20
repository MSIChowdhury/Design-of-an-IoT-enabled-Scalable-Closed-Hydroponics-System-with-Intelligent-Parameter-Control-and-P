# R6 technical audit of theory, implementation and numerical figure inputs

Date: 2026-12-20. Read-only audit of research source/results frozen at
`b90f61e`, plus the subsequently written figure instructions. No research
sweep was repeated, and no manuscript, numerical result, diagram or plot was
changed. This audit was performed by the agent that wrote the independent
verification runner, separately from the agent that wrote the finite-age
compiler and proof. It is AI-assisted internal review, not external peer review
or machine-certified proof verification.

## Decision

**No blocking mathematical, implementation or exported-value error found.**
The finite-age synthesis and age-repair claims are supported under the stated
regular-clock, empty-initialization, sustained-demand model. A minor source-anchor
issue is recorded below. Engineering significance and physical benefit remain
outside this correctness decision.

## What was checked

- **State compression and completeness:** `(target index, block first request,
  current request)` retains every quantity needed by future block-closure and
  terminal tests. Earlier blocks have already passed their closure conditions.
  Merging prefixes with the same state therefore does not discard a future
  feasibility constraint. The forward/backward implementation matches the
  soundness and completeness argument in `R6_FINITE_AGE_THEORY.md`.
- **Lexicographic selection:** windows are sorted; the backward pass retains
  the first successor with a viable suffix; reconstruction starts at the
  earliest viable first request. This establishes the stated lexicographic
  property, not minimum total lateness or joint budget optimality. Empty lists,
  empty windows and overlapping windows have explicit behavior.
- **Complexity:** summing the layer-specific state bounds gives at most `K^2`
  states. Trying next-window entries costs at most `K^3`; validation retains
  the separate `N` term for lists containing empty windows. The note correctly
  qualifies integer arithmetic and does not claim measured speed superiority.
- **Zero persistence:** the episode-start lemma still gives `s=b-p=b` when
  `p=0`; no positive-persistence argument is silently used in the block proof.
  The separate request-count theorem remains restricted to `p>=1` because of
  its freeze-onset scoring convention.
- **Terminal contracts:** the finite test permits a pending request after `T`;
  permanent quiescence checks the untruncated end and assumes all future inputs
  are refused. The oracle's tail through `T+a` covers every request that any
  source accepted by `T` can cause. The note and figures preserve this distinction.
- **Age repair:** with fixed `p,q,T,U`, the block partition is fixed. Separating
  `max(v,b-p+a)<=H` gives exactly `v<=H` and `a<=H-b+p`. The implementation
  distinguishes structural impossibility (`None`) from an unbounded set of
  finite ages (`inf`). Script 87 exports infinity as an explicit string.
  For `(2,8,12,16)`, `p=2,q=4,T=20`, the saved maximum age is 4, whereas
  universal compatibility requires age at most 3. The age-4 witness is
  `[0,0]`, `[6,12]`; it also satisfies permanent quiescence.
- **Export semantics:** inspected script 87 and its saved certificates,
  window solutions/candidates, repair table and selected count rows. The
  binding count example is 6 versus 8 at `n=12`; the equal-capacity example
  is 4 versus 4 at `n=8`; the long-cooldown example has zero placement cost.
  Timing traces include an explicitly identified post-horizon tail. Rejected
  examples show a `forced_prefix_only`, not a claimed complete witness.
- **Conditional bursts:** the region table distinguishes a single isolated
  source (zero forced requests when `a<p`) from the minimum length of a block
  that already contains requests (at least one). Figure instructions retain
  those conditions and label counts as requests, not measured delivered doses.
- **Figure instructions:** saved candidate support is correctly called
  `globally_supported`, not an internal backward-reachability state. Parameter
  substitutions have replay provenance; the restricted region does not imply
  that every schedule is infeasible. No empirical success-rate, physical-safety
  or new closed-loop validation claim is attached to the analytical values.

## Minor source-anchor correction for later reuse

The chamber row of `results/isa_panel_r6/evidence/parameter_provenance.csv`
includes `Code Files/Controller Firmware/README.md:26-35`, which concerns the
authors' NFT controller, not the chamber. Its replay timing values are supported
by `docs/theory/PROTOCOL_V2.md:39-50`. For the chamber's native no-cooldown
description and the EC-agreement/pH-unverified statements, future reuse should
also cite `docs/multisite/RESULTS.md:61-74` and
`docs/theory/RESULTS_V2.md:34` with the surrounding qualification. This is a
provenance-anchor correction, not a numerical discrepancy. The frozen result
table was not changed in this audit.

**Resolution added by the coordinating agent:** the generator's source anchors
were corrected at commit `53f90b3` and a separate `evidence_v2` export was run.
The original output is retained. `evidence_correction_check.json` verifies that
all numerical values are unchanged and only the chamber source field differs.

## Evidence limits

The recorded full verification found zero discrepancies on the declared finite
domains; those checks do not prove the theorem for arbitrary integers. This
audit reviewed the derivations rather than rerunning or expanding those grids.
It did not verify arbitrary changing-demand guarantees, jitter tolerance,
alternative reset semantics, vendor-interface behavior, literature priority,
actuator execution or crop effects. The figure-input tables are analytical
values and worked examples, not new physical observations.
