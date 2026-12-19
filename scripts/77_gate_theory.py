"""Measured-log checks of the gating propositions (frozen: docs/theory/PROTOCOL.md).

E1/E2 command bound and episode durations, E3 run-cap frontier and its
out-of-sample prediction, E4 dose budget, E5 excitation sizes, E6 context
gates against the frontier. Flags, parsers, rules and timing are reused from
scripts/68, 74 and 76. Run once in Docker with PYTHONPATH=/workspace:/workspace/src.
"""
from __future__ import annotations

import importlib
import json
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

from aasvr import gate_theory as gt
from aasvr.config import load_aasvr_config, load_yaml
from aasvr.reanalysis import Timing, authorize, directions, hold_estimate

ms = importlib.import_module("scripts.74_multisite_audit")
idn = importlib.import_module("scripts.76_ec_identification")
audit = importlib.import_module("scripts.68_deployment_audit")

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/theory"
SEED = 20261219
CAPS = 2 ** np.arange(13)
PREDICT_CAPS = (2, 4, 8, 16, 32, 64)
SPLIT = 0.4
DURATION, ONSETS, CONTEXT = 30, 2000, 512
BUDGETS = (1, 2, 5, 10, 20, 50, 100, 200)
BUDGET_WINDOW = 3600.0
ML_PER_REQUEST = 1.5


def series():
    """Yield dicts: site, unit, channel, times, x, flags, and the control rule when known."""
    cfg = load_yaml(audit.CONFIG)
    base = load_aasvr_config(ROOT / "configs/methods/aasvr.yaml")
    frame = pd.read_parquet(audit.SOURCE).sort_values("timestamp").reset_index(drop=True)
    times = frame.timestamp.astype("int64").to_numpy() / 1e9
    timing = Timing(persistence=audit.PERSISTENCE, cooldown=cfg["cooldown_seconds"],
                    max_gap=cfg["max_gap_seconds"], max_age=64.0)
    for s in base.sensors:
        if s.name in cfg["sensors"]:
            x = frame[s.name].to_numpy(dtype=float)
            low, high = cfg["setpoints"][s.name]
            yield dict(site="S0", unit="S0", cell=f"S0 {s.name}", channel=s.name, times=times, x=x,
                       flags=ms.flags(x, s.physical_min, s.physical_max), timing=timing,
                       rule=dict(low=low, high=high, direction=audit.ACTIONABLE[s.name],
                                 range=(s.physical_min, s.physical_max)))
    raw = {}
    for folder in sorted((ms.RAW / "pompeo/repo/Low-Cost Sensor Data").iterdir()):
        trial = folder.name.split()[0]
        frame = ms.read_s1_trial(folder)[0]
        raw[trial] = frame
        if frame.empty:
            continue
        times = frame.timestamp.astype("int64").to_numpy() / 1e9
        for channel, rule in ms.S1_RULE.items():
            for line in range(1, 5):
                if f"{channel}_LNS_{line}" not in frame:
                    continue
                x = frame[f"{channel}_LNS_{line}"].to_numpy(dtype=float)
                dose = np.nan_to_num(frame[ms.S1_DOSE[channel].format(k=line)].to_numpy(dtype=float)) > 0
                yield dict(site="S1", unit=f"S1 {trial} line {line}", cell=f"S1 {trial} {channel}", channel=channel,
                           trial=trial, times=times, x=x, flags=ms.flags(x, *rule["range"]),
                           timing=ms.site_timing(times)[1], rule=rule, logged=dose)
    for path in sorted((ms.RAW / "agc2/x").glob("*/GreenhouseClimate.csv")):
        frame = pd.read_csv(path, low_memory=False)
        frame["timestamp"] = pd.to_datetime(pd.to_numeric(frame["%time"], errors="coerce"), unit="D",
                                            origin="1899-12-30")
        frame = frame.dropna(subset=["timestamp"]).sort_values("timestamp").reset_index(drop=True)
        x = pd.to_numeric(frame["CO2air"], errors="coerce").to_numpy(dtype=float)
        times = frame.timestamp.astype("int64").to_numpy() / 1e9
        yield dict(site="S2", unit=f"S2 {path.parent.name}", cell="S2 CO2", channel="CO2", times=times, x=x,
                   flags=ms.flags(x, *ms.S2_RANGE), timing=ms.site_timing(times)[1], rule=None)
    yield dict(site="raw", raw=raw)


