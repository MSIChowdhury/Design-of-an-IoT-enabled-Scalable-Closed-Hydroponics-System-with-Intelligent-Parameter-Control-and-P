"""Boundary and independent acceptance-enumeration checks for fixed opportunities."""
import itertools

import pytest

from aasvr.fixed_opportunity import request_supports, realize_fixed_requests, singleton_sources


def scalar(sources, decisions, age, accepted, arrivals=None):
    arrivals = sources if arrivals is None else arrivals
    answer = []
    for j, query in enumerate(decisions):
        visible = [s for i, s in enumerate(sources)
                   if i in accepted and arrivals[i] <= query and s < query]
        if visible and query - max(visible) <= age:
            answer.append(j)
    return tuple(answer)


def test_query_endpoints_and_zero_age():
    assert request_supports([0], [0, 0.25, 360, 360.25], 360) == ((1, 2),)
    assert request_supports([0], [0, 1], 0) == ((),)


def test_availability_and_out_of_order_arrivals():
    sources, decisions, arrivals = [0, 1], [1, 2, 3, 5], [3, 1]
    assert request_supports(sources, decisions, 4, available_times=arrivals) == ((2,), (1, 2, 3))
    chosen = realize_fixed_requests(sources, decisions, [2], 4, available_times=arrivals)
    assert chosen == (0,)
    assert scalar(sources, decisions, 4, chosen, arrivals) == (2,)


def test_finite_match_does_not_establish_quiescence():
    assert realize_fixed_requests([240], [300], [0], 360) == (0,)
    assert realize_fixed_requests([240], [300, 600, 900], [0], 360) is None
    assert realize_fixed_requests([239.75], [300, 600, 900], [0], 360) == (0,)
    assert request_supports([300], [300, 600, 900], 360) == ((1,),)


def test_frequent_sources_supply_singleton_witnesses():
    sources, decisions = list(range(0, 900, 15)), [300, 600, 900, 1200]
    witnesses = singleton_sources(sources, decisions, 360)
    assert witnesses is None  # No source arrives after the 900-second decision.
    sources = list(range(0, 1200, 15))
    witnesses = singleton_sources(sources, decisions, 360)
    assert witnesses is not None
    for j, source in enumerate(witnesses):
        assert scalar(sources, decisions, 360, [source]) == (j,)


def test_nominal_age_rule_fails_with_short_actual_spacing():
    assert request_supports([598], [599, 600], 299) == ((0, 1),)


def test_empty_contracts_and_no_unnecessary_empty_support_sources():
    assert realize_fixed_requests([100], [], [], 360) == ()
    assert realize_fixed_requests([], [1], [], 360) == ()
    assert realize_fixed_requests([], [1], [0], 360) is None
    assert singleton_sources([], [], 1) == ()


def test_small_independent_enumeration():
    grid = [0, 1, 2]
    subsets = [tuple(v for i, v in enumerate(grid) if mask & (1 << i)) for mask in range(8)]
    for sources, decisions, age in itertools.product(subsets, subsets, range(4)):
        attainable = {scalar(sources, decisions, age,
                             [i for i in range(len(sources)) if mask & (1 << i)])
                      for mask in range(1 << len(sources))}
        for mask in range(1 << len(decisions)):
            desired = tuple(i for i in range(len(decisions)) if mask & (1 << i))
            witness = realize_fixed_requests(sources, decisions, desired, age)
            assert (witness is not None) == (desired in attainable)
            if witness is not None:
                assert scalar(sources, decisions, age, witness) == desired
        assert (singleton_sources(sources, decisions, age) is not None) == (
            len(attainable) == 1 << len(decisions))


@pytest.mark.parametrize("sources,decisions,age,arrivals", [
    ([1, 1], [2], 1, None), ([1], [2, 1], 1, None),
    ([True], [2], 1, None), ([0], [float("nan")], 1, None),
    ([0], [1], -1, None), ([0], [1], float("inf"), None),
    ([0], [1], True, None), ([0], [1], 1, []),
    ([1], [2], 1, [0]), ([0], [1], 1, [float("inf")]),
])
def test_invalid_inputs(sources, decisions, age, arrivals):
    with pytest.raises(ValueError):
        request_supports(sources, decisions, age, available_times=arrivals)


@pytest.mark.parametrize("desired", [[-1], [1], [True], [0.5]])
def test_invalid_target_indices(desired):
    with pytest.raises(ValueError):
        realize_fixed_requests([0], [1], desired, 1)
