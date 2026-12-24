import re
import sys
from pathlib import Path

path = Path(sys.argv[1])
svg = path.read_text(encoding="utf-8")
root = re.search(r"<svg\b[^>]*>", svg)
if not root:
    raise SystemExit("Missing SVG root")
viewbox = re.search(r'viewBox="([^"]+)"', root.group())
if not viewbox:
    raise SystemExit("Missing SVG viewBox")
x, y, width, height = viewbox.group(1).split()
panel = f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="12" fill="#0B0B1A"/>'
svg = svg[:root.end()] + panel + svg[root.end():]
path.write_text(svg, encoding="utf-8")
