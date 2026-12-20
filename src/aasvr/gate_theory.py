"""Closed-form limits of single-channel gating (docs/theory/THEORY.md).

Pure functions: run lengths, the run-cap frontier and its Neyman-Pearson
reference (Proposition 3), the per-episode command bound (Proposition 1),
a tumbling-window dose budget, and the excitation sample sizes (Proposition 4).
"""
from __future__ import annotations

import numpy as np
from scipy.stats import norm


def run_lengths(values, times=None, max_gap=np.inf):
    """Lengths of maximal identical-reading runs; NaN and time gaps end a run and are not counted."""
    v = np.asarray(values, dtype=float)
    ok = np.isfinite(v)
    new = np.ones(len(v), dtype=bool)
    new[1:] = (v[1:] != v[:-1]) | ~ok[:-1]
    if times is not None:
        new[1:] |= np.diff(np.asarray(times, dtype=float)) > max_gap
    return _counts(np.cumsum(new)[ok])


def _counts(run_id):
    counts = np.bincount(run_id) if len(run_id) else np.zeros(0, dtype=int)
    return counts[counts > 0]


def cap_frontier(lengths, caps, duration=np.inf):
    """Healthy loss and accepted stuck samples per episode for run caps R.

    A reading is accepted iff its current run length is <= R. `loss` is the
    fraction of healthy samples refused. `accepted` is the mean number of
    stuck-at-last-value samples accepted when the onset follows a uniformly
    drawn healthy sample and the fault lasts `duration` samples.
    """
    lengths = np.asarray(lengths, dtype=float)
    n = lengths.sum()
    loss, accepted = [], []
    for cap in caps:
        loss.append(np.maximum(lengths - cap, 0).sum() / n)
        if np.isinf(duration):
            m = np.minimum(lengths, cap)
            accepted.append((m * cap - m * (m + 1) / 2).sum() / n)
        else:
            accepted.append(_position_mass(lengths, lambda r0: np.minimum(np.maximum(cap - r0, 0), duration)) / n)
    return np.asarray(loss), np.asarray(accepted)


def _position_mass(lengths, f):
    """Sum of f(r0) over every healthy sample, r0 being its position in its run."""
    values, counts = np.unique(lengths.astype(int), return_counts=True)
    longest = int(values.max())
    at_least = np.zeros(longest + 2)
    np.add.at(at_least, values, counts)
    at_least = np.cumsum(at_least[::-1])[::-1]  # at_least[r] = runs with length >= r
    r0 = np.arange(1, longest + 1)
    return float((at_least[1:longest + 1] * f(r0)).sum())


def _masses(lengths, duration):
    """Run lengths r, healthy mass pi(r), fault mass m(r) for a stuck duration, and the healthy sample count."""
    lengths = np.asarray(lengths).astype(int)
    longest = int(lengths.max())
    n = lengths.sum()
    values, counts = np.unique(lengths, return_counts=True)
    at_least = np.zeros(longest + duration + 2)
    np.add.at(at_least, values, counts)
    at_least = np.cumsum(at_least[::-1])[::-1]  # runs with length >= r
    healthy = at_least / n  # pi_h(r), r = 0 .. longest+duration+1
    healthy[0] = 0.0
    csum = np.cumsum(healthy)
    r = np.arange(1, longest + duration + 1)
    fault = csum[r - 1] - csum[np.maximum(r - duration, 1) - 1]  # sum of pi_h(s), r-D <= s <= r-1
    return r, healthy[r], fault, int(n), at_least[r].astype(np.int64)


def np_frontier(lengths, duration):
    """Frontier of randomized run-length gates for a finite stuck duration (fractional knapsack).

    Returns cumulative (loss, accepted) after refusing run lengths in decreasing
    order of fault mass per unit healthy mass. Run lengths never seen healthy are
    refused first at no cost. Linear interpolation between the points is reached
    by accepting the boundary run length with a probability; a deterministic
    gate lies on or above it (`knapsack_frontier`).
    """
    _, pi, fault, _, _ = _masses(lengths, duration)
    ratio = np.where(pi > 0, fault / np.where(pi > 0, pi, 1.0), np.inf)
    order = np.argsort(-ratio, kind="stable")
    total = fault.sum()
    return np.r_[0.0, np.cumsum(pi[order])], np.r_[total, total - np.cumsum(fault[order])]


