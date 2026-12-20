"""Focused conformance checks; exhaustive verification has a separate runner."""
from math import inf

import numpy as np
import pytest

from aasvr.finite_age_windows import realize_requests, schedule_certificate, window_gate
from aasvr.reanalysis import Timing, authorize, hold_estimate


def supervised_requests(p, q, T, age, intervals, permanent):
    horizon = T + age + q + p + 1 if permanent else T
    accepted = np.zeros(horizon + 1, dtype=bool)
    for first, last in intervals:
        accepted[first:last + 1] = True
    times = np.arange(horizon + 1)
    values, ages = hold_estimate(times, np.zeros(horizon + 1), accepted, max_gap=inf)
    actions = authorize(
        times, values, ages <= age, 1.0, 2.0,
        Timing(persistence=p, cooldown=q, max_gap=inf, max_age=age),
        allowed_directions=(1,),
    )
    return np.flatnonzero(actions).tolist()


@pytest.mark.parametrize("p,q,T,age,requests,permanent,expected", [
    (2, 4, 20, 6, [2, 6, 12, 16], True, [(0, 0), (10, 10)]),
    (2, 4, 20, 4, [2, 8, 12, 16], True, [(0, 0), (6, 12)]),
    (0, 1, 0, 0, [0], True, [(0, 0)]),
    (0, 2, 8, 3, [0, 2, 6, 8], True, [(0, 0), (6, 6)]),
    (2, 1, 2, 4, [2], False, [(0, 0)]),
    (0, 1, 0, 4, [], True, []),
])
def test_witness_conforms_to_existing_supervisor(p, q, T, age, requests, permanent, expected):
    intervals = realize_requests(p, q, T, requests, age, permanent=permanent)
    assert intervals == expected
    assert supervised_requests(p, q, T, age, intervals, permanent) == requests


@pytest.mark.parametrize("p,q,T,age,windows,expected", [
    (2, 4, 20, 6, [{2}, {6, 8}, {12}, {16}], [2, 6, 12, 16]),
    (2, 1, 10, 0, [{2}, {6, 7, 8}], [2, 6]),
    (2, 1, 4, 0, [{2, 3}, {4}], [3, 4]),
    (0, 1, 2, 0, [{0, 1}, {0, 1, 2}], [0, 1]),
    (1, 3, 9, 1, [{1, 2}, {4, 5}, {8, 9}], [1, 4, 8]),
    (2, 38, 45, 4, [{2}, {40}], [2, 40]),
    (0, 1, 0, 4, [], []),
])
@pytest.mark.parametrize("permanent", [False, True])
def test_earliest_window_witness(p, q, T, age, windows, expected, permanent):
    result = window_gate(p, q, T, windows, age, permanent=permanent)
    assert result is not None
    requests, intervals = result
    assert requests == expected
    assert supervised_requests(p, q, T, age, intervals, permanent) == expected


def test_terminal_contract_changes_feasibility():
    assert window_gate(2, 1, 2, [{2}], 4) == ([2], [(0, 0)])
    assert window_gate(2, 1, 2, [{2}], 4, permanent=True) is None
    assert window_gate(2, 1, 3, [{2}], 4) is None
    certificate = schedule_certificate(2, 1, 2, [2], 4, permanent=True)
    assert certificate["failures"][0]["kind"] == "terminal_request"
    assert certificate["max_age"] == 2


def test_certificate_explains_age_repair_and_structural_failure():
    certificate = schedule_certificate(2, 4, 20, [2, 8, 12, 16], 6)
    assert not certificate["feasible"]
    assert certificate["max_age"] == 4
    assert certificate["blocks"][0]["minimum_end"] == 6
    assert certificate["blocks"][0]["latest_end"] == 4
    assert {item["kind"] for item in certificate["failures"]} == {
        "unlisted_request", "next_block_reset"}
    assert schedule_certificate(2, 4, 20, [2, 8, 12, 16], 4)["feasible"]
    assert schedule_certificate(3, 1, 10, [3, 5], 0)["max_age"] is None
    assert schedule_certificate(2, 1, 2, [2], 100)["max_age"] == inf
    assert schedule_certificate(2, 1, 2, [], 100, permanent=True)["max_age"] == inf
    assert schedule_certificate(2, 1, 4, [1], 0)["max_age"] is None
    assert schedule_certificate(2, 4, 4, [2, 4], 0)["max_age"] is None


@pytest.mark.parametrize("windows", [[set()], [{2}, set()], [{2}, {2}], [{2}, {4}]])
def test_infeasible_window_contracts(windows):
    assert window_gate(2, 1, 4, windows) is None


@pytest.mark.parametrize("p,q,T,age,permanent", [
    (-1, 1, 2, 0, False), (0, 0, 2, 0, False), (0, 1, -1, 0, False),
    (0, 1, 2, -1, False), (True, 1, 2, 0, False), (0, 1.0, 2, 0, False),
    (0, 1, 2.0, 0, False), (0, 1, 2, True, False), (0, 1, 2, 0, 1),
])
def test_invalid_parameters(p, q, T, age, permanent):
    with pytest.raises(ValueError):
        window_gate(p, q, T, [], age, permanent=permanent)
    with pytest.raises(ValueError):
        realize_requests(p, q, T, [], age, permanent=permanent)


@pytest.mark.parametrize("requests", [[0, 0], [1, 0], [-1], [3], [0.0], [True]])
def test_invalid_request_sequences(requests):
    with pytest.raises(ValueError):
        schedule_certificate(0, 1, 2, requests)


@pytest.mark.parametrize("windows", [[{-1}], [{3}], [{0.0}], [{True}], [iter([0])]])
def test_invalid_window_collections(windows):
    with pytest.raises(ValueError):
        window_gate(0, 1, 2, windows)


def test_reject_iterators_at_sequence_boundary():
    with pytest.raises(ValueError):
        window_gate(0, 1, 2, iter([{0}]))
    with pytest.raises(ValueError):
        realize_requests(0, 1, 2, iter([0]))


def test_sparse_large_tick_contract_does_not_enumerate_horizon():
    tick = 10**400
    assert window_gate(0, 1, tick, [{tick}]) == ([tick], [(tick, tick)])
    assert schedule_certificate(0, 1, tick, [tick])["max_age"] == inf
