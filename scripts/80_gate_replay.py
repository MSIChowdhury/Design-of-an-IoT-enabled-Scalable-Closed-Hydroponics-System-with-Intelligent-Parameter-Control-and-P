"""Controller-output replay on fixed windows and injected freezes (frozen: docs/theory/PROTOCOL_V2.md).

F1 field replay on windows fixed by the raw record, F2 injected freezes scored
against the timers policy on the clean segment, F3 deterministic and randomized
frontiers, F4 rolling transfer, F5 sampling statistics and inventory, F6 one
annotated trace. Reads the same series as scripts/77. Run once in Docker with
PYTHONPATH=/workspace:/workspace/src; `--smoke` uses synthetic records only.
"""
from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from aasvr import gate_theory as gt
from aasvr.reanalysis import Timing

g77 = importlib.import_module("scripts.77_gate_theory")
ms = importlib.import_module("scripts.74_multisite_audit")

ROOT = Path(__file__).resolve().parents[1]
SEED = 20261220
CAPS, AGE_STEPS = (1, 2, 3, 4, 8, 16, 64), (0, 1, 2, 4)
LATCH_CAPS, LATCH_RESET = (2, 4, 8, 16), 3
QUANTILES = (0.5, 0.9, 0.99, 1.0)
LOCKOUT_FRACTION = 0.5
BUDGETS = {"S0": (1, 2), "S1": (10, 50, 200)}
INTERLOCKS = (3, 15)
DURATIONS = (60.0, 300.0, 1800.0)
CONTEXT, N_DEMAND, N_UNIFORM, TOL_STEPS, BLOCKS = 128, 150, 300, 4, 5
TRACE_POLICIES = ("timers", "bound", "cap4_age4", "cap2_age0")
KEYS = ("cap", "age", "persistence", "check_range", "reject_bound", "latch_reset", "lockout", "budget", "interlock")


def policies(s, step):
    tm, low = s["timing"], s["rule"]["low"]
    base = dict(cap=np.inf, age=tm.max_age, persistence=tm.persistence, check_range=1, reject_bound=0,
                latch_reset=0, lockout=-np.inf, budget=np.inf, interlock=np.inf, quantile=np.nan)
    rows = [dict(base, name="naive", family="naive", persistence=0.0, check_range=0),
            dict(base, name="timers", family="timers"), dict(base, name="bound", family="bound", reject_bound=1)]
    rows += [dict(base, name=f"cap{c}_age{k}", family="cap", cap=c, age=k * step, reject_bound=1)
             for c in CAPS for k in AGE_STEPS]
    rows += [dict(base, name=f"latch{c}", family="latch", cap=c, age=0.0, reject_bound=1, latch_reset=LATCH_RESET)
             for c in LATCH_CAPS]
    rows += [dict(base, name=f"vcap{q}_age{k}", family="value_cap", quantile=q, age=k * step, reject_bound=1)
             for q in QUANTILES for k in (0, 4)]
    if s["channel"] == "EC" and np.isfinite(low):
        rows.append(dict(base, name="lockout", family="lockout", lockout=LOCKOUT_FRACTION * low))
    rows += [dict(base, name=f"budget{b}", family="budget", budget=b) for b in BUDGETS[s["site"]]]
    rows += [dict(base, name=f"interlock{n}", family="interlock", interlock=n) for n in INTERLOCKS]
    return pd.DataFrame(rows)


def simulate(s, pol, t, y, caps):
    """One row of `y` per row of `pol`; value-cap rows look their cap up from the reading."""
    rule, tm = s["rule"], s["timing"]
    cap = np.repeat(pol.cap.to_numpy(dtype=float)[:, None], y.shape[1], axis=1)
    for q in QUANTILES:
        rows = np.flatnonzero(pol["quantile"].to_numpy() == q)
        if len(rows):
            cap[rows] = gt.lookup_caps(y[rows], *caps[q])
    return gt.supervise(t, y, low=rule["low"], high=rule["high"], directions=rule["direction"],
                        physical=rule["range"], cooldown=tm.cooldown, max_gap=tm.max_gap, cap=cap,
                        **{k: pol[k].to_numpy(dtype=float) for k in KEYS if k != "cap"})


