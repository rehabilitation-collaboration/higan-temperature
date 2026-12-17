"""Make the tables, the figures and the summary of the 54 settings from v2/results/. Numbers are rounded here, once.

Writes table1.md, table2.md, table3.md, figure1.png, figure2.png and summary.json into v2/results/.
summary.json holds the counts over the 54 settings (from grid.csv), the station range (from
stations.tsv) and the days without a temperature (from data/); retracted/build.py reads it next to results.json.

Usage (from the repository root): python -I v2/report.py
"""
import csv
import json
import platform
import sys
from importlib.metadata import version
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402
from measures import window_offset  # noqa: E402

INK, MUTED, RULE = "#222222", "#8a8a8a", "#bdbdbd"
NAMES = {"sapporo": "Sapporo", "sendai": "Sendai", "tokyo": "Tokyo", "nagoya": "Nagoya", "osaka": "Osaka",
         "hiroshima": "Hiroshima", "fukuoka": "Fukuoka", "naha": "Naha"}


def read_csv(path: Path) -> list:
    with open(path, encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter="\t" if path.suffix == ".tsv" else ","))


def q(x: float) -> str:
    return "<0.001" if x < 0.001 else f"{x:.3f}"


def d1(x: float) -> str:
    return f"{x:+.1f}" if x != 0 else "0.0"


def d3(x: float) -> str:
    return f"{x:+.3f}" if x != 0 else "0.000"


def table(header: list, rows: list) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(str(v) for v in r) + " |" for r in rows]
    return "\n".join(out) + "\n"


def stations() -> dict:
    """Latitude and longitude in decimal degrees from the agency's degrees and minutes"""
    out = {}
    for r in read_csv(C.ROOT / "stations.tsv"):
        out[r["station"]] = {"lat": int(r["lat_deg"]) + float(r["lat_min"]) / 60,
                             "lon": int(r["lon_deg"]) + float(r["lon_min"]) / 60,
                             "first_year": int(r["first_year"])}
    if sorted(out) != sorted(C.STATIONS):
        raise ValueError("stations.tsv must list the eight stations")
    return out


def years_analysed() -> dict:
    """Station-years in the analysis: rows of first_offsets.csv (one per kept year)"""
    rows = read_csv(C.RESULTS / "first_offsets.csv")
    return {s: sum(r["station"] == s for r in rows) for s in C.STATIONS}


def table1(st: dict, years: dict) -> str:
    rows = [[NAMES[s], f"{st[s]['lat']:.2f}", f"{st[s]['lon']:.2f}", st[s]["first_year"], years[s]]
            for s in C.STATIONS]
    rows.append(["All", "", "", "", sum(years.values())])
    return table(["Station", "Latitude (N)", "Longitude (E)", "Records from", "Years analysed"], rows)


def table2(r: dict) -> str:
    """The first version's claims, by station, under its setting"""
    f, syn = r["first"], r["first"]["synthetic_rejection"]
    off = f["offsets"]
    rows = []
    for s in C.STATIONS:
        t = f["tests"][s]
        sp, au = off["spring"]["by_station"][s], off["autumn"]["by_station"][s]
        rows.append([NAMES[s], d1(sp["median_offset"]), f"{sp['by_equinox_pct']:.0f}", d1(au["median_offset"]),
                     f"{au['by_equinox_pct']:.0f}", d1(t["distance_median"]), q(t["distance_q"]),
                     f"{syn[s]['distance']['pct']:.1f}", d1(t["signed_median"]), q(t["signed_q"]),
                     f"{syn[s]['signed']['pct']:.1f}"])
    sp, au = off["spring"]["pooled"], off["autumn"]["pooled"]
    rows.append(["All", d1(sp["median_offset"]), f"{sp['by_equinox_pct']:.0f}", d1(au["median_offset"]),
                 f"{au['by_equinox_pct']:.0f}", "", "", "", "", "", ""])
    return table(["Station", "Spring offset", "Spring on or before equinox (%)", "Autumn offset", "Autumn on or before equinox (%)",
                  "Distance difference", "q", "Synthetic (%)", "Signed difference", "q", "Synthetic (%)"], rows)


def table3(r: dict) -> str:
    """Trends of the offsets over the years, by station"""
    f, syn = r["first"], r["first"]["synthetic_rejection"]
    rows = []
    for s in C.STATIONS:
        t = f["tests"][s]
        rows.append([NAMES[s], d3(t["autumn_sen_slope"]), q(t["autumn_trend_q"]),
                     f"{syn[s]['autumn_trend']['pct']:.1f}", d3(t["spring_sen_slope"]),
                     q(t["spring_trend_q"]), f"{syn[s]['spring_trend']['pct']:.1f}"])
    return table(["Station", "Autumn slope (days/year)", "q", "Synthetic (%)", "Spring slope (days/year)", "q",
                  "Synthetic (%)"], rows)


