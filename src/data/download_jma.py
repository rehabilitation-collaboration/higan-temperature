"""Download daily temperature data from JMA etrn pages.

JMA etrn provides daily weather data as HTML tables.
URL pattern: https://www.data.jma.go.jp/obd/stats/etrn/view/daily_s1.php
  ?prec_no=XX&block_no=XXXXX&year=YYYY&month=MM
"""

import logging
import time
from io import StringIO
from pathlib import Path

import pandas as pd
import requests
from bs4 import BeautifulSoup

from .constants import (
    ANALYSIS_END_YEAR,
    ANALYSIS_START_YEAR,
    JMA_ETRN_DAILY_URL,
    REQUEST_DELAY_SEC,
    STATIONS,
    Station,
)

logger = logging.getLogger(__name__)

SESSION = requests.Session()
SESSION.headers.update({
    "User-Agent": "Mozilla/5.0 (research; higan-temperature-study)",
    "Accept-Language": "ja",
})


def fetch_monthly_html(station: Station, year: int, month: int) -> str | None:
    """Fetch one month of daily data as HTML from JMA etrn."""
    params = {
        "prec_no": station.prec_no,
        "block_no": station.block_no,
        "year": year,
        "month": month,
        "day": "",
        "view": "",
    }
    try:
        resp = SESSION.get(JMA_ETRN_DAILY_URL, params=params, timeout=30)
        resp.raise_for_status()
        resp.encoding = "utf-8"
        return resp.text
    except requests.RequestException as e:
        logger.warning("Failed to fetch %s %d/%02d: %s", station.name_en, year, month, e)
        return None


def parse_temperature_from_html(html: str, year: int, month: int) -> list[dict]:
    """Parse daily temperature (avg, max, min) from JMA HTML table.

    Returns list of dicts with keys: date, tavg, tmax, tmin.
    """
    soup = BeautifulSoup(html, "lxml")
    # The main data table is the one with id="tablefix1"
    table = soup.find("table", id="tablefix1")
    if table is None:
        # Fallback: try to find the largest table
        tables = soup.find_all("table")
        if not tables:
            return []
        table = max(tables, key=lambda t: len(t.find_all("tr")))

    rows = []
    for tr in table.find_all("tr"):
        tds = tr.find_all("td")
        if len(tds) < 10:
            continue

        # First column is day number
        day_text = tds[0].get_text(strip=True)
        try:
            day = int(day_text)
        except ValueError:
            continue

        # Temperature columns: indices vary by table layout
        # For daily_s1: col 6=avg temp, col 7=max temp, col 8=min temp
        # (0-indexed: pressure(2), precip(3), temp(3), humidity(2), wind(...))
        # Typical layout: 0=day, 1=local_pres, 2=sea_pres, 3=precip_total,
        #   4=precip_max1h, 5=precip_max10m, 6=tavg, 7=tmax, 8=tmin, ...
        tavg = _parse_float(tds[6])
        tmax = _parse_float(tds[7])
        tmin = _parse_float(tds[8])

        try:
            date = pd.Timestamp(year=year, month=month, day=day)
        except ValueError:
            continue

        rows.append({"date": date, "tavg": tavg, "tmax": tmax, "tmin": tmin})

    return rows


def _parse_float(td_element) -> float | None:
    """Extract float from a table cell, handling missing data markers."""
    text = td_element.get_text(strip=True)
    # Remove quality flags like ), ], *, #, etc.
    text = text.replace(")", "").replace("]", "").replace("*", "").replace("#", "")
    text = text.replace("×", "").replace("--", "").strip()
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def download_station(
    station_key: str,
    output_dir: Path,
    start_year: int = ANALYSIS_START_YEAR,
    end_year: int = ANALYSIS_END_YEAR,
    delay: float = REQUEST_DELAY_SEC,
) -> Path:
    """Download all daily data for one station and save as CSV.

    Returns path to the saved CSV file.
    """
    station = STATIONS[station_key]
    effective_start = max(start_year, station.obs_start)
    output_path = output_dir / f"{station_key}_daily.csv"

    # Resume support: check existing data
    existing_dates = set()
    if output_path.exists():
        existing_df = pd.read_csv(output_path, parse_dates=["date"])
        existing_dates = set(existing_df["date"].dt.to_period("M").astype(str))
        logger.info("Resuming %s: %d months already downloaded", station_key, len(existing_dates))

    all_rows: list[dict] = []
    total_months = (end_year - effective_start + 1) * 12
    done = 0

    for year in range(effective_start, end_year + 1):
        for month in range(1, 13):
            done += 1
            period_key = f"{year}-{month:02d}"
            if period_key in existing_dates:
                continue

            html = fetch_monthly_html(station, year, month)
            if html:
                rows = parse_temperature_from_html(html, year, month)
                all_rows.extend(rows)

            if done % 60 == 0:
                logger.info(
                    "%s: %d/%d months fetched (%d records so far)",
                    station_key, done, total_months, len(all_rows),
                )

            time.sleep(delay)

    if not all_rows and not existing_dates:
        logger.warning("No data downloaded for %s", station_key)
        return output_path

    new_df = pd.DataFrame(all_rows)
    if existing_dates and output_path.exists():
        existing_df = pd.read_csv(output_path, parse_dates=["date"])
        combined = pd.concat([existing_df, new_df], ignore_index=True)
        combined = combined.drop_duplicates(subset=["date"]).sort_values("date")
        combined.to_csv(output_path, index=False)
    else:
        new_df = new_df.sort_values("date")
        new_df.to_csv(output_path, index=False)

    logger.info("Saved %s: %s", station_key, output_path)
    return output_path


def download_all_stations(
    output_dir: Path,
    start_year: int = ANALYSIS_START_YEAR,
    end_year: int = ANALYSIS_END_YEAR,
    station_keys: list[str] | None = None,
) -> dict[str, Path]:
    """Download data for all (or specified) stations."""
    output_dir.mkdir(parents=True, exist_ok=True)
    keys = station_keys or list(STATIONS.keys())
    results = {}
    for key in keys:
        logger.info("Downloading %s (%s)...", key, STATIONS[key].name_ja)
        results[key] = download_station(key, output_dir, start_year, end_year)
    return results


if __name__ == "__main__":
    import sys

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    out = Path(__file__).resolve().parents[2] / "data" / "raw"

    # Accept optional station key as argument
    keys = sys.argv[1:] if len(sys.argv) > 1 else None
    download_all_stations(out, station_keys=keys)