def score(ref_t, ref_d, got_t, got_d, tol):
    """Matched, extra, missed, wrong-direction counts and summed delay, per direction."""
    matched, delay = 0, 0.0
    for d in (1, -1):
        m, delays = gt.match_commands(ref_t[ref_d == d], got_t[got_d == d], tol)
        matched, delay = matched + m, delay + float(np.sum(delays))
    extra, missed = len(got_t) - matched, len(ref_t) - matched
    wrong = 0
    if extra and len(ref_t):
        for d in (1, -1):
            other = ref_t[ref_d == -d]
            g = got_t[got_d == d]
            if len(other) and len(g):
                near = np.searchsorted(other, g)
                gap = np.minimum(np.abs(g - other[np.clip(near, 0, len(other) - 1)]),
                                 np.abs(g - other[np.clip(near - 1, 0, len(other) - 1)]))
                wrong += int((gap <= tol).sum())
    return matched, extra, missed, min(wrong, extra), delay


def split_index(t):
    return int(np.searchsorted(t, t[0] + g77.SPLIT * (t[-1] - t[0])))


def fit_caps(s):
    t, x, f = s["times"], s["x"], s["flags"]
    cut = split_index(t)
    v = np.where(f["in_range"] & ~f["flagged"], x, np.nan)[:cut]
    return {q: gt.value_caps(v, t[:cut], s["timing"].max_gap, q) for q in QUANTILES}


def field_rows(s, pol, caps, step):
    """F1: commands on windows fixed by the raw record, per policy."""
    t, x, f, tm = s["times"], s["x"], s["flags"], s["timing"]
    recovery = tm.persistence + tm.max_age + step
    last_flag = np.maximum.accumulate(np.where(f["flagged"], t, -np.inf))
    window = t - last_flag <= recovery
    out = simulate(s, pol, t, np.tile(x, (len(pol), 1)), caps)
    act = out["actions"]
    src = np.maximum.accumulate(np.where(out["accepted"], np.arange(len(x)), -1), axis=1)
    src_flag = f["flagged"][np.maximum(src, 0)] & (src >= 0)
    unflagged = f["in_range"] & ~f["flagged"]
    late = np.arange(len(x)) >= split_index(t)
    ref = act[(pol.name == "timers").to_numpy()][0]
    ref_out = (ref != 0) & ~window
    rows = []
    for i, p in enumerate(pol.itertuples(index=False)):
        a = act[i] != 0
        got_out = a & ~window
        matched, extra, _, _, delay = score(t[ref_out], ref[ref_out], t[got_out], act[i][got_out], TOL_STEPS * step)
        rows.append({"site": s["site"], "unit": s["unit"], "cell": s["cell"], "policy": p.name, "family": p.family,
                     "cap": p.cap, "age_s": p.age, "quantile": p.quantile, "samples": len(x),
                     "window_samples": int(window.sum()), "flagged_samples": int(f["flagged"].sum()),
                     "commands": int(a.sum()), "commands_in_windows": int((a & window).sum()),
                     "in_windows_source_flagged": int((a & window & src_flag[i]).sum()),
                     "in_windows_source_held_unflagged": int((a & window & ~src_flag[i] & (out["age"][i] > 0)).sum()),
                     "commands_outside": int(got_out.sum()), "reference_outside": int(ref_out.sum()),
                     "matched_outside": matched, "extra_outside": extra, "delay_sum_outside": delay,
                     "unflagged": int(unflagged.sum()), "unflagged_refused": int((unflagged & ~out["accepted"][i]).sum()),
                     "unflagged_late": int((unflagged & late).sum()),
                     "unflagged_refused_late": int((unflagged & late & ~out["accepted"][i]).sum())})
    if "logged" in s:
        naive = act[(pol.name == "naive").to_numpy()][0] != 0
        for row in rows:
            row.update(logged=int(s["logged"].sum()), logged_in_windows=int((s["logged"] & window).sum()),
                       naive_equals_logged=float((naive == s["logged"]).mean()))
    return rows


