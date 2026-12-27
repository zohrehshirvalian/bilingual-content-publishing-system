"""
Technical SEO utilities for bilingual publishing.
Project by Zohreh Shirvalian.

Supports canonical URLs, hreflang, Article structured
data, XML sitemaps and robots.txt generation.
"""

import json
from pathlib import Path
from urllib.parse import urljoin
import xml.etree.ElementTree as ET


SITEMAP_NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
XHTML_NS = "http://www.w3.org/1999/xhtml"

ET.register_namespace("", SITEMAP_NS)
ET.register_namespace("xhtml", XHTML_NS)


def absolute_url(base_url, path):
    return urljoin(
        base_url.rstrip("/") + "/",
        path.lstrip("/")
    )


def build_seo_metadata(
    post,
    lang,
    base_url,
    canonical_path,
    alternate_path
):
    """Generate language-specific SEO metadata."""

    canonical = absolute_url(
        base_url, canonical_path
    )

    alternate = absolute_url(
        base_url, alternate_path
    )

    if lang == "fa":
        title = post.get("seo_title") or post["title"]
        description = (
            post.get("seo_description")
            or post.get("summary", "")
        )
    else:
        title = (
            post.get("seo_title_en")
            or post.get("title_en", "")
        )
        description = (
            post.get("seo_description_en")
            or post.get("summary_en", "")
        )

    hreflang = {
        "fa": canonical if lang == "fa" else alternate,
        "en": canonical if lang == "en" else alternate
    }

    schema = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": title,
        "description": description,
        "inLanguage": lang,
        "datePublished": post.get("date", ""),
        "author": {
            "@type": "Person",
            "name": post.get("author", "")
        },
        "mainEntityOfPage": {
            "@type": "WebPage",
            "@id": canonical
        }
    }

    if post.get("image"):
        schema["image"] = absolute_url(
            base_url, post["image"]
        )

    schema_json = json.dumps(
        schema,
        ensure_ascii=False
    ).replace("<", "\\u003c")

    return {
        "seo_title": title,
        "seo_description": description,
        "canonical_url": canonical,
        "alternate_url": alternate,
        "hreflang": hreflang,
        "schema_json": schema_json
    }


def generate_sitemap(pages, output_dir):
    """Generate XML sitemap with language alternates."""

    root = ET.Element(
        f"{{{SITEMAP_NS}}}urlset"
    )

    for page in pages:
        node = ET.SubElement(
            root, f"{{{SITEMAP_NS}}}url"
        )

        ET.SubElement(
            node, f"{{{SITEMAP_NS}}}loc"
        ).text = page["url"]

        if page.get("lastmod"):
            ET.SubElement(
                node, f"{{{SITEMAP_NS}}}lastmod"
            ).text = page["lastmod"]

        for lang, url in page.get(
            "hreflang", {}
        ).items():
            ET.SubElement(
                node,
                f"{{{XHTML_NS}}}link",
                {
                    "rel": "alternate",
                    "hreflang": lang,
                    "href": url
                }
            )

    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    tree = ET.ElementTree(root)

    ET.indent(tree, space="  ")

    tree.write(
        output / "sitemap.xml",
        encoding="utf-8",
        xml_declaration=True
    )


def generate_robots(base_url, output_dir):
    """Generate robots.txt with sitemap reference."""

    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    sitemap_url = absolute_url(
        base_url, "sitemap.xml"
    )

    content = (
        "User-agent: *\n"
        "Allow: /\n\n"
        f"Sitemap: {sitemap_url}\n"
    )

    (output / "robots.txt").write_text(
        content,
        encoding="utf-8"
    )