def equinox_range() -> dict:
    """Days of year of each equinox over the station-years of the first setting: median (where figure 1 marks
    them), lowest and highest; and the number of calendar years"""
    rows = [x for x in read_csv(C.RESULTS / "change_points.csv") if x["setting"] == C.FIRST]
    out = {"n_calendar_years": len({x["year"] for x in rows})}
    for season in C.SEASONS:
        v = sorted(int(x[C.EQUINOX_COLUMN[season]]) for x in rows)
        out[season] = {"median": v[len(v) // 2], "min": v[0], "max": v[-1]}
    return out


def style(ax) -> None:
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(labelsize=8)


def figure1(r: dict, path: Path) -> None:
    curve = read_csv(C.RESULTS / "shifted_target_curve.csv")
    x = [int(c["target_doy"]) for c in curve]
    y = [float(c["spring_median_distance"]) for c in curve]  # the same curve for both seasons
    eq = {k: v["median"] for k, v in equinox_range().items() if k in C.SEASONS}
    fig, ax = plt.subplots(figsize=(6.0, 3.0), dpi=200)
    ax.plot(x, y, color=MUTED, lw=1.2)
    for season, label, mark in (("spring", "Vernal equinox", "o"), ("autumn", "Autumnal equinox", "s")):
        d = r["first"]["shifted_target"][season]["pooled"]["median_distance_equinox"]
        ax.axhline(d, color=RULE, lw=0.8, ls="--", zorder=0)
        ax.plot(eq[season], d, mark, color=INK, ms=6, mec="white", mew=1.5, label=f"{label}, {d:.0f} days")
    ax.legend(fontsize=8, frameon=False, loc="upper right")
    ax.set_xlabel("Target day of year", fontsize=8)
    ax.set_ylabel("Median distance to the nearest\nchange point (days)", fontsize=8)
    ax.set_xlim(min(x), max(x))
    ax.set_ylim(0, None)
    style(ax)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def figure2(grid: list, path: Path, fewest: list) -> None:
    sp = [float(g["spring_share_days_as_close_pct"]) for g in grid]
    au = [float(g["autumn_share_days_as_close_pct"]) for g in grid]
    first = [g["setting"] == C.FIRST for g in grid]
    few = [g["setting"] in fewest for g in grid]
    fig, ax = plt.subplots(figsize=(4.2, 4.0), dpi=200)
    top = max(sp + au) * 1.08
    ax.plot([0, top], [0, top], color=RULE, lw=1, zorder=0)
    ax.scatter([a for a, f, w in zip(sp, first, few) if not f and not w],
               [b for b, f, w in zip(au, first, few) if not f and not w], s=14, color=MUTED, edgecolors="none")
    ax.scatter([a for a, w in zip(sp, few) if w], [b for b, w in zip(au, few) if w], s=22, facecolors="none",
               edgecolors=INK, linewidths=0.9, label=f"The {len(fewest)} settings with the fewest change points")
    ax.scatter([a for a, f in zip(sp, first) if f], [b for b, f in zip(au, first) if f], s=40, color=INK,
               edgecolors="white", linewidths=1.2, label="Setting of the first version")
    ax.set_xlim(0, top)
    ax.set_ylim(0, top)
    ax.set_aspect("equal")
    ax.set_xlabel("Vernal equinox: share of target days\nas close or closer (%)", fontsize=8)
    ax.set_ylabel("Autumnal equinox: share of target days\nas close or closer (%)", fontsize=8)
    ax.legend(fontsize=7, frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    style(ax)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def candidate_days() -> dict:
    """Under the first setting a change point can fall only on day k + 1 of the year, k a multiple of the candidate
    interval (changepoints.segment and first_days). For each season: the candidate day nearest the equinox in most
    station-years and in how many it was (the earlier of two equally near), and in how many station-years the nearest
    candidate came after the equinox and on or before it. Counted after the first results (design fix 10). Also, per
    station-year, how many days later the spring candidate lay relative to its equinox than the autumn candidate relative
    to its own (design fix 11)."""
    jump = next(s["jump"] for s in C.load_settings() if s["name"] == C.FIRST)
    rows = [x for x in read_csv(C.RESULTS / "change_points.csv") if x["setting"] == C.FIRST]
    out = {"n_station_years": len(rows)}
    gaps = {}
    for season in C.SEASONS:
        days = [int(x[C.EQUINOX_COLUMN[season]]) for x in rows]
        near = [min(range(1, 367, jump), key=lambda c: (abs(c - d), c)) for d in days]
        day = max(sorted(set(near)), key=near.count)
        after = sum(c > d for c, d in zip(near, days))
        out[season] = {"day": day, "n_with_day": near.count(day), "n_after": after, "n_on_or_before": len(rows) - after}
        gaps[season] = [c - d for c, d in zip(near, days)]
    shift = [a - b for a, b in zip(gaps["spring"], gaps["autumn"])]
    out["shift"] = {"min": min(shift), "max": max(shift), "n_positive": sum(x > 0 for x in shift)}
    return out


def reference_daily(grid: list) -> dict:
    """The first setting's values with every day as a candidate (no 5-day grid): its row of grid.csv (design fix 11)"""
    first = next(s for s in C.load_settings() if s["name"] == C.FIRST)
    name = next(s["name"] for s in C.load_settings() if s["jump"] == 1 and
                (s["pen"], s["min_size"], s["gamma"]) == (first["pen"], first["min_size"], first["gamma"]))
    g = next(x for x in grid if x["setting"] == name)
    keys = ("spring_median_offset", "autumn_median_offset", "n_distance_significant_autumn_nearer",
            "n_signed_significant_spring_later", "spring_share_days_as_close_pct", "autumn_share_days_as_close_pct")
    return {"setting": name, **{k: float(g[k]) for k in keys}}


def curve_min() -> dict:
    """The lowest point of figure 1 (shifted_target_curve.csv, first setting): the median distance and its first day"""
    rows = read_csv(C.RESULTS / "shifted_target_curve.csv")
    low = min(float(x["spring_median_distance"]) for x in rows)
    days = [int(x["target_doy"]) for x in rows if float(x["spring_median_distance"]) == low]
    return {"distance": low, "day": days[0], "n_days": len(days)}


def gaps() -> dict:
    """Days without a temperature in v2/data: station-years left out (no temperature at all) and days filled by
    linear interpolation inside the kept years (data.py), with their station, year and months"""
    out = {"years_without_temperature": [], "filled_days": 0, "filled": []}
    for s in C.STATIONS:
        years = {}
        for r in read_csv(C.ROOT / "data" / f"{s}_processed.csv"):
            years.setdefault(int(r["year"]), []).append(r)
        for y, rows in sorted(years.items()):
            empty = [r for r in rows if r["tavg"] == ""]
            if empty and len(empty) == len(rows):
                out["years_without_temperature"].append([s, y])
            elif empty:
                out["filled_days"] += len(empty)
                out["filled"].append([s, y, len(empty), sorted({r["date"][5:7] for r in empty})])
    return out


def fewest_rank(order: list, hit: set) -> int:
    """How many settings, counted from the fewest change points, it takes to hold every setting in hit"""
    return max(order.index(x) for x in hit) + 1 if hit else 0


def change_point_counts(grid: list) -> dict:
    """Mean change points per station-year under each setting (change_points.csv), and where in that order the
    settings fall in which the autumnal equinox had the larger share, or a station was significantly nearer in spring"""
    n = {}
    for x in read_csv(C.RESULTS / "change_points.csv"):
        n.setdefault(x["setting"], []).append(len(x["cps"].split()))
    mean = {k: sum(v) / len(v) for k, v in n.items()}
    order = sorted(mean, key=lambda k: (mean[k], k))
    g = {x["setting"]: x for x in grid}
    rev = {k for k in g if float(g[k]["autumn_share_days_as_close_pct"]) > float(g[k]["spring_share_days_as_close_pct"])}
    spr = {k for k in g if int(g[k]["n_distance_significant_spring_nearer"]) > 0}
    k1, k2 = fewest_rank(order, rev), fewest_rank(order, spr)
    rest2 = order[k2:]
    return {"first_mean": mean[C.FIRST], "min_mean": mean[order[0]], "max_mean": mean[order[-1]],
            "mean_by_setting": {k: mean[k] for k in order},
            "fewest_reversed_settings": order[:k1],
            "n_reversed": len(rev), "reversed_within_fewest": k1, "fewest_reversed_max_mean": mean[order[k1 - 1]],
            "rest_reversed_min_mean": mean[order[k1]], "rest_reversed_n": len(order) - k1,
            "rest_reversed_n_reversed": len(rev & set(order[k1:])),
            "n_spring_significant": len(spr), "spring_significant_within_fewest": k2,
            "spring_significant_max_stations": max(int(g[k]["n_distance_significant_spring_nearer"]) for k in spr),
            "rest_spring_n": len(rest2),
            "rest_spring_autumn_significant": {"min": min(int(g[k]["n_distance_significant_autumn_nearer"]) for k in rest2),
                                               "max": max(int(g[k]["n_distance_significant_autumn_nearer"]) for k in rest2)}}


def window_missing() -> dict:
    """Station-years without a change point within the window of an equinox under each setting (change_points.csv).
    They drop out of that season's offsets and of the paired tests. Counted after the first results."""
    miss, naha = {}, {}
    for x in read_csv(C.RESULTS / "change_points.csv"):
        cps = [int(v) for v in x["cps"].split()]
        if window_offset(cps, int(x["vernal_doy"])) is None or window_offset(cps, int(x["autumnal_doy"])) is None:
            miss[x["setting"]] = miss.get(x["setting"], 0) + 1
            naha[x["setting"]] = naha.get(x["setting"], 0) + (x["station"] == "naha")
    v = list(miss.values())
    return {"first": miss.get(C.FIRST, 0), "n_settings": len(miss), "min": min(v), "max": max(v),
            "total": sum(v), "naha": sum(naha.values())}


def span(grid: list, key: str) -> dict:
    v = [float(g[key]) for g in grid]
    return {"min": min(v), "max": max(v)}


def by_station_span(r: dict) -> dict:
    """Range over the stations of the share of target days as close as the equinox, first setting"""
    out = {}
    for season in C.SEASONS:
        v = [x["share_days_as_close_pct"] for x in r["first"]["shifted_target"][season]["by_station"].values()]
        out[season] = {"min": min(v), "max": max(v)}
    return out


SOFTWARE = ("numpy", "pandas", "scipy", "ruptures", "pymannkendall", "statsmodels")


def summary(grid: list, st: dict, r: dict) -> dict:
    """Counts over the 54 settings for the text, and the versions that ran the scripts"""
    if len(grid) != 54:
        raise ValueError("grid.csv must have 54 settings")
    sp = [float(g["spring_share_days_as_close_pct"]) for g in grid]
    au = [float(g["autumn_share_days_as_close_pct"]) for g in grid]
    lat = [v["lat"] for v in st.values()]
    return {
        "grid": {
            "n_settings": len(grid),
            "spring_share": span(grid, "spring_share_days_as_close_pct"),
            "autumn_share": span(grid, "autumn_share_days_as_close_pct"),
            "n_autumn_share_smaller": sum(b < a for a, b in zip(sp, au)),
            "n_spring_share_smaller": sum(a < b for a, b in zip(sp, au)),
            "n_distance_significant": span(grid, "n_distance_significant"),
            "n_signed_significant": span(grid, "n_signed_significant"),
            "n_signed_spring_later": span(grid, "n_signed_significant_spring_later"),
            "n_signed_spring_earlier": span(grid, "n_signed_significant_spring_earlier"),
            "n_settings_signed_spring_later": sum(int(float(g["n_signed_significant_spring_later"])) > 0 for g in grid),
            "n_settings_signed_spring_earlier": sum(int(float(g["n_signed_significant_spring_earlier"])) > 0 for g in grid),
            "spring_median_offset": span(grid, "spring_median_offset"),
            "autumn_median_offset": span(grid, "autumn_median_offset"),
            "n_settings_more_spring_closer": sum(int(g["n_spring_closer"]) > int(g["n_autumn_closer"]) for g in grid),
            "n_settings_autumn_offset_larger": sum(float(g["autumn_median_offset"]) > float(g["spring_median_offset"]) for g in grid),
            "n_settings_spring_offset_larger": sum(float(g["spring_median_offset"]) > float(g["autumn_median_offset"]) for g in grid),
            "n_autumn_slope_positive": span(grid, "n_autumn_slope_positive"),
            "n_autumn_trend_significant": span(grid, "n_autumn_trend_significant"),
        },
        "segmented": {"n_stations_spring_nearer": sum(
            abs(v["median_offset"]) < abs(r["segmented"]["autumn"]["by_station"][s]["median_offset"])
            for s, v in r["segmented"]["spring"]["by_station"].items())},
        "stations": {"lat_min": min(lat), "lat_max": max(lat)},
        "first_by_station": by_station_span(r),
        "days": equinox_range(),
        "candidates": candidate_days(),
        "reference_daily": reference_daily(grid),
        "curve_min": curve_min(),
        "gaps": gaps(),
        "change_points": change_point_counts(grid),
        "window_missing": window_missing(),
        "synthetic_max_pct": max(t["pct"] for x in r["first"]["synthetic_rejection"].values() for t in x.values()),
        "software": {"python": platform.python_version(), **{k: version(k) for k in SOFTWARE}},
    }


def main() -> None:
    r = json.loads((C.RESULTS / "results.json").read_text())
    grid = read_csv(C.RESULTS / "grid.csv")
    st = stations()
    (C.RESULTS / "table1.md").write_text(table1(st, years_analysed()))
    (C.RESULTS / "table2.md").write_text(table2(r))
    (C.RESULTS / "table3.md").write_text(table3(r))
    figure1(r, C.RESULTS / "figure1.png")
    out = summary(grid, st, r)
    figure2(grid, C.RESULTS / "figure2.png", out["change_points"]["fewest_reversed_settings"])
    with open(C.RESULTS / "summary.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
    print("wrote table1.md table2.md table3.md figure1.png figure2.png summary.json in", C.RESULTS)


if __name__ == "__main__":
    main()
