"""Strict boundaries, zero timers and independent state equivalence for R8."""
import importlib
import itertools
from fractions import Fraction

import pytest

jitter = importlib.import_module("scripts.94_isa_r8_jitter")


@pytest.mark.parametrize("name,P,L,A,expected", jitter.boundary_cases())
def test_certificate_endpoint_conventions(name, P, L, A, expected):
    assert jitter.certificate(4, Fraction(1, 2), P, L, A)["certified"] == expected


def test_interior_example_has_inclusive_exact_margin():
    margin = jitter.uniform_margin(16, 24, 600, 72)
    assert margin["epsilon_supremum"] == "4/19"
    assert margin["endpoint_included"]
    assert jitter.certificate(16, Fraction(4, 19), 24, 600, 72)["certified"]
    assert not jitter.certificate(16, Fraction(4, 19) + Fraction(1, 1000),
                                  24, 600, 72)["certified"]


@pytest.mark.parametrize("cooldown", [600, 608])
def test_nft_has_zero_certificate_margin(cooldown):
    assert jitter.uniform_margin(16, 32, cooldown, 64)["epsilon_supremum"] == "0"
    assert jitter.certificate(16, 0, 32, cooldown, 64)["certified"]
    assert not jitter.certificate(16, Fraction(1, 10000), 32, cooldown, 64)["certified"]


@pytest.mark.parametrize("epsilon", [Fraction(1, 10000), Fraction(1, 4), Fraction(1)])
def test_nft_startup_counterexample_and_nonnecessity(epsilon):
    nominal = jitter.tick_state(2, 38, 4, 3, 7)
    fast = jitter.elapsed_state([0, 16 - epsilon, 32 - 2 * epsilon], 7, 32, 600, 64)
    assert nominal[3] == 4 and fast[3] == 0
    assert jitter.elapsed_state([0, 16, 32], 7, 32, 600, 64) == nominal


def test_positive_timer_lower_equality_can_mature_early():
    nominal = jitter.tick_state(2, 2, 1, 2, 3)
    elapsed = jitter.elapsed_state([0, Fraction(9, 2)], 3, Fraction(9, 2), 6, 6)
    assert nominal[3] == 0 and elapsed[3] == 2


def test_expiry_upper_equality_keeps_source_one_extra_sample():
    nominal = jitter.tick_state(2, 2, 1, 3, 1)
    elapsed = jitter.elapsed_state([0, Fraction(7, 2), 7], 1, 6, 6, 7)
    assert nominal[0] == 3 and elapsed[0] == 7


def test_cooldown_lower_equality_permits_request_early():
    nominal = jitter.tick_state(0, 2, 1, 2, 3)
    elapsed = jitter.elapsed_state([0, Fraction(9, 2)], 3, 0, Fraction(9, 2), 6)
    assert nominal[3] == 1 and elapsed[3] == 3


def test_allowed_equalities_preserve_predicates():
    fast = [0, Fraction(7, 2), 7]
    assert jitter.elapsed_state(fast, 7, 7, 7, 6) == jitter.tick_state(2, 2, 1, 3, 7)
    slow = [0, Fraction(9, 2)]
    assert jitter.elapsed_state(slow, 1, 6, 6, Fraction(9, 2)) == jitter.tick_state(2, 2, 1, 2, 1)


def test_zero_timers_use_one_request_per_observation():
    assert jitter.certificate(16, 1, 0, 0, 0)["certified"]
    times = [0, 15, 32, 47]
    for word in range(16):
        assert jitter.elapsed_state(times, word, 0, 0, 0) == jitter.tick_state(0, 1, 0, 4, word)


@pytest.mark.parametrize("p,q,a", [(0, 1, 0), (1, 2, 1), (2, 1, 3), (3, 4, 2)])
def test_small_extreme_clocks_with_refusal_tail(p, q, a):
    P, L, A = (0 if p == 0 else 16 * p - 8), 16 * q - 8, 16 * a + 8
    for intervals in itertools.product((63, 65), repeat=3):
        times = jitter.elapsed_clock((*intervals, *([63, 65] * (a + 1))[:a + 1]))
        for word in range(16):
            assert jitter.elapsed_state(times, word, P * 4, L * 4, A * 4) == jitter.tick_state(
                p, q, a, len(times), word)


@pytest.mark.parametrize("delta,epsilon,P,L,A", [
    (0, 0, 1, 1, 1), (16, -1, 1, 1, 1), (16, 16, 1, 1, 1),
    (16, 0, -1, 1, 1), (16, 0, 1, -1, 1), (16, 0, 1, 1, -1),
    (True, 0, 1, 1, 1), (16, True, 1, 1, 1), (16, 0, "nan", 1, 1),
])
def test_invalid_certificate_parameters(delta, epsilon, P, L, A):
    with pytest.raises(ValueError):
        jitter.certificate(delta, epsilon, P, L, A)


def test_full_domain_pair_count_without_execution():
    assert len(list(jitter.configurations())) == 80
    expected = 80 * sum(2 ** (T + 1) * (1 + 2 ** (T + 1)) for T in range(7))
    assert expected == 1767840
