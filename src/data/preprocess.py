"""Preprocess raw JMA daily data into analysis-ready format."""

import logging
from pathlib import Path

import numpy as np
import pandas as pd

from .constants import (
    ANALYSIS_END_YEAR,
    ANALYSIS_START_YEAR,
    COL_DATE,
    COL_STATION,
    COL_TAVG,
    COL_TMAX,
    COL_TMIN,
    STATIONS,
)
from .equinox import build_equinox_table

logger = logging.getLogger(__name__)


def load_raw_station(raw_dir: Path, station_key: str) -> pd.DataFrame:
    """Load raw CSV for one station."""
    path = raw_dir / f"{station_key}_daily.csv"
    if not path.exists():
        raise FileNotFoundError(f"Raw data not found: {path}")
    df = pd.read_csv(path, parse_dates=[COL_DATE])
    df[COL_STATION] = station_key
    return df


def clean_station_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean one station's data: handle missing values, filter date range."""
    df = df.copy()

    # Filter to analysis period
    df = df[
        (df[COL_DATE].dt.year >= ANALYSIS_START_YEAR)
        & (df[COL_DATE].dt.year <= ANALYSIS_END_YEAR)
    ]

    # Add derived columns
    df["year"] = df[COL_DATE].dt.year
    df["month"] = df[COL_DATE].dt.month
    df["doy"] = df[COL_DATE].dt.dayofyear

    # Interpolate small gaps (<=3 consecutive days) in temperature
    for col in [COL_TAVG, COL_TMAX, COL_TMIN]:
        # Only interpolate gaps of 3 or fewer consecutive NaNs
        mask = df[col].isna()
        if mask.any():
            groups = mask.ne(mask.shift()).cumsum()
            gap_sizes = mask.groupby(groups).transform("sum")
            small_gaps = mask & (gap_sizes <= 3)
            if small_gaps.any():
                df[col] = df[col].interpolate(method="linear", limit=3)

    return df


def compute_quality_report(df: pd.DataFrame, station_key: str) -> dict:
    """Compute data quality metrics for one station."""
    total_days = len(df)
    years = df["year"].nunique()

    missing = {
        col: df[col].isna().sum()
        for col in [COL_TAVG, COL_TMAX, COL_TMIN]
    }
    missing_pct = {
        col: (count / total_days * 100) if total_days > 0 else 0
        for col, count in missing.items()
    }

    # Check completeness by year (365 or 366 days)
    days_per_year = df.groupby("year")[COL_DATE].count()
    incomplete_years = days_per_year[days_per_year < 360].index.tolist()

    return {
        "station": station_key,
        "total_days": total_days,
        "years": years,
        "year_range": f"{df['year'].min()}-{df['year'].max()}",
        "missing_tavg": missing[COL_TAVG],
        "missing_tavg_pct": missing_pct[COL_TAVG],
        "missing_tmax": missing[COL_TMAX],
        "missing_tmax_pct": missing_pct[COL_TMAX],
        "missing_tmin": missing[COL_TMIN],
        "missing_tmin_pct": missing_pct[COL_TMIN],
        "incomplete_years": incomplete_years,
    }


def add_equinox_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add equinox-related features to the data."""
    df = df.copy()
    years = df["year"].unique()
    eq_table = build_equinox_table(int(years.min()), int(years.max()))
    eq_dict = eq_table.set_index("year").to_dict("index")

    vernal_doy = df["year"].map(lambda y: eq_dict.get(y, {}).get("vernal_doy"))
    autumnal_doy = df["year"].map(lambda y: eq_dict.get(y, {}).get("autumnal_doy"))

    df["vernal_doy"] = vernal_doy
    df["autumnal_doy"] = autumnal_doy

    # Distance from nearest equinox (negative = before, positive = after)
    df["days_from_vernal"] = df["doy"] - df["vernal_doy"]
    df["days_from_autumnal"] = df["doy"] - df["autumnal_doy"]

    # Season assignment based on equinox
    # Spring transition window: vernal_doy ± 30 days
    # Autumn transition window: autumnal_doy ± 30 days
    df["in_spring_window"] = df["days_from_vernal"].abs() <= 30
    df["in_autumn_window"] = df["days_from_autumnal"].abs() <= 30

    return df


def preprocess_all(
    raw_dir: Path,
    output_dir: Path,
    station_keys: list[str] | None = None,
) -> tuple[pd.DataFrame, list[dict]]:
    """Run full preprocessing pipeline.

    Returns (combined DataFrame, quality reports).
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    keys = station_keys or list(STATIONS.keys())
    all_dfs = []
    reports = []

    for key in keys:
        try:
            df = load_raw_station(raw_dir, key)
        except FileNotFoundError:
            logger.warning("Skipping %s: raw data not found", key)
            continue

        df = clean_station_data(df)
        report = compute_quality_report(df, key)
        reports.append(report)
        logger.info(
            "%s: %d days, %.1f%% missing tavg, incomplete years: %s",
            key, report["total_days"], report["missing_tavg_pct"],
            report["incomplete_years"],
        )

        df = add_equinox_features(df)
        all_dfs.append(df)

        # Save individual station
        station_path = output_dir / f"{key}_processed.csv"
        df.to_csv(station_path, index=False)

    if not all_dfs:
        raise RuntimeError("No station data processed")

    combined = pd.concat(all_dfs, ignore_index=True)
    combined.to_csv(output_dir / "all_stations.csv", index=False)

    # Save quality report
    report_df = pd.DataFrame(reports)
    report_df.to_csv(output_dir / "quality_report.csv", index=False)
    logger.info("Quality report saved to %s", output_dir / "quality_report.csv")

    # Save equinox table
    eq_table = build_equinox_table(ANALYSIS_START_YEAR, ANALYSIS_END_YEAR)
    eq_table.to_csv(output_dir / "equinox_dates.csv", index=False)

    return combined, reports


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    project_root = Path(__file__).resolve().parents[2]
    raw = project_root / "data" / "raw"
    processed = project_root / "data" / "processed"
    preprocess_all(raw, processed)
