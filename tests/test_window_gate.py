import numpy as np
import pytest

from aasvr.reanalysis import Timing, authorize, hold_estimate
from aasvr.window_gate import realize_requests, window_gate


@pytest.mark.parametrize(
    "p,q,T,windows,expected",
    [
        (2, 1, 4, [{2, 3}, {4}], ([3, 4], [(1, 4)])),
        (2, 1, 11, [{2}, {3}, {7}, {9, 10, 11}],
         ([2, 3, 7, 11], [(0, 3), (5, 7), (9, 11)])),
        (2, 1, 8, [{2, 3}, {2, 3}], ([2, 3], [(0, 3)])),
        (2, 38, 45, [{2}, {40}], ([2, 40], [(0, 40)])),
        (2, 1, 0, [], ([], [])),
    ],
)
def test_witness_and_existing_supervisor_agree(p, q, T, windows, expected):
    result = window_gate(p, q, T, windows)
    assert result == expected
    requests, intervals = result
    accepted = np.zeros(T + 1, dtype=bool)
    for first, last in intervals:
        accepted[first:last + 1] = True
    actions = authorize(
        np.arange(T + 1), np.zeros(T + 1), accepted, 1.0, 2.0,
        Timing(persistence=p, cooldown=q, max_gap=np.inf, max_age=0),
        allowed_directions=(1,),
    )
    assert np.flatnonzero(actions).tolist() == requests


@pytest.mark.parametrize(
    "T,windows",
    [
        (11, [{2}, {3}, {7}, {9}]),
        (11, [{2}, {3}, {7}, {9, 10}]),
        (3, [{2}, set()]),
        (3, [set(), {3}]),
        (1, [{1}]),
        (3, [{2}, {2}]),
    ],
)
def test_infeasible_windows(T, windows):
    assert window_gate(2, 1, T, windows) is None


@pytest.mark.parametrize(
    "p,q,T,windows",
    [
        (0, 1, 4, []),
        (2, 0, 4, []),
        (2, 1, -1, []),
        (True, 1, 4, []),
        (2, 1.5, 4, []),
        (2, 1, 4.0, []),
        (2, 1, 4, [{-1}]),
        (2, 1, 4, [{5}]),
        (2, 1, 4, [{2.0}]),
        (2, 1, 4, [{True}]),
        (2, 1, 4, iter([{2}])),
        (2, 1, 4, [iter([2])]),
    ],
)
def test_invalid_inputs(p, q, T, windows):
    with pytest.raises(ValueError):
        window_gate(p, q, T, windows)


@pytest.mark.parametrize(
    "p,q,T,age,requests,expected",
    [
        (2, 4, 20, 6, [2, 6, 12, 16], [(0, 0), (10, 10)]),
        (2, 1, 8, 4, [2, 3, 4], [(0, 0)]),
        (2, 1, 2, 4, [2], [(0, 0)]),
        (2, 38, 45, 4, [2, 40], [(0, 36)]),
        (2, 1, 11, 0, [2, 3, 7, 11], [(0, 3), (5, 7), (9, 11)]),
        (2, 1, 0, 4, [], []),
    ],
)
def test_finite_age_witness_against_existing_hold_supervisor(p, q, T, age, requests, expected):
    intervals = realize_requests(p, q, T, requests, age)
    assert intervals == expected
    accepted = np.zeros(T + 1, dtype=bool)
    for first, last in intervals:
        accepted[first:last + 1] = True
    times = np.arange(T + 1)
    estimate, source_age = hold_estimate(times, np.zeros(T + 1), accepted, max_gap=np.inf)
    actions = authorize(
        times, estimate, source_age <= age, 1.0, 2.0,
        Timing(persistence=p, cooldown=q, max_gap=np.inf, max_age=age),
        allowed_directions=(1,),
    )
    assert np.flatnonzero(actions).tolist() == requests


@pytest.mark.parametrize(
    "p,q,T,age,requests",
    [
        (2, 4, 20, 6, [2, 8, 12, 16]),
        (2, 1, 3, 4, [2]),
        (2, 1, 5, 4, [2, 3]),
        (2, 4, 8, 0, [2, 4]),
        (2, 1, 8, 0, [1]),
        (2, 1, 8, 0, [2, 4]),
    ],
)
def test_unrealizable_prescribed_schedule(p, q, T, age, requests):
    assert realize_requests(p, q, T, requests, age) is None


@pytest.mark.parametrize(
    "age,requests",
    [
        (-1, [2]),
        (1.5, [2]),
        (True, [2]),
        (0, [2, 2]),
        (0, [3, 2]),
        (0, [-1]),
        (0, [5]),
        (0, [2.0]),
        (0, [True]),
        (0, iter([2])),
    ],
)
def test_invalid_prescribed_schedule(age, requests):
    with pytest.raises(ValueError):
        realize_requests(2, 1, 4, requests, age)
