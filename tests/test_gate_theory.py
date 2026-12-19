import numpy as np

from aasvr import gate_theory as gt
from aasvr.reanalysis import Timing, authorize


def test_run_lengths_break_on_nan_and_gap():
    v = [1, 1, np.nan, 1, 1, 1, 2]
    assert gt.run_lengths(v).tolist() == [2, 3, 1]
    assert gt.run_lengths([5, 5, 5, 5], times=[0, 1, 50, 51], max_gap=10).tolist() == [2, 2]


def _brute(lengths, cap, duration):
    """Accept iff current run <= cap; onset after every healthy sample in turn."""
    loss = accepted = 0
    for n in lengths:
        for r0 in range(1, n + 1):
            loss += r0 > cap
            accepted += sum(r0 + j <= cap for j in range(1, duration + 1))
    return loss / sum(lengths), accepted / sum(lengths)


def test_cap_frontier_matches_brute_force():
    lengths = np.array([1, 1, 2, 5, 9, 3, 1, 14])
    for cap in (1, 3, 8):
        for duration in (4, 200):
            loss, acc = gt.cap_frontier(lengths, [cap], duration=duration)
            assert np.allclose([loss[0], acc[0]], _brute(lengths, cap, duration))
        assert np.isclose(gt.cap_frontier(lengths, [cap])[1][0], _brute(lengths, cap, 200)[1])


def test_np_frontier_never_above_cap_and_equal_for_permanent_like_faults():
    rng = np.random.default_rng(0)
    lengths = rng.geometric(0.2, 5000)
    for duration in (5, 400):
        loss_np, acc_np = gt.np_frontier(lengths, duration)
        assert np.isclose(acc_np[0], duration) and np.isclose(loss_np[-1], 1)
        for cap in (1, 4, 12):
            loss, acc = gt.cap_frontier(lengths, [cap], duration=duration)
            best = np.interp(loss[0], loss_np, acc_np)  # randomized gates interpolate
            assert best <= acc[0] + 1e-9
            if duration == 400:  # longer than every healthy run: the cap is optimal
                assert np.isclose(best, acc[0])


def test_command_bound_dominates_authorize():
    rng = np.random.default_rng(1)
    for cooldown, persistence in ((0.0, 0.0), (0.0, 20.0), (60.0, 30.0), (600.0, 32.0)):
        times = np.cumsum(rng.choice([10.0, 10.0, 10.0, 500.0], 4000))
        direction = rng.choice([0, 1, 1, 1, -1], 4000)
        flagged = rng.random(4000) < 0.3
        timing = Timing(persistence=persistence, cooldown=cooldown, max_gap=120.0)
        estimate = np.where(direction == 0, 5.0, np.where(direction > 0, 0.0, 10.0))
        actions = authorize(times, estimate, np.ones(4000, bool), 1.0, 9.0, timing)
        since = gt.demand_runs(times, direction, 120.0)
        first, last = gt.episodes(flagged & (direction != 0), since)
        bound = gt.command_bound(times, first, last, since, persistence, cooldown)
        actual = np.array([(actions[a:b + 1] != 0).sum() for a, b in zip(first, last)])
        assert (actual <= bound).all()
        if cooldown == 0:
            assert (actual == bound).all()


def test_budget_keeps_first_requests_per_window():
    times = np.arange(10) * 10.0
    kept = gt.budget_filter(times, np.ones(10, bool), window=50.0, budget=2)
    assert kept.tolist() == [True, True, False, False, False] * 2


def test_burst_size_gives_stated_power():
    rng = np.random.default_rng(2)
    m = gt.burst_required(gain=0.5, noise_sd=4.0)
    cut = 1.6448536269514722 * 4.0
    assert abs(np.mean(m * 0.5 + rng.normal(0, 4.0, 200000) > cut) - 0.95) < 0.005
    assert np.isclose(gt.pulses_required(0.5, 4.0), m**2)


def test_measured_log_pipeline_runs_on_a_synthetic_series():
    import importlib

    script = importlib.import_module("scripts.77_gate_theory")
    rng = np.random.default_rng(3)
    n = 6000
    x = np.round(1200 + np.cumsum(rng.normal(0, 3, n)))
    x[1000:1040] = 0.0  # bound episode that demands nutrient
    x[3000] = -5.0  # out of range
    times = np.arange(n) * 10.0
    s = dict(site="S1", unit="S1 T0 line 1", cell="S1 T0 EC", channel="EC", trial="T0", times=times, x=x,
             flags=script.ms.flags(x, 0.0, 200000.0), timing=script.ms.site_timing(times)[1],
             rule=script.ms.S1_RULE["EC"], logged=x < 1100)
    ep = script.pd.concat(script.bound_rows(s))
    assert (ep.commands <= ep.bound).all() and (ep.commands == ep.bound).all()  # no cooldown: equality
    naive = ep[ep.arm == "naive"]
    assert naive.samples.max() == 40
    assert ep[ep.arm == "range+persistence+bound"].commands.sum() == 0
    parts = script.healthy_parts(s)
    table = script.frontier_rows("S1 T0 EC", [parts])
    assert table.loss.is_monotonic_decreasing and (table.cap_minus_exact_d30 > -1e-9).all()
    assert len(script.context_rows(s, parts["eval_values"], rng)) == 36
    rows = script.budget_rows(s)
    assert rows[0]["flagged_kept"] <= rows[0]["flagged_requests"]
