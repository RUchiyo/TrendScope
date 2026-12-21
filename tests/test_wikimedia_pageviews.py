"""Tests for the public Wikimedia page-view collector."""

import csv
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import Mock

from collectors.wikimedia_pageviews import (
    METRIC,
    UNIT,
    build_pageviews_url,
    fetch_pageviews,
    previous_complete_week,
    write_csv,
)


class WikimediaPageviewsTests(unittest.TestCase):
    def test_selects_a_complete_week_with_api_lag(self):
        start, end = previous_complete_week(date(2026, 12, 21))
        self.assertEqual(start, date(2026, 12, 7))
        self.assertEqual(end, date(2026, 12, 13))

    def test_builds_encoded_official_endpoint(self):
        url = build_pageviews_url(
            "Fidget spinner",
            date(2026, 12, 7),
            date(2026, 12, 13),
        )
        self.assertEqual(
            url,
            "https://wikimedia.org/api/rest_v1/metrics/pageviews/"
            "per-article/en.wikipedia.org/all-access/user/Fidget_spinner/"
            "daily/20261207/20261213",
        )

    def test_parses_daily_observations(self):
        response = Mock()
        response.status_code = 200
        response.headers = {}
        response.json.return_value = {
            "items": [
                {"timestamp": "2026120700", "views": 12},
                {"timestamp": "2026120800", "views": 19},
            ]
        }
        request_get = Mock(return_value=response)

        rows = fetch_pageviews(
            "Hot Wheels",
            date(2026, 12, 7),
            date(2026, 12, 13),
            request_get=request_get,
        )

        self.assertEqual(
            rows,
            [
                {"observed_at": "2026-12-07", "value": 12},
                {"observed_at": "2026-12-08", "value": 19},
            ],
        )
        headers = request_get.call_args.kwargs["headers"]
        self.assertIn("TrendScopePageviewsBot", headers["User-Agent"])
        response.raise_for_status.assert_called_once_with()

    def test_missing_article_returns_empty_series(self):
        response = Mock()
        response.status_code = 404
        request_get = Mock(return_value=response)

        rows = fetch_pageviews(
            "Page that does not exist",
            date(2026, 12, 7),
            date(2026, 12, 13),
            request_get=request_get,
        )
        self.assertEqual(rows, [])

    def test_writes_import_compatible_csv(self):
        row = {
            "item": "Hot Wheels",
            "metric": METRIC,
            "value": 19,
            "unit": UNIT,
            "observed_at": "2026-12-08",
            "source_name": "Wikimedia Pageviews — enwiki — Hot Wheels",
            "source_url": "https://en.wikipedia.org/wiki/Hot_Wheels",
            "description": "Page views are not sales.",
        }
        with tempfile.TemporaryDirectory() as temporary_directory:
            output = Path(temporary_directory) / "signals_2026-12-13.csv"
            write_csv([row], output)
            with output.open("r", encoding="utf-8", newline="") as file:
                rows = list(csv.DictReader(file))

        self.assertEqual(rows[0]["item"], "Hot Wheels")
        self.assertEqual(rows[0]["metric"], METRIC)
        self.assertEqual(rows[0]["value"], "19")


if __name__ == "__main__":
    unittest.main()
