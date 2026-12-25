#!/usr/bin/env python3
"""Validate generated profile stats & streak SVG cards."""

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

REQUIRED_CARDS = (
    "stats-light.svg",
    "stats-dark.svg",
    "streak-light.svg",
    "streak-dark.svg",
)

BAD_PHRASES = (
    "something went wrong",
    "error fetching",
    "could not fetch",
    "failed to fetch",
    "rate limit",
    "invalid user",
)

directory = Path(sys.argv[1])
for name in REQUIRED_CARDS:
    path = directory / name
    if not path.is_file():
        raise SystemExit(f"Missing profile card: {path}")
    root = ET.parse(path).getroot()
    content = path.read_text(encoding="utf-8").lower()
    if root.tag != "{http://www.w3.org/2000/svg}svg" or "viewbox" not in content:
        raise SystemExit(f"Invalid SVG structure: {path}")
    if any(msg in content for msg in BAD_PHRASES):
        raise SystemExit(f"Error card detected: {path}")

print(f"Validated {', '.join(REQUIRED_CARDS)} successfully.")
