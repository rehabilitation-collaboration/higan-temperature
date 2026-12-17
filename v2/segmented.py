"""The first version's second method: the breakpoint of a two-piece line fitted to the temperatures within +-60 days
of each equinox, searched from 10 days inside each end of that window (the first version's code, without its
bootstrap). Only the signed offsets are used here.
"""
import numpy as np
import pandas as pd

from config import EQUINOX_COLUMN, MIN_DAYS_IN_YEAR, SEASONS, SEG_EDGE, SEG_MIN_DAYS, SEG_WINDOW, STATIONS
from data import read_station


def seg_rss(d, y, bp):
    X = np.column_stack([np.ones_like(d), d, np.maximum(d - bp, 0)])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    r = y - X @ beta
    return float(r @ r)


def breakpoint_offset(g, equinox):
    w = g[(g.doy >= equinox - SEG_WINDOW) & (g.doy <= equinox + SEG_WINDOW) & g.tavg.notna()]
    if len(w) < SEG_MIN_DAYS:
        return None
    d, y = w.doy.to_numpy(float), w.tavg.to_numpy(float)
    lo = max(equinox - SEG_WINDOW, int(d.min()) + SEG_EDGE)
    hi = min(equinox + SEG_WINDOW, int(d.max()) - SEG_EDGE)
    best, best_bp = np.inf, equinox
    for bp in range(lo, hi + 1):
        rss = seg_rss(d, y, bp)
        if rss < best:
            best, best_bp = rss, bp
    return best_bp - equinox


def segmented_offsets(processed_dir):
    rows = []
    for station in STATIONS:
        df = read_station(processed_dir, station)
        for year, g in df.groupby("year"):
            if len(g) < MIN_DAYS_IN_YEAR:
                continue
            g = g.sort_values("doy")
            row = {"station": station, "year": int(year)}
            for season in SEASONS:
                row[season + "_offset"] = breakpoint_offset(g, int(g[EQUINOX_COLUMN[season]].iloc[0]))
            rows.append(row)
    return pd.DataFrame(rows)
