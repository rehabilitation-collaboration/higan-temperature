"""Segmented regression analysis for temperature transition.

Fits piecewise linear models to annual temperature curves with
the equinox as a candidate breakpoint, then estimates the optimal
breakpoint and its confidence interval.
"""

import logging

import numpy as np
import pandas as pd
from scipy import optimize
from statsmodels.regression.linear_model import OLS
from statsmodels.tools import add_constant

from ..data.constants import COL_TAVG

logger = logging.getLogger(__name__)


def fit_segmented_regression(
    doy: np.ndarray,
    temp: np.ndarray,
    initial_breakpoint: int,
    window: int = 60,
) -> dict:
    """Fit a two-segment piecewise linear model to temperature data.

    Model: T(d) = a0 + a1*d + a2*max(d - bp, 0)
    where bp is the breakpoint (estimated).

    Args:
        doy: Day-of-year values (subset around equinox).
        temp: Temperature values corresponding to doy.
        initial_breakpoint: Starting estimate for breakpoint (equinox DOY).
        window: Search range around initial_breakpoint.

    Returns:
        Dict with: optimal_bp, bp_ci_lower, bp_ci_upper, slope_before,
        slope_after, r_squared, residual_std, n_obs.
    """
    valid = ~np.isnan(temp) & ~np.isnan(doy)
    doy_clean = doy[valid].astype(float)
    temp_clean = temp[valid].astype(float)

    if len(doy_clean) < 20:
        return _empty_result()

    # Grid search for optimal breakpoint
    bp_min = max(initial_breakpoint - window, int(doy_clean.min()) + 10)
    bp_max = min(initial_breakpoint + window, int(doy_clean.max()) - 10)

    if bp_min >= bp_max:
        return _empty_result()

    best_rss = np.inf
    best_bp = initial_breakpoint

    for bp in range(bp_min, bp_max + 1):
        rss = _compute_rss(doy_clean, temp_clean, bp)
        if rss < best_rss:
            best_rss = rss
            best_bp = bp

    # Fit final model at optimal breakpoint
    X = _design_matrix(doy_clean, best_bp)
    model = OLS(temp_clean, X).fit()

    # Bootstrap confidence interval for breakpoint
    ci_lower, ci_upper = _bootstrap_breakpoint_ci(
        doy_clean, temp_clean, initial_breakpoint, window, n_boot=1000
    )

    slope_before = model.params[1]
    slope_after = model.params[1] + model.params[2]

    return {
        "optimal_bp": best_bp,
        "bp_ci_lower": ci_lower,
        "bp_ci_upper": ci_upper,
        "slope_before": slope_before,
        "slope_after": slope_after,
        "slope_change": model.params[2],
        "r_squared": model.rsquared,
        "residual_std": np.sqrt(model.mse_resid),
        "n_obs": len(doy_clean),
    }


def _design_matrix(doy: np.ndarray, bp: int) -> np.ndarray:
    """Create design matrix for segmented regression."""
    x1 = doy
    x2 = np.maximum(doy - bp, 0)
    return add_constant(np.column_stack([x1, x2]))


def _compute_rss(doy: np.ndarray, temp: np.ndarray, bp: int) -> float:
    """Compute residual sum of squares for a given breakpoint."""
    X = _design_matrix(doy, bp)
    try:
        model = OLS(temp, X).fit()
        return model.ssr
    except Exception:
        return np.inf


def _bootstrap_breakpoint_ci(
    doy: np.ndarray,
    temp: np.ndarray,
    initial_bp: int,
    window: int,
    n_boot: int = 1000,
    alpha: float = 0.05,
) -> tuple[int, int]:
    """Bootstrap 95% CI for the breakpoint location."""
    n = len(doy)
    bp_min = max(initial_bp - window, int(doy.min()) + 10)
    bp_max = min(initial_bp + window, int(doy.max()) - 10)

    if bp_min >= bp_max:
        return initial_bp, initial_bp

    rng = np.random.default_rng(42)
    boot_bps = []

    for _ in range(n_boot):
        idx = rng.choice(n, size=n, replace=True)
        doy_b = doy[idx]
        temp_b = temp[idx]

        best_rss = np.inf
        best_bp = initial_bp
        for bp in range(bp_min, bp_max + 1, 2):  # step=2 for speed
            rss = _compute_rss(doy_b, temp_b, bp)
            if rss < best_rss:
                best_rss = rss
                best_bp = bp

        boot_bps.append(best_bp)

    boot_bps = np.array(boot_bps)
    ci_lower = int(np.percentile(boot_bps, 100 * alpha / 2))
    ci_upper = int(np.percentile(boot_bps, 100 * (1 - alpha / 2)))
    return ci_lower, ci_upper


def analyze_station_segmented(
    df: pd.DataFrame,
    station_key: str,
    window_days: int = 60,
) -> pd.DataFrame:
    """Run segmented regression for all years of one station.

    Analyzes both spring (around vernal equinox) and autumn (around autumnal).

    Returns DataFrame with one row per year × season combination.
    """
    results = []

    for year, year_df in df.groupby("year"):
        year_df = year_df.sort_values("doy")
        if len(year_df) < 350:
            continue

        vernal_doy = int(year_df["vernal_doy"].iloc[0])
        autumnal_doy = int(year_df["autumnal_doy"].iloc[0])

        for season, eq_doy in [("spring", vernal_doy), ("autumn", autumnal_doy)]:
            # Extract window around equinox
            mask = (year_df["doy"] >= eq_doy - window_days) & (
                year_df["doy"] <= eq_doy + window_days
            )
            window_df = year_df[mask]

            if len(window_df) < 30:
                continue

            doy_arr = window_df["doy"].values
            temp_arr = window_df[COL_TAVG].values

            result = fit_segmented_regression(doy_arr, temp_arr, eq_doy, window_days)

            results.append({
                "year": year,
                "station": station_key,
                "season": season,
                "equinox_doy": eq_doy,
                **result,
            })

    return pd.DataFrame(results)


def _empty_result() -> dict:
    return {
        "optimal_bp": None,
        "bp_ci_lower": None,
        "bp_ci_upper": None,
        "slope_before": None,
        "slope_after": None,
        "slope_change": None,
        "r_squared": None,
        "residual_std": None,
        "n_obs": 0,
    }
