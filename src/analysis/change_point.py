"""Change point detection for temperature transition analysis.

Uses PELT algorithm to detect temperature regime shifts within each year,
then compares detected change points with equinox dates.
"""

import logging

import numpy as np
import pandas as pd
import ruptures as rpt

from ..data.constants import COL_DATE, COL_STATION, COL_TAVG

logger = logging.getLogger(__name__)

# PELT parameters
MIN_SEGMENT_SIZE = 14  # minimum 2 weeks between change points
PENALTY_VALUE = "bic"  # Bayesian Information Criterion for model selection


def detect_change_points_single_year(
    daily_temps: np.ndarray,
    min_size: int = MIN_SEGMENT_SIZE,
    penalty: str = PENALTY_VALUE,
) -> list[int]:
    """Detect change points in a single year's daily temperature series.

    Args:
        daily_temps: Array of daily mean temperatures (365 or 366 values).
            NaN values are interpolated before analysis.
        min_size: Minimum segment size between change points.
        penalty: Penalty method for PELT ('bic', 'aic', or numeric value).

    Returns:
        List of change point indices (day-of-year, 1-indexed).
        Does not include the final point (end of year).
    """
    signal = daily_temps.copy()

    # Interpolate NaNs for PELT (it requires complete data)
    nan_mask = np.isnan(signal)
    if nan_mask.all():
        return []
    if nan_mask.any():
        x = np.arange(len(signal))
        signal[nan_mask] = np.interp(x[nan_mask], x[~nan_mask], signal[~nan_mask])

    algo = rpt.Pelt(model="rbf", min_size=min_size).fit(signal.reshape(-1, 1))
    change_points = algo.predict(pen=_resolve_penalty(penalty, len(signal)))

    # Remove the last element (always equals len(signal))
    return [cp for cp in change_points if cp < len(signal)]


def _resolve_penalty(penalty: str | float, n: int) -> float:
    """Resolve penalty string to numeric value."""
    if isinstance(penalty, (int, float)):
        return float(penalty)
    if penalty == "bic":
        return np.log(n) * 2  # BIC-like penalty
    if penalty == "aic":
        return 4.0
    return np.log(n) * 2  # default to BIC


def find_seasonal_transitions(
    change_points: list[int],
    vernal_doy: int,
    autumnal_doy: int,
    search_window: int = 60,
) -> dict:
    """Identify the change points closest to equinoxes.

    Args:
        change_points: List of detected change point DOYs.
        vernal_doy: Day-of-year of vernal equinox.
        autumnal_doy: Day-of-year of autumnal equinox.
        search_window: Maximum days from equinox to search for transition.

    Returns:
        Dict with keys:
        - spring_cp: Nearest change point to vernal equinox (or None)
        - spring_offset: Days between spring_cp and vernal equinox
        - autumn_cp: Nearest change point to autumnal equinox (or None)
        - autumn_offset: Days between autumn_cp and autumnal equinox
    """
    result = {
        "spring_cp": None,
        "spring_offset": None,
        "autumn_cp": None,
        "autumn_offset": None,
    }

    if not change_points:
        return result

    cps = np.array(change_points)

    # Spring: find CP nearest to vernal equinox within window
    spring_mask = np.abs(cps - vernal_doy) <= search_window
    if spring_mask.any():
        spring_candidates = cps[spring_mask]
        idx = np.argmin(np.abs(spring_candidates - vernal_doy))
        result["spring_cp"] = int(spring_candidates[idx])
        result["spring_offset"] = int(spring_candidates[idx] - vernal_doy)

    # Autumn: find CP nearest to autumnal equinox within window
    autumn_mask = np.abs(cps - autumnal_doy) <= search_window
    if autumn_mask.any():
        autumn_candidates = cps[autumn_mask]
        idx = np.argmin(np.abs(autumn_candidates - autumnal_doy))
        result["autumn_cp"] = int(autumn_candidates[idx])
        result["autumn_offset"] = int(autumn_candidates[idx] - autumnal_doy)

    return result


def analyze_station(
    df: pd.DataFrame,
    station_key: str,
) -> pd.DataFrame:
    """Run change point analysis for all years of one station.

    Args:
        df: Processed station data with columns: date, tavg, year, doy,
            vernal_doy, autumnal_doy.
        station_key: Station identifier.

    Returns:
        DataFrame with one row per year, containing:
        - year, station, n_changepoints, all_cps (list)
        - spring_cp, spring_offset, autumn_cp, autumn_offset
    """
    results = []

    for year, year_df in df.groupby("year"):
        year_df = year_df.sort_values("doy")

        # Need near-complete year (at least 350 days)
        if len(year_df) < 350:
            logger.debug("Skipping %s %d: only %d days", station_key, year, len(year_df))
            continue

        # Build full 365/366 day array
        n_days = 366 if _is_leap_year(year) else 365
        temps = np.full(n_days, np.nan)
        for _, row in year_df.iterrows():
            doy_idx = int(row["doy"]) - 1  # 0-indexed
            if 0 <= doy_idx < n_days:
                temps[doy_idx] = row[COL_TAVG]

        cps = detect_change_points_single_year(temps)
        vernal_doy = int(year_df["vernal_doy"].iloc[0])
        autumnal_doy = int(year_df["autumnal_doy"].iloc[0])

        transitions = find_seasonal_transitions(cps, vernal_doy, autumnal_doy)

        results.append({
            "year": year,
            "station": station_key,
            "n_changepoints": len(cps),
            "all_cps": cps,
            "vernal_doy": vernal_doy,
            "autumnal_doy": autumnal_doy,
            **transitions,
        })

    return pd.DataFrame(results)


def _is_leap_year(year: int) -> bool:
    return (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0)
