"""Protect the integrated R9 paper and prior evidence during the R10 follow-up."""
from __future__ import annotations

import importlib
import subprocess

previous = importlib.import_module("scripts.93_isa_r7_integrity")
previous.OUT = previous.ROOT / "results/isa_review_r10"
previous.PATHS += [
    "src/aasvr/finite_age_windows.py", "src/aasvr/finite_age_retention.py",
    "src/aasvr/elapsed_gate.py", "docs/theory/R7_*.md", "docs/theory/R8_*.md",
    "docs/theory/R9_*.md", "tests/test_isa_r7*.py", "tests/test_isa_r8*.py",
    "tests/test_isa_r9*.py",
    *[f"scripts/{name}" for name in (
        "90_isa_r7_retention.py", "91_isa_r7_endpoints.py",
        "92_isa_r7_controller_demo.py", "93_isa_r7_integrity.py",
        "94_isa_r8_jitter.py", "95_isa_r8_controller.py",
        "96_isa_r8_precision.py", "97_isa_r8_integrity.py",
        "98_isa_r9_evaluation.py", "99_isa_r9_obstruction.py")],
]


def protected_files():
    names = subprocess.check_output(
        ["git", "ls-files", "-z", "--", *previous.PATHS], cwd=previous.ROOT)
    tracked = {name.decode() for name in names.split(b"\0")
               if name and not name.startswith(b"results/isa_review_r10/")}
    grid = "results/isa_review_r7/retention/count_grid.csv.gz"
    if (previous.ROOT / grid).is_file():
        tracked.add(grid)
    return sorted(tracked)


if __name__ == "__main__":
    previous.protected_files = protected_files
    raise SystemExit(previous.main())
