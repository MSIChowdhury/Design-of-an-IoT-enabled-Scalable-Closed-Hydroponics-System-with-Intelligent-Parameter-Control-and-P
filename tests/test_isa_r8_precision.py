"""Focused tests for R8 statement precision and interface authority."""
import importlib

import pytest

precision = importlib.import_module("scripts.96_isa_r8_precision")


@pytest.mark.parametrize("function,expected_rows", [
    (precision.interval_examples, 4), (precision.trailing_examples, 6),
    (precision.interface_examples, 4), (precision.zero_cost_examples, 8),
])
def test_focused_examples_match_independent_execution(function, expected_rows):
    record = precision.oracle.Record()
    rows = function(record)
    assert len(rows) == expected_rows
    assert not record.failures


def test_terminal_classification_keeps_empty_distinct():
    record = precision.oracle.Record()
    rows = [dict(p="1", q="1", age="2", T="0", D="2", B="1", branch="empty", pending_after_T="0"),
            dict(p="1", q="1", age="2", T="1", D="2", B="1", branch="terminal_suffix", pending_after_T="1"),
            dict(p="1", q="1", age="0", T="1", D="2", B="1", branch="periodic", pending_after_T="0")]
    result = precision.terminal_classification(rows, record)
    assert result == [dict(p=1, cells=3, raw_terminal=2, empty_terminal=1,
                          nonempty_terminal=1, nonempty_pending=1)]
    assert not record.failures


def test_saved_branch_mislabel_is_not_silently_accepted():
    record = precision.oracle.Record()
    precision.terminal_classification(
        [dict(p=1, q=1, age=2, T=0, D=2, B=1, branch="terminal_suffix", pending_after_T=0)], record)
    assert record.counts["saved_branch_label"]["mismatches"] == 1
