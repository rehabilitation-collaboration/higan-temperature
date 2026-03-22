"""Download all station data. Run as: python download_all.py [station_key ...]"""
import sys
import logging
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(message)s",
    handlers=[
        logging.FileHandler(Path(__file__).parent / "download.log"),
        logging.StreamHandler(),
    ],
)

from src.data.download_jma import download_all_stations
from src.data.constants import ANALYSIS_START_YEAR, ANALYSIS_END_YEAR

out = Path(__file__).parent / "data" / "raw"
keys = sys.argv[1:] if len(sys.argv) > 1 else None
download_all_stations(out, ANALYSIS_START_YEAR, ANALYSIS_END_YEAR, station_keys=keys)
logging.info("All downloads complete!")