def knapsack_frontier(lengths, duration, losses):
    """Least accepted stuck samples of a deterministic run-length gate at each healthy-loss budget (0-1 knapsack)."""
    _, _, fault, n, weight = _masses(lengths, duration)
    capacity = np.floor(np.asarray(losses, dtype=float) * n + 1e-9).astype(np.int64)
    best = np.zeros(int(capacity.max()) + 1)  # most fault mass refused within each healthy-sample budget
    free = fault[weight == 0].sum()
    for w, v in zip(weight, fault):
        if 0 < w <= capacity.max() and v > 0:
            best[w:] = np.maximum(best[w:], best[:-w] + v)
    return fault.sum() - free - best[capacity]


def demand_runs(times, direction, max_gap):
    """Start time of the demand run each sample belongs to (NaN outside demand), as in `authorize`."""
    times = np.asarray(times, dtype=float)
    d = np.asarray(direction)
    new = np.ones(len(d), dtype=bool)
    new[1:] = (d[1:] != d[:-1]) | (np.diff(times) > max_gap)
    since = times[np.maximum.accumulate(np.where(new, np.arange(len(d)), 0))]
    return np.where(d != 0, since, np.nan)


def episodes(state, since):
    """Maximal runs of `state` inside one demand run: (first index, last index) arrays."""
    state = np.asarray(state, dtype=bool)
    brk = np.ones(len(state), dtype=bool)
    brk[1:] = (state[1:] != state[:-1]) | (since[1:] != since[:-1])
    first = np.flatnonzero(brk)
    last = np.r_[first[1:], len(state)] - 1
    return first[state[first]], last[state[first]]


def command_bound(times, first, last, since, persistence, cooldown):
    """Proposition 1: most commands a supervisor can issue inside each episode."""
    times = np.asarray(times, dtype=float)
    open_at = np.maximum(times[first], since[first] + persistence)
    window = times[last] - open_at
    begin = np.maximum(np.searchsorted(times, open_at, side="left"), first)
    samples = np.maximum(last - begin + 1, 0)
    if cooldown <= 0:
        return samples
    return np.where(window >= 0, np.minimum(samples, np.floor(window / cooldown) + 1), 0).astype(int)


def budget_filter(times, requests, window, budget):
    """Keep the first `budget` requests of each tumbling window of `window` seconds."""
    times = np.asarray(times, dtype=float)
    requests = np.asarray(requests, dtype=bool)
    idx = np.flatnonzero(requests)
    slot = np.floor(times[idx] / window)
    rank = np.arange(len(idx)) - np.searchsorted(slot, slot, side="left")
    kept = np.zeros(len(requests), dtype=bool)
    kept[idx[rank < budget]] = True
    return kept


def burst_required(gain, noise_sd, alpha=0.05, beta=0.05):
    """Proposition 4: doses in one observation window to tell a live probe from a stuck one."""
    return (norm.ppf(1 - alpha) + norm.ppf(1 - beta)) * noise_sd / gain


def pulses_required(gain, noise_sd, alpha=0.05, beta=0.05):
    """Proposition 4: independent single-dose windows needed for the same error rates."""
    return burst_required(gain, noise_sd, alpha, beta) ** 2


# ---------- gates on (series x time) arrays, used to challenge the frontier ----------

def run_position(v):
    """Position of each reading in its identical-reading run, along the last axis."""
    v = np.atleast_2d(v)
    pos = np.ones(v.shape, dtype=int)
    for j in range(1, v.shape[1]):
        pos[:, j] = np.where(v[:, j] == v[:, j - 1], pos[:, j - 1] + 1, 1)
    return pos


def gate_cap(v, cap):
    return run_position(v) <= cap


def gate_range(v, window, delta):
    """Refuse when the last `window` readings span at most `delta`."""
    v = np.atleast_2d(v)
    w = np.lib.stride_tricks.sliding_window_view(v, window, axis=1)
    accept = np.ones(v.shape, dtype=bool)
    accept[:, window - 1:] = (w.max(axis=2) - w.min(axis=2)) > delta
    return accept


