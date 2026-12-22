"""Source-preserving validity at fixed controller decision opportunities.

This is not the request-relative cooldown model. All accepted values impose
the same sustained demand; only timestamp validity determines each request.
"""
from bisect import bisect_left, bisect_right
from math import isfinite
from numbers import Integral, Real


def _times(values, name):
    values = tuple(values)
    if any(isinstance(v, bool) or not isinstance(v, Real) or not isfinite(v) for v in values):
        raise ValueError(f"{name} must contain finite real times")
    if any(b <= a for a, b in zip(values, values[1:])):
        raise ValueError(f"{name} must be strictly increasing")
    return values


def request_supports(source_times, decision_times, age, *, available_times=None):
    """Return the decision indices covered by each accepted source.

    A source timestamp s is eligible at query time d exactly when
    s < d <= s+age and its row is available before the query. Equality in
    available_times <= d assumes the write is visible before that query.
    Availability defaults to source time. Out-of-order arrivals are allowed.
    Include every relevant future decision to check terminal quiescence.
    Mathematical age=0 gives empty supports, unlike Mycodo's query option 0.
    """
    sources = _times(source_times, "source_times")
    decisions = _times(decision_times, "decision_times")
    if isinstance(age, bool) or not isinstance(age, Real) or not isfinite(age) or age < 0:
        raise ValueError("age must be finite and nonnegative")
    arrivals = sources if available_times is None else tuple(available_times)
    if len(arrivals) != len(sources) or any(
        isinstance(a, bool) or not isinstance(a, Real) or not isfinite(a) or a < s
        for s, a in zip(sources, arrivals)
    ):
        raise ValueError("available_times must be finite, aligned, and no earlier than sources")
    return tuple(tuple(range(max(bisect_right(decisions, s), bisect_left(decisions, a)),
                             bisect_right(decisions, s + age)))
                 for s, a in zip(sources, arrivals))


def realize_fixed_requests(source_times, decision_times, desired_indices, age, *, available_times=None):
    """Return accepted source indices realizing exactly the desired decisions.

    Returns None for a valid infeasible schedule. The witness accepts every
    source with a nonempty support wholly inside the desired set; it does not
    minimize acceptances or optimize a control objective.
    """
    decisions = tuple(decision_times)
    supports = request_supports(source_times, decisions, age, available_times=available_times)
    desired = tuple(desired_indices)
    if any(isinstance(i, bool) or not isinstance(i, Integral) or i < 0 or i >= len(decisions)
           for i in desired):
        raise ValueError("desired_indices must index supplied decisions")
    desired = set(desired)
    accepted, covered = [], set()
    for index, support in enumerate(supports):
        if support and desired.issuperset(support):
            accepted.append(index)
            covered.update(support)
    return tuple(accepted) if covered == desired else None


def singleton_sources(source_times, decision_times, age, *, available_times=None):
    """Return one singleton-support source per decision, or None if one is absent."""
    decisions = tuple(decision_times)
    witnesses = [None] * len(decisions)
    for index, support in enumerate(request_supports(
            source_times, decisions, age, available_times=available_times)):
        if len(support) == 1 and witnesses[support[0]] is None:
            witnesses[support[0]] = index
    return tuple(witnesses) if all(i is not None for i in witnesses) else None