def segments(s, step, rng):
    """Onsets in the last 60 % whose whole segment is unflagged, in range and gap-free."""
    t, x, f, tm, rule = s["times"], s["x"], s["flags"], s["timing"], s["rule"]
    freeze = [int(np.ceil(d / step)) for d in DURATIONS]
    recover = int(np.ceil(max(tm.cooldown, 8 * step) / step))
    length = CONTEXT + max(freeze) + recover
    good = f["in_range"] & ~f["flagged"] & np.isfinite(x)
    good[1:] &= np.diff(t) <= tm.max_gap
    total = np.r_[0, np.cumsum(good)]
    first = np.flatnonzero(total[length:] - total[:-length] == length)
    first = first[first >= split_index(t)]
    tau = first + CONTEXT - 1
    d = np.where(x[tau] < rule["low"], 1, np.where(x[tau] > rule["high"], -1, 0))
    demanding = tau[np.isin(d, rule["direction"]) & (d != 0)]
    picks = {"demand": np.sort(rng.choice(demanding, min(N_DEMAND, len(demanding)), replace=False)),
             "uniform": np.sort(rng.choice(tau, min(N_UNIFORM, len(tau)), replace=False))}
    return picks, freeze, recover, length


def injection_rows(s, pol, caps, step, rng):
    """F2 and the checks of H1 and H2."""
    t, x, rule = s["times"], s["x"], s["rule"]
    picks, freeze, recover, length = segments(s, step, rng)
    tol, c0, rows = TOL_STEPS * step, CONTEXT - 1, []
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
        # run length at the onset inside the segment: samples since the last different reading
        run0 = np.where(differs.any(axis=1), np.argmax(differs[:, ::-1], axis=1), CONTEXT)
        want = np.where(clean[:, c0] < rule["low"], 1, np.where(clean[:, c0] > rule["high"], -1, 0))
        results = {}
        for p in pol.itertuples(index=False):
            one = pd.DataFrame([p._asdict()] * len(y))
            results[p.name] = simulate(s, one, times, y, caps)
        ref = results["timers"]["actions"][:m]
        for p in pol.itertuples(index=False):
            out = results[p.name]
            act, clean_act, clean_demand = out["actions"], out["actions"][:m], out["demand"][:m]
            for k, dur in enumerate(freeze):
                got, acc = act[(k + 1) * m:(k + 2) * m], out["accepted"][(k + 1) * m:(k + 2) * m]
                win = slice(CONTEXT, CONTEXT + dur + recover)
                fz = slice(CONTEXT, CONTEXT + dur)
                agg = dict.fromkeys(("matched", "extra", "missed", "wrong", "delay_sum", "segments_extra",
                                     "clean_matched", "clean_extra", "clean_missed"), 0.0)
                for i in range(m):
                    r, g, cl = ref[i, win], got[i, win], clean_act[i, win]
                    if r.any() or g.any():
                        a = score(tt[i, win][r != 0], r[r != 0], tt[i, win][g != 0], g[g != 0], tol)
                        for name, value in zip(("matched", "extra", "missed", "wrong", "delay_sum"), a):
                            agg[name] += value
                        agg["segments_extra"] += a[1] > 0
                    if r.any() or cl.any():
                        a = score(tt[i, win][r != 0], r[r != 0], tt[i, win][cl != 0], cl[cl != 0], tol)
                        for name, value in zip(("clean_matched", "clean_extra", "clean_missed"), a[:3]):
                            agg[name] += value
                in_freeze = (got[:, fz] != 0).sum(axis=1)
                row = {"site": s["site"], "unit": s["unit"], "cell": s["cell"], "policy": p.name, "family": p.family,
                       "cap": p.cap, "age_s": p.age, "quantile": p.quantile, "duration_s": DURATIONS[k],
                       "freeze_samples": dur, "stratum": stratum, "segments": m,
                       "reference_commands": int((ref[:, win] != 0).sum()), "commands": int((got[:, win] != 0).sum()),
                       "commands_in_freeze": int(in_freeze.sum()), "segments_freeze_command": int((in_freeze > 0).sum()),
                       "accepted_repeats": int(acc[:, fz].sum()), **agg}
                if p.family == "cap":
                    last = np.where(run0 <= p.cap, c0 + np.minimum(p.cap - run0, dur), c0 - (run0 - p.cap)).astype(int)
                    deadline = tt[np.arange(m), np.maximum(last, 0)] + p.age
                    row["after_deadline"] = int(((got[:, fz] != 0) & (tt[:, fz] > deadline[:, None])).sum())
                    fresh = (run0 == 1) & (want != 0) & (clean_demand[:, c0 - 1] != want) & (stratum == "demand")
                    safe = fresh & (deadline < tt[:, c0] + p.persistence)
                    row.update(rule_cases=int(safe.sum()), rule_violations=int((safe & (in_freeze > 0)).sum()),
                               norule_cases=int((fresh & ~safe).sum()),
                               norule_with_commands=int((fresh & ~safe & (in_freeze > 0)).sum()))
                rows.append(row)
    return rows


