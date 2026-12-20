# Limits of single-channel gating: statements and proofs

> Historical stage-1 record. Later corrections and restrictions are stated in
> `Paper Files/main_theory.tex` and its supplement. The new request-service
> result and scope audit are in [COMMAND_FRONTIER.md](COMMAND_FRONTIER.md).
> Do not use this earlier account as the final statement of current claims or
> rerun its analysis under the present no-new-experiments constraint.

Manuscript-ready statements. Code: `src/aasvr/gate_theory.py`. Checks:
`scripts/78_gate_theory_mc.py` (Monte Carlo) and `scripts/77_gate_theory.py`
(measured logs, protocol in `PROTOCOL.md`).

## Setting

A sensor is sampled at times $t_1 < t_2 < \dots$ with readings $y_k$. A
threshold rule turns a reading into a demand $d_k \in \{-1, 0, +1\}$ (lower,
none, raise). A **gate** decides causally, from the readings of this one
channel up to $t_k$, whether $y_k$ is accepted. The controller acts on the last
accepted reading. A **supervisor** with persistence $P \ge 0$ and cooldown
$L \ge 0$ issues a command at $t_k$ when the demand has kept one direction
since time $s_k$ without interruption, $t_k - s_k \ge P$, and at least $L$ has
passed since the previous command. This is `aasvr.reanalysis.authorize`.

A **fault episode** is a maximal set of consecutive samples, inside one demand
run, whose accepted source reading is faulty. It spans $[t_a, t_b]$ and lies in
a demand run that began at $s \le t_a$. It is *fault-initiated* when $s = t_a$.

## Proposition 1 (command bound)

Let $w = \max(t_a, s + P)$ and let $n_w$ be the number of samples in
$[w, t_b]$. The number of commands issued inside the episode satisfies

$$N \le \begin{cases} 0, & t_b < w,\\ \min\{n_w,\ \lfloor (t_b - w)/L \rfloor + 1\}, & t_b \ge w,\ L > 0,\\ n_w, & L = 0. \end{cases}$$

With $L = 0$ and no earlier command pending, equality holds. If, in addition,
a budget admits at most $B$ commands in every window of length $W$, then
$N \le B(\lfloor (t_b - t_a)/W \rfloor + 1)$ for every episode, whatever the
readings are.

*Proof.* A command at $t_k$ needs $t_k \ge s + P$, and it lies in the episode
only if $t_a \le t_k \le t_b$. Hence every command time lies in $[w, t_b]$,
which is empty when $t_b < w$. Commands occur at sample times, so $N \le n_w$.
Two commands are at least $L$ apart, so an interval of length $t_b - w$ holds
at most $\lfloor (t_b - w)/L \rfloor + 1$ of them. With $L = 0$ and nothing
pending, every sample in $[w, t_b]$ meets both conditions and is a command.
An interval of length $T$ is covered by $\lfloor T/W \rfloor + 1$ windows of
length $W$, each holding at most $B$ commands. $\qquad\blacksquare$

**Corollary 1 (what persistence removes).** Persistence removes every command
of a fault-initiated episode shorter than $P$. It removes nothing from an
episode that starts while a genuine demand has already lasted $P$, because
then $w = t_a$. A fault that persists longer than $P$ keeps all but the first
$P$ of its duration. Range checks and persistence therefore cannot limit
commands from a reading that is in range and persistent, such as a probe
pinned at a bound or frozen at its last value.

## Proposition 2 (stuck readings are indistinguishable)

Let a stuck-at-last-value fault begin after sample $\tau$: $y_k = y_\tau$ for
$k > \tau$. Let $r_k$ be the length of the current run of identical readings
ending at $k$. For any causal single-channel gate, the decision on the fault
sample $\tau + j$ equals its decision on a healthy record that has the same
readings up to $\tau$ and then a run reaching length $r_\tau + j$.

*Proof.* The gate is a function of $(y_1, \dots, y_k)$. Under the fault this
vector is $(y_1, \dots, y_\tau, y_\tau, \dots, y_\tau)$, which is exactly the
healthy record described. $\qquad\blacksquare$

So a gate can refuse a stuck reading only by also refusing every healthy
record that looks the same. What remains is to choose which run lengths to
refuse.

## Proposition 3 (the run cap is optimal; the frontier)

Let healthy readings be stationary and let $\pi(r)$ be the fraction of healthy
samples whose current run length is $r$. If runs have lengths $\ell_i$, then
$\pi(r) = \#\{i : \ell_i \ge r\} / \sum_i \ell_i$, which is non-increasing in
$r$. Let the fault onset follow a healthy sample drawn uniformly, and let the
fault last $D$ samples. Consider gates that accept a reading iff its run length
lies in a set $A$.

- Healthy loss: $\lambda(A) = \sum_{r \notin A} \pi(r)$.
- Expected accepted fault samples per episode: $\phi(A) = \sum_{r \in A} m(r)$,
  with $m(r) = \sum_{s = \max(r-D,1)}^{r-1} \pi(s)$.

