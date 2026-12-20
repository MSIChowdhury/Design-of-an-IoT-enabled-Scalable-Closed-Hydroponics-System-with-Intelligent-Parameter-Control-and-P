"""Protect the existing paper, graphics, raw inputs and frozen research outputs."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/isa_review_r7"
PATHS = ["Paper Files", "manuscript", "results", "data/raw/hydroponic", "configs",
         "src/aasvr/window_gate.py", "src/aasvr/gate_theory.py", "src/aasvr/reanalysis.py",
         *[f"scripts/{name}" for name in (
             "74_multisite_audit.py", "77_gate_theory.py", "78_gate_theory_mc.py",
             "79_gate_theory_report.py", "80_gate_replay.py", "81_gate_replay_report.py",
             "82_firmware_rule_audit.py", "83_gate_replay_followup.py",
             "84_gate_replay_followup_report.py", "85_isa_panel_verification.py",
             "86_isa_panel_evidence.py", "87_isa_panel_values.py",
             "88_isa_panel_integrity.py", "89_isa_panel_figures.py")]]
GRAPHICS = {".png", ".svg", ".jpg", ".jpeg", ".pdf", ".eps", ".tex", ".tikz"}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def protected_files():
    names = subprocess.check_output(["git", "ls-files", "-z", "--", *PATHS], cwd=ROOT)
    return sorted(name.decode() for name in names.split(b"\0")
                  if name and not name.startswith(b"results/isa_review_r7/"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("snapshot", "check"))
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    baseline_path = OUT / "protected_baseline.json"
    if args.mode == "snapshot":
        result = {"git_revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
            "files": {name: digest(ROOT / name) for name in protected_files()}}
        destination = baseline_path
    else:
        baseline = json.loads(baseline_path.read_text())
        changed = [name for name, sha in baseline["files"].items()
                   if not (ROOT / name).is_file() or digest(ROOT / name) != sha]
        added = sorted(set(protected_files()) - set(baseline["files"]))
        graphics = [str(path.relative_to(ROOT)) for path in OUT.rglob("*")
                    if path.is_file() and path.suffix.lower() in GRAPHICS]
        result = dict(protected_files_checked=len(baseline["files"]),
                      changed_or_missing=changed, added_protected_files=added,
                      forbidden_graphical_outputs=graphics,
                      baseline_sha256=digest(baseline_path),
                      passed=not changed and not added and not graphics)
        destination = OUT / "integrity_check.json"
    with destination.open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(json.dumps({"saved": str(destination.relative_to(ROOT)),
                      "protected_files": len(result.get("files", {})),
                      **({} if args.mode == "snapshot" else result)}, indent=2))
    return 0 if result.get("passed", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
