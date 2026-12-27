"""
Automated publishing and security tests.
Project by Zohreh Shirvalian.
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from build_posts import render_markdown, reading_time
from seo_utils import (
    absolute_url,
    build_seo_metadata,
    generate_sitemap,
    generate_robots
)


class ContentTests(unittest.TestCase):

    def test_markdown_heading(self):
        html = render_markdown("## Introduction")
        self.assertIn("<h2", html)
        self.assertIn("Introduction", html)

    def test_persian_content(self):
        html = render_markdown("سلام دنیا")
        self.assertIn("سلام دنیا", html)

    def test_reading_time(self):
        self.assertEqual(reading_time(""), 1)
        self.assertEqual(
            reading_time("word " * 400), 2
        )

    def test_script_sanitization(self):
        html = render_markdown(
            "<script>alert('XSS')</script>"
        )
        self.assertNotIn("<script", html.lower())

    def test_event_handler_sanitization(self):
        html = render_markdown(
            '<img src="test.jpg" onerror="alert(1)">'
        )
        self.assertNotIn("onerror=", html.lower())

    def test_unsafe_url_sanitization(self):
        html = render_markdown(
            '<a href="javascript:alert(1)">Click</a>'
        )
        self.assertNotIn("javascript:", html.lower())

    def test_safe_link_preserved(self):
        html = render_markdown(
            "[Example](https://example.com)"
        )
        self.assertIn(
            'href="https://example.com"', html
        )


class SEOTests(unittest.TestCase):

    def setUp(self):
        self.base_url = "https://example.com/project"

        self.post = {
            "title": "عنوان فارسی",
            "title_en": "English Title",
            "summary": "خلاصه فارسی",
            "summary_en": "English summary",
            "author": "Zohreh Shirvalian",
            "date": "2026-12-27"
        }

    def test_absolute_url(self):
        self.assertEqual(
            absolute_url(
                self.base_url, "fa/articles/test/"
            ),
            self.base_url + "/fa/articles/test/"
        )

    def test_canonical_and_hreflang(self):
        seo = build_seo_metadata(
            self.post,
            "fa",
            self.base_url,
            "fa/articles/test/",
            "en/articles/test/"
        )

        self.assertEqual(
            seo["canonical_url"],
            seo["hreflang"]["fa"]
        )

        self.assertEqual(
            seo["alternate_url"],
            seo["hreflang"]["en"]
        )

    def test_article_schema(self):
        seo = build_seo_metadata(
            self.post,
            "en",
            self.base_url,
            "en/articles/test/",
            "fa/articles/test/"
        )

        schema = json.loads(seo["schema_json"])

        self.assertEqual(schema["@type"], "Article")
        self.assertEqual(schema["inLanguage"], "en")
        self.assertEqual(
            schema["headline"], "English Title"
        )

    def test_sitemap_generation(self):
        with tempfile.TemporaryDirectory() as folder:

            generate_sitemap(
                [{
                    "url": self.base_url + "/",
                    "hreflang": {}
                }],
                folder
            )

            path = Path(folder) / "sitemap.xml"
            self.assertTrue(path.is_file())

            tree = ET.parse(path)

            ns = {
                "s": "http://www.sitemaps.org/schemas/sitemap/0.9"
            }

            urls = tree.findall("s:url", ns)
            self.assertEqual(len(urls), 1)

    def test_robots_generation(self):
        with tempfile.TemporaryDirectory() as folder:

            generate_robots(self.base_url, folder)

            text = (
                Path(folder) / "robots.txt"
            ).read_text(encoding="utf-8")

            self.assertIn(
                self.base_url + "/sitemap.xml",
                text
            )


if __name__ == "__main__":
    unittest.main()
