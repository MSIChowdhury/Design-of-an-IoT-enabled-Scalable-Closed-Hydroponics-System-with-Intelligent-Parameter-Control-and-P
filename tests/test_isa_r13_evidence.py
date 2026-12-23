"""Focused checks of R13 probability and saved-event accounting helpers."""
import importlib
import itertools
from fractions import Fraction

import pytest

study = importlib.import_module("scripts.110_isa_r13_evidence")


@pytest.mark.parametrize("width", range(1, 9))
def test_base_formula_with_two_offsets_and_absolute_times(width):
    expected = sum(study.direct_selector(s, 2, 4, width)
                   for s in itertools.product(range(9), repeat=2))
    actual, denominator, layers = study.selector_phase_count(4, 8, 2, width)
    assert expected == actual
    assert denominator == 81 and len(layers) == 2
    assert Fraction(actual, denominator) == study.base_selector_probability(width, 2)


@pytest.mark.parametrize("q,G,width", [(1, 0, 1), (2, 1, 1), (3, 4, 2),
                                       (5, 2, 4), (4, 0, 8)])
def test_generic_dp_and_translation(q, G, width):
    sequences = list(itertools.product(range(G + 1), repeat=2))
    at_zero = [study.direct_selector(s, 0, q, width) for s in sequences]
    shifted = [study.direct_selector(s, 7, q, width) for s in sequences]
    assert at_zero == shifted
    actual, denominator, _ = study.selector_phase_count(q, G, 2, width)
    assert actual == sum(at_zero) and denominator == len(sequences)


def test_initial_random_phase_cannot_be_omitted():
    assert not study.direct_selector((1,), 2, 4, 1)
    assert study.direct_selector((0,), 2, 4, 1)
    assert study.base_selector_probability(1, 1) == Fraction(1, 3)
    assert study.selector_phase_count(4, 8, 0, 1)[:2] == (1, 1)


@pytest.mark.parametrize("args", [(0, 8, 12, 1), (4, -1, 12, 1), (4, 8, -1, 1),
                                  (4, 8, 12, 0), (4, 8, True, 1), (4., 8, 12, 1)])
def test_invalid_parameters(args):
    with pytest.raises(ValueError):
        study.selector_phase_count(*args)


def fixture(original_age=310, stored_age=10, now=400, allowed="True", limit=299):
    request = dict(case_id="recorded_test", time=str(now), row_id="V:390", raw_id="A:0",
                   raw_time=str(now-original_age), timestamp=str(now-stored_age),
                   validation_raw_time=str(now-original_age), available_at=str(now-stored_age),
                   source_age=str(original_age), stored_age=str(stored_age),
                   max_input_age=str(original_age), allowed=allowed)
    query = dict(case_id=request["case_id"], time=request["time"], row_id=request["row_id"],
                 caller="dose", max_age=str(limit))
    return request, query


def test_common_vs_policy_age_and_exact_horizon():
    request, query = fixture()
    flag = study.request_flags(request, query, 400)
    assert flag["original_over_policy"] and not flag["original_over_360"]
    assert not flag["stored_over_policy"] and flag["region"] == "horizon"
    request, query = fixture(original_age=299, stored_age=299)
    assert not study.request_flags(request, query, 400)["original_over_policy"]
    request, query = fixture(original_age=360, limit=360)
    assert not study.request_flags(request, query, 400)["original_over_360"]


def test_blocked_tail_retains_distinct_age_flags():
    request, query = fixture(original_age=610, allowed="False")
    flag = study.request_flags(request, query, 399)
    assert not flag["allowed"] and flag["region"] == "tail"
    assert flag["original_over_360"] and flag["original_over_policy"]
    assert not flag["stored_over_policy"]


def test_original_reuse_and_row_reuse_are_not_synonyms():
    request, query = fixture()
    first = study.request_flags(request, query, 400)
    second = dict(first, row_id="V:391")
    summary = study.summarize_flags([first, second])
    assert summary["calls"] == 2 and summary["repeated_original"] == 1
    assert summary["repeated_row"] == 0
    assert study.summarize_flags([])["calls"] == 0


@pytest.mark.parametrize("field,value", [("time", "401"), ("row_id", "wrong"),
                                        ("caller", "V"), ("max_age", "0"),
                                        ("max_age", "299.9")])
def test_bad_query_join_or_threshold_fails(field, value):
    request, query = fixture()
    query[field] = value
    with pytest.raises(ValueError):
        study.request_flags(request, query, 400)


@pytest.mark.parametrize("field,value", [("source_age", "nan"), ("source_age", "311"),
                                        ("available_at", "401"), ("allowed", "maybe")])
def test_bad_trace_metadata_fails(field, value):
    request, query = fixture()
    request[field] = value
    with pytest.raises(ValueError):
        study.request_flags(request, query, 400)


def test_query_time_exclusive_and_expired_rows_fail():
    for stored in (0, 300):
        request, query = fixture(stored_age=stored)
        with pytest.raises(ValueError):
            study.request_flags(request, query, 400)


def test_duplicate_query_or_request_cannot_silently_multiply_counts():
    request, query = fixture()
    with pytest.raises(ValueError):
        study.dosing_query_index([query, query])
    index = study.dosing_query_index([query])
    with pytest.raises(ValueError):
        study.recorded_flags([request, request], index, 400)


def test_missing_query_errors_are_not_blocked_output_attempts():
    request, query = fixture(allowed="False")
    missing = dict(query, row_id="")
    index = study.dosing_query_index([missing, dict(query, caller="V")])
    assert index == {}
    assert study.recorded_flags([], index, 400) == []
    with pytest.raises(ValueError):
        study.recorded_flags([request], index, 400)
    flags = study.recorded_flags([request], study.dosing_query_index([query]), 400)
    assert len(flags) == 1 and not flags[0]["allowed"]
