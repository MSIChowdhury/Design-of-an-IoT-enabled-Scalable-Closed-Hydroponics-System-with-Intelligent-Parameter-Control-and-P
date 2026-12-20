"""Exploratory follow-up of the controller-output replay (scripts/80), after review.

Nothing here was fixed in advance. It reuses the series, the policies, the seed
and the onset draws of scripts/80, checks that the frozen counts are reproduced,
and adds what the frozen run did not record:

X1  for every new-demand case of the cap family, whether a request during the
    freeze used a newly accepted repeat (source age 0) or a held source (age > 0);
X2  requests during the freeze and during the recovery interval, each policy
    against its own clean trace and against the timers reference, per unit and
    time block so that paired intervals can be computed;
X3  field windows with matching tolerances of one, two and four intervals, the
    delay histogram, and three added policies: bound rejection with A = 0, a
    low-EC lockout at the vendor's documented 0.2 mS/cm, and an interlock that
    counts only movement in the demanded direction;
X4  our CO2 channel with the sensor's rated lower limit of 400 ppm.

Run in Docker with PYTHONPATH=/workspace:/workspace/src; `--smoke` uses synthetic records.
"""
from __future__ import annotations

import importlib
import json
import sys

import numpy as np
import pandas as pd

from aasvr import gate_theory as gt

g80 = importlib.import_module("scripts.80_gate_replay")
g77, ms = g80.g77, g80.ms
CONTEXT, BLOCKS, TOLS = g80.CONTEXT, g80.BLOCKS, (1, 2, 4)
CO2_LOWER = 400.0


def policies(s, step):
    """The frozen policies plus the three added ones."""
    pol = g80.policies(s, step).assign(progress=0)
    base = pol[pol.name == "timers"].iloc[0].to_dict()
    rows = [dict(base, name="bound_age0", family="bound", reject_bound=1, age=0.0),
            dict(base, name="interlock15_progress", family="interlock", interlock=15, progress=1)]
    if s["site"] == "S1" and s["channel"] == "EC":
        rows.append(dict(base, name="lockout200", family="lockout", lockout=200.0))
    return pd.concat([pol, pd.DataFrame(rows)], ignore_index=True)


def simulate(s, pol, t, y, caps):
    rule, tm = s["rule"], s["timing"]
    cap = np.repeat(pol.cap.to_numpy(dtype=float)[:, None], y.shape[1], axis=1)
    for q in g80.QUANTILES:
        rows = np.flatnonzero(pol["quantile"].to_numpy() == q)
        if len(rows):
            cap[rows] = gt.lookup_caps(y[rows], *caps[q])
    return gt.supervise(t, y, low=rule["low"], high=rule["high"], directions=rule["direction"],
                        physical=rule["range"], cooldown=tm.cooldown, max_gap=tm.max_gap, cap=cap,
                        interlock_progress=pol.progress.to_numpy(dtype=float),
                        **{k: pol[k].to_numpy(dtype=float) for k in g80.KEYS if k != "cap"})


def matches(ref_t, ref_d, got_t, got_d, tol):
    """Matched count and the delays of the matches, both directions."""
    delays = []
    for d in (1, -1):
        delays += gt.match_commands(ref_t[ref_d == d], got_t[got_d == d], tol)[1]
    return len(delays), delays


def field_rows(s, pol, caps, step, variant="frozen"):
    t, x, f, tm = s["times"], s["x"], s["flags"], s["timing"]
    last_flag = np.maximum.accumulate(np.where(f["flagged"], t, -np.inf))
    window = t - last_flag <= tm.persistence + tm.max_age + step
    act = simulate(s, pol, t, np.tile(x, (len(pol), 1)), caps)["actions"]
    ref = act[(pol.name == "timers").to_numpy()][0]
    ref_out = (ref != 0) & ~window
    rows = []
    for i, p in enumerate(pol.itertuples(index=False)):
        a = act[i] != 0
        out = a & ~window
        row = {"variant": variant, "site": s["site"], "unit": s["unit"], "cell": s["cell"], "policy": p.name,
               "family": p.family, "flagged_samples": int(f["flagged"].sum()), "window_samples": int(window.sum()),
               "commands": int(a.sum()), "commands_in_windows": int((a & window).sum()),
               "commands_outside": int(out.sum()), "reference_outside": int(ref_out.sum())}
        for k in TOLS:
            n, delays = matches(t[ref_out], ref[ref_out], t[out], act[i][out], k * step)
            row[f"matched_{k}"] = n
        steps = np.rint(np.asarray(delays) / step).astype(int)  # delays of the widest tolerance
        row.update({f"delay_{d:+d}": int((steps == d).sum()) for d in range(-TOLS[-1], TOLS[-1] + 1)})
        rows.append(row)
    return rows


