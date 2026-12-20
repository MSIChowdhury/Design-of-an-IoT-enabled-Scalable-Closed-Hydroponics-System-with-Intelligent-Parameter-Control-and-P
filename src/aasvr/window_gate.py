"""Reference implementations of finite-age realization and zero-age WindowGate.

The prescribed requests or windows are known before execution. These routines
construct inclusive acceptance intervals, not exposure budgets or plant models.
Window selection supports only immediate source expiry; prescribed schedules
support finite integer source age.
"""
from collections.abc import Collection, Sequence
from numbers import Integral


def _integer(value, name, minimum):
    if isinstance(value, bool) or not isinstance(value, Integral) or value < minimum:
        raise ValueError(f"{name} must be an integer at least {minimum}")
    return int(value)


def realize_requests(
    p: int, q: int, T: int, requests: Sequence[int], age: int = 0
) -> list[tuple[int, int]] | None:
    """Compile a prescribed schedule with finite source age, or return None.

    All timing values count ticks. An accepted source stays valid through its
    acceptance tick plus age. The request sequence must be strictly increasing
    inside [0, T]; invalid input raises ValueError. A valid but unrealizable
    sequence returns None; no requests returns [], meaning refuse all samples.
    Empty initialization, regular sampling and one sustained executable demand
    are required. Refusal does not reset cooldown; requests do not reset
    persistence. No request beyond T is covered by this finite-horizon contract.
    """
    p, q, T = _integer(p, "p", 1), _integer(q, "q", 1), _integer(T, "T", 0)
    age = _integer(age, "age", 0)
    if not isinstance(requests, Sequence):
        raise ValueError("requests must be an ordered finite sequence")
    ticks = [_integer(tick, "request tick", 0) for tick in requests]
    if any(tick > T for tick in ticks):
        raise ValueError("request ticks must not exceed T")
    if any(right <= left for left, right in zip(ticks, ticks[1:])):
        raise ValueError("request ticks must be strictly increasing")
    if not ticks:
        return []
    if ticks[0] < p or any(right - left < q for left, right in zip(ticks, ticks[1:])):
        return None

    blocks = []
    start = last = ticks[0]
    for tick in ticks[1:]:
        if tick - last != q:
            blocks.append((start, last))
            start = tick
        last = tick
    blocks.append((start, last))

    intervals = []
    for i, (first, last) in enumerate(blocks):
        start = first - p
        end = max(last, start + age)
        if i + 1 < len(blocks):
            if end > min(last + q - 1, blocks[i + 1][0] - p - 2):
                return None
        elif min(end, T) >= last + q:
            return None
        intervals.append((start, end - age))
    return intervals


def window_gate(
    p: int, q: int, T: int, windows: Sequence[Collection[int]]
) -> tuple[list[int], list[tuple[int, int]]] | None:
    """Realize all ordered finite windows, or return None if infeasible.

    p and q are positive interval counts; T is the nonnegative last tick.
    Each window is a finite collection of integer ticks in [0, T]. Invalid
    input raises ValueError. No targets returns ([], []), meaning refuse all.
    The model also requires empty initialization, a regular clock and one
    sustained executable demand. Requests do not reset persistence.
    """
    p, q, T = _integer(p, "p", 1), _integer(q, "q", 1), _integer(T, "T", 0)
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

    gap = max(q + 1, p + 2)
    reachable = [set() for _ in allowed]
    reachable[-1] = allowed[-1]
    for i in range(len(allowed) - 2, -1, -1):
        successor = reachable[i + 1]
        if successor:
            latest = max(successor) - gap
            reachable[i] = {t for t in allowed[i] if t + q in successor or t <= latest}
    starts = {t for t in reachable[0] if t >= p}
    if not starts:
        return None
    requests = [min(starts)]
    for successor in reachable[1:]:
        next_tick = requests[-1] + q
        requests.append(next_tick if next_tick in successor else max(successor))

    intervals = realize_requests(p, q, T, requests)
    assert intervals is not None
    return requests, intervals
