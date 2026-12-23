"""Contract and threshold regressions for the separate linear compiler."""
import itertools
from math import inf

import pytest

from aasvr.finite_age_windows import window_gate as quadratic
from aasvr.linear_window_gate import _thresholds, window_gate


@pytest.mark.parametrize("permanent", [False, True])
@pytest.mark.parametrize("p,q,T,age,windows", [
    (2, 4, 20, 6, [{2}, {6, 8}, {12}, {16}]),
    (2, 1, 4, 0, [{2, 3}, {4}]),
    (0, 1, 2, 0, [{1, 0, 1}, {2, 1, 0}]),
    (2, 1, 2, 4, [{2}]),
    (2, 1, 3, 4, [{2}]),
    (0, 1, 0, 4, []),
    (2, 4, 20, 6, [{2}, set(), {12}]),
    (2, 4, 20, 6, [[6, 2, 2], [16, 6, 12], [20, 16]]),
    (0, 1, 10**400, 0, [{10**400}]),
    (10**400, 1, 10**400, 0, [{10**400}]),
])
def test_reference_contract(p, q, T, age, windows, permanent):
    assert window_gate(p, q, T, windows, age, permanent=permanent) == quadratic(
        p, q, T, windows, age, permanent=permanent)


@pytest.mark.parametrize("p,q,T,age,permanent", [
    (-1, 1, 2, 0, False), (0, 0, 2, 0, False), (0, 1, -1, 0, False),
    (0, 1, 2, -1, False), (True, 1, 2, 0, False), (0, 1.0, 2, 0, False),
    (0, 1, 2.0, 0, False), (0, 1, 2, True, False), (0, 1, 2, 0, 1),
])
def test_parameter_rejection(p, q, T, age, permanent):
    with pytest.raises(ValueError):
        window_gate(p, q, T, [], age, permanent=permanent)


@pytest.mark.parametrize("windows", [[{-1}], [{3}], [{0.0}], [{True}],
                                     [iter([0])], iter([{0}]), [[], [3]]])
def test_window_rejection_including_later_invalid_after_empty(windows):
    with pytest.raises(ValueError):
        window_gate(0, 1, 2, windows)


def test_empty_initial_state_and_zero_persistence():
    assert window_gate(0, 1, 0, [{0}], 0, permanent=True) == ([0], [(0, 0)])
    assert window_gate(1, 1, 0, [{0}], 0) is None


def test_no_interval_expansion_for_large_p():
    p = 10**400
    assert window_gate(p, 1, p, [{p}], 0, permanent=True) == ([p], [(0, p)])


def test_terminal_thresholds():
    assert _thresholds(2, 4, 10, [{2, 7}], 6, False) == [{2: 5, 7: inf}]
    assert _thresholds(2, 4, 10, [{2, 7}], 6, True) == [{2: 5, 7: 10}]


@pytest.mark.parametrize("permanent", [False, True])
def test_thresholds_against_direct_suffix_search(permanent):
    def direct(p, q, a, T, windows, t, end):
        if not windows:
            return end < t + q if permanent else min(end, T) < t + q
        for s in windows[0]:
            if s == t + q:
                if direct(p, q, a, T, windows[1:], s, max(end, s)):
                    return True
            elif s > t + q and end <= min(t + q - 1, s - p - 2):
                if direct(p, q, a, T, windows[1:], s, max(s, s - p + a)):
                    return True
        return False

    windows = [{0, 1, 2}, {1, 3, 4}, {2, 4, 5}]
    for p, q, age in itertools.product(range(3), range(1, 4), range(5)):
        layers = _thresholds(p, q, 5, windows, age, permanent)
        for i, window in enumerate(windows):
            for t in window:
                for end in range(t, 12):
                    assert (end <= layers[i].get(t, -1)) == direct(
                        p, q, age, 5, windows[i + 1:], t, end)
