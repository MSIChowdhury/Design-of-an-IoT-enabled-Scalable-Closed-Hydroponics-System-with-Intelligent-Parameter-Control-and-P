"""Boundary and representation checks for the R7 verification package."""
import importlib
import itertools
from math import inf

import pytest

from aasvr import finite_age_windows

endpoints = importlib.import_module("scripts.91_isa_r7_endpoints")
oracle = endpoints.verification


@pytest.mark.parametrize("permanent", [False, True])
def test_age_ceiling_above_old_grid_is_crossed(permanent):
    requests = [4, 8]
    certificate = finite_age_windows.schedule_certificate(4, 4, 12, requests, permanent=permanent)
    assert certificate["max_age"] == 11
    word = sum(1 << tick for tick in requests)
    assert word in oracle.oracle_schedules(4, 4, 11, 12)[permanent]
    assert word not in oracle.oracle_schedules(4, 4, 12, 12)[permanent]


@pytest.mark.parametrize("maximum,expected", [(None, "impossible"), (inf, "unbounded"), (0, "finite")])
def test_age_status_keeps_impossible_distinct_from_unbounded(maximum, expected):
    assert endpoints.age_kind(maximum) == expected


@pytest.mark.parametrize("age", [0, 1, 2])
@pytest.mark.parametrize("permanent", [False, True])
def test_positive_age_gap_corollary_and_shortened_witness(age, permanent):
    requests = [2, 3, 7]
    assert endpoints.gap_feasible(2, 1, requests)
    intervals = finite_age_windows.realize_requests(2, 1, 10, requests, age, permanent=permanent)
    assert intervals == [(0, 3 - age), (5, 7 - age)]
    word = oracle.word_from_intervals(intervals, 10)
    assert oracle.ticks(oracle.scalar_requests(2, 1, age, 10, word)) == tuple(requests)
    if age:
        old_word = oracle.word_from_intervals([(0, 3), (5, 7)], 10)
        assert oracle.ticks(oracle.scalar_requests(2, 1, age, 10, old_word)) != tuple(requests)


@pytest.mark.parametrize("p,q,age,width,N", [(0, 1, 0, 8, 4), (2, 4, 6, 7, 5),
                                          (2, 1, 1, 6, 3), (4, 2, 8, 5, 5)])
def test_two_pass_transition_count_obeys_quadratic_bound(monkeypatch, p, q, age, width, N):
    calls = 0
    successor = finite_age_windows._successor

    def counted(*args):
        nonlocal calls
        calls += 1
        return successor(*args)

    monkeypatch.setattr(finite_age_windows, "_successor", counted)
    windows = [list(range(i * q, i * q + width)) for i in range(N)]
    finite_age_windows.window_gate(p, q, max(windows[-1]), windows, age)
    assert calls <= 2 * sum(len(windows[j]) * len(windows[k])
                            for j in range(N) for k in range(j + 1, N))


def test_compact_interval_output_is_independent_of_tick_magnitude():
    persistence = 10**100
    assert finite_age_windows.window_gate(persistence, 1, persistence, [[persistence]]) == (
        [persistence], [(0, persistence)])


def test_guaranteed_service_is_not_pointwise_maximum():
    services = []
    for history in itertools.product((0, 1), repeat=3):
        accepted = 3 | (4 if history[0] != history[1] else 0)
        requests = oracle.scalar_requests(1, 1, 0, 2, accepted)
        services.append(requests.bit_count())
        for onset in (0, 1):
            for duration in (1, 2):
                scored = range(onset + 1, min(2, onset + duration) + 1)
                if all(history[tick] == history[onset] for tick in scored):
                    assert sum(bool(requests & (1 << tick)) for tick in scored) <= 1
    assert min(services) == 1
    assert max(services) == 2
