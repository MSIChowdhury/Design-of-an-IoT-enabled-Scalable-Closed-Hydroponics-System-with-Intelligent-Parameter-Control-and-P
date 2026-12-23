"""Preserve R12 paper, graphics, inputs and prior evidence during R13 research."""
from __future__ import annotations

import importlib
import subprocess

previous = importlib.import_module("scripts.93_isa_r7_integrity")
previous.OUT = previous.ROOT / "results/isa_review_r13"
NEW_FILES = {
    "src/aasvr/linear_window_gate.py",
    "tests/test_linear_window_gate.py",
    *[f"scripts/{name}" for name in (
        "109_isa_r13_fixed_windows.py", "110_isa_r13_evidence.py",
        "111_isa_r13_linear.py", "112_isa_r13_integrity.py")],
}


def protected_files():
    names = subprocess.check_output(
        ["git", "ls-files", "-z", "--", "Paper Files", "manuscript", "results",
         "data/raw/hydroponic", "configs", "src", "scripts", "tests", "docs/theory"],
        cwd=previous.ROOT)
    tracked = {name.decode() for name in names.split(b"\0") if name}
    tracked = {name for name in tracked if name not in NEW_FILES and not name.startswith(
        ("results/isa_review_r13/", "docs/theory/R13_", "tests/test_isa_r13"))
        and name != "docs/theory/ISA_Panel_Reviews.md"}
    grid = "results/isa_review_r7/retention/count_grid.csv.gz"
    if (previous.ROOT / grid).is_file():
        tracked.add(grid)
    return sorted(tracked)


if __name__ == "__main__":
    previous.protected_files = protected_files
    raise SystemExit(previous.main())
