import importlib

values = importlib.import_module("scripts.87_isa_panel_values")


def test_count_examples_and_boundary_cases():
    assert values.capacity(2, 1, 5, 3, 12)["upstream"] == 6
    assert values.capacity(2, 1, 5, 3, 12)["output"] == 8
    assert values.capacity(2, 1, 5, 2, 8)["placement_cost"] == 0
    assert values.capacity(2, 1, 5, 0, 12)["upstream"] == 0
    assert values.capacity(2, 1, 5, 5, 12)["upstream"] == 12


def test_timing_tail_exposes_hidden_request():
    rows = values.timeline("finite", 2, 1, 4, 2, [(0, 0)], [2])
    assert [r["tick"] for r in rows if r["request"]] == [2, 3, 4]
    assert [r["tick"] for r in rows if r["request"] and r["inside_contract"]] == [2]
