"""Small checks for the matched-allowance comparator and assignment metrics."""
import importlib

import numpy as np
import pytest

r10 = importlib.import_module("scripts.101_isa_r10_comparator")


def test_fixed_acceptance_is_inclusive_and_does_not_consult_state():
    times = np.arange(12.)
    assert np.flatnonzero(r10.predetermined_mask(times, [3, 9], 2, 1)).tolist() == [1, 2, 3, 4, 7, 8, 9, 10]


def test_review_shifted_clock_confound():
    times = np.r_[0., 16., np.arange(33., 801., 16.)]
    old = (times >= 0) & (times <= 576)
    widened = (times >= 0) & (times <= 640)
    per_target = r10.predetermined_mask(times, [32, 640], 32, 64)
    execute = r10.r9.old.elapsed_requests
    assert times[execute(times, old, 32, 600, 64)].tolist() == [33]
    assert times[execute(times, widened, 32, 600, 64)].tolist() == [33, 641]
    assert times[execute(times, per_target, 32, 600, 64)].tolist() == [33, 641]


@pytest.mark.parametrize("targets,requests,W,expected", [
    ([1, 4], [1, 5], 5, {0: 0, 1: 1}),
    ([1, 4], [5], 5, {0: 0}),
    ([0, 10], [1, 2, 30], 5, {0: 0}),
    ([0, 10], [], 5, {}),
    ([0, 10], [0, 10], 0, {0: 0, 1: 1}),
])
def test_one_to_one_matching(targets, requests, W, expected):
    assert r10.matched_target_indices(targets, requests, W) == expected
    assert [requests[j] - targets[i] for i, j in expected.items()] == r10.r9.match(targets, requests, W)


def test_sample_availability_is_not_service():
    times = np.array([0., 1., 10., 11.])
    row, targets, requests, assignment = r10.evaluate_arm(
        "test", "test", times, np.array([0., 5., 10.]), 1, np.ones(4, dtype=bool), [1])
    assert (row["targets"], row["reachable"], row["served"], row["missed_despite_sample"]) == (3, 2, 1, 1)
    assert row["share"] == 1 / 3 and row["service_given_sample"] == .5
    assert assignment == {0: 0} and sum(t["served"] for t in targets) == 1
    assert sum(r["extra"] for r in requests) == 0


@pytest.mark.parametrize("allowance", r10.r9.ALLOWANCES)
def test_fifth_policy_preserves_all_nominal_targets(allowance):
    times = np.arange(300.) * 16
    _, targets = r10.target_plan(times[-1])
    mask = r10.predetermined_mask(times, targets, r10.P, allowance)
    indices = r10.r9.old.elapsed_requests(times, mask, r10.P, r10.L, r10.A)
    assert times[indices].tolist() == targets.tolist()