def gate_changes(v, window, minimum):
    """Refuse when fewer than `minimum` reading changes occurred in the last `window` samples."""
    v = np.atleast_2d(v)
    cs = np.cumsum(np.c_[np.zeros((len(v), 1)), v[:, 1:] != v[:, :-1]], axis=1)
    accept = np.ones(v.shape, dtype=bool)
    accept[:, window:] = (cs[:, window:] - cs[:, :-window]) >= minimum
    return accept


def stuck_segments(v, onsets, duration, context):
    """Rows of `context` healthy readings followed by `duration` stuck-at-last-value readings."""
    v = np.asarray(v, dtype=float)
    seg = v[np.asarray(onsets)[:, None] + np.arange(-context, duration)[None, :]].copy()
    seg[:, context:] = seg[:, [context - 1]]
    return seg


def frontier_at(loss, lengths, duration):
    """Least accepted stuck samples any run-length gate can reach at this healthy loss."""
    loss_np, acc_np = np_frontier(lengths, duration)
    return np.interp(loss, loss_np, acc_np)


# ---------- Algorithm 1 as a row-wise simulator (docs/theory/THEORY.md, Proposition 5) ----------

def supervise(times, y, *, low, high, directions, physical, persistence, cooldown, age, cap=np.inf,
              check_range=True, reject_bound=False, latch_reset=0, lockout=-np.inf, budget=np.inf,
              budget_window=3600.0, interlock=np.inf, max_gap=np.inf, interlock_progress=False):
    """Gated supervisor on rows of readings; every keyword except `directions` may differ per row.

    A reading is accepted if it is finite, in the physical range (`check_range`),
    not at a bound (`reject_bound`) and its run length is at most `cap` (per row
    or per sample). The source is the last accepted reading and is valid through
    age `age` inclusive. A gap longer than `max_gap` clears the source and the
    demand run. `latch_reset` > 0 latches an alarm when a run exceeds the cap
    and clears it after that many accepted readings. `lockout` removes the
    demand of a source below it. `budget` is per tumbling `budget_window`.
    `interlock` stops commands once that many were issued without a change of
    the source value; with `interlock_progress` only a change in the demanded
    direction counts. Returns actions, accepted, source age and demand.
    """
    y = np.atleast_2d(np.asarray(y, dtype=float))
    rows, n = y.shape
    t = np.broadcast_to(np.asarray(times, dtype=float), (rows, n))
    col = lambda p: np.broadcast_to(np.asarray(p, dtype=float), (rows,))  # noqa: E731
    low, high, lo, hi = col(low), col(high), col(physical[0]), col(physical[1])
    persistence, cooldown, age, lockout = col(persistence), col(cooldown), col(age), col(lockout)
    budget, interlock, latch_reset = col(budget), col(interlock), col(latch_reset)
    check_range, reject_bound = col(check_range) > 0, col(reject_bound) > 0
    progress = col(interlock_progress) > 0
    cap = np.asarray(cap, dtype=float)
    up, down = 1 in directions, -1 in directions
    actions = np.zeros((rows, n), dtype=np.int8)
    accepted = np.zeros((rows, n), dtype=bool)
    ages = np.full((rows, n), np.inf)
    demand = np.zeros((rows, n), dtype=np.int8)
    run = np.zeros(rows)
    value, stamp, since = np.full(rows, np.nan), np.full(rows, -np.inf), np.full(rows, np.nan)
    previous, next_ok = np.zeros(rows, dtype=int), np.full(rows, -np.inf)
    alarm, counted = np.zeros(rows, dtype=bool), np.zeros(rows)
    slot, used, stale = np.full(rows, np.nan), np.zeros(rows), np.zeros(rows)
    with np.errstate(invalid="ignore"):
        for j in range(n):
            yj, tj = y[:, j], t[:, j]
            gap = tj - t[:, j - 1] > max_gap if j else np.zeros(rows, dtype=bool)
            same = (yj == y[:, j - 1]) & ~gap if j else np.zeros(rows, dtype=bool)
            run = np.where(same, run + 1, 1)
            value, stamp = np.where(gap, np.nan, value), np.where(gap, -np.inf, stamp)
            capj = cap[:, j] if cap.ndim == 2 else cap
            finite = np.isfinite(yj)
            ok = (finite & (~check_range | ((yj >= lo) & (yj <= hi)))
                  & (~reject_bound | ((yj != lo) & (yj != hi))) & (run <= capj))
            tripped = finite & (run > capj) & (latch_reset > 0)
            counted = np.where(tripped, 0, counted + (ok & alarm))
            alarm = tripped | (alarm & (counted < latch_reset))
            moved = np.where(progress, (yj - value) * previous > 0, yj != value)
            stale = np.where(ok & moved, 0, stale)
            value, stamp = np.where(ok, yj, value), np.where(ok, tj, stamp)
            a = tj - stamp
            d = np.where(value < low, 1, np.where(value > high, -1, 0))
            d = np.where(((d == 1) & up) | ((d == -1) & down), d, 0)
            d = np.where((a <= age) & ~alarm & ~(value < lockout), d, 0)
            start = (d != 0) & ((d != previous) | gap | np.isnan(since))
            since = np.where(d == 0, np.nan, np.where(start, tj, since))
            previous = d
            now = np.floor(tj / budget_window)
            used = np.where(now != slot, 0, used)
            slot = now
            fire = (d != 0) & (tj - since >= persistence) & (tj >= next_ok) & (used < budget) & (stale < interlock)
            actions[:, j] = np.where(fire, d, 0)
            next_ok = np.where(fire, tj + cooldown, next_ok)
            used, stale = used + fire, stale + fire
            accepted[:, j], ages[:, j], demand[:, j] = ok, a, d
    return {"actions": actions, "accepted": accepted, "age": ages, "demand": demand}


