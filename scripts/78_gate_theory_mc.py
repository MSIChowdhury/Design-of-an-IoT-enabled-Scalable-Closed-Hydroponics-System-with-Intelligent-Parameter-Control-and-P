"""Monte Carlo checks of the gating propositions (docs/theory/THEORY.md).

Healthy readings are a unit-variance AR(1) process rounded to a step q. No
measured data are read. Outputs: results/theory/mc_*.csv. Run in Docker with
PYTHONPATH=/workspace:/workspace/src.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.signal import lfilter
from scipy.stats import norm

from aasvr import gate_theory as gt
from aasvr.reanalysis import Timing, authorize

OUT = Path(__file__).resolve().parents[1] / "results/theory"
SEED = 20261219
PHIS = (0.9, 0.99, 0.999)
STEPS = (0.01, 0.05, 0.1, 0.25, 0.5, 1.0)
N, ONSETS, DURATION, CONTEXT = 200_000, 2000, 30, 512
CAPS = (1, 2, 4, 8, 16, 32, 64, 128, 256)


def healthy(rng, phi, step, n=N):
    x = lfilter([np.sqrt(1 - phi**2)], [1, -phi], rng.standard_normal(n + 2000))[2000:]
    return step * np.round(x / step)


def frontier_checks(rng):
    """Proposition 3: formula against explicit simulation, and history-aware gates against the frontier."""
    formula, alt, grid = [], [], []
    for phi in PHIS:
        for step in STEPS:
            train, test = healthy(rng, phi, step), healthy(rng, phi, step)
            lengths = gt.run_lengths(train)
            onsets = rng.integers(CONTEXT, N - DURATION, ONSETS)
            seg = gt.stuck_segments(test, onsets, DURATION, CONTEXT)
            loss_p, acc_p = gt.cap_frontier(lengths, CAPS, duration=DURATION)
            perm = gt.cap_frontier(lengths, CAPS)[1]
            for cap, lp, ap, pp in zip(CAPS, loss_p, acc_p, perm):
                formula.append({"phi": phi, "step": step, "cap": cap, "loss_formula": lp,
                                "loss_simulated": 1 - gt.gate_cap(test, cap).mean(),
                                "accepted_formula": ap,
                                "accepted_simulated": gt.gate_cap(seg, cap)[:, CONTEXT:].sum(axis=1).mean(),
                                "accepted_permanent_formula": pp})
            grid.append({"phi": phi, "step": step, "median_run": float(np.median(lengths)),
                         "mean_run": float(lengths.mean()),
                         **{f"loss_cap_{c}": lo for c, lo in zip(CAPS, loss_p)}})
            test_lengths = gt.run_lengths(test)
            gates = [("range", w, d, lambda v, w=w, d=d: gt.gate_range(v, w, d * step))
                     for w in (4, 8, 16, 32, 64, 128) for d in (0, 1, 2)]
            gates += [("changes", w, m, lambda v, w=w, m=m: gt.gate_changes(v, w, m))
                      for w in (8, 16, 32, 64, 128, 256) for m in (2, 3, 5)]
            for name, window, par, gate in gates:
                loss = 1 - gate(test).mean()
                accepted = gate(seg)[:, CONTEXT:].sum(axis=1).mean()
                best = gt.frontier_at(loss, test_lengths, DURATION)
                alt.append({"phi": phi, "step": step, "gate": name, "window": window, "parameter": par,
                            "loss": loss, "accepted": accepted, "frontier_accepted": best,
                            "excess": accepted - best})
    return formula, grid, alt


def bound_checks(rng):
    """Proposition 1 on the project's own supervisor with injected low-bound fault bursts."""
    rows = []
    times = np.arange(N) * 16.0
    for mean_burst in (2, 20, 200):
        x = healthy(rng, 0.99, 0.05)
        fault = np.zeros(N, dtype=bool)
        for start in rng.integers(0, N - 1, N // 2000):
            fault[start:start + rng.geometric(1 / mean_burst)] = True
        y = np.where(fault, -5.0, x)
        direction = np.where(y < -1.0, 1, 0)  # demand below the low threshold; raise-only actuator
        since = gt.demand_runs(times, direction, 120.0)
        first, last = gt.episodes(fault & (direction != 0), since)
        for persistence in (0.0, 32.0, 96.0, 320.0):
            for cooldown in (0.0, 60.0, 600.0):
                actions = authorize(times, y, np.ones(N, bool), -1.0, np.inf,
                                    Timing(persistence=persistence, cooldown=cooldown), allowed_directions=(1,))
                acted = np.r_[0, np.cumsum(actions != 0)]
                actual = acted[last + 1] - acted[first]
                bound = gt.command_bound(times, first, last, since, persistence, cooldown)
                rows.append({"mean_burst_samples": mean_burst, "persistence_s": persistence,
                             "cooldown_s": cooldown, "episodes": len(first),
                             "violations": int((actual > bound).sum()), "commands": int(actual.sum()),
                             "bound": int(bound.sum()), "episodes_with_zero_bound": float((bound == 0).mean()),
                             "episodes_with_zero_commands": float((actual == 0).mean())})
    return rows


def excitation_checks(rng):
    """Proposition 4: the burst size gives the stated error rates."""
    rows = []
    cut = norm.ppf(0.95)
    for ratio in (0.005, 0.02, 0.1, 0.5, 2.0):  # gain per dose over window noise sd
        m = gt.burst_required(ratio, 1.0)
        noise = rng.standard_normal(400_000)
        rows.append({"gain_over_noise": ratio, "burst_doses": m, "single_dose_windows": gt.pulses_required(ratio, 1.0),
                     "power_simulated": float(np.mean(m * ratio + noise > cut)),
                     "false_alarm_simulated": float(np.mean(noise > cut))})
    return rows


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    formula, grid, alt = frontier_checks(rng)
    tables = {"mc_formula_check": formula, "mc_liveness_map": grid, "mc_alt_gates": alt,
              "mc_bound_check": bound_checks(rng), "mc_excitation": excitation_checks(rng)}
    for name, rows in tables.items():
        pd.DataFrame(rows).to_csv(OUT / f"{name}.csv", index=False, float_format="%.6g")
    f, a, b = (pd.DataFrame(tables[k]) for k in ("mc_formula_check", "mc_alt_gates", "mc_bound_check"))
    pd.set_option("display.width", 220)
    print("max |loss formula - simulated|:", (f.loss_formula - f.loss_simulated).abs().max())
    print("max |accepted formula - simulated| / duration:", (f.accepted_formula - f.accepted_simulated).abs().max() / DURATION)
    print("alternative gates: min excess", a.excess.min(), "share below frontier by > 0.5 sample:", (a.excess < -0.5).mean())
    print(a.sort_values("excess").head(8).to_string(index=False))
    print("bound violations:", b.violations.sum())
    print(b.to_string(index=False))
    print(pd.DataFrame(tables["mc_excitation"]).to_string(index=False))
    print(pd.DataFrame(grid)[["phi", "step", "median_run", "mean_run", "loss_cap_8", "loss_cap_32", "loss_cap_128"]].to_string(index=False))


if __name__ == "__main__":
    main()
