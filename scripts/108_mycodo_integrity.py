"""Preserve the integrated R11 manuscript and all previous research artifacts."""
from __future__ import annotations

import importlib
import subprocess

r10 = importlib.import_module("scripts.103_isa_r10_integrity")
previous = r10.previous
previous.OUT = previous.ROOT / "results/mycodo_study"
previous.PATHS += [
    "docs/theory/R10_*.md", "tests/test_isa_r10*.py",
    *[f"scripts/{name}" for name in (
        "100_isa_r10_elapsed_checks.py", "101_isa_r10_comparator.py",
        "102_isa_r10_exact_share.py", "103_isa_r10_integrity.py")],
]


def protected_files():
    names = subprocess.check_output(
        ["git", "ls-files", "-z", "--", *previous.PATHS], cwd=previous.ROOT)
    tracked = {name.decode() for name in names.split(b"\0")
               if name and not name.startswith(b"results/mycodo_study/")}
    grid = "results/isa_review_r7/retention/count_grid.csv.gz"
    if (previous.ROOT / grid).is_file():
        tracked.add(grid)
    return sorted(tracked)


if __name__ == "__main__":
    previous.protected_files = protected_files
    raise SystemExit(previous.main())
