"""Episode ownership, finite coverage and the review's mathematical edge cases."""
import importlib
from collections import Counter

import numpy as np
import pytest

checks = importlib.import_module("scripts.100_isa_r10_elapsed_checks")
jitter = importlib.import_module("scripts.94_isa_r8_jitter")


def test_overlap_needs_episode_assignment():
    trace = checks.assigned_gate_trace(np.arange(7), [1, 4], 1, 3, 1, 5)
    assert trace["requests"] == [1, 5]
    assert trace["request_targets"] == [0, 1]
    assert all(1 <= r <= 6 for r in trace["requests"])


def test_old_late_episode_keeps_ownership_after_target_is_dropped():
    times = [0, 2, 3, 4, 5, 6, 7]
    trace = checks.assigned_gate_trace(times, [1, 3], 1, 5, 3, 0)
    assert trace["requests"] == [1]
    assert trace["request_targets"] == [0]
    assert times[trace["requests"][0]] > 1


def test_finite_prefix_is_not_continuing_sampling():
    times, targets = np.arange(4), [1, 10]
    trace = checks.assigned_gate_trace(times, targets, 1, 3, 1, 2)
    row = checks.transition_coverage(times, targets, trace, 1, 3, 1, 2)[1]
    assert row["previous_served"] and not row["bracketed"]
    assert row["category"] == "insufficient_record_coverage"
    assert not row["served"] and not row["certified"]


def test_finite_certificate_and_local_gap_failure_are_distinct():
    targets = [1, 10]
    times = np.arange(15)
    trace = checks.assigned_gate_trace(times, targets, 1, 3, 1, 2)
    row = checks.transition_coverage(times, targets, trace, 1, 3, 1, 2)[1]
    assert row["certified"] and row["served"] and row["local_gamma_s"] == 1
    times = [0, 1, 2, 3, 9, 10, 11, 12, 13]
    trace = checks.assigned_gate_trace(times, targets, 1, 3, 1, 2)
    row = checks.transition_coverage(times, targets, trace, 1, 3, 1, 2)[1]
    assert row["served"] and not row["certified"] and row["local_gamma_s"] == 6
    assert row["category"] == "outside_sufficient_conditions"


def test_previous_unserved_transition_not_mistaken_for_guarantee():
    times, targets = np.arange(5, 16), [1, 10]
    trace = checks.assigned_gate_trace(times, targets, 1, 3, 1, 2)
    row = checks.transition_coverage(times, targets, trace, 1, 3, 1, 2)[1]
    assert not row["previous_served"] and not row["certified"]
    assert row["category"] == "no_previous_service"


def test_positive_jitter_at_zero_age_and_zero_persistence():
    assert jitter.certificate(16, 1, 0, 8, 0)["certified"]
    assert not jitter.certificate(16, 1, 32, 600, 64)["certified"]


def test_overlapping_selector_windows_require_distinct_reference_ticks():
    assert not checks.r9.selector_feasible(2, 4, [[2, 3, 4, 5]] * 2)
    assert checks.r9.selector_feasible(2, 4, [[2, 3, 4, 5], [6, 7, 8, 9]])


@pytest.mark.parametrize("P,A,L,W", [(0, 0, 1, 0), (0, 2, 3, 4), (2, 0, 3, 4), (3, 3, 4, 1)])
def test_trace_frozen_implementation_and_independent_supervisor(P, A, L, W):
    counts, failures = Counter(), []
    checks.check_case([0, 1, 4, 5, 7, 8, 9, 12, 13, 14], [3, 5, 7], P, L, A, W,
                      counts, failures, "focused")
    assert not failures


@pytest.mark.parametrize("times,targets,P,L,A,W", [
    ([0, 0], [1], 1, 3, 1, 2), ([0, 1], [1, 1], 1, 3, 1, 2),
    ([0, 1], [1], float("nan"), 3, 1, 2), ([0, 1], [1], 1, 1, 1, 2),
])
def test_trace_rejects_invalid_inputs(times, targets, P, L, A, W):
    with pytest.raises(ValueError):
        checks.assigned_gate_trace(times, targets, P, L, A, W)
