"""
Bilingual static article generator with technical SEO.
Project by Zohreh Shirvalian.
"""

import argparse
import json
import os
import re
from pathlib import Path
from urllib.parse import urlparse

import markdown
import bleach
from jinja2 import Environment, FileSystemLoader, select_autoescape

from seo_utils import (
    build_seo_metadata,
    generate_sitemap,
    generate_robots
)


ROOT = Path(__file__).resolve().parents[1]
POSTS_FILE = ROOT / "build" / "posts.json"
OUTPUT_DIR = ROOT / "dist"
TEMPLATES_DIR = ROOT / "templates"


def render_markdown(text):
    html = markdown.markdown(
        text or "",
        extensions=[
            "extra",
            "sane_lists",
            "toc"
        ]
    )

    allowed_tags = [
        "p", "br", "hr",
        "h1", "h2", "h3", "h4", "h5", "h6",
        "strong", "em", "b", "i",
        "ul", "ol", "li",
        "blockquote", "pre", "code",
        "a", "img",
        "table", "thead", "tbody",
        "tr", "th", "td",
        "div", "span", "sup", "sub",
        "dl", "dt", "dd"
    ]

    allowed_attributes = {
        "a": ["href", "title"],
        "img": ["src", "alt", "title", "width", "height"],
        "ol": ["start"],
        "code": ["class"],
        "div": ["class", "id"],
        "span": ["class", "id"],
        "li": ["id"],
        "h1": ["id"],
        "h2": ["id"],
        "h3": ["id"],
        "h4": ["id"],
        "h5": ["id"],
        "h6": ["id"]
    }

    return bleach.clean(
        html,
        tags=allowed_tags,
        attributes=allowed_attributes,
        protocols=["http", "https", "mailto"],
        strip=True,
        strip_comments=True
    )


def reading_time(text):
    words = len((text or "").split())
    return max(1, (words + 199) // 200)


def build(base_url):

    parsed = urlparse(base_url)

    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("A valid website base URL is required.")

    if parsed.query or parsed.fragment:
        raise ValueError("Base URL must not contain a query or fragment.")

    base_url = base_url.rstrip("/")

    data = json.loads(
        POSTS_FILE.read_text(encoding="utf-8")
    )

    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        autoescape=select_autoescape(["html", "xml"])
    )

    template = env.get_template("article.html")

    generated = 0
    seen_slugs = set()
    sitemap_pages = []
    published_posts = []


    for post in data.get("posts", []):

        if post.get("status") != "published":
            continue

        slug = post.get("slug", "")

        if not re.fullmatch(
            r"[a-z0-9]+(?:-[a-z0-9]+)*", slug
        ):
            raise ValueError(f"Invalid slug: {slug}")

        if slug in seen_slugs:
            raise ValueError(f"Duplicate slug: {slug}")

        seen_slugs.add(slug)

        for field in ("title", "body", "title_en", "body_en"):
            if not str(post.get(field) or "").strip():
                raise ValueError(
                    f"Missing required field {field}: {slug}"
                )

        post = dict(post)

        post["author"] = (
            post.get("author") or "Zohreh Shirvalian"
        )

        published_posts.append(post)

        for lang in ("fa", "en"):


            english = lang == "en"
            suffix = "_en" if english else ""
            alternate_lang = "fa" if english else "en"

            title = post.get("title" + suffix) or ""
            summary = post.get("summary" + suffix) or ""
            body = post.get("body" + suffix) or ""

            canonical_path = f"{lang}/articles/{slug}/"

            alternate_path = (
                f"{alternate_lang}/articles/{slug}/"
            )

            seo = build_seo_metadata(
                post=post,
                lang=lang,
                base_url=base_url,
                canonical_path=canonical_path,
                alternate_path=alternate_path
            )

            article_dir = (
                OUTPUT_DIR / lang / "articles" / slug
            )

            article_dir.mkdir(
                parents=True,
                exist_ok=True
            )

            html = template.render(
                lang=lang,
                direction="ltr" if english else "rtl",
                title=title,
                summary=summary,
                content=render_markdown(body),
                slug=slug,
                date=post.get("date", ""),
                author=post["author"],
                category=post.get("category", ""),
                image=post.get("image", ""),
                image_alt=(
                    post.get("image_alt" + suffix)
                    or post.get("image_alt", "")
                ),
                tags=post.get("tags", []),
                reading_time=reading_time(body),
                alternate_lang=alternate_lang,
                **seo
            )

            (article_dir / "index.html").write_text(
                html,
                encoding="utf-8"
            )

            sitemap_pages.append({
                "url": seo["canonical_url"],
                "lastmod": (
                    post.get("updated_at")
                    or post.get("date", "")
                ),
                "hreflang": seo["hreflang"]
            })

            generated += 1

            print(f"Generated: {canonical_path}")

        # Generate dynamic homepage
    homepage_template = env.get_template("index.html")

    published_posts.sort(
        key=lambda post: post.get("date") or "",
        reverse=True
    )

    homepage_html = homepage_template.render(
        posts=published_posts,
        base_url=base_url
    )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    (OUTPUT_DIR / "index.html").write_text(
        homepage_html,
        encoding="utf-8"
    )

    print("Generated: homepage index.html")

    # Include homepage in XML sitemap
    sitemap_pages.insert(0, {
        "url": base_url.rstrip("/") + "/"
    })

    generate_sitemap(
        pages=sitemap_pages,
        output_dir=OUTPUT_DIR
    )

    generate_robots(
        base_url=base_url,
        output_dir=OUTPUT_DIR
    )

    print("Generated: sitemap.xml")
    print("Generated: robots.txt")
    print(f"Successfully generated {generated} pages.")


def main():

    parser = argparse.ArgumentParser(
        description="Build bilingual SEO-friendly articles."
    )

    parser.add_argument(
        "--base-url",
        default=os.environ.get("SITE_URL"),
        help="Public website base URL"
    )

    args = parser.parse_args()

    if not args.base_url:
        parser.error(
            "Provide --base-url or set the SITE_URL environment variable."
        )

    build(args.base_url)


if __name__ == "__main__":
    main()