def bound_rows(s):
    """E1/E2: per-episode bound against replayed commands for the three arms."""
    f, t, x, timing, rule = s["flags"], s["times"], s["x"], s["timing"], s["rule"]
    arms = {"naive": (np.isfinite(x), 0.0), "range+persistence": (f["in_range"], timing.persistence),
            "range+persistence+bound": (f["in_range"] & ~f["bound"], timing.persistence)}
    rows = []
    for arm, (accepted, persistence) in arms.items():
        tm = replace(timing, persistence=persistence)
        estimate, age = hold_estimate(t, x, accepted, max_gap=tm.max_gap)
        eligible = age <= tm.max_age
        d = directions(estimate, rule["low"], rule["high"])
        d = np.where(np.isin(d, rule["direction"]) & eligible, d, 0)
        actions = authorize(t, estimate, eligible, rule["low"], rule["high"], tm,
                            allowed_directions=rule["direction"])
        source = np.maximum.accumulate(np.where(accepted, np.arange(len(x)), -1))
        src_flag = f["flagged"][np.maximum(source, 0)] & (source >= 0)
        since = gt.demand_runs(t, d, tm.max_gap)
        first, last = gt.episodes(src_flag & (d != 0), since)
        acted = np.r_[0, np.cumsum(actions != 0)]
        rows.append(pd.DataFrame({
            "site": s["site"], "unit": s["unit"], "cell": s["cell"], "arm": arm,
            "persistence_s": persistence, "cooldown_s": tm.cooldown,
            "duration_s": t[last] - t[first], "samples": last - first + 1,
            "fault_initiated": since[first] == t[first],
            "bound": gt.command_bound(t, first, last, since, persistence, tm.cooldown),
            "commands": acted[last + 1] - acted[first]}))
    return rows


def healthy_parts(s):
    """Healthy readings (NaN elsewhere) split at 40 % of the time span."""
    t, f = s["times"], s["flags"]
    v = np.where(f["in_range"] & ~f["flagged"], s["x"], np.nan)
    cut = t < t[0] + SPLIT * (t[-1] - t[0])
    gap = s["timing"].max_gap
    return {"all": gt.run_lengths(v, t, gap), "dev": gt.run_lengths(v[cut], t[cut], gap),
            "eval": gt.run_lengths(v[~cut], t[~cut], gap), "eval_values": v[~cut][np.isfinite(v[~cut])],
            "step": float(np.median(np.diff(t)))}


def frontier_rows(cell, parts):
    """E3 for one cell from pooled run lengths."""
    lengths = {k: np.concatenate([p[k] for p in parts]) for k in ("all", "dev", "eval")}
    step = float(np.median([p["step"] for p in parts]))
    loss, perm = gt.cap_frontier(lengths["all"], CAPS)
    _, fin = gt.cap_frontier(lengths["all"], CAPS, duration=DURATION)
    exact = gt.frontier_at(loss, lengths["all"], DURATION)
    loss_dev = gt.cap_frontier(lengths["dev"], CAPS)[0]
    loss_eval = gt.cap_frontier(lengths["eval"], CAPS)[0]
    return pd.DataFrame({"cell": cell, "step_s": step, "healthy_samples": int(lengths["all"].sum()),
                         "median_run": float(np.median(lengths["all"])),
                         "p99_run": float(np.percentile(lengths["all"], 99)),
                         "max_run": int(lengths["all"].max()), "cap": CAPS, "cap_s": CAPS * step,
                         "loss": loss, "accepted_permanent": perm, "accepted_permanent_s": perm * step,
                         "accepted_d30": fin, "exact_d30": exact, "cap_minus_exact_d30": fin - exact,
                         "loss_predicted": loss_dev, "loss_heldout": loss_eval,
                         "abs_error": np.abs(loss_dev - loss_eval)})


def loss_at_seconds(lengths, step, seconds):
    return float(gt.cap_frontier(lengths, [max(int(round(seconds / step)), 1)])[0][0])


