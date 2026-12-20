"""Snapshot/check the protected tracked manuscript, data and frozen result files."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "results/isa_panel_r6"
PROTECTED = ["Paper Files", "manuscript", "results", "data/raw/hydroponic",
             "src/aasvr/window_gate.py", "src/aasvr/gate_theory.py",
             "src/aasvr/reanalysis.py", "configs", "scripts/74_multisite_audit.py",
             *[f"scripts/{name}" for name in (
                 "77_gate_theory.py", "78_gate_theory_mc.py", "79_gate_theory_report.py",
                 "80_gate_replay.py", "81_gate_replay_report.py", "82_firmware_rule_audit.py",
                 "83_gate_replay_followup.py", "84_gate_replay_followup_report.py")]]


def digest(path):
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            sha.update(block)
    return sha.hexdigest()


def snapshot(destination):
    files = subprocess.check_output(["git", "ls-files", "-z", "--", *PROTECTED], cwd=ROOT)
    files = [f.decode() for f in files.split(b"\0") if f and
             not f.startswith(b"results/isa_panel_r6/")]
    records = {name: dict(bytes=(ROOT / name).stat().st_size, sha256=digest(ROOT / name))
               for name in files}
    result = dict(kind="protected_tracked_file_baseline", files=records,
                  protected_files=len(records), git_revision=subprocess.check_output(
                      ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip())
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(json.dumps(dict(protected_files=len(records), saved=str(destination.relative_to(ROOT)))))


def check(baseline, destination):
    before = json.loads(baseline.read_text())
    changed = [name for name, record in before["files"].items()
               if not (ROOT / name).exists() or digest(ROOT / name) != record["sha256"]]
    forbidden = [str(path.relative_to(ROOT)) for path in OUTPUT.rglob("*")
                 if path.is_file() and path.suffix.lower() in
                 {".png", ".svg", ".jpg", ".jpeg", ".pdf", ".eps", ".tex", ".tikz"}]
    result = dict(protected_files_checked=len(before["files"]), changed_or_missing=changed,
                  forbidden_graphical_or_manuscript_outputs=forbidden,
                  passed=not changed and not forbidden,
                  baseline_sha256=digest(baseline))
    with destination.open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(json.dumps(result, indent=2))
    return result["passed"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("snapshot", "check"))
    parser.add_argument("--baseline", type=Path, default=OUTPUT / "protected_baseline.json")
    parser.add_argument("--report", type=Path, default=OUTPUT / "integrity_check.json")
    args = parser.parse_args()
    if args.mode == "snapshot":
        snapshot(args.baseline)
    else:
        raise SystemExit(0 if check(args.baseline, args.report) else 1)
