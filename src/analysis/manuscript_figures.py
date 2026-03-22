"""Manuscript figures for the higan-temperature paper.

Generates 6 publication-ready figures from output/results/ CSVs.
Output: output/figures/manuscript/
"""

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]
RESULTS_DIR = PROJECT_ROOT / "output" / "results"
OUT_DIR = PROJECT_ROOT / "output" / "figures" / "manuscript"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Style
# ---------------------------------------------------------------------------
plt.rcParams.update({
    "font.size": 10,
    "font.family": "sans-serif",
    "axes.titlesize": 11,
    "axes.labelsize": 10,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 9,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})

SPRING_COLOR = "#2196F3"   # blue
AUTUMN_COLOR = "#FF9800"   # orange
EQUINOX_COLOR = "#4CAF50"  # green

# Stations ordered north to south (by latitude)
STATIONS_NS = [
    ("sapporo",  "Sapporo",  43.06),
    ("sendai",   "Sendai",   38.26),
    ("tokyo",    "Tokyo",    35.69),
    ("nagoya",   "Nagoya",   35.17),
    ("osaka",    "Osaka",    34.68),
    ("hiroshima","Hiroshima",34.40),
    ("fukuoka",  "Fukuoka",  33.58),
    ("naha",     "Naha",     26.34),
]
STATION_KEY_TO_NAME = {k: n for k, n, _ in STATIONS_NS}
STATION_KEY_TO_LAT  = {k: lat for k, _, lat in STATIONS_NS}

# Era definitions
ERAS = [
    ("1950-1979", 1950, 1979),
    ("1980-1999", 1980, 1999),
    ("2000-2025", 2000, 2025),
]

# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

def load_change_points() -> pd.DataFrame:
    return pd.read_csv(RESULTS_DIR / "change_points.csv")


def load_annual_profiles() -> pd.DataFrame:
    return pd.read_csv(RESULTS_DIR / "annual_profiles.csv")


def load_era_comparison() -> pd.DataFrame:
    return pd.read_csv(RESULTS_DIR / "era_comparison.csv")


def load_mann_kendall() -> pd.DataFrame:
    return pd.read_csv(RESULTS_DIR / "mann_kendall_trends.csv")


def load_segmented_regression() -> pd.DataFrame:
    return pd.read_csv(RESULTS_DIR / "segmented_regression.csv")


# ---------------------------------------------------------------------------
# Figure 1: Combined box plot — Spring vs Autumn offset distributions
# ---------------------------------------------------------------------------

def figure1_boxplot(cp: pd.DataFrame) -> Path:
    """Box plot of spring/autumn offsets for all 8 stations (N→S order)."""
    fig, ax = plt.subplots(figsize=(10, 6))

    station_keys = [k for k, _, _ in STATIONS_NS]
    x_positions = np.arange(len(station_keys))
    width = 0.35

    for i, key in enumerate(station_keys):
        df_st = cp[cp["station"] == key]

        spring_data = df_st["spring_offset"].dropna().values
        autumn_data = df_st["autumn_offset"].dropna().values

        bp_spring = ax.boxplot(
            spring_data,
            positions=[x_positions[i] - width / 2],
            widths=width * 0.9,
            patch_artist=True,
            boxprops=dict(facecolor=SPRING_COLOR, alpha=0.7),
            medianprops=dict(color="white", linewidth=2),
            whiskerprops=dict(color=SPRING_COLOR),
            capprops=dict(color=SPRING_COLOR),
            flierprops=dict(marker="o", color=SPRING_COLOR, alpha=0.4, markersize=3),
            showfliers=True,
        )

        bp_autumn = ax.boxplot(
            autumn_data,
            positions=[x_positions[i] + width / 2],
            widths=width * 0.9,
            patch_artist=True,
            boxprops=dict(facecolor=AUTUMN_COLOR, alpha=0.7),
            medianprops=dict(color="white", linewidth=2),
            whiskerprops=dict(color=AUTUMN_COLOR),
            capprops=dict(color=AUTUMN_COLOR),
            flierprops=dict(marker="o", color=AUTUMN_COLOR, alpha=0.4, markersize=3),
            showfliers=True,
        )

    ax.axhline(0, color="black", linewidth=1, linestyle="--", alpha=0.6, label="Equinox (offset = 0)")
    ax.axhspan(-7, 7, color=EQUINOX_COLOR, alpha=0.08, label=r"$\pm$7 days")

    ax.set_xticks(x_positions)
    ax.set_xticklabels([STATION_KEY_TO_NAME[k] for k in station_keys])
    ax.set_xlabel("Station (north to south)")
    ax.set_ylabel("Offset from equinox (days)")
    ax.set_title(
        "Fig. 1  Temperature transition offset: Spring vs. Autumn by station\n"
        "(positive = after equinox; 1950–2025)"
    )

    spring_patch = mpatches.Patch(facecolor=SPRING_COLOR, alpha=0.7, label="Spring")
    autumn_patch = mpatches.Patch(facecolor=AUTUMN_COLOR, alpha=0.7, label="Autumn")
    ax.legend(handles=[spring_patch, autumn_patch], loc="upper right")
    ax.grid(True, axis="y", alpha=0.3)

    out = OUT_DIR / "fig1_boxplot_spring_autumn.png"
    fig.savefig(out)
    plt.close(fig)
    print(f"  Saved: {out}")
    return out


