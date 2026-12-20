import importlib

import numpy as np

audit = importlib.import_module("scripts.82_firmware_rule_audit")


def test_dose_waits_between_commands_and_guard_needs_persistence():
    t = np.arange(10) * 16.0
    wants = np.array([1, 0, 1, 1, 1, 1, 1, 1, 1, 1], dtype=bool)
    assert audit.dose_commands(t, wants, wait=48.0).tolist() == [0, 3, 6, 9]
    # A single-reading request no longer doses; the run from row 2 doses after 32 s.
    guarded = audit.dose_commands(t, wants, 48.0, np.ones(10, dtype=bool), 32.0)
    assert guarded.tolist() == [4, 7]


def test_on_off_actuator_uses_hysteresis():
    x = np.array([17, 19, 17, 19, 16, 19.0])
    assert audit.switch_on_commands(x, 18.0, 16.0, 1).tolist() == [1, 5]


def test_substituted_reading_is_isolated_21():
    x = np.array([24.0, 21.0, 24.1, 21.0, 21.2])
    assert audit.substituted_water_temperature(x).tolist() == [False, True, False, False, False]
