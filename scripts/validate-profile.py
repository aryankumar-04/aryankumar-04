import sys
from pathlib import Path
import xml.etree.ElementTree as ET

directory = Path(sys.argv[1])
bad_phrases = (
    "something went wrong",
    "error fetching",
    "could not fetch",
    "failed to fetch",
    "rate limit",
    "invalid user",
)
for name in ("stats.svg", "streak.svg"):
    path = directory / name
    if not path.is_file():
        raise SystemExit(f"Missing profile card: {path}")
    root = ET.parse(path).getroot()
    content = path.read_text(encoding="utf-8").lower()
    if root.tag != "{http://www.w3.org/2000/svg}svg" or "viewbox" not in content:
        raise SystemExit(f"Invalid SVG structure: {path}")
    if any(msg in content for msg in bad_phrases):
        raise SystemExit(f"Error card detected: {path}")
print("Validated stats.svg and streak.svg successfully.")
