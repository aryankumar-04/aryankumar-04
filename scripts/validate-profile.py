import sys
from pathlib import Path
import xml.etree.ElementTree as ET

directory = Path(sys.argv[1])
for name in ("stats.svg", "streak.svg"):
    path = directory / name
    root = ET.parse(path).getroot()
    content = path.read_text(encoding="utf-8").lower()
    if root.tag != "{http://www.w3.org/2000/svg}svg" or any(
        message in content for message in ("something went wrong", "error fetching", "could not fetch", "failed to fetch")
    ):
        raise SystemExit(f"Invalid profile card: {path}")
