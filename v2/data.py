"""Daily mean temperatures per station and year, as the first version fed them to the change-point method."""
from pathlib import Path

import numpy as np
import pandas as pd

from config import MIN_DAYS_IN_YEAR, STATIONS


def read_station(processed_dir, station):
    return pd.read_csv(Path(processed_dir) / f"{station}_processed.csv", parse_dates=["date"])


def year_series(df):
    """[(year, temperatures indexed by day of year - 1, vernal equinox day, autumnal equinox day)].

    Missing days inside a kept year are filled by linear interpolation, as the first version did before PELT."""
    out = []
    for year, g in df.groupby("year"):
        if len(g) < MIN_DAYS_IN_YEAR:
            continue
        n = 366 if (year % 4 == 0 and year % 100 != 0) or year % 400 == 0 else 365
        x = np.full(n, np.nan)
        doy = g["doy"].to_numpy(int) - 1
        keep = (doy >= 0) & (doy < n)
        x[doy[keep]] = g["tavg"].to_numpy(float)[keep]
        bad = np.isnan(x)
        if bad.all():
            continue
        if bad.any():
            i = np.arange(n)
            x[bad] = np.interp(i[bad], i[~bad], x[~bad])
        out.append((int(year), x, int(g["vernal_doy"].iloc[0]), int(g["autumnal_doy"].iloc[0])))
    return out


def all_series(processed_dir):
    return {s: year_series(read_station(processed_dir, s)) for s in STATIONS}
