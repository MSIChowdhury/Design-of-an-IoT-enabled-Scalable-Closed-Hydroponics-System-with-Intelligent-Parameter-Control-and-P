"""Independent finite-age count/witness checks, including terminal artifacts."""
import importlib

import pytest

from aasvr.finite_age_retention import retention_count, retention_schedule
from aasvr.finite_age_windows import realize_requests

verification = importlib.import_module("scripts.85_isa_panel_verification")
runner = importlib.import_module("scripts.90_isa_r7_retention")


@pytest.mark.parametrize("p,q,age,T,D,B,expected", [
    (2, 1, 0, 13, 5, 3, 6),
    (2, 1, 2, 13, 5, 3, 6),
    (2, 2, 5, 16, 6, 2, 4),
    (2, 2, 4, 16, 6, 2, 6),
    (1, 1, 2, 1, 2, 1, 1),
    (1, 1, 4, 8, 2, 1, 1),
    (2, 38, 4, 250, 190, 3, 5),
    (2, 1, 20, 1, 5, 3, 0),
    (1, 1, 20, 6, 5, 0, 0),
    (1, 1, 20, 6, 5, 5, 6),
])
def test_count_and_independent_oracle(p, q, age, T, D, B, expected):
    assert retention_count(p, q, T, D, B, age) == expected
    requests, intervals = retention_schedule(p, q, T, D, B, age)
    assert len(requests) == expected
    accepted = verification.word_from_intervals(intervals, T)
    observed = verification.scalar_requests(p, q, age, T, accepted) & ((1 << (T + 1)) - 1)
    assert verification.ticks(observed) == tuple(requests)
    assert verification.exposure(observed, T, D) <= B
    assert set(requests) <= set(range(p, T + 1, q))


def test_terminal_suffix_does_not_guarantee_quiescence():
    requests, intervals = retention_schedule(1, 1, 1, 2, 1, 2)
    assert requests == [1]
    assert intervals == [(0, 0)]
    assert realize_requests(1, 1, 1, requests, 2, permanent=True) is None
    observed = verification.scalar_requests(1, 1, 2, 1, 1)
    assert verification.ticks(observed) == (1, 2)


@pytest.mark.parametrize("p,q,age", [(1, 1, 0), (1, 3, 4), (2, 1, 5), (2, 3, 2)])
def test_incremental_oracle_matches_complete_scalar_enumeration(p, q, age):
    outputs = runner.acceptance_oracle(p, q, age, 6)
    for T, possible in enumerate(outputs):
        assert possible == verification.oracle_schedules(p, q, age, T)[0]


def test_small_full_retention_grid():
    for p, q, age in ((1, 1, 0), (1, 1, 4), (2, 2, 5), (2, 3, 2)):
        outputs = runner.acceptance_oracle(p, q, age, 8)
        for T, possible in enumerate(outputs):
            reference_mask = sum(1 << tick for tick in range(p, T + 1, q))
            possible = [mask for mask in possible if not mask & ~reference_mask]
            for D in range(1, 7):
                best = runner.budget_optima(possible, T, D, 4)
                for B in range(5):
                    assert retention_count(p, q, T, D, B, age) == best[B]


@pytest.mark.parametrize("name,value", [
    ("p", 0), ("p", True), ("q", 0), ("T", -1), ("D", 0),
    ("B", -1), ("age", -1), ("age", 1.5), ("B", False),
])
def test_invalid_inputs_rejected(name, value):
    arguments = dict(p=1, q=1, T=4, D=2, B=1, age=0)
    arguments[name] = value
    with pytest.raises(ValueError):
        retention_count(**arguments)
    with pytest.raises(ValueError):
        retention_schedule(**arguments)