# ---------------------------------------------------------------------------
# Figure 2: Tokyo annual temperature profile with equinox + changepoint markers
# ---------------------------------------------------------------------------

def figure2_tokyo_profile(profiles: pd.DataFrame, seg: pd.DataFrame) -> Path:
    """Mean annual temperature profile for Tokyo with equinox & transition markers."""
    tokyo_prof = profiles[profiles["station"] == "tokyo"].copy()
    if tokyo_prof.empty:
        raise ValueError("No annual profile data for Tokyo")

    # Median equinox DOY from change_points (vernal / autumnal)
    cp = load_change_points()
    tokyo_cp = cp[cp["station"] == "tokyo"]
    vernal_doy   = tokyo_cp["vernal_doy"].median()
    autumnal_doy = tokyo_cp["autumnal_doy"].median()

    # Median detected transition DOY (segmented regression optimal_bp)
    tokyo_seg = seg[seg["station"] == "tokyo"]
    spring_bp_med = tokyo_seg[tokyo_seg["season"] == "spring"]["optimal_bp"].median()
    autumn_bp_med = tokyo_seg[tokyo_seg["season"] == "autumn"]["optimal_bp"].median()

    fig, ax = plt.subplots(figsize=(12, 5))

    ax.plot(tokyo_prof["doy"], tokyo_prof["mean_tavg"], "k-", linewidth=1.5, label="76-yr mean")
    ax.fill_between(
        tokyo_prof["doy"],
        tokyo_prof["mean_tavg"] - tokyo_prof["std_tavg"],
        tokyo_prof["mean_tavg"] + tokyo_prof["std_tavg"],
        alpha=0.2, color="gray", label=r"$\pm$1 SD",
    )

    # Equinox lines
    ax.axvline(vernal_doy, color=SPRING_COLOR, linestyle="--", linewidth=1.8,
               label=f"Vernal equinox (DOY {vernal_doy:.0f})")
    ax.axvline(autumnal_doy, color=AUTUMN_COLOR, linestyle="--", linewidth=1.8,
               label=f"Autumnal equinox (DOY {autumnal_doy:.0f})")

    # Median transition (changepoint) markers
    if not np.isnan(spring_bp_med):
        ax.axvline(spring_bp_med, color=SPRING_COLOR, linestyle=":", linewidth=1.5,
                   label=f"Spring transition median (DOY {spring_bp_med:.0f})")
    if not np.isnan(autumn_bp_med):
        ax.axvline(autumn_bp_med, color=AUTUMN_COLOR, linestyle=":", linewidth=1.5,
                   label=f"Autumn transition median (DOY {autumn_bp_med:.0f})")

    ax.set_xlabel("Day of Year")
    ax.set_ylabel("Temperature (°C)")
    ax.set_title("Fig. 2  Tokyo mean annual temperature profile with equinox and transition markers")
    ax.set_xlim(1, 366)
    ax.legend(loc="upper left", fontsize=8.5)
    ax.grid(True, alpha=0.3)

    out = OUT_DIR / "fig2_tokyo_annual_profile.png"
    fig.savefig(out)
    plt.close(fig)
    print(f"  Saved: {out}")
    return out


# ---------------------------------------------------------------------------
# Figure 3: Temporal trend — 4-station autumn offset time series (2×2)
# ---------------------------------------------------------------------------

def _sens_slope(x: np.ndarray, y: np.ndarray):
    """Return Sen's slope and Theil-Sen intercept."""
    n = len(x)
    slopes = []
    for i in range(n):
        for j in range(i + 1, n):
            if x[j] != x[i]:
                slopes.append((y[j] - y[i]) / (x[j] - x[i]))
    slope = float(np.median(slopes))
    intercept = float(np.median(y) - slope * np.median(x))
    return slope, intercept


