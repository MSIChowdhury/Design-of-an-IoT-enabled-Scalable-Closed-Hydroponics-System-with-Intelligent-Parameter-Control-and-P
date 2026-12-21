import importlib

import numpy as np
import pytest

from aasvr.elapsed_gate import elapsed_time_gate
from aasvr.finite_age_windows import window_gate

r9 = importlib.import_module("scripts.98_isa_r9_evaluation")


def test_searches_against_window_gate():
    rng = np.random.default_rng(1)
    missed = 0
    for _ in range(400):
        p, q, a = int(rng.integers(0, 5)), int(rng.integers(1, 5)), int(rng.integers(0, 9))
        windows = r9.windows_of(r9.nominal(rng, p, q, 5, 5), int(rng.integers(1, 4)))
        full = window_gate(p, q, windows[-1][-1], windows, a, permanent=True)
        status, answer = r9.depth_first(p, q, a, windows, 10)
        assert status != "limit" and answer == (None if full is None else full[0])
        quick = r9.forward_only(p, q, a, windows)
        assert quick is None or full is not None
        missed += full is not None and quick is None
    assert missed  # the ablation is not vacuous


def test_forward_only_trap():
    windows = [[2, 3], [4]]
    assert r9.forward_only(2, 1, 0, windows) is None
    assert window_gate(2, 1, 4, windows, 0, permanent=True)[0] == [3, 4]


def test_elapsed_gate_guarantees_on_random_clocks():
    rng = np.random.default_rng(2)
    bounded = 0
    for _ in range(600):
        P, A = int(rng.integers(0, 40)), int(rng.integers(0, 60))
        L, W = A + int(rng.integers(1, 80)), int(rng.integers(0, 80))
        top = int(rng.choice([12, 20, 150]))
        times = np.cumsum(rng.integers(1, top + 1, 300)).astype(float)
        targets = np.cumsum(rng.integers(1, 300, 40)).astype(float)
        accepted, requests = elapsed_time_gate(times, targets, P, L, A, W)
        assert requests == r9.old.elapsed_requests(times, accepted, P, L, A)
        assert len(r9.match(targets, times[requests], W + A)) == len(requests)
        # Causality: a shorter record gives the same decisions.
        assert (elapsed_time_gate(times[:150], targets, P, L, A, W)[0] == accepted[:150]).all()
    for _ in range(200):  # part (ii): equally spaced targets with room for the reset
        P, A, g = int(rng.integers(0, 40)), int(rng.integers(0, 60)), int(rng.integers(1, 20))
        L = A + int(rng.integers(1, 80))
        gap = max(L + 2 * g, P + A + 3 * g + 1)
        targets = P + 5.0 + gap * np.arange(20)
        times = np.cumsum(rng.integers(1, g + 1, 20000)).astype(float)
        times = times[times <= targets[-1] + 2 * g + g]
        _, requests = elapsed_time_gate(np.r_[0.0, times], targets, P, L, A, 2 * g)
        late = np.r_[0.0, times][requests] - targets
        assert len(requests) == 20 and late.min() >= 0 and late.max() <= 2 * g
        bounded += 1
    assert bounded == 200


def test_selector_and_matching():
    assert r9.selector_feasible(2, 4, [[2, 3], [5, 6]])
    assert not r9.selector_feasible(2, 4, [[3], [6]])
    assert r9.match([0, 10], [1, 2, 30], 5) == [1]
    with pytest.raises(ValueError):
        elapsed_time_gate([0, 1], [1], 1, 5, 5, 1)


def test_time_compiled_gate_loses_every_second_target():
    """Statement of the article on the recorded clock at the primary 64 s allowance."""
    stamps = r9.pd.to_datetime(r9.pd.read_csv(r9.old.RAW, usecols=["Timestamp"]).Timestamp, utc=True)
    times = (stamps - stamps.iloc[0]).dt.total_seconds().to_numpy()
    ticks = [t for b in range(0, int(times[-1] // 16) + 1, 114) for t in (b + 2, b + 40) if t * 16 <= times[-1]]
    accepted = np.zeros(len(times), dtype=bool)
    for first, last in r9.schedule_certificate(2, 38, ticks[-1], ticks, 4)["intervals"]:
        accepted[(times >= 16 * first) & (times <= 16 * last)] = True
    requests = times[r9.old.elapsed_requests(times, accepted, 32, 600, 64)]
    served = [bool(((requests >= 16 * t) & (requests <= 16 * t + 64)).any()) for t in ticks]
    assert sum(served[0::2]) == 1074 and sum(served[1::2]) == 0
