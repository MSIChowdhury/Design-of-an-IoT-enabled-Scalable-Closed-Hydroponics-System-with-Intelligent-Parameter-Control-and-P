"""Independent model checks for the R7 controller/solver demonstration."""
import importlib
import itertools

import numpy as np
import pytest

demo = importlib.import_module("scripts.92_isa_r7_controller_demo")


@pytest.mark.parametrize("p,q,age,T,windows", [
    (0, 1, 2, 3, [{0}, {2}]),
    (0, 2, 2, 3, [{0, 1}, {2, 3}]),
    (2, 1, 0, 4, [{2, 3}, {4}]),
    (1, 2, 3, 4, [{1, 2}, {3, 4}]),
    (1, 1, 3, 1, [{1}]),
    (0, 1, 3, 2, []),
    (0, 1, 0, 2, [set()]),
])
@pytest.mark.parametrize("permanent", [False, True])
def test_direct_milp_against_acceptance_enumeration(p, q, age, T, windows, permanent):
    possible = []
    for accepted in itertools.product((False, True), repeat=T + 1):
        decisions = np.r_[accepted, np.zeros(age, dtype=bool)]
        events = demo.elapsed_requests(np.arange(len(decisions)), decisions, p, q, age)
        if not permanent:
            events = [t for t in events if t <= T]
        if len(events) == len(windows) and all(t in w for t, w in zip(events, windows)):
            possible.append(events)
    expected = min(possible) if possible else None
    result = demo.solver_windows(p, q, age, T, windows, permanent)
    assert result["status"] in ("optimal", "infeasible")
    assert result["requests"] == expected


def test_inclusive_expiry_forces_tail_request():
    assert demo.elapsed_requests(np.arange(7), [1, 0, 0, 0, 0, 0, 0], 2, 1, 4) == [2, 3, 4]


def test_observation_evaluated_clock_gap_is_explicit():
    assert demo.elapsed_requests([0, 16, 100], [1, 1, 1], 32, 608, 0) == [2]
    assert demo.elapsed_requests([0, 16, 100], [1, 1, 0], 32, 608, 0) == []


@pytest.mark.parametrize("times,accepted", [([0, 0], [1, 1]), ([0, -1], [1, 1]),
                                          ([0, np.nan], [1, 1]), ([0, 1], [1])])
def test_bad_clock_not_silently_repaired(times, accepted):
    with pytest.raises(ValueError):
        demo.elapsed_requests(times, accepted, 0, 1, 0)


def test_benchmark_size_and_witness_balance():
    cases = list(demo.benchmark_cases())
    assert len(cases) == 156
    assert sum(group == "scaling" for group, _ in cases) == 24
    known = [(p, q, a, T, windows) for group, (name, p, q, a, T, windows) in cases
             if group == "seeded" and int(name.rsplit("_", 1)[1]) % 2 == 0]
    for p, q, a, T, windows in known:
        events = demo.elapsed_requests(np.arange(T + 1), np.ones(T + 1), p, q, a)
        assert len(events) == len(windows)
        assert all(t in w for t, w in zip(events, windows))
