"""Figures and LaTeX tables for the controller-output replay (scripts/80).

Reads results/theory_v2/*.csv and results/theory/*.csv only. Writes figures to
Paper Files/figure/theory, table fragments to Paper Files/tables_theory and
the derived numbers quoted in the manuscript to results/theory_v2/posthoc.json.
Run in Docker.
"""
from __future__ import annotations

import importlib
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

rep = importlib.import_module("scripts.79_gate_theory_report")
SRC, OLD = rep.ROOT / "results/theory_v2", rep.ROOT / "results/theory"
BLUE, ORANGE, AQUA, INK, MUTED, PURPLE = rep.BLUE, rep.ORANGE, rep.AQUA, rep.INK, rep.MUTED, rep.PURPLE
GROUPS = {"S0 pH": "Our system pH", "S0 EC": "Our system EC", "S0 CO2": "Our system CO\\textsubscript{2}",
          "S0 Water_Temp": "Our system water temp.", "S1 EC": "Chamber EC"}
POLICIES = {"timers": "Timers only", "cap2_age0": "Cap 2, $A = 0$", "cap4_age4": "Cap 4, $A = 4\\Delta$",
            "vcap0.99_age0": "Value cap, $A = 0$"}
FIELD = {"naive": "Naive", "timers": "Timers only", "bound": "Bound rejection", "cap2_age0": "Cap 2, $A = 0$",
         "vcap0.99_age4": "Value cap, $A = 4\\Delta$", "lockout": "Low-EC lockout", "interlock15": "Interlock, 15 doses"}
FIELD_CELLS = {"S0 pH": "Our system pH", "S0 CO2": "Our system CO\\textsubscript{2}", "S1 T2 EC": "Chamber T2 EC",
               "S1 T3 EC": "Chamber T3 EC"}
SENSOR = {"pH": "Atlas Scientific analog pH kit", "EC": "Atlas Scientific analog EC kit", "CO2": "MH-Z19C",
          "Air_Temp": "DHT22", "Water_Temp": "DS18B20"}
# Rated measuring ranges as stated in the authors' project report; a dash is a range that was not verified.
RATED = {"pH": "0 to 14", "EC": "--", "CO2": "400 to 5000", "Air_Temp": "-40 to 80", "Water_Temp": "-55 to 125"}
CHANNEL = {"pH": "pH", "EC": "EC (\\textmu S\\,cm$^{-1}$)", "CO2": "CO\\textsubscript{2} (ppm)",
           "Air_Temp": "Air temp. (\\textdegree C)", "Water_Temp": "Water temp. (\\textdegree C)"}


def write(name, header, rows, spec, pre=()):
    lines = [f"\\begin{{tabular}}{{{spec}}}", "\\toprule", *pre, " & ".join(header) + " \\\\", "\\midrule"]
    lines += [" & ".join(r) + " \\\\" if r else "\\midrule" for r in rows]
    (rep.TAB / f"{name}.tex").write_text("\n".join(lines + ["\\bottomrule", "\\end{tabular}"]) + "\n")


def group(frame):
    return np.where(frame.site == "S0", frame.cell, frame.cell.str.replace(r" T\d", "", regex=True))


def timing_table(inj):
    cap = inj[inj.family == "cap"].copy()
    cap["hold"] = (cap.cap - 1 + (cap.age_s / np.where(cap.site == "S0", 16.0, 10.0)).round()).clip(upper=5).astype(int)
    t = cap.groupby(["hold", "site"])[["rule_cases", "rule_violations", "norule_cases", "norule_with_commands"]].sum()
    rows = []
    for hold in range(6):
        cells = [("$\\geq 5$" if hold == 5 else str(hold)) + "$\\Delta$",
                 "Shorter" if hold < 2 else ("Equal" if hold == 2 else "Longer")]
        for site in ("S0", "S1"):
            r = t.loc[(hold, site)]
            cells += [f"{int(r.rule_cases):,}", f"{int(r.rule_violations):,}", f"{int(r.norule_cases):,}",
                      f"{int(r.norule_with_commands):,}"]
        rows.append(cells)
    pre = [" & & \\multicolumn{4}{c}{Our system} & \\multicolumn{4}{c}{Chamber} \\\\",
           " & & \\multicolumn{2}{c}{Before $t_\\tau + P$} & \\multicolumn{2}{c}{Not before} & "
           "\\multicolumn{2}{c}{Before $t_\\tau + P$} & \\multicolumn{2}{c}{Not before} \\\\"]
    write("timing_rule", ["Hold time", "Against $P$", "Cases", "Dosed", "Cases", "Dosed", "Cases", "Dosed", "Cases",
                          "Dosed"], rows, "llrrrrrrrr", pre)
    return t.reset_index()


