"""Constants of the reanalysis.

The analysis was fixed before it was run, in a design sheet kept with the audit records (blessed 2026-12-15).
Settings of the change-point method are listed one per row in settings.tsv.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"

STATIONS = ["sapporo", "sendai", "tokyo", "nagoya", "osaka", "hiroshima", "fukuoka", "naha"]
TEMPERATE = STATIONS[:-1]
SEASONS = ("spring", "autumn")
EQUINOX_COLUMN = {"spring": "vernal_doy", "autumn": "autumnal_doy"}

MIN_DAYS_IN_YEAR = 350  # a year with fewer days of data is left out, as in the first version
WINDOW = 60  # days either side of the equinox searched for the first version's transition
TARGETS = range(40, 335)  # target days of the shifted-target comparison (day of year 40 to 334)

SEG_WINDOW = 60  # segmented regression: temperatures fitted within +-60 days of the equinox (first version)
SEG_EDGE = 10  # the first version's search stops 10 days short of each end of the fitted window
SEG_MIN_DAYS = 30

N_SYNTH = 1000  # synthetic series per station
SEEDS = {"distance": 2026, "signed": 2027, "trend": 2028}
ALPHA = 0.05

FIRST = "jump5_penalty2"  # the first version's setting


def load_settings(path=ROOT / "settings.tsv"):
    """The 54 settings: name, candidate interval (jump), penalty as a multiple of log n, minimum segment, kernel factor"""
    with open(path, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    out = [{"name": r["name"], "jump": int(r["jump"]), "pen": float(r["penalty_x_log_n"]),
            "min_size": int(r["min_size"]), "gamma": float(r["gamma_x"])} for r in rows]
    names = [s["name"] for s in out]
    if len(out) != 54 or len(set(names)) != 54 or names.count(FIRST) != 1:
        raise ValueError("settings.tsv must list 54 distinct settings including %s" % FIRST)
    return out
