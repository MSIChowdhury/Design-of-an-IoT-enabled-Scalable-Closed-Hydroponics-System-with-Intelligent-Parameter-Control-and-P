"""LaTeX tables and quoted numbers for the exploratory follow-up (scripts/83).

Reads results/theory_v2_followup/*.csv only. Rewrites the two main-text tables
that the follow-up extends (field_windows, freeze_output), writes three tables
for the supplement and results/theory_v2_followup/numbers.json. Run in Docker.
"""
from __future__ import annotations

import importlib
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

r81 = importlib.import_module("scripts.81_gate_replay_report")
rep = r81.rep
SRC = rep.ROOT / "results/theory_v2_followup"
GROUPS, POLICIES = r81.GROUPS, r81.POLICIES
FIELD = {"naive": "Naive", "timers": "Timers only", "bound": "Bound rejection",
         "bound_age0": "Bound rejection, $A = 0$", "cap2_age0": "Cap 2, $A = 0$",
         "vcap0.99_age4": "Value cap, $A = 4\\Delta$", "lockout": "Low-EC lockout, half setpoint",
         "lockout200": "Low-EC lockout, 0.2~mS\\,cm$^{-1}$", "interlock15": "Interlock, 15 doses, any change",
         "interlock15_progress": "Interlock, 15 doses, demanded direction"}
SOURCES = {"S0": "Our system", "S1 EC": "Chamber EC", "S1 pH": "Chamber pH (simulated rule)"}
REPS, SEED = 2000, 20261221


def source(frame):
    return np.where(frame.site == "S0", "S0", frame.cell.str.replace(r" T\d", "", regex=True))


def split_table(split):
    t = split.assign(source=source(split)).groupby("source")[
        ["rule_cases", "rule_with_request", "other_cases", "other_with_request", "new_only", "held_only", "both"]].sum()
    t.loc["Total"] = t.sum()
    t.loc["Total without chamber pH"] = t.loc["Total"] - t.loc["S1 pH"]
    rows = []
    for key, r in t.iterrows():
        rows.append([SOURCES.get(key, key), f"{int(r.rule_cases):,}", f"{int(r.rule_with_request):,}",
                     f"{int(r.other_cases):,}", f"{int(r.other_with_request):,}",
                     f"{100 * r.other_with_request / r.other_cases:.1f}", f"{int(r.new_only):,}",
                     f"{int(r.held_only):,}", f"{int(r.both):,}",
                     f"{100 * (r.held_only + r.both) / r.other_cases:.1f}"])
    pre = [" & \\multicolumn{2}{c}{Deadline before $t_\\tau + P$} & \\multicolumn{3}{c}{Other cases} & "
           "\\multicolumn{3}{c}{Source of the requests} & \\\\"]
    r81.write("request_split", ["Source", "Cases", "Request", "Cases", "Request", "(\\%)", "New repeat only",
                                "Held only", "Both", "Held (\\% of cases)"], rows, "lrrrrrrrrr", pre)
    return t


def field_table(field):
    rows = []
    for cell, label in r81.FIELD_CELLS.items():
        g = field[field.cell == cell].groupby("policy").sum(numeric_only=True)
        for policy, name in FIELD.items():
            if policy not in g.index or (cell.startswith("S0") and policy not in ("naive", "timers", "bound", "cap2_age0")):
                continue
            r = g.loc[policy]
            rows.append([label if policy == "naive" else "", name, f"{int(r.commands_in_windows):,}",
                         f"{int(r.commands_outside):,}", f"{int(r.matched_4):,}",
                         f"{100 * (1 - r.matched_4 / r.reference_outside):.0f}"])
        rows.append([])
    r81.write("field_windows", ["Channel", "Policy", "In windows", "Outside", "Matched outside",
                                "Unmatched reference (\\%)"], rows[:-1], "llrrrr")


def grouped(frame):
    return frame.assign(group=r81.group(frame))


def freeze_table(inj, field):
    long = grouped(inj[(inj.duration_s == 1800) & (inj.stratum == "demand") & inj.policy.isin(POLICIES)])
    a = long.groupby(["group", "policy"]).sum(numeric_only=True)
    f = grouped(field).groupby(["group", "policy"])[["reference_outside", "matched_4", "commands_outside"]].sum()
    rows, out = [], []
    for g, label in GROUPS.items():
        for policy, name in POLICIES.items():
            r, s = a.loc[(g, policy)], f.loc[(g, policy)]
            n, ref = r.segments, r.ref_freeze + r.ref_recovery
            v = {"group": g, "policy": policy, "segments": int(n), "own_clean": (r.own_freeze + r.own_recovery) / n,
                 "freeze": r.freeze / n, "recovery": r.recovery / n, "reference": ref / n,
                 "unmatched_clean": (ref - r.own_matched_ref) / n, "unmatched_injected": (ref - r.matched_ref) / n,
                 "unmatched_outside": 1 - s.matched_4 / s.reference_outside,
                 "net_count_outside": s.commands_outside / s.reference_outside - 1}
            out.append(v)
            rows.append([label if policy == "timers" else "", name, f"{v['own_clean']:.1f}", f"{v['freeze']:.2f}",
                         f"{v['recovery']:.2f}", f"{v['unmatched_clean']:.2f}", f"{v['unmatched_injected']:.2f}",
                         f"{100 * v['unmatched_outside']:.0f}", f"{100 * v['net_count_outside']:+.0f}"])
        rows.append([])
    pre = [" & & \\multicolumn{3}{c}{Requests per segment} & \\multicolumn{2}{c}{Unmatched reference} & "
           "\\multicolumn{2}{c}{Outside flagged windows (\\%)} \\\\"]
    r81.write("freeze_output", ["Channel", "Policy", "Clean", "Freeze", "Recovery", "Clean", "Frozen",
                                "Unmatched ref.", "Net count"], rows[:-1], "llrrrrrrr", pre)
    return pd.DataFrame(out)


