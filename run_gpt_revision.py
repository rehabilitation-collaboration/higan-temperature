"""GPT Major Revision response: sensitivity analyses and statistical corrections.

Implements:
1. Full-year PELT sensitivity analysis (no +-60d restriction)
2. Benjamini-Hochberg multiple comparison correction
3. Effect size (Cohen's d) calculation
4. Wilcoxon block bootstrap (temporal dependence)
5. Mann-Kendall variance correction (autocorrelation)

Usage:
    source .venv/bin/activate
    python run_gpt_revision.py
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

sys.path.insert(0, str(Path(__file__).parent))

from src.data.constants import STATIONS
from src.analysis.change_point import detect_change_points_single_year

PROJECT_ROOT = Path(__file__).parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
RESULTS_DIR = PROJECT_ROOT / "output" / "results"


# ---------------------------------------------------------------------------
# 1. Full-year PELT sensitivity analysis
# ---------------------------------------------------------------------------

def find_nearest_to_equinox(change_points: list[int], equinox_doy: int) -> dict:
    """Find the change point nearest to equinox WITHOUT search window restriction."""
    if not change_points:
        return {"cp": None, "offset": None}
    cps = np.array(change_points)
    idx = np.argmin(np.abs(cps - equinox_doy))
    return {"cp": int(cps[idx]), "offset": int(cps[idx] - equinox_doy)}


def run_full_year_pelt_sensitivity() -> pd.DataFrame:
    """Compare +-60d restricted vs unrestricted PELT change point selection."""
    print("\n=== 1. Full-year PELT Sensitivity Analysis ===")

    restricted = pd.read_csv(RESULTS_DIR / "change_points.csv")
    results = []

    for station_key in STATIONS:
        path = PROCESSED_DIR / f"{station_key}_processed.csv"
        if not path.exists():
            continue

        df = pd.read_csv(path, parse_dates=["date"])

        for year, year_df in df.groupby("year"):
            year_df = year_df.sort_values("doy")
            if len(year_df) < 350:
                continue

            n_days = 366 if (year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)) else 365
            temps = np.full(n_days, np.nan)
            for _, row in year_df.iterrows():
                doy_idx = int(row["doy"]) - 1
                if 0 <= doy_idx < n_days:
                    temps[doy_idx] = row["tavg"]

            cps = detect_change_points_single_year(temps)
            vernal_doy = int(year_df["vernal_doy"].iloc[0])
            autumnal_doy = int(year_df["autumnal_doy"].iloc[0])

            spring_unrestricted = find_nearest_to_equinox(cps, vernal_doy)
            autumn_unrestricted = find_nearest_to_equinox(cps, autumnal_doy)

            # Get restricted results for comparison
            row_restricted = restricted[
                (restricted["station"] == station_key) & (restricted["year"] == year)
            ]
            if row_restricted.empty:
                continue

            r = row_restricted.iloc[0]
            results.append({
                "year": year,
                "station": station_key,
                "spring_offset_restricted": r["spring_offset"] if pd.notna(r["spring_offset"]) else None,
                "spring_offset_unrestricted": spring_unrestricted["offset"],
                "autumn_offset_restricted": r["autumn_offset"] if pd.notna(r["autumn_offset"]) else None,
                "autumn_offset_unrestricted": autumn_unrestricted["offset"],
            })

    result_df = pd.DataFrame(results)
    result_df.to_csv(RESULTS_DIR / "pelt_sensitivity.csv", index=False)

    # Summary comparison
    print("\nComparison: restricted (+-60d) vs unrestricted PELT")
    for season in ["spring", "autumn"]:
        r_col = f"{season}_offset_restricted"
        u_col = f"{season}_offset_unrestricted"
        both_valid = result_df[[r_col, u_col]].dropna()
        if both_valid.empty:
            continue

        same = (both_valid[r_col] == both_valid[u_col]).sum()
        total = len(both_valid)
        diff = both_valid[r_col] - both_valid[u_col]

        print(f"\n  {season.upper()}:")
        print(f"    N (both valid): {total}")
        print(f"    Identical results: {same}/{total} ({same/total*100:.1f}%)")
        print(f"    Restricted median offset: {both_valid[r_col].median():+.1f}")
        print(f"    Unrestricted median offset: {both_valid[u_col].median():+.1f}")
        print(f"    Mean absolute difference: {diff.abs().mean():.2f} days")

        # For cases where unrestricted differs, check if the unrestricted CP
        # is outside the +-60d window
        differs = both_valid[both_valid[r_col] != both_valid[u_col]]
        outside_window = (differs[u_col].abs() > 60).sum() if len(differs) > 0 else 0
        print(f"    Differing results: {len(differs)}")
        print(f"    Of which outside +-60d window: {outside_window}")

    # Per-station summary
    print("\n  Per-station median offset comparison:")
    print(f"  {'Station':<12} {'Spring R':>10} {'Spring U':>10} {'Autumn R':>10} {'Autumn U':>10}")
    print(f"  {'-'*54}")
    for station in STATIONS:
        s = result_df[result_df["station"] == station]
        sr = s["spring_offset_restricted"].median()
        su = s["spring_offset_unrestricted"].median()
        ar = s["autumn_offset_restricted"].median()
        au = s["autumn_offset_unrestricted"].median()
        print(f"  {station:<12} {sr:>+10.1f} {su:>+10.1f} {ar:>+10.1f} {au:>+10.1f}")

    return result_df


# ---------------------------------------------------------------------------
# 2. Benjamini-Hochberg multiple comparison correction
# ---------------------------------------------------------------------------

def run_bh_correction() -> pd.DataFrame:
    """Apply BH correction to all hypothesis tests."""
    print("\n=== 2. Benjamini-Hochberg Multiple Comparison Correction ===")

    tests = []

    # Asymmetry tests (Wilcoxon signed-rank): 8 stations
    asym = pd.read_csv(RESULTS_DIR / "asymmetry_tests.csv")
    for _, row in asym.iterrows():
        if pd.notna(row["wilcoxon_p"]):
            tests.append({
                "test_id": f"asym_wilcoxon_{row['station']}",
                "table": "Table 4",
                "station": row["station"],
                "season": "spring-autumn",
                "test_type": "Wilcoxon signed-rank",
                "p_original": row["wilcoxon_p"],
            })

    # Mann-Kendall trend tests: 8 stations x 2 seasons = 16
    mk = pd.read_csv(RESULTS_DIR / "mann_kendall_trends.csv")
    for _, row in mk.iterrows():
        for season in ["spring", "autumn"]:
            p_col = f"{season}_p"
            if pd.notna(row[p_col]):
                tests.append({
                    "test_id": f"mk_{season}_{row['station']}",
                    "table": "Table 5a",
                    "station": row["station"],
                    "season": season,
                    "test_type": "Mann-Kendall",
                    "p_original": row[p_col],
                })

    test_df = pd.DataFrame(tests)
    p_values = test_df["p_original"].values

    # BH correction
    reject, p_adj, _, _ = multipletests(p_values, alpha=0.05, method="fdr_bh")
    test_df["p_adjusted"] = p_adj
    test_df["significant_original"] = test_df["p_original"] < 0.05
    test_df["significant_adjusted"] = reject

    test_df.to_csv(RESULTS_DIR / "bh_correction.csv", index=False)

    # Summary
    n_orig = test_df["significant_original"].sum()
    n_adj = test_df["significant_adjusted"].sum()
    print(f"\n  Total tests: {len(test_df)}")
    print(f"  Significant (uncorrected, p<0.05): {n_orig}")
    print(f"  Significant (BH-corrected, q<0.05): {n_adj}")

    changed = test_df[test_df["significant_original"] != test_df["significant_adjusted"]]
    if len(changed) > 0:
        print(f"\n  Tests that changed significance after BH correction:")
        for _, row in changed.iterrows():
            direction = "lost" if row["significant_original"] else "gained"
            print(f"    {row['test_id']}: p={row['p_original']:.4f} -> q={row['p_adjusted']:.4f} ({direction})")
    else:
        print("  No tests changed significance after BH correction.")

    print(f"\n  Full results:")
    print(f"  {'Test ID':<30} {'p':>8} {'q (BH)':>8} {'Sig?':>5}")
    print(f"  {'-'*53}")
    for _, row in test_df.sort_values("p_original").iterrows():
        sig = "*" if row["significant_adjusted"] else ""
        print(f"  {row['test_id']:<30} {row['p_original']:>8.4f} {row['p_adjusted']:>8.4f} {sig:>5}")

    return test_df


# ---------------------------------------------------------------------------
# 3. Effect size (Cohen's d)
# ---------------------------------------------------------------------------

def run_effect_size() -> pd.DataFrame:
    """Calculate Cohen's d for equinox offsets."""
    print("\n=== 3. Effect Size (Cohen's d) ===")

    cp = pd.read_csv(RESULTS_DIR / "change_points.csv")
    results = []

    for station in STATIONS:
        s = cp[cp["station"] == station]
        for season in ["spring", "autumn"]:
            offsets = s[f"{season}_offset"].dropna()
            if len(offsets) < 2:
                continue

            median_offset = offsets.median()
            mean_offset = offsets.mean()
            sd = offsets.std()

            # Cohen's d: mean / SD (how many SDs is the offset from zero?)
            d = mean_offset / sd if sd > 0 else None

            # Interpretation
            if d is not None:
                abs_d = abs(d)
                if abs_d < 0.2:
                    interpretation = "negligible"
                elif abs_d < 0.5:
                    interpretation = "small"
                elif abs_d < 0.8:
                    interpretation = "medium"
                else:
                    interpretation = "large"
            else:
                interpretation = "N/A"

            results.append({
                "station": station,
                "season": season,
                "n": len(offsets),
                "median_offset": median_offset,
                "mean_offset": mean_offset,
                "sd": sd,
                "cohens_d": d,
                "interpretation": interpretation,
            })

    result_df = pd.DataFrame(results)
    result_df.to_csv(RESULTS_DIR / "effect_sizes.csv", index=False)

    print(f"\n  {'Station':<12} {'Season':<8} {'Median':>8} {'Mean':>8} {'SD':>8} {'d':>8} {'Interp':<12}")
    print(f"  {'-'*68}")
    for _, row in result_df.iterrows():
        d_str = f"{row['cohens_d']:.3f}" if pd.notna(row["cohens_d"]) else "N/A"
        print(f"  {row['station']:<12} {row['season']:<8} {row['median_offset']:>+8.1f} "
              f"{row['mean_offset']:>+8.1f} {row['sd']:>8.1f} {d_str:>8} {row['interpretation']:<12}")

    return result_df


