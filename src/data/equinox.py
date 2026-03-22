"""Calculate vernal and autumnal equinox dates using astronomical computation."""

import datetime

import ephem
import pandas as pd


def vernal_equinox(year: int) -> datetime.date:
    """Return the vernal (spring) equinox date for a given year in JST."""
    d = ephem.next_vernal_equinox(f"{year}/1/1")
    # ephem returns UTC; add 9 hours for JST
    utc_dt = ephem.Date(d).datetime()
    jst_dt = utc_dt + datetime.timedelta(hours=9)
    return jst_dt.date()


def autumnal_equinox(year: int) -> datetime.date:
    """Return the autumnal equinox date for a given year in JST."""
    d = ephem.next_autumnal_equinox(f"{year}/1/1")
    utc_dt = ephem.Date(d).datetime()
    jst_dt = utc_dt + datetime.timedelta(hours=9)
    return jst_dt.date()


def build_equinox_table(start_year: int, end_year: int) -> pd.DataFrame:
    """Build a table of equinox dates for the given year range.

    Returns DataFrame with columns: year, vernal_equinox, autumnal_equinox,
    vernal_doy (day of year), autumnal_doy.
    """
    rows = []
    for year in range(start_year, end_year + 1):
        ve = vernal_equinox(year)
        ae = autumnal_equinox(year)
        rows.append({
            "year": year,
            "vernal_equinox": ve,
            "autumnal_equinox": ae,
            "vernal_doy": ve.timetuple().tm_yday,
            "autumnal_doy": ae.timetuple().tm_yday,
        })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    from .constants import ANALYSIS_END_YEAR, ANALYSIS_START_YEAR

    df = build_equinox_table(ANALYSIS_START_YEAR, ANALYSIS_END_YEAR)
    print(f"Equinox table: {len(df)} years ({ANALYSIS_START_YEAR}-{ANALYSIS_END_YEAR})")
    print(f"Vernal equinox DOY range: {df['vernal_doy'].min()}-{df['vernal_doy'].max()}")
    print(f"Autumnal equinox DOY range: {df['autumnal_doy'].min()}-{df['autumnal_doy'].max()}")
    print(df.head(10))
