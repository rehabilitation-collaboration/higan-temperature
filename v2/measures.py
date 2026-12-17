"""Distances and offsets from target days to change points.

The shifted-target comparison: for each year, the distance from a target day to the nearest change point of that
year (all change points, no window). The median distance with the equinox as the target is compared with the
median distance for every target day from 40 to 334; the result is the share of those days whose median distance
is as small as or smaller than the equinox's. The equinox side and the other days use the same function and the
same years (years with at least one change point).
"""
import math

import numpy as np
import pandas as pd

from config import EQUINOX_COLUMN, SEASONS, STATIONS, TARGETS, WINDOW


def nearest_offset(cps, target):
    """Signed offset (days after the target are positive) of the nearest change point; ties go to the earlier one"""
    if not cps:
        return None
    return min(cps, key=lambda c: (abs(c - target), c)) - target


def window_offset(cps, equinox, window=WINDOW):
    """The first version's transition: the nearest change point within +-window days of the equinox, or None"""
    near = [c for c in cps if abs(c - equinox) <= window]
    return nearest_offset(near, equinox)


def target_distances(cps_list):
    """(years, target days): distance from each target day to the year's nearest change point"""
    tg = np.array(TARGETS)
    return np.vstack([np.abs(np.asarray(k)[:, None] - tg[None, :]).min(axis=0) for k in cps_list])


def shifted_target(cps_list, equinoxes, dist):
    """Median distance at the equinox, median over all target days, the share of target days doing as well, and
    the median distance per target day. dist is target_distances(cps_list)."""
    if len(cps_list) == 0:
        raise ValueError("no years with a change point")
    eq = float(np.median([abs(nearest_offset(k, e)) for k, e in zip(cps_list, equinoxes)]))
    by_day = np.median(dist, axis=0)
    if not math.isfinite(eq) or not np.all(np.isfinite(by_day)):
        raise ValueError("a median distance is not finite")
    return {"n_years": int(len(cps_list)), "median_distance_equinox": eq,
            "median_distance_all_days": float(np.median(by_day)),
            "share_days_as_close_pct": 100 * float(np.mean(by_day <= eq))}, by_day


def shifted_target_summary(table):
    """Pooled over the eight stations and by station, for one setting; and the pooled curve per target day"""
    t = table[table.cps.map(len) > 0].reset_index(drop=True)
    if len(t) == 0:
        raise ValueError("no years with a change point")
    dist = target_distances(t.cps)
    out, curves = {}, {}
    for season in SEASONS:
        eqs = t[EQUINOX_COLUMN[season]].to_numpy(int)
        pooled, curves[season] = shifted_target(list(t.cps), eqs, dist)
        by_station = {}
        for s in STATIONS:
            m = (t.station == s).to_numpy()
            by_station[s] = shifted_target(list(t.cps[m]), eqs[m], dist[m])[0]
        out[season] = {"pooled": pooled, "by_station": by_station}
    return out, curves


def first_version_offsets(table):
    """Per station and year: the offsets of the first version's transitions (window of +-60 days)"""
    rows = []
    for r in table.itertuples():
        rows.append({"station": r.station, "year": r.year,
                     "spring_offset": window_offset(r.cps, r.vernal_doy),
                     "autumn_offset": window_offset(r.cps, r.autumnal_doy)})
    return pd.DataFrame(rows)


def offset_stats(values):
    v = [x for x in values if x is not None and not (isinstance(x, float) and math.isnan(x))]
    if not v:
        raise ValueError("no offsets")
    return {"n_years": len(v), "median_offset": float(np.median(v)),
            "by_equinox_pct": 100 * float(np.mean([x <= 0 for x in v]))}


def offset_summary(off):
    """Median signed offset and share of years with the transition on or before the equinox, pooled and by station;
    the number of years without a change point within the window"""
    out = {}
    for season in SEASONS:
        col = season + "_offset"
        out[season] = {"pooled": offset_stats(off[col].tolist()),
                       "by_station": {s: offset_stats(off.loc[off.station == s, col].tolist()) for s in STATIONS},
                       "years_without": int(off[col].isna().sum())}
    return out
