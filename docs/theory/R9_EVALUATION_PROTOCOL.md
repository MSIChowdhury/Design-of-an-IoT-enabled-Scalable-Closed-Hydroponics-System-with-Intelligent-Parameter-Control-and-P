# R9 evaluation protocol: ablation, feasible share and an elapsed-time gate

Date: 2026-12-21. Written and committed before the full runs of
`scripts/98_isa_r9_evaluation.py`. The authors authorized these three software runs.
They use no new physical data. The questions were chosen after the earlier results
(including the negative recorded-clock result) were known, so this is a follow-up
and not an independent confirmation. All outcomes are reported, whichever way they go.
Outputs go to `results/isa_eval_r9/`; earlier results stay frozen.

## Synthetic window problems (experiments A and B)

One generator: `u_1 = p + X_0` and `u_{i+1} = u_i + q + X_i`, with `X_i` independent and
uniform on `{0,...,G}`. Target `i` has the window `{u_i,...,u_i+w-1}`, so `w-1` is the
allowed lateness. Permanent quiescence is used, so no pending request is hidden.
The problems are synthetic and are not samples of deployed plans.

## A. What the stored states and the backward pass contribute

1. *Completeness.* On every problem of B, the forward-only rule takes the smallest
   tick of each window that extends the current state and never revises it. It is scored
   by the share of the feasible problems that it misses.
2. *Running time.* `(p,q,a)=(2,4,6)`, `G=8`, `w=4`, `N` in `{4,8,16,32,64}`. For each `N`,
   problems are drawn until 10 feasible and 10 infeasible ones are found (at most
   20,000 draws; feasibility is decided by WindowGate, and a shortfall is reported).
   Methods: WindowGate, depth-first search over the same successor relation without
   stored states (complete, earliest tick first), and the tick-level integer program
   of script 92. Limit 30 s per problem; a method that reaches the limit on more than
   half of the problems of one `N` is not run at larger `N`. One process and one thread.
   Report medians, the range and the number of time-outs. Completed answers must agree.

## B. How often the gate restricts a plan

Base setting `p=2, q=4, N=12, G=8`; one-at-a-time variations `(p,q)` in `{(5,2),(2,1)}`,
`N` in `{6,24}` and `G` in `{4,16}`. Ages `a=0,...,12`, widths `w=1,...,8`, 1,000 problems per
family with the same nominal requests at every age and width. Outcome: share of
feasible problems with a 95% Wilson interval, for the gate and for an output selector of
the accept-all reference (independent of `a`). Checks that must hold: share 1 at `w=1`
whenever `q >= max(p,a)+1`; each problem stays feasible when `a` decreases or `w` grows; and the
selector serves every problem at `w >= q`.

## C. An elapsed-time gate on the recorded timestamps

Clock: the 121,244 timestamps of the NFT log, and a regular 16 s clock as control.
`P=32 s, L=600 s, A=64 s`, declared sustained demand, as in R8. Targets in wall time:
`16(2+114j)` and `16(40+114j)` seconds, up to the last timestamp, whether or not the log
has samples there. A target is served by a request within the allowance after it;
matching is one-to-one in time order, and every unmatched request is an extra.
Allowances: 16, 32, 48, 64, 96, 128 s. Primary: 64 s, the source age of the replay.

Arms: (1) the index-compiled gate of R8; (2) the same acceptance intervals converted
to elapsed seconds, without knowledge of the supervisor state; (3) the elapsed-time
gate of `src/aasvr/elapsed_gate.py`, which mirrors the supervisor and drops expired
targets; (4) an output selector that passes the first reference request inside
each allowance. The upper bound is the share of targets with at least one sample inside the
allowance. Every request sequence is recomputed from the acceptance decisions by the
independent supervisor of script 92. No acceptance threshold is set.

## Elapsed-time gate: statement and proof

Let the sampling times be any strictly increasing sequence, `A < L`, and one sustained demand.

(i) *Any clock.* Every request belongs to one target `x`, lies in `[x, x+W+A]` for
allowance `W`, and no target receives two requests. Proof: the episode of `x` starts by a
fresh acceptance at `s >= x-P`, so a request is at or after `s+P >= x`. Acceptances for `x`
stop at `x+W` or at its request `r`. The source is therefore invalid after `x+W+A`, and also
after `r+A < r+L`, before the cooldown ends. A new episode for another target
starts only after a sample without a demand.

(ii) *Lateness.* Let consecutive samples be at most `g` apart from `x_{i-1}` on, let target `i-1` be
served with lateness `e` and let `x_i - x_{i-1} > P+A+g+e`. If
`W >= max(2g, e+L+g-(x_i-x_{i-1}))`, target `i` is served with a lateness less than or equal to this
maximum. Proof: the last acceptance for `i-1` is at or before `x_{i-1}+e`, so a sample
in `(x_{i-1}+e+A, x_i-P)` exists, is refused and has no demand. The first sample at or after `x_i-P`
is at most `g` later and starts the episode. The persistence matures at a sample at most `2g`
after `x_i`, and the cooldown ends at a sample at most `x_{i-1}+e+L+g`. The request is
at the later of the two, before which every sample is accepted.

The statement and proof are AI-assisted and await checking by the authors.

## Development record

A reduced development run (20 problems per family, two problems per class) preceded the
freeze. Experiment C has no reduced size, so that run also computed it on the full
log. The definitions, arms and allowances above were written before that run and were
not changed after it.

## Post hoc addition to A (written after the timing part of A was seen)

On the random problems of A.2 the depth-first search was faster than WindowGate at every
`N`, because their conflicts are met early in the search. To see the case that the stored
states address, the same depth-first search is run on the 96 permanent-quiescence problems
of the saved R8 set (`results/isa_review_r8/controller/restricted_cases.json`), whose
infeasible family has its obstruction in a middle block. The problems are unchanged.
WindowGate is timed again in the same process. Limit 30 s per call, one repetition. The integer-program
times are those already saved by R8. This addition is exploratory, and both outcomes are reported.
