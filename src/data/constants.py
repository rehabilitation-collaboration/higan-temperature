"""Station definitions and project constants."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Station:
    name_ja: str
    name_en: str
    prec_no: int
    block_no: int
    latitude: float
    obs_start: int  # year
    note: str = ""


# 8 representative stations covering latitude bands from Hokkaido to Okinawa
# prec_no and block_no: JMA identifiers for etrn data pages
STATIONS: dict[str, Station] = {
    "sapporo": Station("札幌", "Sapporo", 14, 47412, 43.06, 1876, "Cold region"),
    "sendai": Station("仙台", "Sendai", 34, 47590, 38.26, 1927, "Pacific side"),
    "tokyo": Station("東京", "Tokyo", 44, 47662, 35.69, 1875, "Longest record"),
    "nagoya": Station("名古屋", "Nagoya", 51, 47636, 35.17, 1891, "Inland"),
    "osaka": Station("大阪", "Osaka", 62, 47772, 34.68, 1883, "Seto Inland"),
    "hiroshima": Station("広島", "Hiroshima", 67, 47765, 34.40, 1879, "Chugoku"),
    "fukuoka": Station("福岡", "Fukuoka", 82, 47807, 33.58, 1890, "Kyushu"),
    "naha": Station("那覇", "Naha", 91, 47936, 26.34, 1890, "Subtropical"),
}

# Analysis period
ANALYSIS_START_YEAR = 1950
ANALYSIS_END_YEAR = 2025

# JMA base URL for daily data
JMA_ETRN_DAILY_URL = (
    "https://www.data.jma.go.jp/obd/stats/etrn/view/daily_s1.php"
)

# Polite scraping: seconds between requests
REQUEST_DELAY_SEC = 2.0

# Higan (equinox) context: days before/after to analyze
HIGAN_WINDOW_DAYS = 7

# Column names in processed data
COL_DATE = "date"
COL_TAVG = "tavg"
COL_TMAX = "tmax"
COL_TMIN = "tmin"
COL_STATION = "station"