# ---------------------------------------------------------------------------
# 4. Wilcoxon block bootstrap
# ---------------------------------------------------------------------------

def block_bootstrap_wilcoxon(
    spring_abs: np.ndarray,
    autumn_abs: np.ndarray,
    n_bootstrap: int = 10000,
    block_length: int = 5,
    seed: int = 42,
) -> dict:
    """Block bootstrap test for Wilcoxon signed-rank with temporal dependence.

    Resamples paired (spring, autumn) in contiguous blocks to preserve
    autocorrelation structure, then computes the Wilcoxon statistic under H0.
    """
    rng = np.random.default_rng(seed)
    n = len(spring_abs)

    # Observed statistic
    diffs = spring_abs - autumn_abs
    obs_stat, _ = stats.wilcoxon(spring_abs, autumn_abs)

    # Center differences under H0 (subtract mean to create null)
    diffs_centered = diffs - diffs.mean()

    # Block bootstrap
    n_blocks = max(1, n // block_length)
    boot_stats = np.zeros(n_bootstrap)

    for i in range(n_bootstrap):
        # Sample block start indices
        starts = rng.integers(0, n - block_length + 1, size=n_blocks)
        indices = np.concatenate([np.arange(s, s + block_length) for s in starts])[:n]

        boot_diffs = diffs_centered[indices]
        # Reconstruct pseudo spring/autumn from centered diffs
        pseudo_spring = np.abs(boot_diffs)
        pseudo_autumn = np.zeros(n)

        try:
            stat, _ = stats.wilcoxon(pseudo_spring, pseudo_autumn)
            boot_stats[i] = stat
        except ValueError:
            boot_stats[i] = 0

    # Two-sided p-value
    p_boot = np.mean(boot_stats >= obs_stat) * 2
    p_boot = min(p_boot, 1.0)

    return {
        "obs_stat": obs_stat,
        "p_bootstrap": p_boot,
        "n_bootstrap": n_bootstrap,
        "block_length": block_length,
    }


def run_block_bootstrap() -> pd.DataFrame:
    """Run block bootstrap Wilcoxon for all stations."""
    print("\n=== 4. Wilcoxon Block Bootstrap ===")

    cp = pd.read_csv(RESULTS_DIR / "change_points.csv")
    asym = pd.read_csv(RESULTS_DIR / "asymmetry_tests.csv")
    results = []

    for station in STATIONS:
        s = cp[cp["station"] == station]
        paired = s[["year", "spring_offset", "autumn_offset"]].dropna()
        if len(paired) < 10:
            continue

        spring_abs = paired["spring_offset"].abs().values
        autumn_abs = paired["autumn_offset"].abs().values

        boot = block_bootstrap_wilcoxon(spring_abs, autumn_abs)

        # Get original p-value
        asym_row = asym[asym["station"] == station].iloc[0]
        p_orig = asym_row["wilcoxon_p"]

        results.append({
            "station": station,
            "n_paired": len(paired),
            "wilcoxon_p_original": p_orig,
            "wilcoxon_p_bootstrap": boot["p_bootstrap"],
            "significant_original": p_orig < 0.05 if pd.notna(p_orig) else False,
            "significant_bootstrap": boot["p_bootstrap"] < 0.05,
            "block_length": boot["block_length"],
            "n_bootstrap": boot["n_bootstrap"],
        })

    result_df = pd.DataFrame(results)
    result_df.to_csv(RESULTS_DIR / "block_bootstrap_wilcoxon.csv", index=False)

    print(f"\n  {'Station':<12} {'N':>4} {'p(orig)':>10} {'p(boot)':>10} {'Sig(O)':>7} {'Sig(B)':>7}")
    print(f"  {'-'*52}")
    for _, row in result_df.iterrows():
        so = "*" if row["significant_original"] else ""
        sb = "*" if row["significant_bootstrap"] else ""
        print(f"  {row['station']:<12} {row['n_paired']:>4} "
              f"{row['wilcoxon_p_original']:>10.4f} {row['wilcoxon_p_bootstrap']:>10.4f} "
              f"{so:>7} {sb:>7}")

    changed = result_df[result_df["significant_original"] != result_df["significant_bootstrap"]]
    if len(changed) > 0:
        print(f"\n  Conclusions changed for: {', '.join(changed['station'].tolist())}")
    else:
        print(f"\n  No conclusions changed with block bootstrap correction.")

    return result_df


# ---------------------------------------------------------------------------
# 5. Mann-Kendall variance correction
# ---------------------------------------------------------------------------

def run_mk_variance_correction() -> pd.DataFrame:
    """Run modified Mann-Kendall test with variance correction for autocorrelation."""
    print("\n=== 5. Mann-Kendall Variance Correction ===")

    import pymannkendall as mk_pkg

    cp = pd.read_csv(RESULTS_DIR / "change_points.csv")
    mk_orig = pd.read_csv(RESULTS_DIR / "mann_kendall_trends.csv")
    results = []

    for station in STATIONS:
        s = cp[cp["station"] == station].sort_values("year")

        for season in ["spring", "autumn"]:
            series = s[f"{season}_offset"].dropna()
            if len(series) < 10:
                continue

            # Original MK
            orig_row = mk_orig[mk_orig["station"] == station].iloc[0]
            p_orig = orig_row[f"{season}_p"]
            slope_orig = orig_row[f"{season}_slope"]

            # Modified MK (Hamed and Rao 1998 variance correction)
            try:
                mod_result = mk_pkg.hamed_rao_modification_test(series.values, alpha=0.05)
                p_mod = mod_result.p
                slope_mod = mod_result.slope
                trend_mod = mod_result.trend
            except Exception as e:
                print(f"  Warning: modified MK failed for {station} {season}: {e}")
                p_mod = None
                slope_mod = None
                trend_mod = "error"

            results.append({
                "station": station,
                "season": season,
                "n": len(series),
                "p_original": p_orig,
                "p_modified": p_mod,
                "slope_original": slope_orig,
                "slope_modified": slope_mod,
                "significant_original": p_orig < 0.05 if pd.notna(p_orig) else False,
                "significant_modified": p_mod < 0.05 if p_mod is not None else False,
                "trend_modified": trend_mod,
            })

    result_df = pd.DataFrame(results)
    result_df.to_csv(RESULTS_DIR / "mk_variance_correction.csv", index=False)

    print(f"\n  {'Station':<12} {'Season':<8} {'p(orig)':>10} {'p(mod)':>10} {'Slope':>8} {'Sig(O)':>7} {'Sig(M)':>7}")
    print(f"  {'-'*65}")
    for _, row in result_df.iterrows():
        so = "*" if row["significant_original"] else ""
        sm = "*" if row["significant_modified"] else ""
        p_mod_str = f"{row['p_modified']:.4f}" if pd.notna(row["p_modified"]) else "N/A"
        slope_str = f"{row['slope_modified']:+.4f}" if pd.notna(row["slope_modified"]) else "N/A"
        print(f"  {row['station']:<12} {row['season']:<8} "
              f"{row['p_original']:>10.4f} {p_mod_str:>10} {slope_str:>8} {so:>7} {sm:>7}")

    changed = result_df[result_df["significant_original"] != result_df["significant_modified"]]
    if len(changed) > 0:
        print(f"\n  Conclusions changed:")
        for _, row in changed.iterrows():
            direction = "lost" if row["significant_original"] else "gained"
            print(f"    {row['station']} {row['season']}: {direction} significance")
    else:
        print(f"\n  No conclusions changed with variance correction.")

    return result_df


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    print("=" * 70)
    print("GPT Major Revision: Sensitivity Analyses & Statistical Corrections")
    print("=" * 70)

    pelt_sens = run_full_year_pelt_sensitivity()
    bh = run_bh_correction()
    effect = run_effect_size()
    bootstrap = run_block_bootstrap()
    mk_corr = run_mk_variance_correction()

    print("\n" + "=" * 70)
    print("SUMMARY: All analyses complete")
    print("=" * 70)
    print(f"\nOutput files in {RESULTS_DIR}/:")
    print("  - pelt_sensitivity.csv")
    print("  - bh_correction.csv")
    print("  - effect_sizes.csv")
    print("  - block_bootstrap_wilcoxon.csv")
    print("  - mk_variance_correction.csv")

    # Key question: do any conclusions change?
    print("\n--- Robustness Check Summary ---")

    # PELT sensitivity
    for season in ["spring", "autumn"]:
        r_col = f"{season}_offset_restricted"
        u_col = f"{season}_offset_unrestricted"
        both = pelt_sens[[r_col, u_col]].dropna()
        if len(both) > 0:
            same_pct = (both[r_col] == both[u_col]).mean() * 100
            print(f"  PELT {season}: {same_pct:.1f}% identical (restricted vs unrestricted)")

    # BH correction
    n_lost = ((bh["significant_original"]) & (~bh["significant_adjusted"])).sum()
    print(f"  BH correction: {n_lost} tests lost significance")

    # Block bootstrap
    n_changed_boot = (bootstrap["significant_original"] != bootstrap["significant_bootstrap"]).sum()
    print(f"  Block bootstrap: {n_changed_boot} stations changed conclusion")

    # MK correction
    n_changed_mk = (mk_corr["significant_original"] != mk_corr["significant_modified"]).sum()
    print(f"  MK variance correction: {n_changed_mk} tests changed conclusion")


if __name__ == "__main__":
    main()
