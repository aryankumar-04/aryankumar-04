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
x, y, width, height = (float(v) for v in viewbox.group(1).split())
frame = (
    '<defs><linearGradient id="snake-panel-bg" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0%" stop-color="#0B0B1A"/><stop offset="100%" stop-color="#15122E"/>'
    '</linearGradient></defs>'
    f'<rect x="{x + 0.75:g}" y="{y + 0.75:g}" width="{width - 1.5:g}" height="{height - 1.5:g}" '
    'rx="12" fill="url(#snake-panel-bg)" stroke="#2E2A5E" stroke-width="1.5"/>'
)
svg = svg[:root.end()] + frame + svg[root.end():]
path.write_text(svg, encoding="utf-8")
