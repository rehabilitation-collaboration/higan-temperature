"""Visualization functions for higan-temperature analysis.

All figures follow publication-ready formatting for EarthArXiv / AMS journals.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from pathlib import Path

# Publication-quality defaults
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

SEASON_COLORS = {"spring": "#E74C3C", "autumn": "#2980B9"}
EQUINOX_COLOR = "#2ECC71"


def plot_annual_profile_with_equinox(
    profile_df: pd.DataFrame,
    station_name: str,
    vernal_doy: float,
    autumnal_doy: float,
    output_path: Path | None = None,
) -> plt.Figure:
    """Plot mean annual temperature profile with equinox markers."""
    fig, ax = plt.subplots(figsize=(10, 4))

    ax.plot(profile_df["doy"], profile_df["mean_tavg"], "k-", linewidth=1, label="Mean")
    ax.fill_between(
        profile_df["doy"],
        profile_df["mean_tavg"] - profile_df["std_tavg"],
        profile_df["mean_tavg"] + profile_df["std_tavg"],
        alpha=0.2, color="gray", label=r"$\pm$1 SD",
    )

    # Equinox lines
    ax.axvline(vernal_doy, color=SEASON_COLORS["spring"], linestyle="--",
               linewidth=1.5, label=f"Vernal equinox (DOY {vernal_doy:.0f})")
    ax.axvline(autumnal_doy, color=SEASON_COLORS["autumn"], linestyle="--",
               linewidth=1.5, label=f"Autumnal equinox (DOY {autumnal_doy:.0f})")

    ax.set_xlabel("Day of Year")
    ax.set_ylabel("Temperature (\u00b0C)")
    ax.set_title(f"Mean Annual Temperature Profile: {station_name}")
    ax.legend(loc="upper left")
    ax.set_xlim(1, 366)
    ax.grid(True, alpha=0.3)

    if output_path:
        fig.savefig(output_path)
    return fig


def plot_offset_histogram(
    cp_results: pd.DataFrame,
    station_name: str,
    output_path: Path | None = None,
) -> plt.Figure:
    """Plot histogram of change point offsets from equinox."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)

    for ax, season in zip(axes, ["spring", "autumn"]):
        col = f"{season}_offset"
        offsets = cp_results[col].dropna()

        if len(offsets) == 0:
            ax.set_title(f"{season.title()} (no data)")
            continue

        ax.hist(offsets, bins=range(-60, 61, 5), color=SEASON_COLORS[season],
                alpha=0.7, edgecolor="white")
        ax.axvline(0, color=EQUINOX_COLOR, linewidth=2, linestyle="--",
                   label="Equinox")
        ax.axvline(offsets.median(), color="black", linewidth=1.5,
                   linestyle="-", label=f"Median ({offsets.median():.0f}d)")

        ax.set_xlabel("Offset from equinox (days)")
        ax.set_title(f"{season.title()} transition ({station_name})")
        ax.legend()
        ax.grid(True, alpha=0.3)

    axes[0].set_ylabel("Frequency (years)")
    fig.tight_layout()

    if output_path:
        fig.savefig(output_path)
    return fig


def plot_offset_timeseries(
    cp_results: pd.DataFrame,
    station_name: str,
    output_path: Path | None = None,
) -> plt.Figure:
    """Plot change point offset over time with trend line."""
    fig, axes = plt.subplots(2, 1, figsize=(10, 6), sharex=True)

    for ax, season in zip(axes, ["spring", "autumn"]):
        col = f"{season}_offset"
        data = cp_results[["year", col]].dropna()

        if len(data) == 0:
            continue

        ax.scatter(data["year"], data[col], color=SEASON_COLORS[season],
                   alpha=0.5, s=15, label="Observed")

        # Trend line (simple linear regression)
        if len(data) >= 10:
            z = np.polyfit(data["year"], data[col], 1)
            p = np.poly1d(z)
            ax.plot(data["year"], p(data["year"]), "k--", linewidth=1,
                    label=f"Trend ({z[0]:.2f} d/yr)")

        ax.axhline(0, color=EQUINOX_COLOR, linewidth=1, linestyle="-",
                   label="Equinox = 0")
        ax.fill_between(data["year"].values, -7, 7, color=EQUINOX_COLOR,
                        alpha=0.1, label=r"$\pm$7 days")

        ax.set_ylabel("Offset (days)")
        ax.set_title(f"{season.title()} transition offset ({station_name})")
        ax.legend(loc="upper right", fontsize=8)
        ax.grid(True, alpha=0.3)

    axes[1].set_xlabel("Year")
    fig.tight_layout()

    if output_path:
        fig.savefig(output_path)
    return fig


def plot_latitude_comparison(
    all_cp_results: pd.DataFrame,
    stations_info: dict,
    output_path: Path | None = None,
) -> plt.Figure:
    """Plot median offsets by latitude for all stations."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 5))

    for ax, season in zip(axes, ["spring", "autumn"]):
        col = f"{season}_offset"
        station_stats = []

        for station_key, group in all_cp_results.groupby("station"):
            offsets = group[col].dropna()
            if len(offsets) < 5:
                continue
            info = stations_info[station_key]
            station_stats.append({
                "station": station_key,
                "name": info.name_en,
                "latitude": info.latitude,
                "median_offset": offsets.median(),
                "q25": offsets.quantile(0.25),
                "q75": offsets.quantile(0.75),
            })

        if not station_stats:
            continue

        sdf = pd.DataFrame(station_stats).sort_values("latitude")

        ax.errorbar(
            sdf["latitude"], sdf["median_offset"],
            yerr=[sdf["median_offset"] - sdf["q25"], sdf["q75"] - sdf["median_offset"]],
            fmt="o", color=SEASON_COLORS[season], capsize=5,
        )
        for _, row in sdf.iterrows():
            ax.annotate(row["name"], (row["latitude"], row["median_offset"]),
                        textcoords="offset points", xytext=(5, 5), fontsize=8)

        ax.axhline(0, color=EQUINOX_COLOR, linewidth=1, linestyle="--")
        ax.set_xlabel("Latitude (\u00b0N)")
        ax.set_ylabel("Median offset from equinox (days)")
        ax.set_title(f"{season.title()} transition")
        ax.grid(True, alpha=0.3)

    fig.suptitle("Temperature transition offset by latitude", y=1.02)
    fig.tight_layout()

    if output_path:
        fig.savefig(output_path)
    return fig
