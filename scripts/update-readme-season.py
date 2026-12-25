#!/usr/bin/env python3
"""Update only the ?v=<season>-<year> query param on header/footer SVGs in README.md."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

README_PATH = Path(__file__).resolve().parent.parent / "README.md"

# Matches ONLY the 8 seasonal header/footer SVG paths (with or without existing ?v=...).
ASSET_RE = re.compile(
    r"(\./assets/(?:header|footer)(?:-narrow)?-(?:light|dark)\.svg)(?:\?v=[^\"'\s>]+)?"
)


def update_readme_version(season: str, year: int, readme_path: Path = README_PATH) -> tuple[bool, int]:
    """Rewrite header/footer image paths in README.md to use ``?v=<season>-<year>``.

    Returns ``(changed, replacement_count)``.
    """
    tag = f"{season}-{year}"
    raw_bytes = readme_path.read_bytes()
    eol = "\r\n" if b"\r\n" in raw_bytes else "\n"
    text = raw_bytes.decode("utf-8")

    new_text, count = ASSET_RE.subn(rf"\1?v={tag}", text)
    if count != 8:
        raise SystemExit(f"Expected 8 header/footer SVG paths in {readme_path}, found {count}.")

    if new_text == text:
        return False, count

    readme_path.write_bytes(new_text.replace("\r\n", "\n").replace("\n", eol).encode("utf-8"))
    return True, count


def main() -> None:
    parser = argparse.ArgumentParser(description="Set ?v=<season>-<year> on header/footer SVGs in README.md.")
    parser.add_argument("--season", required=True, choices=("none", "christmas", "holi", "diwali"))
    parser.add_argument("--year", required=True, type=int)
    parser.add_argument("--readme", type=Path, default=README_PATH)
    args = parser.parse_args()

    changed, count = update_readme_version(args.season, args.year, args.readme)
    status = "updated" if changed else "unchanged"
    print(f"README.md {status} ({count} header/footer paths set to ?v={args.season}-{args.year})")


if __name__ == "__main__":
    main()