def frontier_rows(cell, parts):
    """F3: run cap, randomized frontier and deterministic optimum for 30-sample freezes."""
    lengths = np.concatenate([p["all"] for p in parts])
    loss, capped = gt.cap_frontier(lengths, g77.CAPS, duration=g77.DURATION)
    return pd.DataFrame({"cell": cell, "cap": g77.CAPS, "loss": loss, "accepted_cap": capped,
                         "accepted_randomized": gt.frontier_at(loss, lengths, g77.DURATION),
                         "accepted_deterministic": gt.knapsack_frontier(lengths, g77.DURATION, loss)})


def rolling_rows(cell, group):
    """F4: healthy loss of block i against block i + 1, pooled over the units of a cell."""
    blocks = [[] for _ in range(BLOCKS)]
    for s in group:
        t, f = s["times"], s["flags"]
        v = np.where(f["in_range"] & ~f["flagged"], s["x"], np.nan)
        edges = np.searchsorted(t, np.linspace(t[0], t[-1], BLOCKS + 1))
        edges[-1] = len(t)
        for b in range(BLOCKS):
            part = slice(edges[b], edges[b + 1])
            blocks[b].append(gt.run_lengths(v[part], t[part], s["timing"].max_gap))
    loss = [gt.cap_frontier(np.concatenate(b), g77.PREDICT_CAPS)[0] if sum(map(len, b)) else
            np.full(len(g77.PREDICT_CAPS), np.nan) for b in blocks]
    return [{"cell": cell, "from_block": b + 1, "cap": int(cap), "loss_from": float(loss[b][j]),
             "loss_to": float(loss[b + 1][j]), "abs_error": float(abs(loss[b][j] - loss[b + 1][j]))}
            for b in range(BLOCKS - 1) for j, cap in enumerate(g77.PREDICT_CAPS)]


def sampling_row(s):
    t = s["times"]
    dt = np.diff(t)
    gap = s["timing"].max_gap
    q = np.quantile(dt, [0.05, 0.25, 0.5, 0.75, 0.95, 0.99])
    return {"site": s["site"], "unit": s["unit"], "samples": len(t), "elapsed_days": (t[-1] - t[0]) / 86400,
            "interval_p05": q[0], "interval_p25": q[1], "interval_median": q[2], "interval_p75": q[3],
            "interval_p95": q[4], "interval_p99": q[5], "gaps_over_max_gap": int((dt > gap).sum()),
            "max_gap_s": gap, "time_in_gaps_share": float(dt[dt > gap].sum() / (t[-1] - t[0])),
            "longest_gap_s": float(dt.max()), "slots_at_median_interval": (t[-1] - t[0]) / q[2]}


