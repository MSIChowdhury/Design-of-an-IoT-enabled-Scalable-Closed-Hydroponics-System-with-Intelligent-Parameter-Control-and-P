"""Threshold form of finite-age WindowGate; the released compiler is unchanged.

The suffix state is its latest request t and minimum demand end E. Smaller E
preserves every continuation, so one upper threshold per t suffices.
"""
from collections.abc import Collection, Sequence
from math import inf

from aasvr.finite_age_windows import _parameters, realize_requests
from aasvr.window_gate import _integer


def _thresholds(p, q, T, allowed, age, permanent):
    """Return suffix-viability thresholds, retaining only H(t)>=t."""
    layers = [{} for _ in allowed]
    layers[-1] = {t: inf if not permanent and t + q > T else t + q - 1
                  for t in allowed[-1]}
    excess = max(0, age - p)
    for i in range(len(allowed) - 2, -1, -1):
        following = layers[i + 1]
        latest_restart = max((s for s, limit in following.items()
                              if s + excess <= limit), default=None)
        current = layers[i]
        for t in allowed[i]:
            limit = following.get(t + q, -1)
            if latest_restart is not None and latest_restart > t + q:
                limit = max(limit, min(t + q - 1, latest_restart - p - 2))
            if limit >= t:
                current[t] = limit
    return layers


def window_gate(p, q, T, windows, age=0, *, permanent=False):
    """Return the lexicographically first feasible schedule and compact intervals.

    Same input/output contract as finite_age_windows.window_gate. For N finite
    windows and K supplied ticks (including duplicates), expected O(N+K) time
    and O(N+K) space include validation, normalization and reconstruction under
    unit-cost integer arithmetic and expected constant-time hash operations.
    No input sorting or expansion of the acceptance intervals is performed.
    These are operation-count assumptions, not a bit-complexity bound.
    """
    p, q, T, age = _parameters(p, q, T, age, permanent)
    if not isinstance(windows, Sequence):
        raise ValueError("windows must be an ordered finite sequence")
    allowed = []
    for window in windows:
        if not isinstance(window, Collection):
            raise ValueError("each window must be a finite collection")
        ticks = {_integer(tick, "window tick", 0) for tick in window}
        if any(tick > T for tick in ticks):
            raise ValueError("window ticks must not exceed T")
        allowed.append(ticks)
    if not allowed:
        return [], []
    if any(not window for window in allowed):
        return None

    layers = _thresholds(p, q, T, allowed, age, permanent)
    excess = max(0, age - p)
    first = min((t for t, limit in layers[0].items()
                 if t >= p and t + excess <= limit), default=None)
    if first is None:
        return None
    requests = [first]
    end = first + excess
    for following in layers[1:]:
        last = requests[-1]
        chosen = None
        for tick, limit in following.items():
            if tick == last + q:
                viable = max(tick, end) <= limit
            else:
                viable = (tick > last + q and end <= min(last + q - 1, tick - p - 2)
                          and tick + excess <= limit)
            if viable and (chosen is None or tick < chosen):
                chosen = tick
        assert chosen is not None
        end = max(chosen, end) if chosen == last + q else chosen + excess
        requests.append(chosen)
    intervals = realize_requests(p, q, T, requests, age, permanent=permanent)
    assert intervals is not None
    return requests, intervals