(a) For a permanent fault ($D = \infty$), the cap $A = \{r \le R\}$ minimises
$\phi$ among all sets with the same loss, for every healthy run distribution.
Randomising between adjacent caps gives the whole frontier

$$\lambda(R) = \frac{\sum_i (\ell_i - R)^+}{\sum_i \ell_i}, \qquad \phi(R) = \frac{\sum_i \left(m_i R - m_i(m_i+1)/2\right)}{\sum_i \ell_i},\quad m_i = \min(\ell_i, R).$$

(b) For finite $D$ the optimum refuses run lengths in decreasing order of
$m(r)/\pi(r)$. This is a cap whenever that ratio is non-decreasing, which
holds if the healthy run-length hazard is non-decreasing. Otherwise the exact
frontier is computed by sorting (`np_frontier`).

*Proof.* A fault with onset run length $r_0$ visits run lengths
$r_0 + 1, \dots, r_0 + D$ once each, and $r_0$ has distribution $\pi$. Hence
the expected number of fault samples at run length $r$ is $m(r)$. Minimising
$\sum_{r \in A} m(r)$ subject to $\sum_{r \notin A} \pi(r) \le \alpha$ is a
fractional knapsack: refuse run lengths in decreasing order of $m(r)/\pi(r)$
(Neyman-Pearson lemma). For $D = \infty$, $m(r) = \sum_{s < r} \pi(s)$ is
non-decreasing and $\pi(r)$ is non-increasing, so the ratio is non-decreasing
and the refused set is $\{r > R\}$. For finite $D$,
$m(r)/\pi(r) = \sum_{j=1}^{D} \pi(r-j)/\pi(r)$, and each term is non-decreasing
in $r$ when $\pi(r+1)/\pi(r)$, one minus the hazard, is non-increasing. The
closed forms follow by counting: a run of length $\ell$ has $(\ell - R)^+$
samples beyond the cap, and an onset at position $r_0 \le R$ leaves $R - r_0$
accepted fault samples. $\qquad\blacksquare$

**Consequences.**
1. A learned liveness test, a fixed repeat cap and a zero-variance window test
   are the same gate at different $R$. None can beat the frontier.
2. The price of liveness is set by the healthy run-length distribution alone.
   Coarse quantisation of a slow signal gives long healthy runs and a high
   price. A finely resolved signal gives a low price.
3. The same argument conditioned on the reading value gives a value-specific
   cap. A value that healthy operation never produces, such as a declared
   physical bound, has $\pi = 0$ and is refused at no cost. This is bound
   rejection.
4. A gate may also condition on the readings before the run. Proposition 2
   still applies, so such a gate is a context-dependent cap. Whether context
   helps is an empirical question, tested in the protocol.

## Proposition 4 (value of excitation)

Suppose one dose shifts a live reading by $g > 0$ and the reading change over
an observation window has standard deviation $\sigma$ without dosing. To tell
a responsive probe from an unresponsive one with false-alarm rate $\alpha$ and
miss rate $\beta$:

- a burst of $m$ doses in one window needs $m \ge (z_{1-\alpha} + z_{1-\beta})\,\sigma / g$;
- $n$ separate single-dose windows need $n \ge \left((z_{1-\alpha} + z_{1-\beta})\,\sigma / g\right)^2$.

*Proof.* The change is $N(mg, \sigma^2)$ for a live probe and $N(0, \sigma^2)$
for an unresponsive one. The one-sided test with cut $z_{1-\alpha}\sigma$ has
power $1 - \beta$ iff $mg \ge (z_{1-\alpha} + z_{1-\beta})\sigma$. Averaging $n$
independent windows divides the variance by $n$. $\qquad\blacksquare$

**Corollary 4 (identifiability of a dose model).** Let $h$ be the root mean
square change of the reading over a horizon, and $u = |g|\,\mathrm{rms}(N_H)$
the root mean square dose-driven change, with $N_H$ the doses in the horizon.
If doses and noise are uncorrelated, a perfect dose model has error
$\sqrt{h^2 - u^2}$, and holding the reading has error $h$. The model beats
Hold by the factor $\rho \le 0.8$ only if $u/h \ge 0.6$. If $u/h > 1$, the
gain is inconsistent with the data.

## What the propositions do not say

They concern commands, not delivered volume or crop effect. Proposition 3
assumes stationary healthy readings and a stuck-at-last-value fault with an
onset independent of the signal. Faults that drift or add bias inside the
normal range are outside every statement here.

## Additions after review (2026-12-19)

The manuscript `Paper Files/main_theory.tex` now holds the current statements.
Changes against this note: the gate (accepts a reading) is separated from the
supervisor (authorizes a dose from the last accepted reading, valid through a
maximum age A); a hold-time proposition and the timing rule (c - 1) * step + A < P
were added; the frontier proposition is stated for randomized run-length gates,
with the deterministic case as a 0-1 knapsack; the gate class is restricted to
run-length gates; the persistence corollary is a bound, not an equality; the
excitation results moved to an appendix as exploratory. See `RESULTS_V2.md`.