def figure3_temporal_trends(cp: pd.DataFrame, mk: pd.DataFrame) -> Path:
    """2×2 subplot: autumn offset time series + Sen's slope for 4 stations."""
    stations_4 = ["sapporo", "nagoya", "osaka", "fukuoka"]
    names_4    = ["Sapporo", "Nagoya", "Osaka", "Fukuoka"]

    fig, axes = plt.subplots(2, 2, figsize=(12, 10), sharex=False)
    axes_flat = axes.flatten()

    for ax, key, name in zip(axes_flat, stations_4, names_4):
        df_st = cp[cp["station"] == key][["year", "autumn_offset"]].dropna()
        x = df_st["year"].values
        y = df_st["autumn_offset"].values

        ax.scatter(x, y, color=AUTUMN_COLOR, alpha=0.5, s=18, zorder=3)

        slope, intercept = _sens_slope(x, y)
        y_fit = slope * x + intercept
        ax.plot(x, y_fit, color="black", linewidth=1.5, linestyle="--",
                label=f"Sen's slope: {slope:+.3f} d/yr", zorder=4)

        # p-value from Mann-Kendall
        mk_row = mk[mk["station"] == key]
        if not mk_row.empty:
            p_val = mk_row["autumn_p"].values[0]
            p_text = f"p = {p_val:.3f}" if p_val >= 0.001 else "p < 0.001"
        else:
            p_text = "p = N/A"

        ax.axhline(0, color="black", linewidth=0.8, linestyle="-", alpha=0.4)
        ax.axhspan(-7, 7, color=EQUINOX_COLOR, alpha=0.08)

        ax.set_title(name)
        ax.set_xlabel("Year")
        ax.set_ylabel("Autumn offset (days)")
        ax.legend(loc="upper left", fontsize=8)
        ax.text(0.98, 0.05, p_text, transform=ax.transAxes,
                ha="right", va="bottom", fontsize=8.5,
                bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.7))
        ax.grid(True, alpha=0.3)

    fig.suptitle(
        "Fig. 3  Temporal trend in autumn equinox offset (4 stations, 1950–2025)\n"
        "Dashed line = Sen's slope; shading = ±7 days of equinox",
        fontsize=11,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.95])

    out = OUT_DIR / "fig3_temporal_trends_autumn.png"
    fig.savefig(out)
    plt.close(fig)
    print(f"  Saved: {out}")
    return out


# ---------------------------------------------------------------------------
# Figure 4: Latitude comparison — median offset with IQR error bars
# ---------------------------------------------------------------------------

def figure4_latitude(cp: pd.DataFrame) -> Path:
    """Median spring/autumn offset vs latitude with IQR error bars."""
    fig, ax = plt.subplots(figsize=(8, 6))

    for season, color, marker, label in [
        ("spring_offset", SPRING_COLOR, "o", "Spring"),
        ("autumn_offset", AUTUMN_COLOR, "s", "Autumn"),
    ]:
        lats, meds, q25s, q75s, names = [], [], [], [], []
        for key, name, lat in STATIONS_NS:
            data = cp[cp["station"] == key][season].dropna()
            if len(data) < 5:
                continue
            lats.append(lat)
            meds.append(data.median())
            q25s.append(data.quantile(0.25))
            q75s.append(data.quantile(0.75))
            names.append(name)

        lats  = np.array(lats)
        meds  = np.array(meds)
        yerr_low  = meds - np.array(q25s)
        yerr_high = np.array(q75s) - meds

        ax.errorbar(
            lats, meds,
            yerr=[yerr_low, yerr_high],
            fmt=marker, color=color, capsize=5, capthick=1.5,
            markersize=7, linewidth=1.5, label=label, zorder=3,
        )
        for lat, med, name in zip(lats, meds, names):
            ax.annotate(
                name, (lat, med),
                textcoords="offset points", xytext=(6, 4), fontsize=8,
            )

    ax.axhline(0, color="black", linewidth=1, linestyle="--", alpha=0.6)
    ax.axhspan(-7, 7, color=EQUINOX_COLOR, alpha=0.08, label=r"$\pm$7 days")
    ax.set_xlabel("Latitude (°N)")
    ax.set_ylabel("Median offset from equinox (days)")
    ax.set_title("Fig. 4  Median temperature transition offset by latitude\n(error bars = IQR; 1950–2025)")
    ax.legend(loc="upper left")
    ax.grid(True, alpha=0.3)
    ax.invert_xaxis()  # north (high lat) on left

    out = OUT_DIR / "fig4_latitude_comparison.png"
    fig.savefig(out)
    plt.close(fig)
    print(f"  Saved: {out}")
    return out


# ---------------------------------------------------------------------------
# Figure 5: Era comparison bar chart — autumn offset
# ---------------------------------------------------------------------------

