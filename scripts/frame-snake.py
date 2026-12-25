#!/usr/bin/env python3
"""Wrap a generated contribution snake SVG in a flat Flexoki panel.

Usage:
    python scripts/frame-snake.py <path/to/snake.svg> <light|dark>
"""

import re
import sys
from pathlib import Path

THEMES = {
    "light": {"bg": "#FFFCF0", "border": "#E6E4D9"},
    "dark": {"bg": "#100F0F", "border": "#282726"},
}

if len(sys.argv) < 3 or sys.argv[2] not in THEMES:
    raise SystemExit("Usage: python scripts/frame-snake.py <path/to/snake.svg> <light|dark>")

path = Path(sys.argv[1])
theme = sys.argv[2]
colors = THEMES[theme]

svg = path.read_text(encoding="utf-8")
root = re.search(r"<svg\b[^>]*>", svg)
if not root:
    raise SystemExit("Missing SVG root")
viewbox = re.search(r'viewBox="([^"]+)"', root.group())
if not viewbox:
    raise SystemExit("Missing SVG viewBox")

x, y, width, height = (float(v) for v in viewbox.group(1).split())
frame = (
    f'<rect x="{x + 0.5:g}" y="{y + 0.5:g}" width="{width - 1:g}" height="{height - 1:g}" '
    f'rx="12" fill="{colors["bg"]}" stroke="{colors["border"]}" stroke-width="1"/>'
)
svg = svg[: root.end()] + frame + svg[root.end() :]
path.write_text(svg, encoding="utf-8")
print(f"Framed {path} with Flexoki {theme} panel ({colors['bg']} / {colors['border']}).")
