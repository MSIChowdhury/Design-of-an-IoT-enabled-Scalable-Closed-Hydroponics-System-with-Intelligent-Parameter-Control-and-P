"""Fixed-window request uniqueness, equivalence and distinct failure modes."""
import importlib

import numpy as np
import pytest

r13 = importlib.import_module("scripts.109_isa_r13_fixed_windows")


@pytest.mark.parametrize("index", range(9))
def test_counterexamples_and_boundaries(index):
    row = r13.counterexamples()[index]
    assert row["example_agrees"], row
    assert all(row["checks"].values()), row


def test_reset_endpoints_are_excluded():
    case = r13.check_case([0, 1, 2, 4, 5, 6], [1, 5], 1, 3, 1, 0)
    row = case["rows"][1]
    assert (row["reset_lower_open_s"], row["reset_upper_open_s"]) == (2, 4)
    assert row["reset_samples"] == 0
    assert not case["global_hypotheses"]
    assert not row["local_certificate"]


def test_single_use_is_not_timely_service():
    case = r13.check_case([0, 2, 4], [1], 1, 5, 2, 0)
    assert case["global_hypotheses"] and case["sequences_equal"]
    assert case["rows"][0]["local_certificate"]
    assert case["times"][case["fixed"]["requests"]].tolist() == [2]
    assert r13.comparison.matched_target_indices([1], [2], 0) == {}


def test_reset_does_not_repair_different_incoming_cooldown():
    case = r13.check_case([0, 1, 2, 4, 5, 6, 6.5, 7, 8, 9, 10], [1, 5, 8], 1, 3, 1, 0)
    row = case["rows"][2]
    assert row["reset_samples"] == 1 and row["both_demands_cleared"]
    assert row["fixed_previous_request_s"] == 4
    assert row["elapsed_previous_request_s"] == 6
    assert not row["incoming_cooldowns_equal"]
    assert not row["both_cooldowns_inactive_by_opening"]
    assert not row["local_certificate"] and not row["segment_sequences_equal"]


def test_later_inactive_cooldowns_restore_local_certificate():
    case = r13.check_case([0, 1, 2, 4, 5, 6, 7, 9, 10, 11, 12], [1, 5, 10], 1, 3, 1, 0)
    row = case["rows"][2]
    assert not row["incoming_cooldowns_equal"]
    assert row["both_cooldowns_inactive_by_opening"]
    assert row["local_certificate"] and row["local_conclusion_holds"]
    assert not case["global_hypotheses"]


def test_truncated_tail_is_not_complete_local_certificate():
    case = r13.check_case([0, 1], [1], 1, 5, 2, 0)
    assert case["global_hypotheses"] and case["sequences_equal"]
    assert not case["rows"][0]["envelope_fully_observed"]
    assert not case["rows"][0]["local_certificate"]


@pytest.mark.parametrize("P,A,W,L", [(0, 0, 0, 1), (0, 1, 1, 3), (2, 0, 1, 4), (2, 2, 2, 5)])
def test_zero_timers_and_safeguarded_regular_clocks(P, A, W, L):
    case = r13.check_case(np.arange(30.), [P, P+12], P, L, A, W)
    assert case["global_hypotheses"]
    assert case["sequences_equal"] and case["fixed_unique"] and case["fixed_envelope"]
    assert all(case["checks"].values())


def test_empty_plan():
    case = r13.check_case([0, 1, 2], [], 1, 3, 1, 0)
    assert case["fixed"]["requests"] == case["elapsed"]["requests"] == []
    assert all(case["checks"].values())


@pytest.mark.parametrize("times,targets,P,L,A,W", [
    ([0, 0], [1], 1, 3, 1, 0), ([0, 1], [1, 1], 1, 3, 1, 0),
    ([0, 1], [1], 1, 1, 1, 0), ([0, 1], [1], 1, 3, 1, -1),
])
def test_invalid_inputs(times, targets, P, L, A, W):
    with pytest.raises(ValueError):
        r13.check_case(times, targets, P, L, A, W)
