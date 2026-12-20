"""Descriptive assumption coverage and frozen-evidence ledger; no replay or plots.

Protocol: docs/theory/R6_EVIDENCE_METHODS.md. Outputs never modify prior results.
Run in Docker with PYTHONPATH=/workspace:/workspace/src.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib
import json
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from aasvr.config import load_aasvr_config, load_yaml

ROOT = Path(__file__).resolve().parents[1]
ms = importlib.import_module("scripts.74_multisite_audit")
audit = importlib.import_module("scripts.68_deployment_audit")
EPS = 1e-5  # Floating-point timestamp representation tolerance, not permitted jitter.


def ratio(numerator, denominator):
    return float(numerator / denominator) if denominator else None


def source_record(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return {"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size,
            "sha256": digest.hexdigest()}


def seconds(timestamps):
    stamps = pd.to_datetime(timestamps, errors="coerce", utc=True)
    result = np.asarray(stamps.astype("int64"), dtype=float) / 1e9
    result[np.asarray(pd.isna(stamps))] = np.nan
    return result


def clock_summary(times, nominal):
    """Original ordering and adjacent finite pairs; invalid stamps are not bridged."""
    times = np.asarray(times, dtype=float)
    dt = np.diff(times)
    finite = np.isfinite(dt)
    valid = dt[finite]
    positive = valid[valid > 0]
    all_span = float(positive.sum())
    exact = np.isclose(valid, nominal, atol=EPS, rtol=0)
    near = (valid > 0) & (np.abs(valid - nominal) <= 1 + EPS)
    gap = valid > 2 * nominal + EPS
    return {"rows": len(times), "invalid_timestamp_rows": int((~np.isfinite(times)).sum()),
            "adjacent_pairs": len(dt), "finite_adjacent_pairs": len(valid),
            "nonpositive_intervals": int((valid <= 0).sum()),
            "duplicate_adjacent_timestamps": int((valid == 0).sum()),
            "backward_intervals": int((valid < 0).sum()),
            "nominal_interval_s": nominal, "representation_tolerance_s": EPS,
            "exact_nominal_intervals": int(exact.sum()),
            "exact_nominal_share": ratio(exact.sum(), len(valid)),
            "within_one_second_intervals": int(near.sum()),
            "within_one_second_share": ratio(near.sum(), len(valid)),
            "gaps_over_two_nominal": int(gap.sum()),
            "gap_interval_share": ratio(gap.sum(), len(valid)),
            "gap_positive_time_share": ratio(valid[gap].sum(), all_span),
            "positive_adjacent_time_s": all_span,
            "span_s": float(np.nanmax(times) - np.nanmin(times)) if np.isfinite(times).any() else None,
            "interval_min_s": float(valid.min()) if len(valid) else None,
            "interval_median_s": float(np.median(valid)) if len(valid) else None,
            "interval_p95_s": float(np.quantile(valid, .95)) if len(valid) else None,
            "interval_p99_s": float(np.quantile(valid, .99)) if len(valid) else None,
            "interval_max_s": float(valid.max()) if len(valid) else None}


def demand_summary(times, x, valid, low, high, executable, nominal, p, q, clock):
    """Observed same-direction runs; no interpolation, resampling or hidden-state inference."""
    t, x = np.asarray(times), np.asarray(x)
    dt = np.diff(t)
    if clock == "exact_nominal":
        edge = np.isclose(dt, nominal, atol=EPS, rtol=0)
    elif clock == "within_one_second":
        edge = (dt > 0) & (np.abs(dt - nominal) <= 1 + EPS)
    elif clock == "positive_at_most_two_nominal":
        edge = (dt > 0) & (dt <= 2 * nominal + EPS)
    else:
        raise ValueError("unknown clock rule")
    direction = np.where(x < low, 1, np.where(x > high, -1, 0))
    eligible = np.asarray(valid) & np.isfinite(t) & np.isin(direction, executable)
    direction = np.where(eligible, direction, 0)
    continuous = edge & (direction[1:] == direction[:-1]) & (direction[1:] != 0)
    starts = np.flatnonzero((direction != 0) & np.r_[True, ~continuous])
    ends = np.flatnonzero((direction != 0) & np.r_[~continuous, True])
    lengths = ends - starts + 1
    spans = t[ends] - t[starts]
    out = {"rows": len(t), "finite_values": int(np.isfinite(x).sum()),
           "eligible_values": int(valid.sum()), "demand_samples": int(eligible.sum()),
           "clock_rule": clock, "nominal_interval_s": nominal, "p": p, "q": q,
           "observed_run_count": len(starts), "within_run_time_s": float(spans.sum()),
           "positive_adjacent_time_s": float(dt[np.isfinite(dt) & (dt > 0)].sum()),
           "median_run_samples": float(np.median(lengths)) if len(lengths) else None,
           "max_run_samples": int(lengths.max()) if len(lengths) else 0,
           "median_run_span_s": float(np.median(spans)) if len(spans) else None,
           "max_run_span_s": float(spans.max()) if len(spans) else 0.0}
    for label, threshold in (("p", p), ("p_plus_q", p + q)):
        by_samples = lengths >= threshold + 1
        by_time = spans + EPS >= threshold * nominal
        both = by_samples & by_time
        out.update({f"{label}_threshold_intervals": threshold,
                    f"{label}_threshold_seconds": threshold * nominal,
                    f"{label}_runs_by_samples": int(by_samples.sum()),
                    f"{label}_runs_by_elapsed_time": int(by_time.sum()),
                    f"{label}_runs_both": int(both.sum()),
                    f"{label}_samples_in_runs_both": int(lengths[both].sum()),
                    f"{label}_sample_share_all_rows": ratio(lengths[both].sum(), len(t)),
                    f"{label}_sample_share_demand_rows": ratio(lengths[both].sum(), eligible.sum()),
                    f"{label}_within_run_time_s": float(spans[both].sum())})
    return out


def load_records(manifest, availability, parse):
    """Same sorted analysis frames/rules as frozen scripts; raw order retained separately."""
    raw = ROOT / "data/raw/hydroponic/Hydroponics Data First Trial.csv"
    if audit.SOURCE.exists() and raw.exists():
        frame = pd.read_parquet(audit.SOURCE).sort_values("timestamp").reset_index(drop=True)
        original = pd.read_csv(raw, usecols=["Timestamp"])
        cfg = load_yaml(audit.CONFIG)
        sensors = load_aasvr_config(ROOT / "configs/methods/aasvr.yaml").sensors
        channels = [(s.name, frame[s.name].to_numpy(dtype=float),
                     dict(low=cfg["setpoints"][s.name][0], high=cfg["setpoints"][s.name][1],
                          direction=audit.ACTIONABLE[s.name], range=(s.physical_min, s.physical_max)))
                    for s in sensors if s.name in cfg["sensors"]]
        for path in (raw, audit.SOURCE, audit.CONFIG, ROOT / "configs/methods/aasvr.yaml"):
            manifest.append(source_record(path))
        availability.append({"source": "S0", "status": "available", "reason": "raw and prepared NFT log"})
        yield "S0", "S0", seconds(original.Timestamp), seconds(frame.timestamp), 16.0, 2, 38, channels
    else:
        availability.append({"source": "S0", "status": "absent", "reason": "raw or prepared NFT log missing"})
    base = ms.RAW / "pompeo/repo/Low-Cost Sensor Data"
    if base.exists():
        for folder in sorted(p for p in base.iterdir() if p.is_dir()):
            frame, log = ms.read_s1_trial(folder)
            trial = folder.name.split()[0]
            parse.extend({"trial": trial, **entry} for entry in log)
            stamps = []
            for path in sorted(folder.glob("*.txt")):
                manifest.append(source_record(path))
                with path.open(newline="", encoding="utf-8", errors="replace") as handle:
                    reader = csv.reader(handle)
                    header = next(reader, [])
                    header = [c.strip() for c in header]
                    if "Datetime" not in header:
                        continue
                    column = header.index("Datetime")
                    stamps.extend(row[column].strip() for row in reader if len(row) == len(header))
            if frame.empty:
                availability.append({"source": f"S1 {trial}", "status": "empty", "reason": "no parsed rows"})
                continue
            channels = [(f"{channel} line {line}", frame[f"{channel}_LNS_{line}"].to_numpy(dtype=float), rule)
                        for channel, rule in ms.S1_RULE.items() for line in range(1, 5)
                        if f"{channel}_LNS_{line}" in frame]
            availability.append({"source": f"S1 {trial}", "status": "available", "reason": "frozen chamber parser"})
            yield "S1", f"S1 {trial}", seconds(pd.Series(stamps)), seconds(frame.timestamp), 10.0, 2, 1, channels
    else:
        availability.append({"source": "S1", "status": "absent", "reason": "local chamber files missing"})
    greenhouse = sorted((ms.RAW / "agc2/x").glob("*/GreenhouseClimate.csv"))
    if not greenhouse:
        availability.append({"source": "S2", "status": "absent", "reason": "local greenhouse files missing"})
    for path in greenhouse:
        frame = pd.read_csv(path, usecols=["%time"])
        times = seconds(pd.to_datetime(pd.to_numeric(frame["%time"], errors="coerce"),
                                       unit="D", origin="1899-12-30"))
        manifest.append(source_record(path))
        availability.append({"source": f"S2 {path.parent.name}", "status": "timing_only",
                             "reason": "controller demand rule not established"})
        yield "S2", f"S2 {path.parent.name}", times, np.sort(times[np.isfinite(times)]), 300.0, None, None, []


def frozen_ledger(manifest):
    """Aggregate existing output CSVs only; retain declared failures and exact criteria."""
    rows = []
    paths = {"split": ROOT / "results/theory_v2_followup/x1_split.csv",
             "transfer": ROOT / "results/theory/e3_frontier.csv",
             "identification": ROOT / "results/multisite/identification_validation_EC.csv"}
    for path in paths.values():
        manifest.append(source_record(path))
    split = pd.read_csv(paths["split"])
    sums = split[["rule_cases", "rule_with_request", "other_cases", "other_with_request",
                  "new_only", "held_only", "both"]].sum()
    for name, numerator, denominator, interpretation in (
        ("outside_rule_request_during_freeze", sums.other_with_request, sums.other_cases,
         "Injected-freeze cases with any request; not held-source cases or observed field prevalence"),
        ("outside_rule_held_source_involved", sums.held_only + sums.both, sums.other_cases,
         "At least one request attributed to a held source during the injected freeze"),
        ("outside_rule_new_repeats_only", sums.new_only, sums.other_cases,
         "Request-bearing cases using newly accepted repeats only"),
        ("inside_rule_any_request", sums.rule_with_request, sums.rule_cases,
         "Earlier sufficient deadline condition; does not test the finite-age theorem")):
        rows.append(dict(metric=name, numerator=int(numerator), denominator=int(denominator),
                         fraction=ratio(numerator, denominator), criterion=None, passed=None,
                         source=str(paths["split"].relative_to(ROOT)), interpretation=interpretation))
    frontier = pd.read_csv(paths["transfer"])
    transfer = frontier[frontier.cap.isin((2, 4, 8, 16, 32, 64))]
    count = int((transfer.abs_error <= .05).sum())
    rows.append(dict(metric="transfer_pairs_within_0.05", numerator=count, denominator=len(transfer),
                     fraction=ratio(count, len(transfer)), criterion="at least 80% (68/84)",
                     passed=bool(count >= .8 * len(transfer)),
                     source=str(paths["transfer"].relative_to(ROOT)),
                     interpretation="Frozen criterion failed; CSV values rounded by original writer"))
    valid = pd.read_csv(paths["identification"])
    primary = valid[valid.horizon_min == 30]
    passing = ((primary.starts >= 20) & (primary.rmse_sim <= .8 * primary.rmse_hold)
               & (primary.rmse_sim < primary.rmse_drift))
    for metric, count, interpretation in (
        ("EC_identification_primary_cells", int(passing.sum()),
         "20% RMSE reduction versus Hold AND below drift baseline with >=20 starts; NO-GO retained"),
        ("EC_any_RMSE_improvement_vs_hold", int((primary.rmse_sim < primary.rmse_hold).sum()),
         "Any improvement is a different endpoint; it does not change the failed primary criterion")):
        rows.append(dict(metric=metric, numerator=count, denominator=len(primary),
                         fraction=ratio(count, len(primary)), criterion=None, passed=None,
                         source=str(paths["identification"].relative_to(ROOT)), interpretation=interpretation))
    return rows


def provenance():
    rows = []
    for site, channels, P, L, A, delta, p, q, age in (
        ("NFT", "pH;EC", 32, 600, 64, 16, 2, 38, 4),
        ("NFT", "Air_Temp;Water_Temp;CO2", 32, 600, 64, 16, 2, 38, 4),
        ("chamber", "EC;pH", 20, 0, 40, 10, 2, 1, 4)):
        rows.append({"site": site, "channels": channels, "persistence_s": P,
                     "cooldown_s": L, "source_age_s": A, "nominal_interval_s": delta,
                     "p": p, "q": q, "age_ticks": age,
                     "persistence_provenance": "authors' replay; not installed",
                     "cooldown_provenance": ("authors confirm experiment-2 lockout" if channels == "pH;EC"
                                             else "authors' replay assumption" if site == "NFT"
                                             else "no native cooldown; q=max(1,ceil(L/Delta))"),
                     "age_provenance": "authors' replay; not deployed source-expiry setting",
                     "interval_provenance": "nominal substitution; observed timing profiled separately",
                     "native_rule_status": ("EC high row agreement; pH unverified" if site == "chamber"
                                            else "archived source predates experiment 2"),
                     "unrestricted_nominal_scheduling": q >= max(p, age) + 1,
                     "source": ("docs/theory/PROTOCOL_V2.md:39-50; "
                                + ("docs/multisite/RESULTS.md:61-74; docs/theory/RESULTS_V2.md:34"
                                   if site == "chamber" else
                                   "Code Files/Controller Firmware/README.md:26-35"))})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "results/isa_panel_r6/evidence")
    args = parser.parse_args()
    if args.out.exists() and any(args.out.iterdir()):
        raise SystemExit(f"Refusing to overwrite nonempty output directory: {args.out}")
    args.out.mkdir(parents=True, exist_ok=True)
    manifest, availability, parse, clocks, demand, intervals = [], [], [], [], [], []
    for site, unit, raw, times, nominal, p, q, channels in load_records(manifest, availability, parse):
        for ordering, values in (("raw_file_order", raw), ("sorted_analysis", times)):
            clocks.append(dict(site=site, unit=unit, ordering=ordering, **clock_summary(values, nominal)))
        dt = np.diff(times)
        for label, lo, hi in (("nonpositive", -np.inf, 0), ("0_to_half_nominal", 0, nominal / 2),
                              ("half_to_two_nominal", nominal / 2, 2 * nominal),
                              ("two_to_ten_nominal", 2 * nominal, 10 * nominal),
                              ("over_ten_nominal", 10 * nominal, np.inf)):
            selected = np.isfinite(dt) & (dt > lo) & (dt <= hi)
            intervals.append(dict(site=site, unit=unit, bin=label, count=int(selected.sum()),
                                  seconds=float(dt[selected].sum()), finite_pairs=int(np.isfinite(dt).sum())))
        for channel, values, rule in channels:
            flags = ms.flags(values, *rule["range"])
            variants = {"all_finite": np.isfinite(values),
                        "in_range_unflagged": flags["in_range"] & ~flags["flagged"]}
            for label, mask in variants.items():
                for clock in ("exact_nominal", "within_one_second", "positive_at_most_two_nominal"):
                    result = demand_summary(times, values, mask, rule["low"], rule["high"],
                                            rule["direction"], nominal, p, q, clock)
                    demand.append(dict(site=site, unit=unit, channel=channel, value_filter=label,
                                       missing_values=int(flags["missing"].sum()),
                                       flagged_values=int(flags["flagged"].sum()), **result))
    optional = []
    for name in ("actuator_state_log.csv", "reference_measurements.csv", "water_level_calibration.csv"):
        path = ROOT / "data/raw/hydroponic" / name
        optional.append({"file": str(path.relative_to(ROOT)), "exists": path.exists(),
                         "interpretation": "presence only; provenance/contents not validated"})
    ledger = frozen_ledger(manifest)
    tables = {"sampling": clocks, "interval_bins": intervals, "demand_runs": demand,
              "source_availability": availability, "chamber_parse": parse,
              "frozen_evidence": ledger, "parameter_provenance": provenance(),
              "optional_evidence_status": optional}
    for name, rows in tables.items():
        pd.DataFrame(rows).to_csv(args.out / f"{name}.csv", index=False)
    for path in (Path(__file__), ROOT / "scripts/74_multisite_audit.py", ROOT / "scripts/68_deployment_audit.py",
                 ROOT / "docs/theory/R6_EVIDENCE_METHODS.md", ROOT / "docs/theory/PROTOCOL_V2.md",
                 ROOT / "Code Files/Controller Firmware/README.md", ROOT / "docs/multisite/RESULTS.md",
                 ROOT / "docs/theory/RESULTS_V2.md"):
        manifest.append(source_record(path))
    metadata = {"utc": datetime.now(timezone.utc).isoformat(),
                "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                "python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__,
                "tables": {key: len(value) for key, value in tables.items()},
                "scope": "Descriptive existing-data assumption coverage; no theorem or physical validation",
                "sources": sorted({r["path"]: r for r in manifest}.values(), key=lambda r: r["path"])}
    (args.out / "manifest.json").write_text(json.dumps(metadata, indent=2, allow_nan=False) + "\n")
    print(json.dumps(metadata["tables"], indent=2))


if __name__ == "__main__":
    main()