def budget_rows(s):
    """E4: tumbling one-hour budgets on logged EC requests."""
    logged, flagged, t = s["logged"], s["flags"]["flagged"], s["times"]
    rows = []
    for budget in BUDGETS:
        kept = gt.budget_filter(t, logged, BUDGET_WINDOW, budget)
        rows.append({"trial": s["trial"], "unit": s["unit"], "budget_per_hour": budget,
                     "clean_requests": int((logged & ~flagged).sum()), "clean_kept": int((kept & ~flagged).sum()),
                     "flagged_requests": int((logged & flagged).sum()), "flagged_kept": int((kept & flagged).sum())})
    return rows


def excitation_rows(raw):
    """E5: burst sizes from the fitted gains, and u/h on the held-out cells."""
    params = pd.read_csv(ms.OUT / "identification_params_EC.csv").set_index("line")
    valid = pd.read_csv(ms.OUT / "identification_validation_EC.csv")
    rows = []
    for r in valid.itertuples():
        p = params.loc[r.line]
        estimable = p.a_ci_low > 0
        b = idn.bins(raw[r.trial], "EC", r.line)
        d = int(p.delay_min)
        ks = idn.starts(b, d, r.horizon_min)
        doses = np.array([b["N"][np.arange(k, k + r.horizon_min) - d].sum() for k in ks])
        u = abs(p.a_gain_per_request) * float(np.sqrt(np.mean(doses**2))) if len(ks) else np.nan
        ratio = u / r.rmse_hold
        burst = gt.burst_required(p.a_gain_per_request, r.rmse_hold) if estimable else np.nan
        rows.append({"line": r.line, "trial": r.trial, "horizon_min": r.horizon_min, "gain": p.a_gain_per_request,
                     "gain_ci_low": p.a_ci_low, "gain_ci_high": p.a_ci_high, "hold_rmse": r.rmse_hold,
                     "rms_requests_in_horizon": float(np.sqrt(np.mean(doses**2))) if len(ks) else np.nan,
                     "u_over_h": ratio, "sim_over_hold": r.rmse_sim / r.rmse_hold,
                     "regime": "below identifiability ratio" if ratio < 0.6 else
                               "gain inconsistent with data" if ratio > 1 else "identifiable in principle",
                     "burst_requests": burst, "burst_ml": burst * ML_PER_REQUEST,
                     "burst_ml_at_ci_low": gt.burst_required(p.a_ci_low, r.rmse_hold) * ML_PER_REQUEST
                     if estimable else np.nan})
    return rows


