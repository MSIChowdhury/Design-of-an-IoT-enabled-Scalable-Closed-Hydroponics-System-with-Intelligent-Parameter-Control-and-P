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


def np_frontier(lengths, duration):
    """Exact Neyman-Pearson frontier over run-length accept sets for a finite stuck duration.

    Returns cumulative (loss, accepted) after refusing run lengths in decreasing
    order of fault mass per unit healthy mass. Run lengths never seen healthy are
    refused first at no cost.
    """
    lengths = np.asarray(lengths).astype(int)
    longest = int(lengths.max())
    n = lengths.sum()
    values, counts = np.unique(lengths, return_counts=True)
    at_least = np.zeros(longest + duration + 2)
    np.add.at(at_least, values, counts)
    healthy = np.cumsum(at_least[::-1])[::-1] / n  # pi_h(r), r = 0 .. longest+duration+1
    healthy[0] = 0.0
    csum = np.cumsum(healthy)
    r = np.arange(1, longest + duration + 1)
    fault = csum[r - 1] - csum[np.maximum(r - duration, 1) - 1]  # sum of pi_h(s), r-D <= s <= r-1
    pi = healthy[r]
    ratio = np.where(pi > 0, fault / np.where(pi > 0, pi, 1.0), np.inf)
    order = np.argsort(-ratio, kind="stable")
    total = fault.sum()
    return np.r_[0.0, np.cumsum(pi[order])], np.r_[total, total - np.cumsum(fault[order])]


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
