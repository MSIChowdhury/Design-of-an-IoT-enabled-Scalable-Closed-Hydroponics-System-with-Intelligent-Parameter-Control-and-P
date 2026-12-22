"""Independent bounded checks of the synthetic probability calculation."""
import importlib
import itertools

import pytest

model = importlib.import_module("scripts.102_isa_r10_exact_share")


@pytest.mark.parametrize("p,q,age,width", [(2, 4, 4, 1), (2, 4, 5, 4), (2, 4, 6, 4),
                                         (2, 4, 6, 8), (2, 4, 6, 1), (0, 1, 2, 3)])
def test_grouping_counts_all_reduced_generator_sequences(p, q, age, width):
    expected = sum(model.schedule_possible(p, q, age, width, gaps)
                   for gaps in itertools.product(range(q, q + 3), repeat=3))
    result = model.exact_probability(p, q, age, width, 4, 2)
    assert result["numerator"] == expected
    assert result["denominator"] == 27
    assert result["status"] == "exact"


def test_independent_acceptance_oracle_and_existing_compiler():
    result = model.validation_checks()
    assert result["scalar_cases"] == 1215
    assert result["compiler_cases"] == 1701
    assert not result["failures"]


def test_rounding_has_distinct_reference_ticks_and_permanent_feasibility():
    from aasvr.finite_age_windows import realize_requests

    oracle = importlib.import_module("scripts.85_isa_panel_verification")
    for gaps in itertools.product(range(4, 13), repeat=3):
        starts = [2]
        for gap in gaps:
            starts.append(starts[-1] + gap)
        rounded = [2 + 4 * ((start - 2 + 3) // 4) for start in starts]
        assert all(start <= tick <= start + 3 for start, tick in zip(starts, rounded))
        assert all(right > left for left, right in zip(rounded, rounded[1:]))
        for age in range(6):
            T = rounded[-1]
            intervals = realize_requests(2, 4, T, rounded, age, permanent=True)
            assert intervals is not None
            accepted = oracle.word_from_intervals(intervals, T)
            assert oracle.ticks(oracle.scalar_requests(2, 4, age, T, accepted)) == tuple(rounded)


def test_resource_limit_is_unresolved_not_zero_probability():
    result = model.exact_probability(2, 4, 6, 8, 4, 8, state_limit=1)
    assert result["status"] == "unresolved_resource_limit"
    assert result["numerator"] is None


@pytest.mark.parametrize("kwargs", [dict(width=0), dict(p=-1), dict(q=0), dict(N=0),
                                  dict(age=True), dict(G=-1)])
def test_invalid_model_parameters(kwargs):
    inputs = dict(p=2, q=4, age=6, width=4, N=4, G=2)
    inputs.update(kwargs)
    with pytest.raises(ValueError):
        model.exact_probability(**inputs)