def context_rows(s, values, rng):
    """E6: window-range and change-count gates against the exact frontier on healthy held-out readings."""
    if len(values) < 4 * CONTEXT:
        return []
    onsets = rng.integers(CONTEXT, len(values) - DURATION, ONSETS)
    seg = gt.stuck_segments(values, onsets, DURATION, CONTEXT)
    lengths = gt.run_lengths(values)
    levels = np.unique(values)
    resolution = float(np.diff(levels).min()) if len(levels) > 1 else 0.0
    gates = [("range", w, k, lambda v, w=w, k=k: gt.gate_range(v, w, k * resolution))
             for w in (4, 8, 16, 32, 64, 128) for k in (0, 1, 2)]
    gates += [("changes", w, m, lambda v, w=w, m=m: gt.gate_changes(v, w, m))
              for w in (8, 16, 32, 64, 128, 256) for m in (2, 3, 5)]
    rows = []
    for name, window, par, gate in gates:
        loss = float(1 - gate(values).mean())
        accepted = float(gate(seg)[:, CONTEXT:].sum(axis=1).mean())
        best = float(gt.frontier_at(loss, lengths, DURATION))
        rows.append({"site": s["site"], "unit": s["unit"], "channel": s["channel"], "resolution": resolution,
                     "gate": name, "window": window, "parameter": par, "loss": loss, "accepted": accepted,
                     "frontier_accepted": best, "excess": accepted - best})
    return rows


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    episodes, budget, context, parts, raw = [], [], [], {}, None
    for s in series():
        if s["site"] == "raw":
            raw = s["raw"]
            continue
        p = healthy_parts(s)
        parts.setdefault(s["cell"], []).append(p)
        if s["rule"] is not None:
            episodes += bound_rows(s)
            context += context_rows(s, p["eval_values"], rng)
        if s["site"] == "S1" and s["channel"] == "EC":
            budget += budget_rows(s)
    ep = pd.concat(episodes, ignore_index=True)
    ep["violation"] = ep.commands > ep.bound
    ep["longer_than_site_persistence"] = ep.duration_s >= ep.groupby("cell").persistence_s.transform("max")
    e1 = ep.groupby(["cell", "arm"], sort=False).agg(
        episodes=("bound", "size"), violations=("violation", "sum"), commands=("commands", "sum"),
        bound=("bound", "sum"), fault_initiated_share=("fault_initiated", "mean"),
        duration_median_s=("duration_s", "median"), duration_p90_s=("duration_s", lambda d: d.quantile(0.9)),
        duration_max_s=("duration_s", "max"), flagged_samples=("samples", "sum")).reset_index()
    naive = ep[ep.arm == "naive"]
    e2 = naive.groupby("cell", sort=False).apply(lambda g: pd.Series({
        "episodes": len(g), "flagged_demand_samples": int(g.samples.sum()),
        "share_of_samples_in_long_episodes": g.samples[g.longer_than_site_persistence].sum() / g.samples.sum(),
        "share_of_episodes_long": g.longer_than_site_persistence.mean()})).reset_index()
    e3 = pd.concat([frontier_rows(cell, ps) for cell, ps in parts.items()], ignore_index=True)
    price = pd.DataFrame([{"cell": cell, "step_s": np.median([p["step"] for p in ps]),
                           **{f"loss_cap_{m}min": loss_at_seconds(np.concatenate([p["all"] for p in ps]),
                                                                  np.median([p["step"] for p in ps]), 60 * m)
                              for m in (1, 5, 30)}} for cell, ps in parts.items()])
    e4 = pd.DataFrame(budget).groupby(["trial", "budget_per_hour"], sort=False).sum(numeric_only=True).reset_index()
    e4["clean_retained"] = e4.clean_kept / e4.clean_requests
    e5 = pd.DataFrame(excitation_rows(raw))
    e6 = pd.DataFrame(context)
    tables = {"episodes": ep.drop(columns="unit"), "e1_command_bound": e1, "e2_persistence": e2,
              "e3_frontier": e3, "e3_price_of_liveness": price, "e4_budget": e4, "e5_excitation": e5,
              "e6_context_gates": e6}
    for name, table in tables.items():
        table.to_csv(OUT / f"{name}.csv", index=False, float_format="%.6g")
    pred = e3[e3.cap.isin(PREDICT_CAPS)]
    h30 = e5[e5.horizon_min == 30]
    s1_native = e1[e1.cell.str.startswith("S1")]
    summary = {
        "protocol": "docs/theory/PROTOCOL.md",
        "e1_violations": int(e1.violations.sum()), "e1_episodes": int(e1.episodes.sum()),
        "e1_s1_bound_equals_count": bool((s1_native.commands == s1_native.bound).all()),
        "e2_failed_cells_share_long": e2[e2.cell.isin([f"S1 T{i} EC" for i in (1, 2, 3)])]
        .set_index("cell").share_of_samples_in_long_episodes.to_dict(),
        "e3_pairs": int(len(pred)), "e3_pairs_within_0.05": int((pred.abs_error <= 0.05).sum()),
        "e3_criterion_met": bool((pred.abs_error <= 0.05).mean() >= 0.8),
        "e3_max_cap_minus_exact_d30": float(e3.cap_minus_exact_d30.max()),
        "e5_regimes_h30": h30.regime.value_counts().to_dict(),
        "e5_prediction_met": bool((h30.regime != "identifiable in principle").all()),
        "e6_pairs": int(len(e6)), "e6_share_below_frontier_by_1": float((e6.excess < -1).mean()),
        "e6_prediction_met": bool((e6.excess < -1).mean() <= 0.05), "e6_min_excess": float(e6.excess.min())}
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2))
    pd.set_option("display.width", 250, "display.max_rows", 400, "display.max_columns", 40)
    for name in ("e1_command_bound", "e2_persistence", "e3_price_of_liveness", "e4_budget", "e5_excitation"):
        print(f"\n== {name}\n{tables[name].to_string(index=False)}")
    print("\n== e3 out-of-sample\n", pred[["cell", "cap", "loss_predicted", "loss_heldout", "abs_error"]].to_string(index=False))
    print("\n== e6 worst\n", e6.sort_values("excess").head(15).to_string(index=False))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
