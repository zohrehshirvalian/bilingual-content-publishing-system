"""
Automated bilingual content translation pipeline.
Project by Zohreh Shirvalian.
"""

import json
import sys
from pathlib import Path

from setup_translator import (
    setup_translator,
    ENGINE_DIR
)


ROOT = Path(__file__).resolve().parents[1]
POSTS_FILE = ROOT / "data" / "posts.json"
OUTPUT_FILE = ROOT / "build" / "posts.json"


def main():
    setup_translator()

    sys.path.insert(0, str(ENGINE_DIR))

    from translator import PersianEnglishTranslator
    from markdown_utils import translate_markdown
    from translation_cache import TranslationCache

    data = json.loads(
        POSTS_FILE.read_text(encoding="utf-8")
    )

    posts = data.get("posts", [])

    cache = TranslationCache(
        cache_file=str(
            ROOT / ".cache" / "translations.json"
        )
    )

    translator = None

    def infer(text):
        nonlocal translator

        if translator is None:
            translator = PersianEnglishTranslator()

        return translator.translate(text)

    def translate_text(text):
        if not text or not text.strip():
            return text

        return cache.translate(text, infer)

    published_posts = []

    for post in posts:
        if post.get("status") != "published":
            continue

        post = dict(post)

        print(
            f"Processing: {post.get('slug', '')}",
            flush=True
        )

        fields = [
            ("title", "title_en"),
            ("summary", "summary_en"),
            ("body", "body_en")
        ]

        for source, target in fields:
            text = post.get(source) or ""

            if not text or post.get(target):
                continue

            if source == "body":
                post[target] = translate_markdown(
                    text,
                    translate_text
                )
            else:
                post[target] = translate_text(text)

        published_posts.append(post)

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    OUTPUT_FILE.write_text(
        json.dumps(
            {"posts": published_posts},
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    print(
        f"Processed {len(published_posts)} articles.",
        flush=True
    )


if __name__ == "__main__":
    main()
