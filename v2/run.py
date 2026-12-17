"""Runs the reanalysis and writes its results into v2/results/.

Usage (from the repository root):
    python -I v2/run.py --processed <folder with <station>_processed.csv>
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from changepoints import change_point_table  # noqa: E402
from config import FIRST, RESULTS, TARGETS, load_settings  # noqa: E402
from data import all_series  # noqa: E402
from measures import first_version_offsets, offset_summary, shifted_target_summary  # noqa: E402
from segmented import segmented_offsets  # noqa: E402
from station_tests import bh_correct, counts, station_tests, synthetic_rates, tests_frame  # noqa: E402


def one_setting(t):
    shifted, curves = shifted_target_summary(t)
    off = first_version_offsets(t)
    tests = bh_correct(station_tests(off))
    return {"shifted_target": shifted, "offsets": offset_summary(off), "tests": tests, "counts": counts(tests)}, curves, off


def grid_row(name, s, r):
    c = r["counts"]
    row = {"setting": name, **{k: s[k] for k in ("jump", "pen", "min_size", "gamma")}}
    for season in ("spring", "autumn"):
        p = r["shifted_target"][season]["pooled"]
        row[season + "_median_distance"] = p["median_distance_equinox"]
        row[season + "_share_days_as_close_pct"] = p["share_days_as_close_pct"]
        row[season + "_median_offset"] = r["offsets"][season]["pooled"]["median_offset"]
    row["n_distance_significant"] = len(c["significant"]["distance_p"])
    row["n_signed_significant"] = len(c["significant"]["signed_p"])
    row["n_autumn_closer"] = len(c["autumn_closer"])
    row["n_spring_closer"] = len(c["spring_closer"])
    row["n_autumn_slope_positive"] = len(c["autumn_slope_positive"])
    row["n_autumn_trend_significant"] = len(c["significant"]["autumn_trend_p"])
    # added after the first results: the distance difference by direction
    sig = c["significant"]["distance_p"]
    row["n_distance_significant_autumn_nearer"] = sum(r["tests"][s]["distance_median"] > 0 for s in sig)
    row["n_distance_significant_spring_nearer"] = sum(r["tests"][s]["distance_median"] < 0 for s in sig)
    # added after the first results: the signed difference by direction
    sig = c["significant"]["signed_p"]
    row["n_signed_significant_spring_later"] = sum(r["tests"][s]["signed_median"] > 0 for s in sig)
    row["n_signed_significant_spring_earlier"] = sum(r["tests"][s]["signed_median"] < 0 for s in sig)
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--processed", required=True)
    args = ap.parse_args()
    RESULTS.mkdir(exist_ok=True)
    settings = load_settings()
    table = change_point_table(all_series(args.processed), settings)
    out, grid = {"settings_file": "v2/settings.tsv", "first_setting": FIRST}, []
    for s in settings:
        r, curves, off = one_setting(table[table.setting == s["name"]])
        grid.append(grid_row(s["name"], s, r))
        if s["name"] == FIRST:
            out["first"] = r
            out["first"]["synthetic_rejection"] = synthetic_rates(off)
            pd.DataFrame({"target_doy": list(TARGETS), **{k + "_median_distance": v for k, v in curves.items()}}).to_csv(
                RESULTS / "shifted_target_curve.csv", index=False)
            off.to_csv(RESULTS / "first_offsets.csv", index=False)
            tests_frame(r["tests"]).to_csv(RESULTS / "first_tests.csv", index=False)
    seg = segmented_offsets(args.processed)
    seg.to_csv(RESULTS / "segmented_offsets.csv", index=False)
    out["segmented"] = offset_summary(seg)
    pd.DataFrame(grid).to_csv(RESULTS / "grid.csv", index=False)
    cp = table.assign(cps=table.cps.map(lambda k: " ".join(map(str, k))))
    cp.to_csv(RESULTS / "change_points.csv", index=False)
    with open(RESULTS / "results.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
    print("wrote", RESULTS)


if __name__ == "__main__":
    main()
