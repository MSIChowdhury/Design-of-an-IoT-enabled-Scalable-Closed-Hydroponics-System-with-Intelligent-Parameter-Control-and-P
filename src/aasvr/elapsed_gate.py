"""Acceptance gate that decides from elapsed time and a mirror of the supervisor.

Unlike the compiled gates it does not store sample indices, so it does not need
a regular clock. The demand is declared as sustained; this is not a plant policy.
"""
import numpy as np


def elapsed_time_gate(times, targets, persistence, cooldown, age, allowance):
    """Return (accepted mask, request sample indices) for wall-time targets.

    A target is served by a request in [target, target + allowance]. The gate opens
    one demand episode per target, at the first sample at or after target -
    persistence at which the previous demand has cleared, and it drops a target once
    its allowance has passed. For any strictly increasing sampling times and
    age < cooldown, every request lies in [target, target + allowance + age] and no
    target receives two requests. The decision at a sample uses no later sample.
    """
    times = np.asarray(times, dtype=float)
    targets = np.asarray(targets, dtype=float)
    if not np.isfinite(times).all() or np.any(np.diff(times) <= 0):
        raise ValueError("sampling times must be finite and strictly increasing")
    if not np.isfinite(targets).all() or np.any(np.diff(targets) <= 0):
        raise ValueError("targets must be finite and strictly increasing")
    if persistence < 0 or allowance < 0 or not 0 <= age < cooldown:
        raise ValueError("need nonnegative timers and age < cooldown")
    accepted, requests = np.zeros(len(times), dtype=bool), []
    source = next_allowed = -np.inf
    start = episode = None
    i = 0
    for k, now in enumerate(times):
        while i < len(targets) and targets[i] + allowance < now:
            i += 1
        accepted[k] = (i < len(targets) and now >= targets[i] - persistence
                       and (start is None or episode == i))
        if accepted[k]:
            source = now
        if now - source > age:
            start = None
            continue
        if start is None:
            start, episode = now, i
        if now - start >= persistence and now >= next_allowed:
            requests.append(k)
            next_allowed = now + cooldown
            if episode == i:
                i += 1
    return accepted, requests
