import importlib

import numpy as np

m = importlib.import_module("scripts.86_isa_panel_evidence")


def test_clock_summary_does_not_bridge_missing_timestamps():
    r = m.clock_summary([0, 16, np.nan, 100, 116, 116, 115, 150], 16)
    assert r["adjacent_pairs"] == 7
    assert r["finite_adjacent_pairs"] == 5
    assert r["exact_nominal_intervals"] == 2
    assert r["duplicate_adjacent_timestamps"] == 1
    assert r["backward_intervals"] == 1
    assert r["gaps_over_two_nominal"] == 1


def test_runs_split_at_missing_directions_and_clock_breaks():
    times = np.arange(12, dtype=float)
    values = np.array([0, 0, 0, np.nan, 0, 0, 3, 3, 0, 0, 0, 0])
    times[-2:] += 2
    result = m.demand_summary(times, values, np.isfinite(values), 1, 2, (1,), 1, 2, 1,
                              "positive_at_most_two_nominal")
    assert result["demand_samples"] == 9
    assert result["observed_run_count"] == 4
    assert result["p_runs_both"] == 1
    assert result["p_samples_in_runs_both"] == 3
    assert result["p_plus_q_runs_both"] == 0


def test_regular_and_jitter_fragments_are_distinct():
    times = np.array([0, 16, 33, 49], dtype=float)
    values = np.zeros(4)
    args = (times, values, np.isfinite(values), 1, 2, (1,), 16, 2, 1)
    strict = m.demand_summary(*args, "exact_nominal")
    relaxed = m.demand_summary(*args, "within_one_second")
    assert strict["observed_run_count"] == 2
    assert strict["p_runs_both"] == 0
    assert relaxed["observed_run_count"] == 1
    assert relaxed["p_plus_q_runs_both"] == 1
    assert relaxed["p_plus_q_samples_in_runs_both"] == 4
