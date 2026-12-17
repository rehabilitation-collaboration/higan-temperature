"""Tests of the reanalysis in v2/ (run: python -I -m pytest tests/test_v2.py from the repository root)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import ruptures as rpt
from scipy.spatial.distance import pdist

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "v2"))

from changepoints import cost_matrix, first_days, segment  # noqa: E402
from config import FIRST, TARGETS, load_settings  # noqa: E402
from measures import (nearest_offset, offset_stats, shifted_target, shifted_target_summary,  # noqa: E402
                      target_distances, window_offset)
from station_tests import bh_correct  # noqa: E402


def test_settings_are_the_54_of_the_design():
    s = load_settings()
    assert len(s) == 54
    first = [x for x in s if x["name"] == FIRST]
    assert first == [{"name": FIRST, "jump": 5, "pen": 2.0, "min_size": 14, "gamma": 1.0}]


def test_change_point_is_the_first_day_of_the_new_segment():
    x = np.r_[np.zeros(100), np.full(100, 10.0)] + np.random.default_rng(0).normal(0, 0.1, 200)
    breaks = segment(cost_matrix(x), 2 * np.log(200), 1, 14)
    assert breaks == [100]  # 100 days before the break
    assert first_days(breaks) == [101]  # day 101 is the first warm day (days counted from 1)


def ruptures_breaks(x, jump, pen_mult, min_size, gamma_mult):
    signal = x.reshape(-1, 1)
    if gamma_mult == 1.0:
        algo = rpt.Pelt(model="rbf", min_size=min_size, jump=jump)
    else:
        med = np.median(pdist(signal, metric="sqeuclidean"))
        algo = rpt.Pelt(custom_cost=rpt.costs.CostRbf(gamma=gamma_mult / med), min_size=min_size, jump=jump)
    return [c for c in algo.fit(signal).predict(pen=pen_mult * np.log(len(x))) if c < len(x)]


@pytest.mark.parametrize("jump,pen,min_size,gamma", [(5, 2.0, 14, 1.0), (1, 2.0, 14, 1.0), (5, 3.0, 14, 0.5),
                                                     (2, 1.5, 7, 1.0), (5, 2.0, 28, 4.0)])
def test_exact_segmentation_matches_ruptures(jump, pen, min_size, gamma):
    rng = np.random.default_rng(1)
    d = np.arange(365)
    x = 15 - 10 * np.cos(2 * np.pi * (d - 20) / 365) + rng.normal(0, 2.5, 365)
    got = segment(cost_matrix(x, gamma), pen * np.log(365), jump, min_size)
    assert got == ruptures_breaks(x, jump, pen, min_size, gamma)


def test_nearest_ties_go_to_the_earlier_change_point():
    assert nearest_offset([70, 90], 80) == -10
    assert nearest_offset([], 80) is None


def test_window_offset_is_none_without_a_change_point_in_the_window():
    assert window_offset([200], 80) is None
    assert window_offset([100, 200], 80) == 20


def test_by_equinox_counts_the_equinox_day():
    r = offset_stats([-2, 0, 3, None])
    assert r["n_years"] == 3 and r["by_equinox_pct"] == pytest.approx(200 / 3)


def test_shifted_target_stops_instead_of_reporting_zero():
    with pytest.raises(ValueError):
        shifted_target([], np.array([], int), np.empty((0, len(TARGETS))))
    empty = pd.DataFrame({"setting": [FIRST], "station": ["tokyo"], "year": [2000], "vernal_doy": [80],
                          "autumnal_doy": [266], "cps": [[]]})
    with pytest.raises(ValueError):
        shifted_target_summary(empty)


def test_shifted_target_uses_the_same_years_and_function_on_both_sides():
    cps = [[80, 200], [85, 300]]
    dist = target_distances(cps)
    r, by_day = shifted_target(cps, np.array([80, 80]), dist)
    assert r["median_distance_equinox"] == 2.5  # distances 0 and 5
    assert by_day[list(TARGETS).index(80)] == 2.5  # day 80 as a target gives the same
    assert 0 < r["share_days_as_close_pct"] < 100


def test_bh_refuses_a_missing_p_value():
    from config import STATIONS
    tests = {s: {"signed_p": 0.5, "distance_p": 0.5, "autumn_trend_p": 0.5, "spring_trend_p": 0.5} for s in STATIONS}
    tests["tokyo"]["signed_p"] = float("nan")
    with pytest.raises(ValueError):
        bh_correct(tests)
