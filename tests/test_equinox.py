"""Tests for equinox date calculation."""

import datetime

import pytest

from src.data.equinox import autumnal_equinox, build_equinox_table, vernal_equinox


class TestVernalEquinox:
    """Verify vernal equinox dates against known values (National Astronomical Observatory of Japan)."""

    @pytest.mark.parametrize(
        "year, expected_day",
        [
            (2000, 20),  # 2000-03-20
            (2020, 20),  # 2020-03-20
            (2024, 20),  # 2024-03-20
            (2025, 20),  # 2025-03-20
            (1990, 21),  # 1990-03-21
        ],
    )
    def test_known_dates(self, year: int, expected_day: int):
        result = vernal_equinox(year)
        assert result.month == 3
        assert result.day == expected_day, f"Expected March {expected_day}, got March {result.day}"

    def test_returns_date_type(self):
        result = vernal_equinox(2024)
        assert isinstance(result, datetime.date)

    def test_always_in_march(self):
        for year in range(1950, 2026):
            result = vernal_equinox(year)
            assert result.month == 3, f"Year {year}: expected March, got month {result.month}"


class TestAutumnalEquinox:
    @pytest.mark.parametrize(
        "year, expected_day",
        [
            (2000, 23),  # 2000-09-23
            (2020, 22),  # 2020-09-22
            (2024, 22),  # 2024-09-22
            (2025, 23),  # 2025-09-23
        ],
    )
    def test_known_dates(self, year: int, expected_day: int):
        result = autumnal_equinox(year)
        assert result.month == 9
        assert result.day == expected_day, f"Expected Sep {expected_day}, got Sep {result.day}"

    def test_always_in_september(self):
        for year in range(1950, 2026):
            result = autumnal_equinox(year)
            assert result.month == 9, f"Year {year}: expected Sep, got month {result.month}"


class TestEquinoxTable:
    def test_table_length(self):
        df = build_equinox_table(2000, 2010)
        assert len(df) == 11

    def test_table_columns(self):
        df = build_equinox_table(2000, 2000)
        expected_cols = {"year", "vernal_equinox", "autumnal_equinox", "vernal_doy", "autumnal_doy"}
        assert set(df.columns) == expected_cols

    def test_doy_ranges(self):
        df = build_equinox_table(1950, 2025)
        # Vernal equinox should be around day 79-81 (March 20-21)
        assert df["vernal_doy"].min() >= 78
        assert df["vernal_doy"].max() <= 82
        # Autumnal equinox should be around day 265-267 (Sep 22-23)
        assert df["autumnal_doy"].min() >= 264
        assert df["autumnal_doy"].max() <= 268