def freeze_table(inj, field):
    long = inj[(inj.duration_s == 1800) & (inj.stratum == "demand") & inj.policy.isin(POLICIES)]
    cols = ["segments", "reference_commands", "extra", "missed"]
    a = long.assign(group=group(long)).groupby(["group", "policy"])[cols].sum()
    f = field.assign(group=group(field)).groupby(["group", "policy"])[["reference_outside", "matched_outside"]].sum()
    rows, out = [], []
    for g, label in GROUPS.items():
        for policy, name in POLICIES.items():
            r, s = a.loc[(g, policy)], f.loc[(g, policy)]
            lost = 1 - s.matched_outside / s.reference_outside
            rows.append([label if policy == "timers" else "", name, f"{r.reference_commands / r.segments:.1f}",
                         f"{r.extra / r.segments:.2f}", f"{r.missed / r.segments:.2f}", f"{100 * lost:.0f}"])
            out.append({"group": g, "policy": policy, "segments": int(r.segments),
                        "reference_per_freeze": r.reference_commands / r.segments, "extra_per_freeze": r.extra / r.segments,
                        "missed_per_freeze": r.missed / r.segments, "service_lost_without_fault": lost})
        rows.append([])
    write("freeze_output", ["Channel", "Policy", "Needed", "Extra", "Missed", "Lost without fault (\\%)"], rows[:-1],
          "llrrrr")
    return pd.DataFrame(out)


def field_table(field):
    rows = []
    for cell, label in FIELD_CELLS.items():
        g = field[field.cell == cell].groupby("policy").sum(numeric_only=True)
        for policy, name in FIELD.items():
            if policy not in g.index:
                continue
            r = g.loc[policy]
            rows.append([label if policy == "naive" else "", name, f"{int(r.commands_in_windows):,}",
                         f"{int(r.in_windows_source_flagged):,}", f"{int(r.in_windows_source_held_unflagged):,}",
                         f"{int(r.commands_outside):,}", f"{100 * r.matched_outside / r.reference_outside:.0f}"])
        rows.append([])
    write("field_windows", ["Channel", "Policy", "In windows", "Flagged source", "Held source", "Outside",
                            "Matched outside (\\%)"], rows[:-1], "llrrrrr")


def parameter_table(inv):
    rows = []
    for r in inv[inv.site == "S0"].itertuples():
        direction = {"(1, -1)": "Both", "(1,)": "Raise", "(-1,)": "Lower"}[r.directions]
        rows.append([CHANNEL[r.channel], SENSOR[r.channel], RATED[r.channel], f"{r.range_low:g} to {r.range_high:g}",
                     f"{r.resolution:g}",
                     f"{r.low:g} to {r.high:g}", direction, f"{r.out_of_range:,}", f"{r.bound:,}"])
    write("parameters", ["Channel", "Sensor", "Rated range", "Replay range", "Step", "Setpoint band", "Direction",
                         "Out of range", "At a bound"], rows, "llllrllrr")


def transfer_table(e3, rolling):
    name = lambda c: (c.replace("S0 ", "Our system ").replace("CO2", "CO\\textsubscript{2}")  # noqa: E731
                      .replace("S1 ", "Chamber ").replace("S2 ", "Greenhouse ").replace("Air_Temp", "air temp.")
                      .replace("Water_Temp", "water temp."))
    pred = e3[e3.cap.isin((2, 4, 8, 16, 32, 64))]
    a = pred.groupby("cell", sort=False).agg(worst=("abs_error", "max"), ok=("abs_error", lambda v: int((v <= 0.05).sum())))
    b = rolling.groupby("cell").agg(worst=("abs_error", "max"), ok=("abs_error", lambda v: int((v <= 0.05).sum())))
    write("transfer", ["Channel", "Within 0.05 (of 6)", "Largest error", "Within 0.05 (of 24)", "Largest error"],
          [[name(c), str(a.ok[c]), f"{a.worst[c]:.3f}", str(b.ok[c]), f"{b.worst[c]:.3f}"] for c in a.index], "lrrrr")
    return int(b.ok.sum()), int(len(rolling))