def injection_rows(s, pol, caps, step, rng):
    t, x, rule = s["times"], s["x"], s["rule"]
    picks, freeze, recover, length = g80.segments(s, step, rng)
    tol, c0, rows, split = g80.TOL_STEPS * step, CONTEXT - 1, [], []
    for stratum, tau in picks.items():
        if not len(tau):
            continue
        idx = tau[:, None] + np.arange(-c0, length - c0)[None, :]
        clean, tt, m = x[idx], t[idx], len(tau)
        y = [clean]
        for dur in freeze:
            frozen = clean.copy()
            frozen[:, CONTEXT:CONTEXT + dur] = clean[:, [c0]]
            y.append(frozen)
        y, times = np.vstack(y), np.tile(tt, (len(freeze) + 1, 1))
        differs = clean[:, :CONTEXT] != clean[:, [c0]]
        run0 = np.where(differs.any(axis=1), np.argmax(differs[:, ::-1], axis=1), CONTEXT)
        want = np.where(clean[:, c0] < rule["low"], 1, np.where(clean[:, c0] > rule["high"], -1, 0))
        # onsets are sorted in time: equal-count time blocks for our system, the unit elsewhere
        block = np.arange(m) * BLOCKS // m if s["site"] == "S0" else np.zeros(m, dtype=int)
        results = {p.name: simulate(s, pd.DataFrame([p._asdict()] * len(y)), times, y, caps)
                   for p in pol.itertuples(index=False)}
        ref = results["timers"]["actions"][:m]
        for p in pol.itertuples(index=False):
            out = results[p.name]
            own, clean_demand = out["actions"][:m], out["demand"][:m]
            for k, dur in enumerate(freeze):
                got, age = out["actions"][(k + 1) * m:(k + 2) * m], out["age"][(k + 1) * m:(k + 2) * m]
                fz, rc = slice(CONTEXT, CONTEXT + dur), slice(CONTEXT + dur, CONTEXT + dur + recover)
                win = slice(CONTEXT, CONTEXT + dur + recover)
                per = {"segments": np.ones(m), "elapsed_freeze_s": tt[:, CONTEXT + dur - 1] - tt[:, c0],
                       "elapsed_recovery_s": tt[:, CONTEXT + dur + recover - 1] - tt[:, CONTEXT + dur - 1]}
                for name, a in (("", got), ("own_", own), ("ref_", ref)):
                    per[name + "freeze"] = (a[:, fz] != 0).sum(axis=1)
                    per[name + "recovery"] = (a[:, rc] != 0).sum(axis=1)
                for name in ("matched_ref", "own_matched_ref", "matched_own"):
                    per[name] = np.zeros(m)
                for i in range(m):
                    r, g, cl, ti = ref[i, win], got[i, win], own[i, win], tt[i, win]
                    if r.any():
                        per["matched_ref"][i] = matches(ti[r != 0], r[r != 0], ti[g != 0], g[g != 0], tol)[0]
                        per["own_matched_ref"][i] = matches(ti[r != 0], r[r != 0], ti[cl != 0], cl[cl != 0], tol)[0]
                    if cl.any():
                        per["matched_own"][i] = matches(ti[cl != 0], cl[cl != 0], ti[g != 0], g[g != 0], tol)[0]
                key = {"site": s["site"], "unit": s["unit"], "cell": s["cell"], "policy": p.name, "family": p.family,
                       "cap": p.cap, "age_s": p.age, "duration_s": g80.DURATIONS[k], "freeze_samples": dur,
                       "recovery_samples": recover, "stratum": stratum}
                for b in np.unique(block):
                    rows.append({**key, "block": int(b), **{n: float(v[block == b].sum()) for n, v in per.items()}})
                if p.family == "cap" and stratum == "demand":
                    last = np.where(run0 <= p.cap, c0 + np.minimum(p.cap - run0, dur), c0 - (run0 - p.cap)).astype(int)
                    deadline = tt[np.arange(m), np.maximum(last, 0)] + p.age
                    fresh = (run0 == 1) & (want != 0) & (clean_demand[:, c0 - 1] != want)
                    safe = fresh & (deadline < tt[:, c0] + p.persistence)
                    cmd = got[:, fz] != 0
                    new, held = (cmd & (age[:, fz] == 0)).any(axis=1), (cmd & (age[:, fz] > 0)).any(axis=1)
                    other = fresh & ~safe
                    split.append({**key, "rule_cases": int(safe.sum()), "rule_with_request": int((safe & (new | held)).sum()),
                                  "other_cases": int(other.sum()), "other_with_request": int((other & (new | held)).sum()),
                                  "new_only": int((other & new & ~held).sum()), "held_only": int((other & held & ~new).sum()),
                                  "both": int((other & new & held).sum()),
                                  "requests_new": int((cmd & (age[:, fz] == 0))[other].sum()),
                                  "requests_held": int((cmd & (age[:, fz] > 0))[other].sum())})
    return rows, split


