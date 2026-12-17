"""Change points of each year's temperatures under each setting.

An exact minimiser of the same cost as ruptures' PELT with the rbf kernel (tests/test_v2.py checks that it returns
the same change points as ruptures). A change point is reported as the day of year of the first day of the new
segment: ruptures returns k, the number of days before the break, and day k + 1 is the first day after it.
"""
import numpy as np
import pandas as pd
from scipy.spatial.distance import pdist, squareform


def cost_matrix(x, gamma_mult=1.0):
    """C[s, e] = ruptures' CostRbf error of the segment x[s:e] (same kernel, median heuristic and clipping)"""
    k = pdist(np.asarray(x, float).reshape(-1, 1), metric="sqeuclidean")
    med = np.median(k)
    k = k * ((1 / med if med != 0 else 1.0) * gamma_mult)
    g = np.exp(squareform(-np.clip(k, 1e-2, 1e2)))
    n = len(x)
    p = np.zeros((n + 1, n + 1))
    p[1:, 1:] = g.cumsum(0).cumsum(1)
    d = np.diag(p)
    sq = d[None, :] - p - p.T + d[:, None]
    i = np.arange(n + 1)
    with np.errstate(divide="ignore", invalid="ignore"):
        return (i[None, :] - i[:, None]) - sq / (i[None, :] - i[:, None])


def segment(c, pen, jump, min_size):
    """Breaks k (days before the break) minimising the summed segment costs plus pen per break, over breaks on
    multiples of jump, as ruptures' PELT returns them without the end of the series"""
    n = c.shape[0] - 1
    ends = [k for k in range(0, n, jump) if k >= min_size] + [n]
    f, back = {0: 0.0}, {}
    for e in ends:
        starts = np.array([s0 for s0 in f if e - s0 >= min_size])
        if len(starts) == 0:
            continue
        val = np.array([f[s0] for s0 in starts]) + c[starts, e] + pen
        j = int(np.argmin(val))
        f[e], back[e] = float(val[j]), int(starts[j])
    cps, e = [], n
    while back.get(e, 0) > 0:
        e = back[e]
        cps.append(e)
    return cps[::-1]


def first_days(breaks):
    """Day of year of the first day of each new segment"""
    return [k + 1 for k in breaks]


def change_point_table(series, settings):
    """One row per setting, station and year: the change points as days of year, and the two equinox days"""
    rows = []
    gammas = sorted({s["gamma"] for s in settings})
    for station, years in series.items():
        for year, x, vernal, autumnal in years:
            costs = {g: cost_matrix(x, g) for g in gammas}
            for s in settings:
                br = segment(costs[s["gamma"]], s["pen"] * np.log(len(x)), s["jump"], s["min_size"])
                rows.append({"setting": s["name"], "station": station, "year": year, "vernal_doy": vernal,
                             "autumnal_doy": autumnal, "cps": first_days(br)})
    return pd.DataFrame(rows)
