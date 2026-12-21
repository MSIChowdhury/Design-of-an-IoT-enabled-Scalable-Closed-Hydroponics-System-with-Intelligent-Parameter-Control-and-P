"""Post hoc addition to R9-A: depth-first search on the saved R8 problems; no graphics."""
import importlib
import json
import time
from pathlib import Path

from aasvr.finite_age_windows import window_gate

r9 = importlib.import_module("scripts.98_isa_r9_evaluation")
ROOT = Path(__file__).resolve().parents[1]


def main():
    out = ROOT / "results/isa_eval_r9_obstruction"
    out.mkdir(exist_ok=False)
    cases = json.loads((ROOT / "results/isa_review_r8/controller/restricted_cases.json").read_text())
    rows, mismatches = [], 0
    for case in (c for c in cases if c["permanent"]):
        p, q, a, windows = (case[k] for k in ("p", "q", "age", "windows"))
        begin = time.perf_counter()
        gate = window_gate(p, q, case["T"], windows, a, permanent=True)
        middle = time.perf_counter()
        status, answer = r9.depth_first(p, q, a, windows, 30.0)
        end = time.perf_counter()
        mismatches += status != "limit" and answer != (None if gate is None else gate[0])
        rows.append({k: case[k] for k in ("case", "p", "q", "age", "N", "width", "K", "family")}
                    | dict(windowgate_s=middle - begin, depth_first_s=end - middle, depth_first_status=status))
        print(rows[-1], flush=True)
    r9.old.csv_write(out / "depth_first.csv", rows)
    (out / "summary.json").write_text(json.dumps(dict(
        problems=len(rows), mismatches=mismatches, limit_s=30,
        limit_reached=sum(r["depth_first_status"] == "limit" for r in rows)), indent=2) + "\n")
    return int(bool(mismatches))


if __name__ == "__main__":
    raise SystemExit(main())
