"""Figures and LaTeX tables for the gate-limit theory results.

Reads only results/theory/*.csv (written by scripts/77 and 78). Writes PDF and
PNG figures to Paper Files/figure/theory, table fragments to
Paper Files/tables_theory, and the post-hoc statistics noted in
docs/theory/RESULTS.md to results/theory/posthoc.json. Run in Docker.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "results/theory"
FIG = ROOT / "Paper Files/figure/theory"
TAB = ROOT / "Paper Files/tables_theory"
BLUE, ORANGE, AQUA, GRAY, INK, MUTED, PURPLE = "#1b76d2", "#dc8969", "#128070", "#b4b2a9", "#0b0b0b", "#52514e", "#483e8c"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.titlesize": 10})
S0_COLORS = {"S0 EC": BLUE, "S0 pH": ORANGE, "S0 CO2": AQUA, "S0 Air_Temp": PURPLE, "S0 Water_Temp": INK}
LABEL = {"S0 EC": "EC", "S0 pH": "pH", "S0 CO2": "CO$_2$", "S0 Air_Temp": "Air temperature",
         "S0 Water_Temp": "Water temperature"}


def read(name):
    return pd.read_csv(SRC / f"{name}.csv")


def clean_axes(ax, grid_axis="both"):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.grid(axis=grid_axis, alpha=.25, lw=.6)
    ax.set_axisbelow(True)


def save(fig, name):
    FIG.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(FIG / f"{name}.pdf")
    fig.savefig(FIG / f"{name}.png", dpi=200)
    plt.close(fig)


def latex(table, name, formats):
    """Plain tabular fragment; `formats` maps column -> (header, format)."""
    TAB.mkdir(parents=True, exist_ok=True)
    lines = ["\\begin{tabular}{" + "".join("l" if f == "{}" else "r" for _, f in formats.values()) + "}", "\\toprule",
             " & ".join(h for h, _ in formats.values()) + " \\\\", "\\midrule"]
    for row in table.itertuples(index=False):
        cells = [fmt.format(getattr(row, col)) if not isinstance(getattr(row, col), str) else getattr(row, col)
                 for col, (_, fmt) in formats.items()]
        lines.append(" & ".join(cells).replace("_", "\\_").replace("%", "\\%") + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}"]
    (TAB / f"{name}.tex").write_text("\n".join(lines) + "\n")


def frontier_figure(e3):
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.3), sharey=True)
    for cell, g in e3.groupby("cell", sort=False):
        g = g[g.cap <= max(g.max_run.iloc[0], 2)]
        x, y = g.loss.clip(lower=1e-5), g.cap_s
        if cell.startswith("S0"):
            axes[0].plot(x, y, marker="o", ms=3, lw=1.4, color=S0_COLORS[cell], label=LABEL[cell])
        elif cell.startswith("S1"):
            color = BLUE if cell.endswith("EC") else ORANGE
            axes[1].plot(x, y, lw=1.0, color=color, alpha=.75,
                         label={"S1 T1 EC": "Chamber EC (4 trials)", "S1 T1 pH": "Chamber pH (4 trials)"}.get(cell))
        else:
            axes[1].plot(x, y, marker="s", ms=3, lw=1.4, color=AQUA, label="Greenhouse CO$_2$")
    for ax, title in zip(axes, ("Our system (16 s sampling)", "Public sites")):
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlim(1e-5, 1)
        ax.set_title(title, loc="left")
        ax.set_xlabel("Unflagged readings refused (fraction)")
        ax.legend(frameon=False, fontsize=8)
        clean_axes(ax)
    axes[0].set_ylabel("Run cap: longest accepted\nunchanged reading (s)")
    save(fig, "run_cap_frontier")


def episode_figure(ep):
    naive = ep[ep.arm == "naive"]
    groups = {"Our system pH": (naive.cell == "S0 pH", ORANGE, "-"), "Our system CO$_2$": (naive.cell == "S0 CO2", AQUA, "-"),
              "Chamber EC": (naive.cell.str.startswith("S1") & naive.cell.str.endswith("EC"), BLUE, "--"),
              "Chamber pH": (naive.cell.str.startswith("S1") & naive.cell.str.endswith("pH"), ORANGE, "--")}
    fig, ax = plt.subplots(figsize=(5.2, 3.3))
    for label, (mask, color, style) in groups.items():
        g = naive[mask].sort_values("samples")
        ax.step(g.samples, g.samples.cumsum() / g.samples.sum(), where="post", color=color, ls=style, lw=1.5,
                label=label)
    ax.axvline(3, color=MUTED, lw=.8, ls=":")
    ax.text(3.3, .12, "persistence passed\nfrom the 3rd sample", fontsize=8, color=MUTED)
    ax.set_xscale("log")
    ax.set_xlabel("Fault episode length (samples)")
    ax.set_ylabel("Share of flagged demand samples\nin episodes up to this length")
    ax.legend(frameon=False, fontsize=8, loc="center right")
    clean_axes(ax)
    save(fig, "episode_lengths")


def map_figure(grid):
    piv = grid.pivot(index="phi", columns="step", values="loss_cap_32")
    fig, ax = plt.subplots(figsize=(5.2, 2.6))
    im = ax.imshow(piv.to_numpy(), cmap="Blues", vmin=0, vmax=1, aspect="auto")
    for (i, j), value in np.ndenumerate(piv.to_numpy()):
        ax.text(j, i, f"{value:.2f}" if value >= .005 else "0", ha="center", va="center", fontsize=9,
                color="white" if value > .5 else INK)
    ax.set_xticks(range(len(piv.columns)), [f"{c:g}" for c in piv.columns])
    ax.set_yticks(range(len(piv.index)), [f"{c:g}" for c in piv.index])
    ax.set_xlabel("Reading resolution / signal standard deviation")
    ax.set_ylabel("Lag-1 correlation")
    fig.colorbar(im, ax=ax, label="Healthy readings refused\nat a 32-sample cap")
    save(fig, "mc_liveness_map")


def context_figure(e6, mc):
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.3), sharex=True, sharey=True)
    for ax, table, title in zip(axes, (mc, e6), ("Monte Carlo (648 settings)", f"Measured logs ({len(e6)} settings)")):
        for gate, color in (("range", BLUE), ("changes", ORANGE)):
            g = table[table.gate == gate]
            ax.scatter(g.frontier_accepted, g.accepted, s=7, color=color, alpha=.5, lw=0,
                       label={"range": "Window-range gate", "changes": "Change-count gate"}[gate])
        ax.plot([0, 30], [0, 30], color=MUTED, lw=.8)
        ax.set_title(title, loc="left")
        ax.set_xlabel("Frontier: least accepted stuck samples\nat the same healthy loss")
        clean_axes(ax)
    axes[0].set_ylabel("Accepted stuck samples (of 30)")
    axes[0].legend(frameon=False, fontsize=8)
    save(fig, "context_gates")


def budget_figure(e4):
    fig, ax = plt.subplots(figsize=(5.0, 3.3))
    for trial, color, marker in zip(("T1", "T2", "T3", "T4"), (BLUE, ORANGE, AQUA, PURPLE), "os^D"):
        g = e4[e4.trial == trial]
        ax.plot(g.clean_retained, g.flagged_kept / g.flagged_requests, marker=marker, ms=3.5, lw=1.3, color=color,
                label=f"Trial {trial[1]}")
    ax.plot([0, 1], [0, 1], color=MUTED, lw=.8, ls=":")
    ax.set_xlabel("Unflagged requests retained")
    ax.set_ylabel("Flagged requests passed")
    ax.legend(frameon=False, fontsize=8)
    clean_axes(ax)
    save(fig, "dose_budget")


def prediction_figure(e3):
    g = e3[e3.cap.isin((2, 4, 8, 16, 32, 64))]
    fig, ax = plt.subplots(figsize=(3.8, 3.5))
    for site, color, marker, label in (("S0", ORANGE, "s", "Our system"), ("S1", BLUE, "o", "Chamber"), ("S2", AQUA, "^", "Greenhouse")):
        p = g[g.cell.str.startswith(site)]
        ax.scatter(p.loss_predicted, p.loss_heldout, s=14, marker=marker, color=color, alpha=.8, lw=0, label=label)
    ax.plot([0, 1], [0, 1], color=MUTED, lw=.8)
    ax.fill_between([0, 1], [-.05, .95], [.05, 1.05], color=GRAY, alpha=.25, lw=0)
    ax.set_xlim(0, .9)
    ax.set_ylim(0, .9)
    ax.set_xlabel("Loss predicted from first 40 %")
    ax.set_ylabel("Loss in remaining 60 %")
    ax.legend(frameon=False, fontsize=8)
    clean_axes(ax)
    save(fig, "loss_prediction")


def tables(e1, e2, e3, price, e5, bound):
    name = lambda c: (c.replace("S0 ", "Our system ").replace("CO2", "CO\\textsubscript{2}").replace("S1 ", "Chamber ").replace("S2 ", "Greenhouse ")  # noqa: E731
                      .replace("Air_Temp", "air temp.").replace("Water_Temp", "water temp."))
    t = e1.assign(cell=e1.cell.map(name), arm=e1.arm.map(
        {"naive": "Naive", "range+persistence": "Range check + persistence",
         "range+persistence+bound": "Same + bound rejection"}))
    assert t.arm.notna().all()
    latex(t, "command_bound",
          {"cell": ("Channel", "{}"), "arm": ("Arm", "{}"), "episodes": ("Episodes", "{:d}"),
           "commands": ("Commands", "{:d}"), "bound": ("Bound", "{:d}"),
           "duration_max_s": ("Longest (s)", "{:.0f}")})
    runs = e3.groupby("cell", sort=False).agg(median_run=("median_run", "first"), p99_run=("p99_run", "first"),
                                              max_run=("max_run", "first")).reset_index()
    p = price.merge(runs, on="cell").merge(e2[["cell", "share_of_samples_in_long_episodes"]], on="cell", how="left")
    p["cell"] = p.cell.map(name)
    for minutes in (1, 5, 30):  # a horizon shorter than the sampling step cannot be resolved
        column = f"loss_cap_{minutes}min"
        p[column] = [f"{v:.3f}" if 60 * minutes >= step else "--" for v, step in zip(p[column], p.step_s)]
    latex(p, "price_of_liveness",
          {"cell": ("Channel", "{}"), "step_s": ("Step (s)", "{:.0f}"), "p99_run": ("99th pct. run", "{:.0f}"),
           "max_run": ("Longest run", "{:d}"), "loss_cap_1min": ("1 min", "{:>}"),
           "loss_cap_5min": ("5 min", "{:>}"), "loss_cap_30min": ("30 min", "{:>}")})
    h = e5[e5.horizon_min == 30].copy()
    h["cell"] = "Line " + h.line.astype(str) + " " + h.trial
    h["regime"] = h.regime.map({"below identifiability ratio": "Below 0.6", "identifiable in principle": "0.6 to 1",
                                "gain inconsistent with data": "Above 1"})
    assert h.regime.notna().all()
    h["burst_ml"] = h.burst_ml.map(lambda v: f"{v:.0f}" if np.isfinite(v) else "--")
    latex(h, "excitation",
          {"cell": ("Unit", "{}"), "gain": ("Gain", "{:.3f}"), "hold_rmse": ("Hold error", "{:.1f}"),
           "u_over_h": ("$\\nu/\\eta$", "{:.2f}"), "sim_over_hold": ("Model / hold", "{:.2f}"),
           "regime": ("Range of $\\nu/\\eta$", "{}"), "burst_ml": ("Burst (mL)", "{:>}")})
    latex(bound, "mc_command_bound",
          {"mean_burst_samples": ("Mean burst", "{:d}"), "persistence_s": ("$P$ (s)", "{:.0f}"),
           "cooldown_s": ("$L$ (s)", "{:.0f}"), "episodes": ("Episodes", "{:d}"), "commands": ("Commands", "{:d}"),
           "bound": ("Bound", "{:d}"), "violations": ("Violations", "{:d}")})


def main():
    ep, e1, e2, e3, price, e4, e5, e6 = (read(n) for n in (
        "episodes", "e1_command_bound", "e2_persistence", "e3_frontier", "e3_price_of_liveness", "e4_budget",
        "e5_excitation", "e6_context_gates"))
    mc, grid, bound, formula = (read(n) for n in ("mc_alt_gates", "mc_liveness_map", "mc_bound_check",
                                                  "mc_formula_check"))
    frontier_figure(e3)
    episode_figure(ep)
    map_figure(grid)
    context_figure(e6, mc)
    budget_figure(e4)
    prediction_figure(e3)
    tables(e1, e2, e3, price, e5, bound)
    seen = e3[e3.cap <= e3.max_run]
    pred = e3[e3.cap.isin((2, 4, 8, 16, 32, 64))]
    posthoc = {
        "note": "post-hoc statistics, not part of the frozen protocol",
        "cap_minus_exact_d30_max_over_observed_caps": seen.groupby("cell").cap_minus_exact_d30.max().round(3).to_dict(),
        "e3_abs_error_median": float(pred.abs_error.median()), "e3_abs_error_max": float(pred.abs_error.max()),
        "e3_cells_with_any_error_over_0.05": sorted(pred[pred.abs_error > 0.05].cell.unique()),
        "mc_formula_max_loss_error": float((formula.loss_formula - formula.loss_simulated).abs().max()),
        "mc_formula_max_accepted_error": float((formula.accepted_formula - formula.accepted_simulated).abs().max()),
        "mc_bound_violations": int(bound.violations.sum()), "mc_bound_settings": int(len(bound)),
        "mc_alt_min_excess": float(mc.excess.min()), "mc_alt_settings": int(len(mc))}
    (SRC / "posthoc.json").write_text(json.dumps(posthoc, indent=2))
    print(json.dumps(posthoc, indent=2))


if __name__ == "__main__":
    main()
