"""
Bilingual static article generator.
Project by Zohreh Shirvalian.
"""

import json
import re
from pathlib import Path

import markdown
from jinja2 import Environment, FileSystemLoader, select_autoescape


ROOT = Path(__file__).resolve().parents[1]
POSTS_FILE = ROOT / "build" / "posts.json"
OUTPUT_DIR = ROOT / "dist"
TEMPLATES_DIR = ROOT / "templates"


def render_markdown(text):
    return markdown.markdown(
        text or "",
        extensions=[
            "extra",
            "sane_lists",
            "toc"
        ]
    )


def reading_time(text):
    words = len((text or "").split())
    return max(1, (words + 199) // 200)


def build():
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

    for post in data.get("posts", []):
        if post.get("status") != "published":
            continue

        slug = post.get("slug", "")

        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
            raise ValueError(f"Invalid slug: {slug}")

        if slug in seen_slugs:
            raise ValueError(f"Duplicate slug: {slug}")

        seen_slugs.add(slug)

        if not post.get("title_en") or not post.get("body_en"):
            raise ValueError(f"Missing English translation: {slug}")

        for lang in ("fa", "en"):
            english = lang == "en"
            suffix = "_en" if english else ""

            title = post.get("title" + suffix) or ""
            summary = post.get("summary" + suffix) or ""
            body = post.get("body" + suffix) or ""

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
                author=post.get("author") or "Zohreh Shirvalian",
                category=post.get("category", ""),
                image=post.get("image", ""),
                image_alt=post.get("image_alt", ""),
                tags=post.get("tags", []),
                reading_time=reading_time(body),
                alternate_url=(
                    f"../../../{'fa' if english else 'en'}"
                    f"/articles/{slug}/"
                ),
                seo_title=(
                    title if english
                    else post.get("seo_title") or title
                ),
                seo_description=(
                    summary if english
                    else post.get("seo_description") or summary
                )
            )

            (article_dir / "index.html").write_text(
                html,
                encoding="utf-8"
            )

            generated += 1

            print(f"Generated: {lang}/articles/{slug}/")

    print(f"Successfully generated {generated} pages.")


if __name__ == "__main__":
    build()
