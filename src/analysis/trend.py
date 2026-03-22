"""Temporal trend analysis for temperature transition points.

Uses Mann-Kendall test to detect secular trends in:
- Change point locations (are transitions shifting over time?)
- Offset from equinox (is the proverb becoming less accurate?)
"""

import logging

import numpy as np
import pandas as pd
import pymannkendall as mk

logger = logging.getLogger(__name__)


def mann_kendall_test(series: pd.Series, alpha: float = 0.05) -> dict:
    """Run Mann-Kendall trend test on a time series.

    Returns dict with: trend, p, z, tau, slope (Sen's slope),
    intercept, significant.
    """
    clean = series.dropna()
    if len(clean) < 10:
        return {
            "trend": "insufficient_data",
            "p": None,
            "z": None,
            "tau": None,
            "slope": None,
            "intercept": None,
            "significant": False,
            "n": len(clean),
        }

    result = mk.original_test(clean.values, alpha=alpha)
    return {
        "trend": result.trend,
        "p": result.p,
        "z": result.z,
        "tau": result.Tau,
        "slope": result.slope,
        "intercept": result.intercept,
        "significant": result.p < alpha,
        "n": len(clean),
    }


def analyze_temporal_trends(
    cp_results: pd.DataFrame,
    station_key: str,
) -> dict:
    """Analyze temporal trends in change point offsets for one station.

    Args:
        cp_results: Output of change_point.analyze_station(),
            with columns: year, spring_offset, autumn_offset.
        station_key: Station identifier.

    Returns:
        Dict with trend test results for spring and autumn offsets.
    """
    results = {"station": station_key}

    for season in ["spring", "autumn"]:
        col = f"{season}_offset"
        if col not in cp_results.columns:
            continue

        series = cp_results.set_index("year")[col].dropna()
        mk_result = mann_kendall_test(series)

        for key, val in mk_result.items():
            results[f"{season}_{key}"] = val

    return results


def analyze_era_comparison(
    cp_results: pd.DataFrame,
    station_key: str,
    era_boundaries: list[int] | None = None,
) -> pd.DataFrame:
    """Compare change point distributions across eras.

    Default eras: 1950-1979, 1980-1999, 2000-2025 (pre-warming,
    early warming, accelerated warming).
    """
    if era_boundaries is None:
        era_boundaries = [1950, 1980, 2000, 2026]

    era_labels = []
    for i in range(len(era_boundaries) - 1):
        era_labels.append(f"{era_boundaries[i]}-{era_boundaries[i + 1] - 1}")

    results = []
    for i, label in enumerate(era_labels):
        start = era_boundaries[i]
        end = era_boundaries[i + 1]
        era_df = cp_results[(cp_results["year"] >= start) & (cp_results["year"] < end)]

        if len(era_df) == 0:
            continue

        for season in ["spring", "autumn"]:
            col = f"{season}_offset"
            if col not in era_df.columns:
                continue

            offsets = era_df[col].dropna()
            results.append({
                "station": station_key,
                "era": label,
                "season": season,
                "n_years": len(offsets),
                "mean_offset": offsets.mean() if len(offsets) > 0 else None,
                "median_offset": offsets.median() if len(offsets) > 0 else None,
                "std_offset": offsets.std() if len(offsets) > 1 else None,
                "pct_within_7d": (offsets.abs() <= 7).mean() * 100 if len(offsets) > 0 else None,
            })

    return pd.DataFrame(results)
