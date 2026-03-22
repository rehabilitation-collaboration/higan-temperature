"""Run full analysis pipeline: preprocess -> PELT -> segmented regression -> trends -> figures.

Usage:
    python run_analysis.py                  # All stations (requires downloaded data)
    python run_analysis.py tokyo            # Single station
    python run_analysis.py --skip-preprocess # Skip preprocessing (use existing processed data)
"""

import argparse
import logging
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))

from src.data.constants import STATIONS
from src.data.preprocess import preprocess_all
from src.analysis.change_point import analyze_station
from src.analysis.segmented_regression import analyze_station_segmented
from src.analysis.trend import analyze_temporal_trends, analyze_era_comparison
from src.analysis.descriptive import (
    compute_higan_comparison,
    compute_annual_profile,
    test_spring_autumn_asymmetry,
)
from src.analysis.visualize import (
    plot_annual_profile_with_equinox,
    plot_offset_histogram,
    plot_offset_timeseries,
    plot_latitude_comparison,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(Path(__file__).parent / "analysis.log"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_DIR = PROJECT_ROOT / "output"
FIGURES_DIR = OUTPUT_DIR / "figures"
RESULTS_DIR = OUTPUT_DIR / "results"


def run_preprocessing(station_keys: list[str] | None = None) -> tuple[pd.DataFrame, list[dict]]:
    """Run preprocessing pipeline."""
    logger.info("=== Phase 1: Preprocessing ===")
    combined, reports = preprocess_all(RAW_DIR, PROCESSED_DIR, station_keys)
    logger.info("Preprocessed %d stations, %d total records", len(reports), len(combined))

    report_df = pd.DataFrame(reports)
    print("\n--- Data Quality Report ---")
    print(report_df.to_string(index=False))
    print()
    return combined, reports


def run_change_point_analysis(station_keys: list[str]) -> pd.DataFrame:
    """Run PELT change point detection for all stations."""
    logger.info("=== Phase 2b: Change Point Detection (PELT) ===")
    all_cp = []

    for key in station_keys:
        path = PROCESSED_DIR / f"{key}_processed.csv"
        if not path.exists():
            logger.warning("Skipping %s: processed data not found", key)
            continue

        df = pd.read_csv(path, parse_dates=["date"])
        cp_results = analyze_station(df, key)
        all_cp.append(cp_results)
        logger.info(
            "%s: %d years analyzed, spring offset median=%.1f, autumn offset median=%.1f",
            key,
            len(cp_results),
            cp_results["spring_offset"].median() if cp_results["spring_offset"].notna().any() else float("nan"),
            cp_results["autumn_offset"].median() if cp_results["autumn_offset"].notna().any() else float("nan"),
        )

    combined_cp = pd.concat(all_cp, ignore_index=True)
    combined_cp.to_csv(RESULTS_DIR / "change_points.csv", index=False)
    logger.info("Change point results saved: %d rows", len(combined_cp))
    return combined_cp


def run_segmented_regression(station_keys: list[str]) -> pd.DataFrame:
    """Run segmented regression for all stations."""
    logger.info("=== Phase 2c: Segmented Regression ===")
    all_seg = []

    for key in station_keys:
        path = PROCESSED_DIR / f"{key}_processed.csv"
        if not path.exists():
            continue

        df = pd.read_csv(path, parse_dates=["date"])
        seg_results = analyze_station_segmented(df, key)
        all_seg.append(seg_results)
        logger.info("%s: %d season-year combinations analyzed", key, len(seg_results))

    combined_seg = pd.concat(all_seg, ignore_index=True)
    combined_seg.to_csv(RESULTS_DIR / "segmented_regression.csv", index=False)
    logger.info("Segmented regression results saved: %d rows", len(combined_seg))
    return combined_seg


def run_descriptive(station_keys: list[str]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Run descriptive statistics."""
    logger.info("=== Phase 2a: Descriptive Statistics ===")
    all_higan = []
    all_profiles = []

    for key in station_keys:
        path = PROCESSED_DIR / f"{key}_processed.csv"
        if not path.exists():
            continue

        df = pd.read_csv(path, parse_dates=["date"])
        higan = compute_higan_comparison(df)
        profile = compute_annual_profile(df, key)
        all_higan.append(higan)
        all_profiles.append(profile)

    combined_higan = pd.concat(all_higan, ignore_index=True)
    combined_profiles = pd.concat(all_profiles, ignore_index=True)

    combined_higan.to_csv(RESULTS_DIR / "higan_comparison.csv", index=False)
    combined_profiles.to_csv(RESULTS_DIR / "annual_profiles.csv", index=False)
    logger.info("Descriptive stats saved: %d higan comparisons, %d profile rows",
                len(combined_higan), len(combined_profiles))
    return combined_higan, combined_profiles


def run_trend_analysis(cp_results: pd.DataFrame, station_keys: list[str]) -> tuple[list[dict], pd.DataFrame]:
    """Run Mann-Kendall trend analysis."""
    logger.info("=== Phase 2e: Trend Analysis (Mann-Kendall) ===")
    all_trends = []
    all_eras = []

    for key in station_keys:
        station_cp = cp_results[cp_results["station"] == key]
        if len(station_cp) < 10:
            logger.warning("Skipping trend for %s: only %d years", key, len(station_cp))
            continue

        trend = analyze_temporal_trends(station_cp, key)
        all_trends.append(trend)

        era_df = analyze_era_comparison(station_cp, key)
        all_eras.append(era_df)

    trend_df = pd.DataFrame(all_trends)
    trend_df.to_csv(RESULTS_DIR / "mann_kendall_trends.csv", index=False)

    era_combined = pd.concat(all_eras, ignore_index=True) if all_eras else pd.DataFrame()
    if not era_combined.empty:
        era_combined.to_csv(RESULTS_DIR / "era_comparison.csv", index=False)

    logger.info("Trend results saved: %d stations", len(all_trends))
    return all_trends, era_combined


def run_asymmetry_test(cp_results: pd.DataFrame, station_keys: list[str]) -> list[dict]:
    """Run spring-autumn asymmetry tests."""
    logger.info("=== Phase 2f: Spring-Autumn Asymmetry ===")
    results = []
    for key in station_keys:
        station_cp = cp_results[cp_results["station"] == key]
        asym = test_spring_autumn_asymmetry(station_cp, key)
        results.append(asym)

    asym_df = pd.DataFrame(results)
    asym_df.to_csv(RESULTS_DIR / "asymmetry_tests.csv", index=False)
    logger.info("Asymmetry test results saved: %d stations", len(results))

    # Print summary
    for r in results:
        sig = "*" if r.get("significant") else ""
        logger.info(
            "%s: spring |offset| median=%.1f, autumn |offset| median=%.1f, Wilcoxon p=%s %s",
            r["station"],
            r.get("spring_abs_median") or float("nan"),
            r.get("autumn_abs_median") or float("nan"),
            f"{r['wilcoxon_p']:.4f}" if r.get("wilcoxon_p") is not None else "N/A",
            sig,
        )
    return results


def run_visualizations(
    cp_results: pd.DataFrame,
    profiles: pd.DataFrame,
    station_keys: list[str],
) -> None:
    """Generate all figures."""
    logger.info("=== Phase 2: Visualization ===")
    import matplotlib
    matplotlib.use("Agg")

    eq_table = pd.read_csv(PROCESSED_DIR / "equinox_dates.csv")
    mean_vernal = eq_table["vernal_doy"].mean()
    mean_autumnal = eq_table["autumnal_doy"].mean()

    for key in station_keys:
        station_name = STATIONS[key].name_en

        # Annual profile
        profile = profiles[profiles["station"] == key]
        if not profile.empty:
            plot_annual_profile_with_equinox(
                profile, station_name, mean_vernal, mean_autumnal,
                FIGURES_DIR / f"profile_{key}.png",
            )

        # Offset histogram
        station_cp = cp_results[cp_results["station"] == key]
        if not station_cp.empty:
            plot_offset_histogram(station_cp, station_name,
                                  FIGURES_DIR / f"offset_hist_{key}.png")
            plot_offset_timeseries(station_cp, station_name,
                                   FIGURES_DIR / f"offset_ts_{key}.png")

    # Multi-station latitude comparison (only if multiple stations)
    if len(station_keys) > 1:
        plot_latitude_comparison(cp_results, STATIONS,
                                 FIGURES_DIR / "latitude_comparison.png")

    logger.info("Figures saved to %s", FIGURES_DIR)


def print_summary(
    cp_results: pd.DataFrame,
    trends: list[dict],
    era_df: pd.DataFrame,
    asymmetry: list[dict] | None = None,
) -> None:
    """Print summary of key findings."""
    print("\n" + "=" * 70)
    print("ANALYSIS SUMMARY")
    print("=" * 70)

    # Overall offset statistics
    for season in ["spring", "autumn"]:
        col = f"{season}_offset"
        offsets = cp_results[col].dropna()
        if len(offsets) == 0:
            continue
        print(f"\n{season.upper()} equinox transition:")
        print(f"  N years (all stations): {len(offsets)}")
        print(f"  Median offset: {offsets.median():+.1f} days")
        print(f"  Mean offset:   {offsets.mean():+.1f} days (SD {offsets.std():.1f})")
        print(f"  IQR:           [{offsets.quantile(0.25):+.1f}, {offsets.quantile(0.75):+.1f}]")
        print(f"  Within +/-7d:  {(offsets.abs() <= 7).mean() * 100:.1f}%")

    # Per-station summary
    print(f"\n{'Station':<12} {'Spring med':>10} {'Spring SD':>10} {'Autumn med':>10} {'Autumn SD':>10}")
    print("-" * 54)
    for key, group in cp_results.groupby("station"):
        sp = group["spring_offset"].dropna()
        au = group["autumn_offset"].dropna()
        print(f"{key:<12} {sp.median():>+10.1f} {sp.std():>10.1f} {au.median():>+10.1f} {au.std():>10.1f}")

    # Trend summary
    if trends:
        print("\nMann-Kendall Trend Tests:")
        for t in trends:
            for season in ["spring", "autumn"]:
                sig = t.get(f"{season}_significant", False)
                slope = t.get(f"{season}_slope")
                p = t.get(f"{season}_p")
                if slope is not None:
                    marker = "*" if sig else ""
                    print(f"  {t['station']} {season}: slope={slope:+.3f} d/yr, p={p:.4f} {marker}")

    # Era comparison
    if not era_df.empty:
        print("\nEra Comparison (median offset in days):")
        pivot = era_df.pivot_table(
            values="median_offset", index="station", columns=["season", "era"]
        )
        print(pivot.to_string())

    # Asymmetry results
    if asymmetry:
        print("\nSpring-Autumn Asymmetry (Wilcoxon signed-rank on |offset|):")
        for r in asymmetry:
            if r.get("wilcoxon_p") is not None:
                sig = "*" if r["significant"] else ""
                print(f"  {r['station']}: spring |med|={r['spring_abs_median']:.1f}d, "
                      f"autumn |med|={r['autumn_abs_median']:.1f}d, p={r['wilcoxon_p']:.4f} {sig}")
            else:
                print(f"  {r['station']}: insufficient paired data (n={r['n_paired_years']})")

    print("\n" + "=" * 70)


def main():
    parser = argparse.ArgumentParser(description="Run higan-temperature analysis")
    parser.add_argument("stations", nargs="*", help="Station keys (default: all available)")
    parser.add_argument("--skip-preprocess", action="store_true",
                        help="Skip preprocessing, use existing processed data")
    args = parser.parse_args()

    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # Determine available stations
    if args.stations:
        station_keys = args.stations
    else:
        # Use all stations that have raw data
        available = [k for k in STATIONS if (RAW_DIR / f"{k}_daily.csv").exists()]
        if not available:
            logger.error("No raw data found in %s. Run download_all.py first.", RAW_DIR)
            sys.exit(1)
        station_keys = available

    logger.info("Stations to analyze: %s", station_keys)

    # Step 1: Preprocessing
    if not args.skip_preprocess:
        run_preprocessing(station_keys)
    else:
        logger.info("Skipping preprocessing (--skip-preprocess)")

    # Step 2a: Descriptive statistics
    higan_comp, profiles = run_descriptive(station_keys)

    # Step 2b: Change point detection
    cp_results = run_change_point_analysis(station_keys)

    # Step 2c: Segmented regression
    seg_results = run_segmented_regression(station_keys)

    # Step 2e: Trend analysis
    trends, era_df = run_trend_analysis(cp_results, station_keys)

    # Step 2f: Spring-autumn asymmetry
    asymmetry_results = run_asymmetry_test(cp_results, station_keys)

    # Visualizations
    run_visualizations(cp_results, profiles, station_keys)

    # Summary
    print_summary(cp_results, trends, era_df, asymmetry_results)

    logger.info("Analysis complete! Results in %s, figures in %s", RESULTS_DIR, FIGURES_DIR)


if __name__ == "__main__":
    main()