def tolerance_table(field):
    g = grouped(field).groupby(["group", "policy"]).sum(numeric_only=True)
    delays = [c for c in field.columns if c.startswith("delay_")]
    rows, out = [], []
    for grp, label in GROUPS.items():
        for policy, name in list(POLICIES.items())[1:]:
            r = g.loc[(grp, policy)]
            d = r[delays].to_numpy(dtype=float)
            steps = np.array([int(c.split("_")[1]) for c in delays])
            median = float(steps[np.searchsorted(np.cumsum(d), d.sum() / 2)]) if d.sum() else np.nan
            v = {"group": grp, "policy": policy, **{f"unmatched_{k}": 1 - r[f"matched_{k}"] / r.reference_outside
                                                     for k in (1, 2, 4)},
                 "unmatched_candidate": 1 - r.matched_4 / r.commands_outside if r.commands_outside else np.nan,
                 "net_count": r.commands_outside / r.reference_outside - 1,
                 "same_sample": d[steps == 0].sum() / d.sum() if d.sum() else np.nan, "median_delay_steps": median}
            out.append(v)
            rows.append([label if policy == "cap2_age0" else "", name, f"{int(r.reference_outside):,}",
                         f"{int(r.commands_outside):,}", *[f"{100 * v[f'unmatched_{k}']:.1f}" for k in (1, 2, 4)],
                         f"{100 * v['unmatched_candidate']:.1f}", f"{100 * v['net_count']:+.1f}",
                         f"{100 * v['same_sample']:.0f}", f"{median:+.0f}"])
        rows.append([])
    pre = [" & & & & \\multicolumn{3}{c}{Unmatched reference (\\%) within} & & & \\multicolumn{2}{c}{Matched requests} \\\\"]
    r81.write("matching_tolerance", ["Channel", "Policy", "Reference", "Policy", "$1\\Delta$", "$2\\Delta$", "$4\\Delta$",
                                     "Unmatched policy (\\%)", "Net count (\\%)", "Zero offset (\\%)",
                                     "Median offset ($\\Delta$)"], rows[:-1], "llrrrrrrrrr", pre)
    return pd.DataFrame(out)


def interval_table(inj):
    """Paired cluster bootstrap over units (chamber) and time blocks (our system)."""
    rng = np.random.default_rng(SEED)
    long = grouped(inj[(inj.duration_s == 1800) & (inj.stratum == "demand") & inj.policy.isin(POLICIES)])
    rows, out = [], []
    for grp, label in GROUPS.items():
        g = long[long.group == grp]
        wide = g.pivot_table(index=["unit", "block"], columns="policy", aggfunc="sum",
                             values=["segments", "freeze", "ref_freeze", "ref_recovery", "matched_ref", "own_matched_ref"])
        n, pick = len(wide), None
        pick = rng.integers(0, n, size=(REPS, n))
        for policy, name in list(POLICIES.items())[1:]:
            seg = wide["segments"][policy].to_numpy()
            extra = (wide["freeze"][policy] - wide["freeze"]["timers"]).to_numpy()
            lost = (wide["own_matched_ref"][policy] - wide["matched_ref"][policy]).to_numpy()
            cells = [label if policy == "cap2_age0" else "", name, str(n)]
            v = {"group": grp, "policy": policy, "clusters": n}
            for key, x in (("freeze_minus_timers", extra), ("unmatched_frozen_minus_clean", lost)):
                boot = x[pick].sum(axis=1) / seg[pick].sum(axis=1)
                lo, hi = np.quantile(boot, [0.025, 0.975])
                v.update({key: x.sum() / seg.sum(), key + "_lo": lo, key + "_hi": hi})
                cells.append(f"{v[key]:.2f} [{lo:.2f}, {hi:.2f}]")
            rows.append(cells)
            out.append(v)
        rows.append([])
    r81.write("paired_intervals", ["Channel", "Policy", "Clusters", "Requests in freeze, policy minus timers",
                                   "Unmatched reference, frozen minus clean"], rows[:-1], "llrrr")
    return pd.DataFrame(out)


