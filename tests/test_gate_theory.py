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


def test_randomized_and_deterministic_frontier_on_reviewer_example():
    """Runs 3, 2, 1 with a one-sample fault and a loss budget of 2/6: sorting by ratio is exact only with mixing."""
    lengths = np.array([3, 2, 1])
    assert np.isclose(gt.frontier_at(2 / 6, lengths, 1), 1 / 4)
    assert np.isclose(gt.knapsack_frontier(lengths, 1, [2 / 6])[0], 2 / 6)
    assert np.isclose(gt.knapsack_frontier(lengths, 1, [1 / 6])[0], 3 / 6)
    loss = np.linspace(0, 1, 13)
    assert (gt.knapsack_frontier(lengths, 1, loss) >= gt.frontier_at(loss, lengths, 1) - 1e-12).all()


def test_supervise_matches_hold_and_authorize():
    from aasvr.reanalysis import hold_estimate
    rng = np.random.default_rng(3)
    t = np.cumsum(rng.choice([16.0, 16.0, 17.0, 200.0], 3000, p=[.6, .3, .09, .01]))
    x = np.round(6 + np.cumsum(rng.normal(0, .05, 3000)), 1)
    x[rng.random(3000) < .02] = 20.0
    tm = Timing(persistence=32.0, cooldown=600.0, max_gap=120.0, max_age=64.0)
    accepted = (x >= 0) & (x <= 14)
    estimate, age = hold_estimate(t, x, accepted, max_gap=tm.max_gap)
    want = authorize(t, estimate, age <= tm.max_age, 5.8, 6.5, tm, allowed_directions=(1,))
    got = gt.supervise(t, x, low=5.8, high=6.5, directions=(1,), physical=(0, 14), persistence=32.0,
                       cooldown=600.0, age=64.0, max_gap=120.0)
    assert (got["actions"][0] == want).all() and want.any()


def test_held_source_doses_after_refusal_and_deadline_holds():
    """Reviewer trace: a valid low reading freezes; cap 1 refuses every repeat, the held value still doses."""
    t = np.arange(0, 160, 16.0)
    x = np.full(len(t), 1050.0)
    kw = dict(low=1100, high=1500, directions=(1, -1), physical=(0, 5000), persistence=32.0, cooldown=600.0, cap=1)
    held = gt.supervise(t, x, age=64.0, **kw)
    assert held["accepted"][0].tolist() == [True] + [False] * 9
    assert np.flatnonzero(held["actions"][0]).tolist() == [2]
    assert t[2] <= gt.hold_deadline(0.0, 1, 1, 16.0, 64.0)
    safe = gt.supervise(t, x, age=16.0, **kw)  # (c - 1) * step + age < persistence
    assert not safe["actions"].any()


def test_latch_lockout_budget_interlock_and_matching():
    t = np.arange(0, 1600, 16.0)
    x = np.full(len(t), 900.0)
    kw = dict(low=1100, high=1500, directions=(1,), physical=(0, 5000), persistence=0.0, cooldown=0.0, age=0.0)
    assert gt.supervise(t, x, **kw)["actions"].sum() == len(t)
    assert gt.supervise(t, x, lockout=1000, **kw)["actions"].sum() == 0
    assert gt.supervise(t, x, interlock=3, **kw)["actions"].sum() == 3
    assert gt.supervise(t, x, budget=5, budget_window=1e9, **kw)["actions"].sum() == 5
    y = x.copy()
    y[50:] = 901 + np.arange(50)  # the reading moves again after a long run
    plain = gt.supervise(t, y, cap=4, **kw)["actions"][0]
    latched = gt.supervise(t, y, cap=4, latch_reset=3, **kw)["actions"][0]
    assert plain[:4].all() and not plain[4:50].any() and plain[50] and not latched[50:52].any() and latched[52]
    assert gt.match_commands([0, 100, 200], [10, 190, 400], 20) == (2, [10, -10])


def test_value_caps_use_the_value():
    """A, B, B repeated: a cap of one for A and two for B refuses no healthy reading."""
    v = np.tile([1.0, 2.0, 2.0], 50)
    levels, caps, fallback = gt.value_caps(v, np.arange(len(v)), 10, 1.0)
    assert levels.tolist() == [1.0, 2.0] and caps.tolist() == [1.0, 2.0] and fallback == 2.0
    assert gt.lookup_caps([1.0, 2.0, 3.0], levels, caps, fallback).tolist() == [1.0, 2.0, 2.0]


def test_freeze_request_count_matches_the_supervisor():
    for step in (1.0, 5.0, 16.0):
        for repeats in (1, 3, 10):
            for cap in (1, 2, 3, 8):
                for age in (0.0, 5.0, 16.0, 40.0):
                    for persistence in (1.0, 15.0, 32.0):
                        for cooldown in (0.0, 4.0, 60.0):
                            y = np.r_[6.0, 6.1, np.full(repeats + 1, 7.0), 6.0]
                            t = np.arange(len(y)) * step
                            out = gt.supervise(t, y, low=5.0, high=6.5, directions=(1, -1), physical=(0.0, 14.0),
                                               persistence=persistence, cooldown=cooldown, age=age, cap=cap)
                            got = int((out["actions"][0, 3:3 + repeats] != 0).sum())
                            assert got == gt.freeze_requests(repeats, cap, age, persistence, cooldown, step)


def test_interlock_progress_counts_only_movement_in_the_demanded_direction():
    y = np.r_[4.0, 3.9, 3.8, 3.7, 3.6, 3.5]  # demand to raise while the reading keeps falling
    t = np.arange(len(y)) * 10.0
    kw = dict(low=5.0, high=6.5, directions=(1,), physical=(0.0, 14.0), persistence=0.0, cooldown=0.0, age=0.0)
    assert int((gt.supervise(t, y, interlock=2, **kw)["actions"] != 0).sum()) == len(y)
    assert int((gt.supervise(t, y, interlock=2, interlock_progress=True, **kw)["actions"] != 0).sum()) == 2
