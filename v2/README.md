# v2: the reanalysis used in the notice of retraction

This folder is not version 2 of the paper. It holds the reanalysis that gives the numbers of the notice of
retraction (`retracted/notice-of-retraction.pdf`) and the data it used. The paper (EarthArXiv,
doi:10.31223/X5XZ0F) is retracted, and no corrected paper has been posted. Besides `v2/`, the files added for the
retraction are `README.md`, `CORRECTIONS.md`, `retracted/` and `tests/test_v2.py`; the other files are the first
version's, kept unchanged for the record. Every item the December 2026 audit asked to fix is listed in
`CORRECTIONS.md` at the top of the repository.

## Data

- `data/<station>_processed.csv`: daily mean temperature (`tavg`, degrees Celsius) at eight stations,
  1950-2025, with `year`, day of year (`doy`) and the days of year of the vernal and autumnal
  equinoxes (`vernal_doy`, `autumnal_doy`). An empty `tavg` is a missing day.
- Source: Japan Meteorological Agency, past weather data, daily values
  (https://www.data.jma.go.jp/obd/stats/etrn/view/daily_s1.php), downloaded page by page by the first
  version's code (`src/data/download_jma.py`) in March 2026. The values were processed, not as published:
  the first version's code removed the agency's quality marks and kept the marked values, and its rule
  for filling gaps of up to 3 days by linear interpolation (`src/data/preprocess.py`) changed no value
  in these data; the equinox days
  were computed with PyEphem (`src/data/equinox.py`). This folder keeps only the columns the analysis reads.
  The agency's content is used under its terms of use (https://www.jma.go.jp/jma/kishou/info/coment.html,
  Public Data License version 1.0), which ask that the source and any processing be stated.
- `stations.tsv`: the agency's station numbers, latitude and longitude in degrees and minutes, and the
  first year of its annual table for each station, read from the agency's station pages on 2026-12-10.

## Run

From the repository root, with Python 3.14.3 and the packages in `v2/requirements.txt`
(the versions that ran this analysis):

```
python -I -m pytest tests/test_v2.py
python -I v2/run.py --processed v2/data
python -I v2/report.py
python -I retracted/build.py
```

`run.py` (about two minutes) writes every result to `results/`: `results.json`, the 54 settings in
`grid.csv`, the median distance per target day in `shifted_target_curve.csv`, the offsets and station
tests of the first version's setting in `first_offsets.csv` and `first_tests.csv`, the segmented
regression offsets in `segmented_offsets.csv` (Naha 1950 and 1951 are empty rows: no temperatures) and
the change points of every setting, station and year in `change_points.csv`. `report.py` makes
the tables, the figures and `summary.json` (counts over the 54 settings), and `retracted/build.py` writes
the notice with the numbers from `results.json` and `summary.json`.

## What the analysis does

- A year is left out when it has fewer than 350 rows or no temperature at all; this leaves out Naha in 1950
  and 1951 only. The other missing days (31 days of July 1954 at Naha) are filled by linear interpolation
  before the change-point search (`data.py`); segmented regression leaves them out (`segmented.py`).
- Change points: PELT with the rbf kernel cost of `ruptures`, by an exact search over the same cost
  (`changepoints.py`; `tests/test_v2.py` checks it against `ruptures`). Each change point is the day of
  year of the first day of the new segment.
- The 54 settings are in `settings.tsv` (candidate interval `jump`, penalty as a multiple of log n,
  minimum segment in days, kernel parameter as a multiple of the default). The first version's setting
  is `jump5_penalty2`.
- Distance from a target day (`measures.py`): for each station-year, the distance from the target day to
  the nearest change point of the year (all change points). The median over station-years at each
  equinox is compared with the median at every target day from day 40 to 334.
- The first version's claims (`measures.py`, `station_tests.py`, `segmented.py`): the change point
  nearest each equinox within 60 days; per station, Wilcoxon signed-rank tests of the signed and of the
  absolute offsets (spring against autumn of the same year) and Mann-Kendall tests with Sen's slope of
  each season's offsets; the 32 tests corrected together by Benjamini-Hochberg; the rate at which each
  test gives P < 0.05 on 1,000 synthetic series per station without a difference or a trend (seeds in
  `config.py`); and the breakpoint of a two-piece line fitted to the temperatures within 60 days of each equinox,
  searched within 50 days of it.
- The distance measure and the settings were chosen after the results of the first version, of the audit and of an
  unposted correction that had run these settings had been seen, and fixed before the first run of this code. After
  its first results, four columns were added to `grid.csv` (the stations with a significant difference in distance,
  and in signed offsets, split by direction) and several counts to `summary.json`; none of them changed another
  output.

## Where the numbers of the notice are

- The block bootstrap: `block_bootstrap_wilcoxon` in `run_gpt_revision.py` joins whole blocks of 5 years, which gives
  75 values for a station with 76 years (70 for the 74 years of Naha), and compares them with as many zeros as there
  are years. The lengths differ, so `scipy.stats.wilcoxon` raises an error in every resample, and the code records 0.
- The spring-autumn test at 2 stations, not 4: `first.counts.significant` in `results/results.json` (`signed_p`
  and `distance_p`), for the first version's setting. The lists hold the stations significant after the
  Benjamini-Hochberg correction over the 32 station tests, not those with an uncorrected P below 0.05.
- The difference between spring and autumn reversed in 8 of 54 settings and kept in the other 46: `spring_median_offset` and
  `autumn_median_offset` in `results/grid.csv`, the medians of the signed offsets pooled over the stations (positive after the equinox), as in
  the paper's abstract. They are counted in `results/summary.json` as `grid.n_settings_spring_offset_larger` and
  `grid.n_settings_autumn_offset_larger`. By the median distance, which has no sign, 7 settings are reversed. Six
  of the 54 settings change only the minimum segment and give the same values in `grid.csv` as the setting they vary;
  none of the 8 is among them.
- The autumn trend at 4 stations in the paper and at 0 to 4 in the reanalysis: `first.counts.significant` in
  `results/results.json` (`autumn_trend_p`) and `n_autumn_trend_significant` in `results/grid.csv`.
  Every significant trend is toward later dates.
- The two settings the paper did not report are the interval between candidate days (`jump`, 5 days) and the kernel
  parameter (`gamma`, set from each year's temperatures).
- Segmented regression: `segmented` in `results/results.json` (median offsets and the share of years with the
  breakpoint on or before the equinox). The 6 stations at which the median breakpoint is nearer the equinox in spring
  are counted in `results/summary.json` as `segmented.n_stations_spring_nearer`; the paper's Supplementary Table S1
  gives the same 6.
