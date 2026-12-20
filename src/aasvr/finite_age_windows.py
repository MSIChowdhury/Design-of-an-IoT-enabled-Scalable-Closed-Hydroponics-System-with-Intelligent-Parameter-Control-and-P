"""Finite-age timing contracts, kept separate from the frozen r5 compilers.

All inputs count regular sampling ticks. Requests do not reset persistence,
and persistence accumulates during cooldown. The model has empty initialization
and one sustained executable demand; these are not plant-control policies.
"""
from collections.abc import Collection, Sequence
from math import inf

from aasvr.window_gate import _integer


def _parameters(p, q, T, age, permanent):
    if not isinstance(permanent, bool):
        raise ValueError("permanent must be a boolean")
    return (_integer(p, "p", 0), _integer(q, "q", 1),
            _integer(T, "T", 0), _integer(age, "age", 0))


def _requests(requests, T):
    if not isinstance(requests, Sequence):
        raise ValueError("requests must be an ordered finite sequence")
    ticks = [_integer(tick, "request tick", 0) for tick in requests]
    if any(tick > T for tick in ticks):
        raise ValueError("request ticks must not exceed T")
    if any(right <= left for left, right in zip(ticks, ticks[1:])):
        raise ValueError("request ticks must be strictly increasing")
    return ticks


def schedule_certificate(p, q, T, requests, age=0, *, permanent=False):
    """Return a prescribed-schedule witness or its violated conditions.

    ``max_age`` is the greatest feasible nonnegative integer age for this same
    schedule and these same p,q,T,terminal semantics. None means no age works;
    infinity means every finite age works (not a never-expiring source).
    ``permanent=True`` also prohibits requests after T when future inputs are
    refused. Blocks/failures use zero-based indices. Invalid input raises
    ValueError; an unrealizable, valid schedule returns a negative certificate.
    """
    p, q, T, age = _parameters(p, q, T, age, permanent)
    ticks = _requests(requests, T)
    failures = []
    if ticks and ticks[0] < p:
        failures.append({"kind": "startup", "actual": ticks[0], "required": p})
    for i, (left, right) in enumerate(zip(ticks, ticks[1:])):
        if right - left < q:
            failures.append({"kind": "cooldown", "request_index": i + 1,
                             "actual": right - left, "required": q})
    if failures:
        return {"feasible": False, "intervals": None, "blocks": [],
                "failures": failures, "max_age": None}

    pairs = []
    for tick in ticks:
        if pairs and tick - pairs[-1][1] == q:
            pairs[-1] = (pairs[-1][0], tick)
        else:
            pairs.append((tick, tick))
    blocks, intervals = [], []
    maximum_age = inf
    for i, (first, last) in enumerate(pairs):
        start = first - p
        end = max(last, start + age)
        bounds = []
        if i + 1 < len(pairs):
            bounds = [("unlisted_request", last + q - 1),
                      ("next_block_reset", pairs[i + 1][0] - p - 2)]
        elif permanent or last + q <= T:
            bounds = [("terminal_request", last + q - 1)]
        upper = min((bound for _, bound in bounds), default=inf)
        age_limit = inf if upper == inf else upper - start
        if last > upper:
            maximum_age = None
        elif maximum_age is not None:
            maximum_age = min(maximum_age, age_limit)
        blocks.append({"block_index": i, "first": first, "last": last,
                       "start": start, "minimum_end": end,
                       "latest_end": upper, "age_limit": age_limit})
        for kind, bound in bounds:
            if end > bound:
                failures.append({"kind": kind, "block_index": i,
                                 "actual": end, "maximum": bound,
                                 "excess": end - bound})
        intervals.append((start, end - age))
    return {"feasible": not failures,
            "intervals": intervals if not failures else None,
            "blocks": blocks, "failures": failures, "max_age": maximum_age}


def realize_requests(p, q, T, requests, age=0, *, permanent=False):
    """Compile a finite-age schedule for p>=0; None denotes infeasibility."""
    return schedule_certificate(p, q, T, requests, age,
                                permanent=permanent)["intervals"]


def _successor(first, last, tick, p, q, age):
    if tick - last == q:
        return first, tick
    if tick - last > q and max(last, first - p + age) <= min(
        last + q - 1, tick - p - 2
    ):
        return tick, tick
    return None


def window_gate(p, q, T, windows, age=0, *, permanent=False):
    """Return the lexicographically earliest feasible request/acceptance pair.

    Windows are ordered finite collections in [0,T], may overlap and may be
    empty. Exactly one distinct increasing request per target is required,
    with no extra requests. No targets returns ([], []); infeasibility returns
    None. Supports p>=0 and finite age>=0. With unit-cost tick arithmetic and
    expected constant-time hash lookup, N windows and K total supplied ticks
    give expected O(N + K**2) time and O(N + K**2) space. The witness uses
    compact inclusive intervals. This does not jointly impose a rolling budget.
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
        allowed.append(sorted(ticks))
    if not allowed:
        return [], []
    if any(not window for window in allowed):
        return None

    reachable = [{(tick, tick) for tick in allowed[0] if tick >= p}]
    for window in allowed[1:]:
        layer = set()
        for first, last in reachable[-1]:
            for tick in window:
                state = _successor(first, last, tick, p, q, age)
                if state is not None:
                    layer.add(state)
        if not layer:
            return None
        reachable.append(layer)

    viable = set()
    for first, last in reachable[-1]:
        end = max(last, first - p + age)
        if (end if permanent else min(end, T)) < last + q:
            viable.add((first, last))
    choices = [{} for _ in allowed[:-1]]
    for i in range(len(allowed) - 2, -1, -1):
        for first, last in reachable[i]:
            for tick in allowed[i + 1]:
                state = _successor(first, last, tick, p, q, age)
                if state in viable:
                    choices[i][first, last] = state
                    break
        viable = set(choices[i])
    if not viable:
        return None
    state = min(viable, key=lambda item: item[1])
    requests = [state[1]]
    for layer in choices:
        state = layer[state]
        requests.append(state[1])
    intervals = realize_requests(p, q, T, requests, age, permanent=permanent)
    assert intervals is not None
    return requests, intervals
