"""
Translation engine dependency setup.
Project by Zohreh Shirvalian.
"""

import subprocess
from pathlib import Path


REPOSITORY = (
    "https://github.com/zohrehshirvalian/"
    "persian-english-auto-translator.git"
)

VERSION = "v0.1.0"

ROOT = Path(__file__).resolve().parents[1]
ENGINE_DIR = ROOT / "vendor" / "translator"


def setup_translator():
    ENGINE_DIR.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if not ENGINE_DIR.exists():
        subprocess.run(
            [
                "git",
                "clone",
                "--branch",
                VERSION,
                "--depth",
                "1",
                REPOSITORY,
                str(ENGINE_DIR)
            ],
            check=True
        )
    else:
        version = subprocess.check_output(
            ["git", "describe", "--tags", "--exact-match"],
            cwd=ENGINE_DIR,
            text=True
        ).strip()

        if version != VERSION:
            raise RuntimeError(
                f"Expected {VERSION}, found {version}"
            )

    print(f"Translation engine ready: {VERSION}")


if __name__ == "__main__":
    setup_translator()