def main():
    smoke = "--smoke" in sys.argv
    out = g80.ROOT / ("results/run_logs/theory_v2_followup_smoke" if smoke else "results/theory_v2_followup")
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(g80.SEED)
    field, inj, split, co2 = [], [], [], []
    for s in (g80.smoke_series() if smoke else g77.series()):
        if s["site"] == "raw" or s["rule"] is None:
            continue
        step = float(np.median(np.diff(s["times"])))
        pol, caps = policies(s, step), g80.fit_caps(s)
        field += field_rows(s, pol, caps, step)
        a, b = injection_rows(s, pol, caps, step, rng)
        inj, split = inj + a, split + b
        if s["site"] == "S0" and s["channel"] == "CO2":
            rule = dict(s["rule"], range=(CO2_LOWER, s["rule"]["range"][1]))
            alt = dict(s, rule=rule, flags=ms.flags(s["x"], *rule["range"]))
            co2 = field_rows(alt, pol, g80.fit_caps(alt), step, variant="lower limit 400 ppm")
        print(s["unit"], s["channel"], flush=True)
    field, inj, split = pd.DataFrame(field), pd.DataFrame(inj), pd.DataFrame(split)
    summary = {"rule_cases": int(split.rule_cases.sum()), "rule_with_request": int(split.rule_with_request.sum()),
               "other_cases": int(split.other_cases.sum()), "other_with_request": int(split.other_with_request.sum()),
               "new_only": int(split.new_only.sum()), "held_only": int(split.held_only.sum()), "both": int(split.both.sum())}
    if not smoke:  # the frozen run must be reproduced before anything new is read
        frozen = json.loads((g80.ROOT / "results/theory_v2/summary.json").read_text())
        assert summary["rule_cases"] == frozen["h2_rule_cases"], summary
        assert summary["other_cases"] == frozen["h2_complement_cases"], summary
        assert summary["other_with_request"] == frozen["h2_complement_with_commands"], summary
        old = pd.read_csv(g80.ROOT / "results/theory_v2/f1_field.csv").set_index(["unit", "cell", "policy"])
        new = field.set_index(["unit", "cell", "policy"]).loc[old.index]
        assert (new.commands_in_windows == old.commands_in_windows).all()
        assert (new.matched_4 == old.matched_outside).all()
    for name, table in (("x1_split", split), ("x2_injection", inj), ("x3_field", field), ("x4_co2_lower_limit", pd.DataFrame(co2))):
        table.to_csv(out / f"{name}.csv", index=False, float_format="%.6g")
    (out / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
