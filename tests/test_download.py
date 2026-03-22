"""Tests for JMA data download and parsing."""

import pytest

from src.data.download_jma import _parse_float, parse_temperature_from_html


class TestParseFloat:
    def test_normal_value(self):
        from bs4 import BeautifulSoup
        td = BeautifulSoup("<td>15.5</td>", "lxml").find("td")
        assert _parse_float(td) == 15.5

    def test_negative_value(self):
        from bs4 import BeautifulSoup
        td = BeautifulSoup("<td>-3.2</td>", "lxml").find("td")
        assert _parse_float(td) == -3.2

    def test_missing_dashes(self):
        from bs4 import BeautifulSoup
        td = BeautifulSoup("<td>--</td>", "lxml").find("td")
        assert _parse_float(td) is None

    def test_empty(self):
        from bs4 import BeautifulSoup
        td = BeautifulSoup("<td></td>", "lxml").find("td")
        assert _parse_float(td) is None

    def test_with_quality_flag(self):
        from bs4 import BeautifulSoup
        td = BeautifulSoup("<td>15.5)</td>", "lxml").find("td")
        assert _parse_float(td) == 15.5

    def test_with_asterisk(self):
        from bs4 import BeautifulSoup
        td = BeautifulSoup("<td>15.5*</td>", "lxml").find("td")
        assert _parse_float(td) == 15.5


class TestParseTemperature:
    def test_empty_html(self):
        result = parse_temperature_from_html("<html></html>", 2024, 1)
        assert result == []

    def test_no_table(self):
        result = parse_temperature_from_html("<html><body>No data</body></html>", 2024, 1)
        assert result == []