def inventory_row(s):
    x, f = s["x"], s["flags"]
    levels = np.unique(x[f["in_range"] & ~f["flagged"]])
    rule = s["rule"]
    return {"site": s["site"], "unit": s["unit"], "cell": s["cell"], "channel": s["channel"], "samples": len(x),
            "missing": int(f["missing"].sum()), "out_of_range": int(f["out_of_range"].sum()),
            "bound": int(f["bound"].sum()), "spike": int(f["spike"].sum()),
            "resolution": float(np.diff(levels).min()) if len(levels) > 1 else np.nan, "levels": len(levels),
            "has_rule": rule is not None, "low": rule["low"] if rule else np.nan,
            "high": rule["high"] if rule else np.nan, "directions": str(rule["direction"]) if rule else "",
            "range_low": rule["range"][0] if rule else np.nan, "range_high": rule["range"][1] if rule else np.nan}


def trace_rows(s, pol, caps):
    """F6: the longest flagged run of this series with the replay of a few policies around it."""
    t, x, f = s["times"], s["x"], s["flags"]
    edge = np.flatnonzero(np.diff(np.r_[0, f["flagged"].astype(int), 0]))
    start, stop = edge[::2], edge[1::2] - 1
    if not len(start):
        return 0.0, pd.DataFrame()
    k = int(np.argmax(t[stop] - t[start]))
    part = slice(max(start[k] - 90, 0), min(stop[k] + 90, len(x)))
    chosen = pol[pol.name.isin(TRACE_POLICIES)].reset_index(drop=True)
    out = simulate(s, chosen, t[part], np.tile(x[part], (len(chosen), 1)), caps)
    frame = pd.DataFrame({"unit": s["unit"], "time_s": t[part] - t[start[k]], "reading": x[part],
                          "flagged": f["flagged"][part], "logged": s["logged"][part] if "logged" in s else False})
    for i, name in enumerate(chosen.name):
        frame[f"{name}_accepted"] = out["accepted"][i]
        frame[f"{name}_age"] = out["age"][i]
        frame[f"{name}_demand"] = out["demand"][i]
        frame[f"{name}_command"] = out["actions"][i]
    return float(t[stop[k]] - t[start[k]]), frame


def smoke_series():
    rng = np.random.default_rng(1)
    for site, step, timing, rule in (
            ("S0", 16.0, Timing(), dict(low=5.8, high=6.5, direction=(1, -1), range=(0.0, 14.0))),
            ("S1", 10.0, None, dict(low=1100.0, high=np.inf, direction=(1,), range=(0.0, 200000.0)))):
        n = 6000
        t = np.cumsum(np.full(n, step))
        level = 6.2 if site == "S0" else 1150.0
        scale, digits = (0.4, 1) if site == "S0" else (80.0, -1)
        z = np.zeros(n)
        for i in range(1, n):
            z[i] = 0.995 * z[i - 1] + rng.normal(0, 0.1)
        x = np.round(level + scale * z, digits)
        x[2000:2100] = 0.0
        x[rng.random(n) < 0.002] = rule["range"][1] * 2
        timing = timing or ms.site_timing(t)[1]
        channel = "pH" if site == "S0" else "EC"
        s = dict(site=site, unit=f"{site} smoke", cell=f"{site} T3 {channel}", channel=channel, times=t, x=x,
                 flags=ms.flags(x, *rule["range"]), timing=timing, rule=rule)
        if site == "S1":
            s["logged"] = x < rule["low"]
        yield s