def match_commands(reference, got, tolerance):
    """One-to-one matching of two sorted command-time arrays within `tolerance`: (matched, delays)."""
    i = j = 0
    delays = []
    while i < len(reference) and j < len(got):
        dt = got[j] - reference[i]
        if abs(dt) <= tolerance:
            delays.append(dt)
            i, j = i + 1, j + 1
        elif dt < 0:
            j += 1
        else:
            i += 1
    return len(delays), delays


def freeze_requests(repeats, cap, age, persistence, cooldown, step):
    """Requests during a freeze of `repeats` samples under a regular clock.

    The frozen value was newly accepted at the onset (run length 1) and started
    an executable demand there; no cooldown is active, nothing resets the run
    and no other inhibition applies. Repeats j..k are eligible and one request
    is issued every h samples.
    """
    j = int(np.ceil(persistence / step - 1e-9))
    k = min(repeats, cap - 1 + int(np.floor(age / step + 1e-9)))
    h = max(1, int(np.ceil(cooldown / step - 1e-9)))
    return 0 if k < j else 1 + (k - j) // h


def hold_deadline(t_last_healthy, run_at_onset, cap, step, age):
    """Proposition 5: latest time at which a frozen run can still supply a valid source (regular sampling)."""
    return t_last_healthy + max(cap - run_at_onset, 0) * step + age


def value_caps(values, times, max_gap, quantile):
    """Per-value run caps from a training record: the `quantile` of the run lengths seen at each value.

    Returns (sorted values, their caps, fallback cap for unseen values).
    """
    v = np.asarray(values, dtype=float)
    ok = np.isfinite(v)
    new = np.ones(len(v), dtype=bool)
    new[1:] = (v[1:] != v[:-1]) | ~ok[:-1] | (np.diff(np.asarray(times, dtype=float)) > max_gap)
    run_id = np.cumsum(new)[ok]
    lengths = np.bincount(run_id)[np.unique(run_id)]
    run_value = v[ok][np.r_[True, run_id[1:] != run_id[:-1]]]
    levels = np.unique(run_value)
    caps = np.array([np.ceil(np.quantile(lengths[run_value == u], quantile)) for u in levels])
    return levels, caps, float(np.ceil(np.quantile(lengths, quantile)))


def lookup_caps(y, levels, caps, fallback):
    """Cap for each reading of `y` from `value_caps` output."""
    y = np.asarray(y, dtype=float)
    idx = np.clip(np.searchsorted(levels, y), 0, len(levels) - 1)
    return np.where(levels[idx] == y, caps[idx], fallback)
