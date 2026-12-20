"""Replay of the documented controller rule on the measured experiment-2 log.

The rule is read from the recovered controller source in
``Code Files/Controller Firmware/`` (January 2024, experiment 1). It doses on a
single reading with a per-channel wait and fixed pump pulses; cooling is on/off
with hysteresis. The authors confirm that experiment 2 ran the thresholds
reported in the manuscripts, so this is a sensitivity check under earlier thresholds.
Post hoc and exploratory; frozen audit outputs are not touched. Run in Docker.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from aasvr.config import load_aasvr_config
from aasvr.standin import _spikes

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/processed/hydro_exp1_measurements.parquet"
TABLE = ROOT / "results/tables/firmware_rule_audit.csv"

# Thresholds as written in the two recovered controller versions.
RULES = {
    "Documented rule (17 Jan 2024 source)": dict(
        wait=1200.0, ph=(5.5, 6.5), ec_gate=1000.0, ec_low=950.0,
        on_off={"Water_Temp": (18.0, 16.0, 1), "Air_Temp": (20.0, 16.0, 1)}),
    # This file has a syntax error and its control block is commented out: it shows
    # the intended thresholds of an earlier draft, including the CO2 rule.
    "Draft rule (14 Jan 2024 source, commented out)": dict(
        wait=600.0, ph=(5.7, 6.5), ec_gate=900.0, ec_low=900.0,
        on_off={"Water_Temp": (22.0, 18.0, 1), "Air_Temp": (22.0, 18.0, 1),
                "CO2": (2000.0, 2100.0, -1)}),
}
PERSISTENCE = 32.0  # same guard as the audit's range-plus-persistence arm


def dose_commands(t, wants, wait, valid=None, persistence=0.0):
    """Rows at which a dose is issued: ``wants`` true, wait elapsed since the last dose.

    With ``valid`` and ``persistence`` the request must also come from valid readings
    and have held for ``persistence`` seconds (the guard the source does not have).
    """
    wants = wants if valid is None else wants & valid
    out, last, since = [], -np.inf, None
    for i in range(len(t)):
        since = (t[i] if since is None else since) if wants[i] else None
        if wants[i] and t[i] - last >= wait and t[i] - since >= persistence:
            out.append(i)
            last = t[i]
    return np.array(out, dtype=int)


def switch_on_commands(x, on, off, sign):
    """Rows at which an on/off actuator switches on (``sign`` +1: on above ``on``)."""
    out, state = [], False
    for i, y in enumerate(x):
        if not state and sign * (y - on) > 0:
            out.append(i)
            state = True
        elif state and sign * (y - off) <= 0:
            state = False
    return np.array(out, dtype=int)


def substituted_water_temperature(x):
    """Readings of exactly 21.0 between neighbours more than 1 degree away.

    The source replaces any water temperature outside 0-50 with 21.
    """
    s = pd.Series(x)
    return ((s == 21.0) & ((s.shift(1) - 21).abs() > 1) & ((s.shift(-1) - 21).abs() > 1)).to_numpy()


def main():
    sensors = {s.name: s for s in load_aasvr_config(ROOT / "configs/methods/aasvr.yaml").sensors}
    frame = pd.read_parquet(SOURCE).sort_values("timestamp").reset_index(drop=True)
    t = frame.timestamp.astype("int64").to_numpy() / 1e9
    ph, ec = frame.pH.to_numpy(float), frame.EC.to_numpy(float)
    flags = {}
    for name in ("pH", "EC", "Water_Temp", "Air_Temp", "CO2"):
        x, s = frame[name].to_numpy(float), sensors[name]
        in_range = (x >= s.physical_min) & (x <= s.physical_max)
        bound = (x == s.physical_min) | (x == s.physical_max)
        spike, _, _ = _spikes(np.where(in_range, x, np.nan))
        flags[name] = dict(out_of_range=~in_range, bound=bound, spike=spike & in_range & ~bound,
                           valid=in_range & ~bound)
    substituted = substituted_water_temperature(frame.Water_Temp.to_numpy(float))
    print("substituted water temperature readings:", int(substituted.sum()))

    rows = []
    for rule, p in RULES.items():
        for guard in (False, True):
            want = {"pH": (ec > p["ec_gate"]) & ((ph > p["ph"][1]) | (ph < p["ph"][0])),
                    "EC": ec < p["ec_low"]}
            commands = {
                name: dose_commands(t, w, p["wait"], flags[name]["valid"] if guard else None,
                                    PERSISTENCE if guard else 0.0)
                for name, w in want.items()}
            if not guard:
                commands |= {name: switch_on_commands(frame[name].to_numpy(float), *args)
                             for name, args in p["on_off"].items()}
            for name, idx in commands.items():
                f = flags[name]
                flagged = f["out_of_range"][idx] | f["bound"][idx] | f["spike"][idx]
                rows.append({
                    "rule": rule + (" + range and 32 s persistence" if guard else ""),
                    "sensor": name, "commands": len(idx),
                    "out_of_range_commands": int(f["out_of_range"][idx].sum()),
                    "bound_commands": int((f["bound"][idx] & ~f["out_of_range"][idx]).sum()),
                    "spike_commands": int(f["spike"][idx].sum()),
                    "flagged_commands": int(flagged.sum()),
                    "flagged_fraction": float(flagged.mean()) if len(idx) else np.nan,
                    "substituted_reading_commands":
                        int(substituted[idx].sum()) if name == "Water_Temp" else 0})
    table = pd.DataFrame(rows)
    TABLE.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(TABLE, index=False, float_format="%.4g")
    pd.set_option("display.width", 220)
    print(table.to_string(index=False))


if __name__ == "__main__":
    main()
