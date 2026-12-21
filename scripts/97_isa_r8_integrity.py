"""Protect the current R7 manuscript and earlier evidence during the R8 follow-up."""
from __future__ import annotations

import importlib
import subprocess

previous = importlib.import_module("scripts.93_isa_r7_integrity")
previous.OUT = previous.ROOT / "results/isa_review_r8"
previous.PATHS += [
    "src/aasvr/finite_age_windows.py", "src/aasvr/finite_age_retention.py",
    "docs/theory/R7_*.md", "tests/test_isa_r7*.py",
    *[f"scripts/{name}" for name in (
        "90_isa_r7_retention.py", "91_isa_r7_endpoints.py",
        "92_isa_r7_controller_demo.py", "93_isa_r7_integrity.py")],
]


def protected_files():
    names = subprocess.check_output(
        ["git", "ls-files", "-z", "--", *previous.PATHS], cwd=previous.ROOT)
    tracked = {name.decode() for name in names.split(b"\0")
               if name and not name.startswith(b"results/isa_review_r8/")}
    # The saved generated grid is untracked, but is an input to reclassification.
    grid = "results/isa_review_r7/retention/count_grid.csv.gz"
    if (previous.ROOT / grid).is_file():
        tracked.add(grid)
    return sorted(tracked)


if __name__ == "__main__":
    previous.protected_files = protected_files
    raise SystemExit(previous.main())
