"""Descriptive statistics for temperature around equinoxes.

Provides basic comparisons (higan pre vs post) and annual temperature profiles.
"""

import numpy as np
import pandas as pd
from scipy import stats

from ..data.constants import COL_TAVG, HIGAN_WINDOW_DAYS


def compute_higan_comparison(
    df: pd.DataFrame,
    window_days: int = HIGAN_WINDOW_DAYS,
) -> pd.DataFrame:
    """Compare mean temperature before vs after equinox for each year.

    For each year × season, computes:
    - mean_pre: mean tavg in [equinox - window, equinox - 1]
    - mean_post: mean tavg in [equinox + 1, equinox + window]
    - diff: mean_post - mean_pre
    - t_stat, p_value: Welch's t-test
    """
    results = []

    for year, year_df in df.groupby("year"):
        for season, offset_col in [
            ("spring", "days_from_vernal"),
            ("autumn", "days_from_autumnal"),
        ]:
            if offset_col not in year_df.columns:
                continue

            pre = year_df[
                (year_df[offset_col] >= -window_days) & (year_df[offset_col] < 0)
            ][COL_TAVG].dropna()

            post = year_df[
                (year_df[offset_col] > 0) & (year_df[offset_col] <= window_days)
            ][COL_TAVG].dropna()

            if len(pre) < 3 or len(post) < 3:
                continue

            diff = post.mean() - pre.mean()
            t_stat, p_val = stats.ttest_ind(post, pre, equal_var=False)

            results.append({
                "year": year,
                "station": df["station"].iloc[0],
                "season": season,
                "mean_pre": pre.mean(),
                "mean_post": post.mean(),
                "diff": diff,
                "t_stat": t_stat,
                "p_value": p_val,
                "n_pre": len(pre),
                "n_post": len(post),
            })

    return pd.DataFrame(results)


def test_spring_autumn_asymmetry(
    cp_results: pd.DataFrame,
    station_key: str,
) -> dict:
    """Test whether spring and autumn equinox offsets differ significantly.

    Uses Wilcoxon signed-rank test (paired by year) and independent Mann-Whitney U.

    Returns dict with test statistics and descriptive comparison.
    """
    paired = cp_results[["year", "spring_offset", "autumn_offset"]].dropna()

    result = {
        "station": station_key,
        "n_paired_years": len(paired),
        "spring_median": None,
        "autumn_median": None,
        "spring_abs_median": None,
        "autumn_abs_median": None,
    }

    if len(paired) < 10:
        result["wilcoxon_p"] = None
        result["wilcoxon_stat"] = None
        result["mannwhitney_p"] = None
        result["significant"] = False
        return result

    spring = paired["spring_offset"]
    autumn = paired["autumn_offset"]

    result["spring_median"] = spring.median()
    result["autumn_median"] = autumn.median()
    result["spring_abs_median"] = spring.abs().median()
    result["autumn_abs_median"] = autumn.abs().median()

    # Wilcoxon signed-rank on absolute offsets (paired by year)
    try:
        w_stat, w_p = stats.wilcoxon(spring.abs(), autumn.abs())
        result["wilcoxon_stat"] = w_stat
        result["wilcoxon_p"] = w_p
    except ValueError:
        result["wilcoxon_stat"] = None
        result["wilcoxon_p"] = None

    # Mann-Whitney U on raw offsets (spring vs autumn direction)
    u_stat, u_p = stats.mannwhitneyu(spring, autumn, alternative="two-sided")
    result["mannwhitney_stat"] = u_stat
    result["mannwhitney_p"] = u_p

    result["significant"] = (result.get("wilcoxon_p") or 1.0) < 0.05
    return result


def compute_annual_profile(
    df: pd.DataFrame,
    station_key: str,
) -> pd.DataFrame:
    """Compute mean daily temperature profile across all years.

    Returns DataFrame with columns: doy, mean_tavg, std_tavg, n_years.
    """
    profile = (
        df.groupby("doy")[COL_TAVG]
        .agg(["mean", "std", "count"])
        .reset_index()
    )
    profile.columns = ["doy", "mean_tavg", "std_tavg", "n_years"]
    profile["station"] = station_key
    return profile