def trace_figure(trace):
    t = trace.time_s / 60
    fig, axes = plt.subplots(3, 1, figsize=(7.0, 5.0), sharex=True, height_ratios=(2, 1.5, 1.3))
    axes[0].plot(t, trace.reading, color=INK, lw=1.0)
    axes[0].axhline(1100, color=MUTED, lw=.8, ls=":")
    axes[0].text(t.iloc[-1], 1100, "request below 1100 ", ha="right", va="bottom", fontsize=8, color=MUTED)
    axes[0].set_ylabel("EC reading\n($\\mu$S cm$^{-1}$)")
    rows = [("logged", "Logged by firmware", INK), ("timers_command", "Timers only", ORANGE),
            ("bound_command", "Bound rejection", BLUE), ("cap2_age0_command", "Cap 2, $A = 0$", AQUA)]
    for k, (col, label, color) in enumerate(rows):
        on = trace[col].to_numpy() != 0
        axes[1].scatter(t[on], np.full(on.sum(), len(rows) - k), s=3, color=color, marker="|", lw=.8)
        axes[1].text(t.iloc[-1] + 1, len(rows) - k, f"{label}: {int(on.sum()):,}", va="center", fontsize=8, color=color)
    axes[1].set_yticks([])
    axes[1].set_ylim(.4, len(rows) + .6)
    axes[1].set_ylabel("Requests")
    axes[2].plot(t, trace.bound_age.clip(upper=120), color=BLUE, lw=1.0)
    axes[2].axhline(40, color=MUTED, lw=.8, ls=":")
    axes[2].text(t.iloc[-1], 42, "maximum age $A$ = 40 s ", ha="right", va="bottom", fontsize=8, color=MUTED)
    axes[2].set_ylabel("Age of the source\nunder bound\nrejection (s)")
    axes[2].set_xlabel("Time from the first flagged reading (min)")
    for ax in axes:
        rep.clean_axes(ax, "y")
        ax.axvspan(0, t[trace.flagged].max(), color=ORANGE, alpha=.07, lw=0)
    fig.subplots_adjust(right=.72)
    rep.FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(rep.FIG / "trace_t3.pdf", bbox_inches="tight")
    fig.savefig(rep.FIG / "trace_t3.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def tradeoff_figure(inj, field):
    long = inj[(inj.duration_s == 1800) & (inj.stratum == "demand")]
    a = long.assign(group=group(long)).groupby(["group", "policy", "family", "cap", "age_s"], dropna=False)[
        ["segments", "extra", "missed"]].sum().reset_index()
    f = field.assign(group=group(field)).groupby(["group", "policy"])[["reference_outside", "matched_outside"]].sum()
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.9))
    for ax, (g, title, step, persistence) in zip(axes, (("S0 CO2", "Our system CO$_2$", 16, 32),
                                                        ("S0 pH", "Our system pH", 16, 32),
                                                        ("S1 EC", "Chamber EC", 10, 20))):
        p = a[a.group == g].copy()
        p["lost"] = [1 - f.loc[(g, n)].matched_outside / f.loc[(g, n)].reference_outside for n in p.policy]
        p["extra"] = p.extra / p.segments
        cap = p[p.family == "cap"]
        short = (cap.cap - 1) * step + cap.age_s < persistence
        ax.scatter(cap.lost[short], cap.extra[short], s=22, color=BLUE, label="Cap, hold time < $P$", zorder=3)
        ax.scatter(cap.lost[~short], cap.extra[~short], s=22, facecolors="none", edgecolors=ORANGE,
                   label="Cap, hold time $\\geq P$", zorder=3)
        for family, marker, color, label in (("value_cap", "s", AQUA, "Value cap"), ("timers", "x", INK, "Timers only"),
                                             ("interlock", "^", PURPLE, "Interlock")):
            q = p[p.family == family]
            ax.scatter(q.lost, q.extra, s=22, marker=marker, color=color, label=label, zorder=3)
        ax.set_title(title, loc="left")
        ax.set_xlabel("Commands lost\nwithout a fault (share)")
        ax.set_xlim(-.04, 1.0)
        ax.set_ylim(bottom=0)
        rep.clean_axes(ax)
    axes[0].set_ylabel("Extra commands per\n30-min freeze")
    axes[2].legend(frameon=False, fontsize=7, loc="upper right")
    rep.save(fig, "freeze_tradeoff")