def figure5_era_comparison(era_df: pd.DataFrame) -> Path:
    """Grouped bar chart: autumn median offset by station and era."""
    autumn_df = era_df[era_df["season"] == "autumn"].copy()

    station_keys = [k for k, _, _ in STATIONS_NS]
    station_names = [STATION_KEY_TO_NAME[k] for k in station_keys]
    era_labels = [e[0] for e in ERAS]
    era_colors = ["#5C6BC0", "#42A5F5", "#FF7043"]  # indigo / light-blue / deep-orange

    x = np.arange(len(station_keys))
    n_eras = len(era_labels)
    width = 0.25

    fig, ax = plt.subplots(figsize=(12, 6))

    for i, (era_label, era_color) in enumerate(zip(era_labels, era_colors)):
        medians = []
        for key in station_keys:
            row = autumn_df[(autumn_df["station"] == key) & (autumn_df["era"] == era_label)]
            if row.empty:
                medians.append(np.nan)
            else:
                medians.append(row["median_offset"].values[0])

        offsets = x + (i - n_eras / 2 + 0.5) * width
        ax.bar(offsets, medians, width=width * 0.9, color=era_color, alpha=0.8,
               label=era_label, zorder=3)

    ax.axhline(0, color="black", linewidth=1, linestyle="--", alpha=0.6)
    ax.axhspan(-7, 7, color=EQUINOX_COLOR, alpha=0.07, label=r"$\pm$7 days")

    ax.set_xticks(x)
    ax.set_xticklabels(station_names)
    ax.set_xlabel("Station (north to south)")
    ax.set_ylabel("Median autumn offset (days)")
    ax.set_title("Fig. 5  Era comparison of autumn equinox offset by station\n"
                 "(positive = transition occurs after equinox)")
    ax.legend(loc="upper right")
    ax.grid(True, axis="y", alpha=0.3)

    out = OUT_DIR / "fig5_era_comparison_autumn.png"
    fig.savefig(out)
    plt.close(fig)
    print(f"  Saved: {out}")
    return out


# ---------------------------------------------------------------------------
# Figure 6: Offset histograms — Tokyo, Fukuoka, Naha (3×1)
# ---------------------------------------------------------------------------

def figure6_histograms(cp: pd.DataFrame) -> Path:
    """Overlapping spring/autumn offset histograms for 3 representative stations."""
    stations_3 = [
        ("tokyo",   "Tokyo"),
        ("fukuoka", "Fukuoka"),
        ("naha",    "Naha"),
    ]

    fig, axes = plt.subplots(3, 1, figsize=(12, 12), sharex=True)

    bins = range(-60, 65, 5)

    for ax, (key, name) in zip(axes, stations_3):
        df_st = cp[cp["station"] == key]
        spring_data = df_st["spring_offset"].dropna().values
        autumn_data = df_st["autumn_offset"].dropna().values

        ax.hist(spring_data, bins=bins, color=SPRING_COLOR, alpha=0.5,
                label=f"Spring (n={len(spring_data)}, median={np.median(spring_data):.1f} d)",
                edgecolor="white", linewidth=0.5)
        ax.hist(autumn_data, bins=bins, color=AUTUMN_COLOR, alpha=0.5,
                label=f"Autumn (n={len(autumn_data)}, median={np.median(autumn_data):.1f} d)",
                edgecolor="white", linewidth=0.5)

        ax.axvline(0, color="black", linewidth=1.5, linestyle="--", label="Equinox (0 days)")
        ax.axvline(np.median(spring_data), color=SPRING_COLOR, linewidth=1.5,
                   linestyle="-", alpha=0.9)
        ax.axvline(np.median(autumn_data), color=AUTUMN_COLOR, linewidth=1.5,
                   linestyle="-", alpha=0.9)

        ax.set_title(name, fontsize=11)
        ax.set_ylabel("Frequency (years)")
        ax.legend(loc="upper right", fontsize=8.5)
        ax.grid(True, alpha=0.3)

    axes[-1].set_xlabel("Offset from equinox (days)")
    fig.suptitle(
        "Fig. 6  Distribution of spring and autumn offset — representative stations (1950–2025)\n"
        "Dashed line = equinox; solid lines = season medians",
        fontsize=11,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.96])

    out = OUT_DIR / "fig6_offset_histograms.png"
    fig.savefig(out)
    plt.close(fig)
    print(f"  Saved: {out}")
    return out


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    print(f"Loading data from: {RESULTS_DIR}")
    cp   = load_change_points()
    prof = load_annual_profiles()
    era  = load_era_comparison()
    mk   = load_mann_kendall()
    seg  = load_segmented_regression()

    print(f"\nGenerating figures → {OUT_DIR}\n")

    figure1_boxplot(cp)
    figure2_tokyo_profile(prof, seg)
    figure3_temporal_trends(cp, mk)
    figure4_latitude(cp)
    figure5_era_comparison(era)
    figure6_histograms(cp)

    print("\nAll 6 figures generated successfully.")


if __name__ == "__main__":
    main()
