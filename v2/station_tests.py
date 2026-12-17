"""Station tests of the first version's claims, the Benjamini-Hochberg correction, and how often the tests reject on
synthetic series without a difference or a trend.

Tests per station: Wilcoxon signed-rank on the signed spring-minus-autumn offset of the same year, Wilcoxon on the
difference in distance (|spring| - |autumn|, the first version's test), and Mann-Kendall with Sen's slope on the
autumn and the spring offsets over the years. The 32 station tests are corrected together (the first version
corrected its 24 together). The synthetic series are made as in the unpublished correction of 2026-12 (v15).
"""
import math

import numpy as np
import pandas as pd
import pymannkendall as mk
from scipy import stats
from statsmodels.stats.multitest import multipletests

from config import ALPHA, N_SYNTH, SEASONS, SEEDS, STATIONS


def paired(off, station):
    t = off[off.station == station].dropna(subset=["spring_offset", "autumn_offset"]).sort_values("year")
    sp, au = t.spring_offset.astype(float).to_numpy(), t.autumn_offset.astype(float).to_numpy()
    return sp - au, np.abs(sp) - np.abs(au)


def season_series(off, station, season):
    t = off[off.station == station].dropna(subset=[season + "_offset"]).sort_values("year")
    return t[season + "_offset"].astype(float).to_numpy()


def station_tests(off):
    """{station: {...}} with p values and the medians the tests compare"""
    out = {}
    for s in STATIONS:
        signed, distance = paired(off, s)
        r = {"n_pairs": int(len(signed)),
             "signed_median": float(np.median(signed)), "signed_p": float(stats.wilcoxon(signed).pvalue),
             "distance_median": float(np.median(distance)), "distance_p": float(stats.wilcoxon(distance).pvalue)}
        for season in SEASONS:
            y = season_series(off, s, season)
            m = mk.original_test(y)
            r[season + "_sen_slope"], r[season + "_trend_p"], r[season + "_n_years"] = float(m.slope), float(m.p), int(len(y))
        out[s] = r
    return out


TEST_KEYS = ("signed_p", "distance_p", "autumn_trend_p", "spring_trend_p")


def bh_correct(tests):
    """q values for the 32 station tests, corrected together; adds <key>_q next to each p"""
    keys = [(s, k) for s in STATIONS for k in TEST_KEYS]
    p = np.array([tests[s][k] for s, k in keys])
    if not np.all(np.isfinite(p)):
        raise ValueError("a p value is not finite")
    q = multipletests(p, method="fdr_bh")[1]
    for (s, k), v in zip(keys, q):
        tests[s][k.replace("_p", "_q")] = float(v)
    return tests


def counts(tests):
    """Stations with q < ALPHA per test, and which season is closer"""
    sig = {k: [s for s in STATIONS if tests[s][k.replace("_p", "_q")] < ALPHA] for k in TEST_KEYS}
    return {"significant": sig,
            "autumn_closer": [s for s in STATIONS if tests[s]["distance_median"] > 0],
            "spring_closer": [s for s in STATIONS if tests[s]["distance_median"] < 0],
            "autumn_slope_positive": [s for s in STATIONS if tests[s]["autumn_sen_slope"] > 0]}


def autocorr(x, lag):
    x = np.asarray(x, float) - np.mean(x)
    return float((x[lag:] * x[:-lag]).sum() / (x * x).sum())


def ar1_quantiles(pool, phi, m, rng, n):
    z = np.empty((m, n))
    z[0] = rng.standard_normal(n)
    for t in range(1, m):
        z[t] = phi * z[t - 1] + math.sqrt(1 - phi ** 2) * rng.standard_normal(n)
    return np.quantile(np.sort(pool), stats.norm.cdf(z), method="inverted_cdf")


def synthetic_null(d, rng, n=N_SYNTH):
    """Series with the lag-1 autocorrelation of d and its distribution made symmetric about zero (v15)"""
    phi = float(np.clip(autocorr(d, 1), -0.9, 0.9))
    return ar1_quantiles(np.r_[d - np.median(d), np.median(d) - d], phi, len(d), rng, n)


def detrended_null(y, rng, n=N_SYNTH):
    """Series without a trend: y minus its Sen's slope line, with the lag-1 autocorrelation of the residuals (v15)"""
    y = np.asarray(y, float)
    res = y - mk.original_test(y).slope * np.arange(len(y), dtype=float)
    res = res - np.median(res)
    phi = float(np.clip(autocorr(res, 1), -0.9, 0.9))
    return ar1_quantiles(res, phi, len(y), rng, n)


def rejection_pct(pvals):
    p = np.asarray(pvals, float)
    ok = ~np.isnan(p)
    if ok.sum() == 0:
        raise ValueError("no p values")
    return {"pct": 100 * float((p[ok] < ALPHA).mean()), "n": int(ok.sum()), "no_p": int((~ok).sum())}


def wilcoxon_ps(X):
    return [stats.wilcoxon(X[:, j]).pvalue if (X[:, j] != 0).any() else np.nan for j in range(X.shape[1])]


def synthetic_rates(off):
    """Rejection rate (p < 0.05, before correction) of each station test on synthetic series"""
    rng = {k: np.random.default_rng(v) for k, v in SEEDS.items()}
    out = {}
    for s in STATIONS:
        signed, distance = paired(off, s)
        out[s] = {"distance": rejection_pct(wilcoxon_ps(synthetic_null(distance, rng["distance"]))),
                  "signed": rejection_pct(wilcoxon_ps(synthetic_null(signed, rng["signed"])))}
        for season in SEASONS:
            X = detrended_null(season_series(off, s, season), rng["trend"])
            out[s][season + "_trend"] = rejection_pct([mk.original_test(X[:, j]).p for j in range(X.shape[1])])
    return out


def tests_frame(tests):
    return pd.DataFrame(tests).T.reset_index(names="station")