def frontier_figure(f3):
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.8), sharey=True)
    for ax, (cell, title) in zip(axes, (("S0 pH", "Our system pH"), ("S0 Water_Temp", "Our system water temp."),
                                       ("S1 T3 EC", "Chamber T3 EC"))):
        g = f3[f3.cell == cell].sort_values("loss")
        ax.plot(g.loss, g.accepted_randomized, color=BLUE, lw=1.3, label="Frontier (randomized)")
        ax.scatter(g.loss, g.accepted_deterministic, s=14, color=AQUA, zorder=3, label="Best deterministic gate")
        ax.scatter(g.loss, g.accepted_cap, s=18, facecolors="none", edgecolors=ORANGE, zorder=3, label="Run cap")
        ax.set_title(title, loc="left")
        ax.set_xlabel("Healthy loss $\\Lambda$")
        rep.clean_axes(ax)
    axes[0].set_ylabel("Fault acceptance $\\Psi$\n(readings of 30)")
    axes[0].legend(frameon=False, fontsize=7)
    rep.save(fig, "frontier_d30")


def main():
    field, inj, f3, rolling, inv, sampling, trace, h3 = (pd.read_csv(SRC / f"{n}.csv") for n in (
        "f1_field", "f2_injection", "f3_frontier", "f4_rolling", "f5_inventory", "f5_sampling", "f6_trace",
        "h3_value_cap"))
    e3, ep = pd.read_csv(OLD / "e3_frontier.csv"), pd.read_csv(OLD / "episodes.csv")
    timing = timing_table(inj)
    freeze = freeze_table(inj, field)
    field_table(field)
    parameter_table(inv)
    rolling_ok, rolling_n = transfer_table(e3, rolling)
    trace_figure(trace)
    tradeoff_figure(inj, field)
    frontier_figure(f3)
    seen = f3.merge(e3[["cell", "cap", "max_run"]], on=["cell", "cap"])
    seen = seen[seen.cap <= seen.max_run]
    t3 = ep[ep.cell == "S1 T3 EC"].copy()
    t3["kind"] = np.where(~t3.fault_initiated, "demand_already_active",
                          np.where(t3.duration_s < t3.persistence_s, "initiated_shorter_than_P", "initiated_longer"))
    s0 = sampling[sampling.site == "S0"].iloc[0]
    logged = field[field.policy == "naive"].dropna(subset=["naive_equals_logged"])
    logged = logged.assign(channel=logged.cell.str[-2:]).groupby("channel").naive_equals_logged.agg(["min", "max"])
    cap = inj[inj.family == "cap"]
    posthoc = {
        "note": "numbers derived from results/theory_v2 and results/theory for the manuscript",
        "h2_by_site": cap.groupby("site")[["rule_cases", "rule_violations", "norule_cases",
                                           "norule_with_commands"]].sum().astype(int).to_dict("index"),
        "h3_improved_cells": h3[h3.improves].cell.tolist(),
        "freeze_segments": inj[(inj.policy == "timers") & (inj.duration_s == 60)].groupby("stratum").segments.sum().to_dict(),
        "frontier_max_deterministic_minus_randomized": float((seen.accepted_deterministic - seen.accepted_randomized).max()),
        "frontier_max_cap_minus_deterministic": float((seen.accepted_cap - seen.accepted_deterministic).max()),
        "frontier_max_cap_minus_randomized": float((seen.accepted_cap - seen.accepted_randomized).max()),
        "rolling_pairs_within_0.05": rolling_ok, "rolling_pairs": rolling_n,
        "t3_ec_episodes": t3.groupby(["arm", "kind"]).agg(episodes=("samples", "size"), samples=("samples", "sum"),
                                                          commands=("commands", "sum")).astype(int).reset_index().to_dict("records"),
        "s0_sampling": {k: float(s0[k]) for k in ("samples", "elapsed_days", "interval_median", "interval_p95",
                                                   "gaps_over_max_gap", "time_in_gaps_share", "longest_gap_s",
                                                   "slots_at_median_interval")},
        "s1_naive_equals_logged": logged.to_dict("index"),
        "timing": timing.astype({"rule_cases": int, "norule_cases": int}).to_dict("records"),
        "freeze": freeze.round(4).to_dict("records")}
    (SRC / "posthoc.json").write_text(json.dumps(posthoc, indent=2))
    print(json.dumps({k: v for k, v in posthoc.items() if k not in ("timing", "freeze")}, indent=2))


if __name__ == "__main__":
    main()
