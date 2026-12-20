"""Small oracle sanity checks; the reproducible full grid is script 85."""
import importlib

import pytest

verification = importlib.import_module("scripts.85_isa_panel_verification")


@pytest.mark.parametrize(
    "p,q,age,T,accepted,expected",
    [
        (2, 4, 6, 20, (0, 10), (2, 6, 12, 16)),
        (2, 1, 4, 2, (0,), (2, 3, 4)),
        (0, 1, 0, 3, (0, 2), (0, 2)),
        (2, 4, 0, 8, (0, 1, 2, 4, 5, 6), (2, 6)),
        (3, 1, 2, 5, (0,), ()),
        (1, 2, 0, 2, (), ()),
    ],
)
def test_oracle_known_tick_sequences(p, q, age, T, accepted, expected):
    word = sum(1 << t for t in accepted)
    observed = verification.scalar_requests(p, q, age, T, word)
    assert verification.ticks(observed) == expected
    assert observed == verification.existing_requests(p, q, age, T, word)


def test_oracle_separates_finite_horizon_from_permanent_quiescence():
    finite, permanent = verification.oracle_schedules(2, 1, 4, 2)
    assert 1 << 2 in finite
    assert 1 << 2 not in permanent
    assert 0 in finite and 0 in permanent


def test_windows_use_exact_lexicographic_schedule_not_mask_order():
    possible = {sum(1 << t for t in u) for u in ((2, 6), (3, 4), (2,), ())}
    assert verification.window_expected(possible, [(2, 3), (4, 6)]) == [2, 6]
    assert verification.window_expected(possible, []) == []
    assert verification.window_expected(possible, [()]) is None


def test_physical_tick_budget_and_count_formula_example():
    assert verification.exposure((1 << 2) | (1 << 6), 8, 4) == 1
    assert verification.exposure((1 << 2) | (1 << 6), 8, 5) == 2
    assert verification.count_formula(2, 1, 13, 5, 3) == 6
    assert verification.count_formula(2, 1, 13, 5, 3, output=True) == 8


def test_invalid_interval_fails_instead_of_silently_truncating():
    with pytest.raises(ValueError):
        verification.word_from_intervals([(0, 5)], 4)