def summarize(field, inj):
    cap = inj[inj.family == "cap"]
    h3 = []
    late = field.groupby(["cell", "policy"], sort=False)[["unflagged_late", "unflagged_refused_late"]].sum()
    late = (late.unflagged_refused_late / late.unflagged_late).rename("loss")
    long = inj[(inj.stratum == "uniform") & (inj.duration_s == DURATIONS[-1])]
    acc = long.groupby(["cell", "policy"], sort=False)[["accepted_repeats", "segments"]].sum()
    acc = (acc.accepted_repeats / acc.segments).rename("accepted")
    both = pd.concat([late, acc], axis=1).dropna().reset_index()
    for cell, g in both.groupby("cell", sort=False):
        curve = g[g.policy.isin(["bound"] + [f"cap{c}_age0" for c in CAPS])].sort_values(["loss", "accepted"])
        v = g[g.policy == "vcap0.99_age0"].iloc[0]
        at = float(np.interp(v.loss, curve.loss, curve.accepted))
        h3.append({"cell": cell, "value_cap_loss": float(v.loss), "value_cap_accepted": float(v.accepted),
                   "global_cap_accepted_at_same_loss": at, "improves": bool(v.accepted <= at - 1)})
    h3 = pd.DataFrame(h3)
    return h3, {
        "protocol": "docs/theory/PROTOCOL_V2.md",
        "h1_after_deadline_commands": int(cap.after_deadline.sum()), "h1_met": bool(cap.after_deadline.sum() == 0),
        "h2_rule_cases": int(cap.rule_cases.sum()), "h2_rule_violations": int(cap.rule_violations.sum()),
        "h2_met": bool(cap.rule_violations.sum() == 0 and cap.rule_cases.sum() >= 100),
        "h2_complement_cases": int(cap.norule_cases.sum()),
        "h2_complement_with_commands": int(cap.norule_with_commands.sum()),
        "h3_cells": int(len(h3)), "h3_cells_improved": int(h3.improves.sum()),
        "h3_met": bool(h3.improves.sum() >= 7)}


def main():
    smoke = "--smoke" in sys.argv
    out = ROOT / ("results/run_logs/theory_v2_smoke" if smoke else "results/theory_v2")
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    field, inj, parts, groups, sampling, inventory, trace = [], [], {}, {}, [], [], (0.0, pd.DataFrame())
    seen = set()
    for s in (smoke_series() if smoke else g77.series()):
        if s["site"] == "raw":
            continue
        parts.setdefault(s["cell"], []).append(g77.healthy_parts(s))
        groups.setdefault(s["cell"], []).append(s)
        inventory.append(inventory_row(s))
        key = (s["site"], s.get("trial", s["unit"]))
        if key not in seen:
            seen.add(key)
            sampling.append(sampling_row(s))
        if s["rule"] is None:
            continue
        step = float(np.median(np.diff(s["times"])))
        pol, caps = policies(s, step), fit_caps(s)
        field += field_rows(s, pol, caps, step)
        inj += injection_rows(s, pol, caps, step, rng)
        if s["cell"].endswith("T3 EC"):
            candidate = trace_rows(s, pol, caps)
            trace = max(trace, candidate, key=lambda c: c[0])
        print(s["unit"], s["channel"], flush=True)
    field, inj = pd.DataFrame(field), pd.DataFrame(inj)
    h3, summary = summarize(field, inj)
    summary["f6_trace_seconds"] = trace[0]
    tables = {"f1_field": field, "f2_injection": inj, "h3_value_cap": h3,
              "f3_frontier": pd.concat([frontier_rows(c, p) for c, p in parts.items()], ignore_index=True),
              "f4_rolling": pd.DataFrame([r for c, g in groups.items() for r in rolling_rows(c, g)]),
              "f5_sampling": pd.DataFrame(sampling), "f5_inventory": pd.DataFrame(inventory), "f6_trace": trace[1]}
    for name, table in tables.items():
        table.to_csv(out / f"{name}.csv", index=False, float_format="%.6g")
    (out / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