def tradeoff_figure(inj, field):
    """Requests during the freeze against the unmatched reference requests outside the flagged windows."""
    long = grouped(inj[(inj.duration_s == 1800) & (inj.stratum == "demand")])
    a = long.groupby(["group", "policy", "family", "cap", "age_s"], dropna=False)[["segments", "freeze"]].sum().reset_index()
    f = grouped(field).groupby(["group", "policy"])[["reference_outside", "matched_4"]].sum()
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.9))
    for ax, (g, title, step, persistence) in zip(axes, (("S0 CO2", "Our system CO$_2$", 16, 32),
                                                        ("S0 pH", "Our system pH", 16, 32),
                                                        ("S1 EC", "Chamber EC", 10, 20))):
        p = a[(a.group == g) & (a.family != "budget")].copy()
        p["x"] = [1 - f.loc[(g, n)].matched_4 / f.loc[(g, n)].reference_outside for n in p.policy]
        p["y"] = p.freeze / p.segments
        cap = p[p.family == "cap"]
        short = (cap.cap - 1) * step + cap.age_s < persistence
        ax.scatter(cap.x[short], cap.y[short], s=22, color=r81.BLUE, label="Cap, hold time < $P$", zorder=3)
        ax.scatter(cap.x[~short], cap.y[~short], s=22, facecolors="none", edgecolors=r81.ORANGE,
                   label="Cap, hold time $\\geq P$", zorder=3)
        for family, marker, color, label in (("value_cap", "s", r81.AQUA, "Value cap"), ("timers", "x", r81.INK, "Timers only"),
                                             ("bound", "D", r81.MUTED, "Bound rejection"),
                                             ("lockout", "v", r81.INK, "Low-EC lockout"),
                                             ("interlock", "^", r81.PURPLE, "Interlock")):
            q = p[p.family == family]
            ax.scatter(q.x, q.y, s=22, marker=marker, color=color, label=label, zorder=3)
        ax.set_title(title, loc="left")
        ax.set_xlabel("Unmatched reference\nrequests (share)")
        ax.set_xlim(-.04, 1.0)
        ax.set_ylim(bottom=0)
        rep.clean_axes(ax)
    axes[0].set_ylabel("Requests during a\n30-min freeze")
    axes[2].legend(frameon=False, fontsize=6.5, loc="upper right")
    rep.save(fig, "freeze_tradeoff")


def main():
    split, inj = pd.read_csv(SRC / "x1_split.csv"), pd.read_csv(SRC / "x2_injection.csv")
    field, co2 = pd.read_csv(SRC / "x3_field.csv"), pd.read_csv(SRC / "x4_co2_lower_limit.csv")
    t = split_table(split)
    r81.parameter_table(pd.read_csv(r81.SRC / "f5_inventory.csv"))
    field_table(field)
    tradeoff_figure(inj, field)
    demand = inj[inj.stratum == "demand"]
    elapsed = demand[demand.policy == "timers"].groupby(["site", "duration_s"])[
        ["segments", "elapsed_freeze_s", "elapsed_recovery_s", "freeze_samples", "recovery_samples"]].agg(
        {"segments": "sum", "elapsed_freeze_s": "sum", "elapsed_recovery_s": "sum", "freeze_samples": "first",
         "recovery_samples": "first"})
    elapsed["mean_freeze_s"] = elapsed.elapsed_freeze_s / elapsed.segments
    elapsed["mean_recovery_s"] = elapsed.elapsed_recovery_s / elapsed.segments
    cap1 = split[split.cap == 1][["other_cases", "other_with_request", "new_only", "held_only", "both"]].sum()
    age0 = split[split.age_s == 0][["other_cases", "other_with_request", "new_only", "held_only", "both"]].sum()
    keep = ["naive", "timers", "bound"]
    co2_new = co2[co2.policy.isin(keep)].set_index("policy")
    co2_old = field[(field.cell == "S0 CO2") & field.policy.isin(keep)].set_index("policy")
    cols = ["flagged_samples", "window_samples", "commands", "commands_in_windows", "commands_outside"]
    numbers = {
        "split": t.reset_index().to_dict("records"), "cap_1": cap1.to_dict(), "age_0": age0.to_dict(),
        "freeze": freeze_table(inj, field).to_dict("records"),
        "tolerance": tolerance_table(field).to_dict("records"),
        "intervals": interval_table(inj).to_dict("records"),
        "elapsed": elapsed.reset_index().to_dict("records"),
        "co2_lower_250": co2_old[cols].reset_index().to_dict("records"),
        "co2_lower_400": co2_new[cols].reset_index().to_dict("records"),
        "field_chamber": field[field.cell.isin(["S1 T2 EC", "S1 T3 EC"]) & field.policy.isin(FIELD)].groupby(
            ["cell", "policy"])[["commands_in_windows", "commands_outside", "reference_outside", "matched_4"]].sum()
        .reset_index().to_dict("records")}
    (SRC / "numbers.json").write_text(json.dumps(numbers, indent=1, default=float))
    print(t.to_string())


if __name__ == "__main__":
    main()
