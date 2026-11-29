import json
import sys
import unittest
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "newsletter_email"))

from rssfeed_json.rssfeed_json import rssfeed_json
from rssfeed_xml.rssfeed_xml import rssfeed_xml
from rssfeed_xml.rssfeed_xml_entry_whatsnew import rssfeed_xml_entry_whatsnew


class RSSFeedTests(unittest.TestCase):
    def test_xml_wrapper_keeps_only_entries_newer_than_cutoff(self):
        parsed_feed = SimpleNamespace(
            feed=SimpleNamespace(title="Example feed"),
            entries=[
                {
                    "title": "Recent",
                    "summary": "New item",
                    "link": "https://example.com/recent",
                    "published": "2026-11-29T12:00:00Z",
                },
                {
                    "title": "At cutoff",
                    "summary": "Old item",
                    "link": "https://example.com/cutoff",
                    "published": "2026-11-28T12:00:00Z",
                },
            ],
        )

        with patch("rssfeed_xml.rssfeed_xml.feedparser.parse", return_value=parsed_feed):
            feed = rssfeed_xml(
                {"link": "https://example.com/feed.xml", "class_name": "rssfeed_xml_entry"},
                date(2026, 11, 28),
            )

        self.assertEqual(feed.title, "Example feed")
        self.assertEqual([entry.title for entry in feed.entries], ["Recent"])

    def test_json_wrapper_parses_items_and_filters_by_cutoff(self):
        response_data = {
            "items": [
                {
                    "item": {
                        "additionalFields": {
                            "headline": "Recent",
                            "headlineUrl": "https://example.com/recent",
                            "startDate": "2026-11-29T12:00:00Z",
                        }
                    }
                },
                {
                    "item": {
                        "additionalFields": {
                            "headline": "At cutoff",
                            "headlineUrl": "https://example.com/cutoff",
                            "startDate": "2026-11-28T12:00:00Z",
                        }
                    }
                },
            ]
        }
        response = SimpleNamespace(data=json.dumps(response_data).encode("utf-8"))

        with patch("rssfeed_json.rssfeed_json.urllib3.PoolManager") as pool_manager:
            pool_manager.return_value.request.return_value = response
            feed = rssfeed_json(
                {"link": "https://example.com/feed.json", "class_name": "rssfeed_json_entry"},
                date(2026, 11, 28),
            )

        pool_manager.return_value.request.assert_called_once_with(
            "GET", "https://example.com/feed.json"
        )
        self.assertEqual([entry.title for entry in feed.entries], ["Recent"])

    def test_whats_new_excludes_special_items_and_extracts_product(self):
        cutoff = date(2026, 11, 28)

        def make_entry(title, tag):
            return rssfeed_xml_entry_whatsnew(
                {
                    "title": title,
                    "summary": "Summary",
                    "link": "https://example.com/item",
                    "published": "2026-11-29T12:00:00Z",
                    "tags": [SimpleNamespace(term=tag)],
                }
            )

        regular = make_entry("New feature", "service/amazon-new-service,other")
        govcloud = make_entry("New feature", "service/amazon-govcloud-feature")
        regional = make_entry("Now available in Europe", "service/new-feature")

        self.assertEqual(regular.product, "amazon new service")
        self.assertTrue(regular.isAddable(cutoff))
        self.assertFalse(govcloud.isAddable(cutoff))
        self.assertFalse(regional.isAddable(cutoff))


if __name__ == "__main__":
    unittest.main()
