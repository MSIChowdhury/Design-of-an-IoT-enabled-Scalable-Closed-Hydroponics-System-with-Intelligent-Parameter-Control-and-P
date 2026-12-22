"""Function-level conformance checks; no installed Mycodo service or hardware."""
import math
import importlib
import json
import sys

import pytest

from aasvr.mycodo_harness import ARMS, MycodoHarness, latest_row


def stopped(arm, age=None):
    h = MycodoHarness(arm, age=age)
    h.add_raw(0, "first")
    return h.run([10.001, 310.001, 610.001, 910.001],
                 [i+.001 for i in range(0, 901, 60)])


@pytest.mark.parametrize("arm,count", [("direct", 2), ("withhold", 2),
    ("verification", 3), ("verification_short", 2), ("origin", 2),
    ("origin_short", 1), ("once_per_raw", 1)])
def test_stopped_source_composition(arm, count):
    h = stopped(arm)
    assert sum(r["allowed"] for r in h.requests) == count
    assert {r["raw_id"] for r in h.requests} == {"A:first"}


def test_healthy_equal_values_remain_new_sources():
    h = MycodoHarness("once_per_raw")
    for timestamp in range(0, 931, 15):
        h.add_raw(timestamp, str(timestamp))
    h.run([10.001, 310.001, 610.001, 910.001], [i+.001 for i in range(0, 931, 60)])
    assert len(h.requests) == 4
    assert all(r["allowed"] for r in h.requests)


def test_origin_preserving_storage_upserts():
    h = stopped("origin")
    assert len(h.publications) > 1
    assert len(h.rows["V"]) == 1
    assert len({r["row_id"] for r in h.publications}) == 1


def test_disagreement_stops_publication():
    h = MycodoHarness("verification")
    h.add_raw(0, "first", other_value=20)
    h.run([10.001], [.001])
    assert h.publications == h.requests == []


def test_none_verification_input_is_rejected_by_real_loop():
    h = MycodoHarness("verification")
    h.add_raw(0, "first", other_value=None)
    h.run([10.001], [.001])
    assert h.publications == h.requests == []


def test_nan_is_not_silently_sanitized_by_harness():
    h = MycodoHarness("verification")
    h.add_raw(0, "first", value=math.nan)
    h.run([10.001], [.001])
    assert math.isnan(h.publications[0]["value"])
    assert h.requests == []


def test_dosing_none_is_a_real_source_error_not_hidden():
    h = MycodoHarness("direct")
    h.add_raw(0, "first", value=None)
    h.run([10.001])
    assert h.errors[0]["type"] == "TypeError"
    assert h.requests == []


def test_exact_timer_equality_does_not_advance_until_next_call():
    h = MycodoHarness("direct", phase=300)
    h.add_raw(299, "first")
    h.run([300, 300.001])
    assert [r["time"] for r in h.requests] == [300, 300.001]
    assert h.dosing.timer_loop == 600


def test_late_loop_can_have_short_actual_spacing():
    h = MycodoHarness("direct", phase=300, age=299)
    h.add_raw(598, "first")
    h.run([599, 600])
    assert len(h.requests) == 2


def test_flux_endpoints_and_zero_fallback():
    row = dict(timestamp=0, available_at=0, value=5)
    assert latest_row([row], 0, 360) is None
    assert latest_row([row], 360, 360) is row
    assert latest_row([row], 360.001, 360) is None
    assert latest_row([row], 10000, 0) is row
    row["available_at"] = 400
    assert latest_row([row], 360, 360) is None


@pytest.mark.parametrize("arm", ARMS)
def test_empty_input_produces_no_requests(arm):
    h = MycodoHarness(arm).run([10.001], [.001])
    assert h.requests == []
    assert len(h.errors) == 1
    assert h.errors[0]["component"] == "dosing"
    assert h.errors[0]["type"] == "TypeError"


def test_invalid_configuration():
    with pytest.raises(ValueError):
        MycodoHarness("unknown")
    with pytest.raises(ValueError):
        MycodoHarness().run([math.nan])


@pytest.mark.parametrize("arm,delay,count", [("verification", 0, 0),
    ("verification", .000001, 1), ("origin", 0, 1), ("origin", .000001, 1)])
def test_same_event_publication_visibility(arm, delay, count):
    h = MycodoHarness(arm, phase=10)
    h.add_raw(0, "first")
    h.run([10.001+delay], [10.001])
    assert len(h.requests) == count


def test_unexpected_loop_exception_is_not_hidden():
    h = MycodoHarness()

    def fail():
        raise RuntimeError("deliberate source boundary error")

    h.dosing.loop = fail
    with pytest.raises(RuntimeError):
        h.run([10.001])
    assert not h.errors[0]["expected"]


def test_runner_preserves_failed_attempt(tmp_path, monkeypatch):
    runner = importlib.import_module("scripts.104_mycodo_study")
    destination = tmp_path / "failed"
    monkeypatch.setattr(sys, "argv", ["study", "--out", str(destination), "--smoke"])

    def fail(*args):
        raise RuntimeError("deliberate fixture failure")

    monkeypatch.setattr(runner, "grid", fail)
    with pytest.raises(RuntimeError, match="deliberate fixture failure"):
        runner.main()
    assert json.loads((destination / "failure.json").read_text())["type"] == "RuntimeError"
    assert (destination / "manifest.json").is_file()
