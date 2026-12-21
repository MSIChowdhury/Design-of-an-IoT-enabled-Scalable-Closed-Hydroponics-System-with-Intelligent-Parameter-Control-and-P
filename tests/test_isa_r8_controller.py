"""Checks for fixed-input cooldown comparisons and restricted benchmark construction."""
import importlib

import numpy as np
import pytest

new = importlib.import_module("scripts.95_isa_r8_controller")


def test_two_targets_per_three_reference_opportunities():
    assert len(new.targets(121244, 2, 38)) == 2128
    assert len(new.targets(121244, 2, 4)) == 20208
    assert new.targets(120) == [2, 40, 116]


def test_600_and_608_match_nominal_with_identical_acceptances():
    times = np.arange(400) * 16.
    desired, short = new.clock_arms(times, 600)
    other, long = new.clock_arms(times, 608)
    assert desired == other
    for label in short:
        assert short[label]["requests"] == long[label]["requests"] == desired
        assert short[label]["acceptance_sha256"] == long[label]["acceptance_sha256"]


def test_one_second_earlier_observation_separates_cooldowns():
    times = list(range(0, 625, 16)) + [639]
    accepted = np.ones(len(times))
    assert new.old.elapsed_requests(times, accepted, 32, 600, 64) == [2, len(times) - 1]
    assert new.old.elapsed_requests(times, accepted, 32, 608, 64) == [2]


def test_full_grid_and_feasible_witnesses():
    cases = list(new.restricted_cases())
    assert len(cases) == 192
    assert sum(case["expected_feasible"] for case in cases) == 96
    for case in cases:
        H = case["T"] + case["age"]
        accepted = new.old.acceptance_mask(case["feasible_control_intervals"], H + 1)
        assert new.old.elapsed_requests(np.arange(H + 1), accepted, case["p"], case["q"],
                                        case["age"]) == case["feasible_control_requests"]
        assert len(case["feasible_control_intervals"]) >= 2
    for config in new.CONFIGS:
        for N in new.COUNTS:
            for family in ("multiblock_feasible", "pinned_obstruction"):
                group = [case for case in cases if tuple(case[k] for k in ("p", "q", "age")) == config
                         and case["N"] == N and case["family"] == family and not case["permanent"]]
                assert len(set(case["T"] for case in group)) == 1
                for first, second in zip(group, group[1:]):
                    assert all(set(a) <= set(b) for a, b in zip(first["windows"], second["windows"]))


@pytest.mark.parametrize("config", new.CONFIGS)
@pytest.mark.parametrize("family", ("multiblock_feasible", "pinned_obstruction"))
@pytest.mark.parametrize("permanent", (False, True))
def test_restricted_labels_and_witnesses_with_independent_milp(config, family, permanent):
    case = next(case for case in new.restricted_cases()
                if tuple(case[k] for k in ("p", "q", "age")) == config and case["N"] == 6
                and case["width"] == 8 and case["family"] == family and case["permanent"] == permanent)
    result = new.old.solver_windows(*config, case["T"], case["windows"], permanent, limit=10.)
    assert result["status"] == ("optimal" if case["expected_feasible"] else "infeasible")
    gate, _ = new.execute_gate(case)
    assert result["requests"] == (None if gate is None else gate[0])
    assert new.execute_gate_witness(case, gate) == (True if gate is not None else None)
