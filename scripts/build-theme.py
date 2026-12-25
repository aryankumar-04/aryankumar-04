#!/usr/bin/env python3
"""Generate Flexoki light & dark SVG assets for aryankumar-04 profile README.

Single source of truth for the Flexoki palette. Reads the existing monochrome/
brand assets (skills, typing, about, tags, contact logos, gmail.svg, white.svg)
and emits ``-light.svg`` and ``-dark.svg`` variants without relying on
``prefers-color-scheme`` CSS inside the SVGs.
"""

from __future__ import annotations

import argparse
import importlib
import re
import sys
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
LOGOS = ASSETS / "logos"
SCRIPTS = Path(__file__).resolve().parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from seasons import christmas, diwali, holi
from seasons.dates import emit_warnings, resolve_season

none_season = importlib.import_module("seasons.none")

# Registered modular seasons (each exposes build_header_wide/narrow & build_footer_wide/narrow)
SEASONS = {
    "none": none_season,
    "christmas": christmas,
    "holi": holi,
    "diwali": diwali,
}

# Default mode when invoked without --season (uses Asia/Kolkata date via scripts/seasons.json).
SEASON = "auto"

# Official Flexoki palette — UI colours MUST come exclusively from this dict.
PALETTE = {
    "light": {
        "bg": "#FFFCF0",
        "card": "#F2F0E5",
        "border": "#E6E4D9",
        "border_hover": "#DAD8CE",
        "border_active": "#CECDC3",
        "text": "#100F0F",
        "text_muted": "#6F6E69",
        "text_faint": "#B7B5AC",
        "blue": "#205EA6",
        "orange": "#BC5215",
        "red": "#AF3029",
        "yellow": "#AD8301",
        "green": "#66800B",
        "cyan": "#24837B",
        "purple": "#5E409D",
        "magenta": "#A02F6F",
        "graph": ["#F2F0E5", "#C6DDE8", "#66A0C8", "#3171B2", "#205EA6"],
    },
    "dark": {
        "bg": "#100F0F",
        "card": "#1C1B1A",
        "border": "#282726",
        "border_hover": "#343331",
        "border_active": "#403E3C",
        "text": "#CECDC3",
        "text_muted": "#878580",
        "text_faint": "#575653",
        "blue": "#4385BE",
        "orange": "#DA702C",
        "red": "#D14D41",
        "yellow": "#D0A215",
        "green": "#879A39",
        "cyan": "#3AA99F",
        "purple": "#8B7EC8",
        "magenta": "#CE5D97",
        "graph": ["#1C1B1A", "#12253B", "#163B66", "#205EA6", "#4385BE"],
    },
}

FONT_MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
PANEL_RADIUS = 12
CELL = 8  # Retro pixel grid size (px)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def write_svg(path: Path, content: str) -> None:
    """Validate XML strictly before writing an SVG file."""
    ET.fromstring(content.encode("utf-8"))
    path.write_text(content, encoding="utf-8", newline="\n")


def titlebar_bg(width: int, height: int, rx: int, fill: str, clip_id: str) -> str:
    """Flat title bar fill rounded only at the top corners of the panel."""
    return (
        f'<defs><clipPath id="{clip_id}">'
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="{rx}"/>'
        f"</clipPath></defs>"
    )


def panel_rect(width: int, height: int, p: dict[str, str], rx: int = PANEL_RADIUS) -> str:
    return (
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" '
        f'rx="{rx}" fill="{p["bg"]}" stroke="{p["border"]}" stroke-width="1"/>'
    )


def window_dots(cx_list: list[float], cy: float, r: float, p: dict[str, str]) -> str:
    colors = (p["red"], p["yellow"], p["green"])
    return "\n".join(
        f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="{col}"/>'
        for cx, col in zip(cx_list, colors)
    )


# ---------------------------------------------------------------------------
# Retro pixel "terminal stream + code matrix" header & footer
# ---------------------------------------------------------------------------

def _build_matrix_columns(
    cols_spec: list[tuple[int, int, float, float, str, list[str]]],
    field_y: int,
    field_h: int,
    p: dict[str, str],
) -> tuple[str, str]:
    """Generate CSS rules and SVG markup for stepping code-matrix columns.

    Each tuple in cols_spec is:
        (col_x, row_count, duration_s, delay_s, accent_key, chars)
    where ``row_count`` is the trail length in 8px cells.
    """
    css_lines: list[str] = []
    groups: list[str] = []
    opacities = [0.90, 0.62, 0.40, 0.24, 0.13]

    for idx, (col_x, trail_len, dur, delay, accent, chars) in enumerate(cols_spec):
        sprite_h = trail_len * CELL
        total_dist = field_h + sprite_h
        steps = total_dist // CELL
        start_y = field_y - sprite_h
        end_y = field_y + field_h

        # Static resting offset inside the visible field for reduced motion
        frac = ((abs(delay) % dur) / dur) if dur > 0 else 0.5
        rest_step = int(frac * steps)
        rest_ty = rest_step * CELL

        cls = f"mc{idx}"
        kf = f"mk{idx}"
        css_lines.append(
            f".{cls}{{transform:translateY({rest_ty}px);"
            f"animation:{kf} {dur:.2f}s steps({steps},end) {delay:.2f}s infinite;}}"
            f"@keyframes {kf}{{0%{{transform:translateY(0px);}}"
            f"100%{{transform:translateY({total_dist}px);}}}}"
        )

        # Build trail cells from tail (top) to head (bottom)
        items: list[str] = []
        for t in range(trail_len):
            dist_from_head = (trail_len - 1) - t
            cy = start_y + t * CELL
            op = opacities[min(dist_from_head, len(opacities) - 1)]
            ch = chars[t % len(chars)]

            if dist_from_head == 0:
                # Head: crisp pixel block in primary blue or rare orange accent
                fill = p[accent]
                if ch == "BLOCK":
                    items.append(
                        f'<rect x="{col_x + 1}" y="{cy + 1}" width="6" height="6" '
                        f'fill="{fill}" opacity="{op:.2f}"/>'
                    )
                else:
                    esc = _xml_esc(ch)
                    items.append(
                        f'<rect x="{col_x + 1}" y="{cy + 1}" width="6" height="6" '
                        f'fill="{fill}" opacity="0.22"/>'
                        f'<text x="{col_x + 4}" y="{cy + 7.5:g}" font-size="9" '
                        f'font-weight="700" text-anchor="middle" fill="{fill}" '
                        f'opacity="{op:.2f}">{esc}</text>'
                    )
            else:
                # Tail: muted blue or decorative text_faint glyphs/blocks
                if accent == "orange" and dist_from_head == 1:
                    fill = p["orange"]
                elif dist_from_head <= 2 and accent == "blue":
                    fill = p["blue"]
                else:
                    fill = p["text_faint"]

                if ch == "BLOCK":
                    sz = 6 if dist_from_head <= 1 else 4
                    off = (CELL - sz) // 2
                    items.append(
                        f'<rect x="{col_x + off}" y="{cy + off}" width="{sz}" height="{sz}" '
                        f'fill="{fill}" opacity="{op:.2f}"/>'
                    )
                else:
                    esc = _xml_esc(ch)
                    items.append(
                        f'<text x="{col_x + 4}" y="{cy + 7.5:g}" font-size="9" '
                        f'text-anchor="middle" fill="{fill}" opacity="{op:.2f}">{esc}</text>'
                    )

        groups.append(f'<g class="{cls}">' + "".join(items) + "</g>")

    return "\n  ".join(css_lines), "\n  ".join(groups)


def _xml_esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _build_terminal_stream(
    tile_w: int,
    strip_y: int,
    strip_h: int,
    tokens: list[tuple[str, str]],
    duration_s: float,
    p: dict[str, str],
) -> tuple[str, str]:
    """Straight horizontal pixel-stream strip along the bottom sliding left.

    ``tokens`` is a list of ``(kind, value)`` where kind is ``'block'``,
    ``'bar'``, ``'gap'``, or ``'code'`` (rendered in monospace text).
    Repeated twice at x=0 and x=tile_w for a 100% seamless stepped loop.
    """
    steps = tile_w // CELL
    css = (
        f".tstream{{animation:tslide {duration_s:.1f}s steps({steps},end) infinite;}}"
        f"@keyframes tslide{{0%{{transform:translateX(0px);}}"
        f"100%{{transform:translateX(-{tile_w}px);}}}}"
    )

    def render_tile() -> str:
        parts: list[str] = []
        x = 0
        idx = 0
        mid_y = strip_y + strip_h // 2
        while x < tile_w:
            kind, val = tokens[idx % len(tokens)]
            idx += 1
            if kind == "gap":
                w = int(val) * CELL
                x += w
            elif kind == "bar":
                # val = "<cells>:<color_key>:<opacity>"
                n_s, col_k, op_s = val.split(":")
                n = int(n_s)
                if x + n * CELL > tile_w:
                    break
                for j in range(n):
                    parts.append(
                        f'<rect x="{x + j * CELL + 1}" y="{mid_y - 3}" '
                        f'width="6" height="6" fill="{p[col_k]}" opacity="{op_s}"/>'
                    )
                x += n * CELL
            elif kind == "dot":
                # Single crisp pixel in upper/lower lane for retro bus feel
                col_k, lane = val.split(":")
                py = mid_y - 3 if lane == "c" else (strip_y + 5 if lane == "t" else strip_y + strip_h - 9)
                if x + CELL <= tile_w:
                    parts.append(
                        f'<rect x="{x + 1}" y="{py}" width="6" height="4" '
                        f'fill="{p[col_k]}" opacity="0.85"/>'
                    )
                x += CELL
            elif kind == "code":
                # val = "<text>:<cells>:<color_key>"
                txt, n_s, col_k = val.rsplit(":", 2)
                w = int(n_s) * CELL
                if x + w > tile_w:
                    break
                parts.append(
                    f'<text x="{x + w // 2}" y="{mid_y + 3.5:g}" font-size="10" '
                    f'font-weight="600" text-anchor="middle" fill="{p[col_k]}">'
                    f'{_xml_esc(txt)}</text>'
                )
                x += w
        return "".join(parts)

    tile_markup = render_tile()
    markup = (
        f'<g class="tstream">'
        f'<g transform="translate(0,0)">{tile_markup}</g>'
        f'<g transform="translate({tile_w},0)">{tile_markup}</g>'
        f"</g>"
    )
    return css, markup


WIDE_STREAM_TOKENS = [
    ("code", "$:2:orange"),
    ("bar", "3:blue:0.85"),
    ("bar", "1:blue:0.35"),
    ("gap", "2"),
    ("code", "0x1F:5:text_muted"),
    ("gap", "2"),
    ("bar", "2:text_faint:0.80"),
    ("dot", "orange:c"),
    ("bar", "2:text_faint:0.50"),
    ("gap", "2"),
    ("code", "{}:3:blue"),
    ("gap", "2"),
    ("bar", "4:blue:0.45"),
    ("gap", "2"),
    ("code", "0101:5:text_muted"),
    ("gap", "2"),
    ("bar", "1:orange:0.90"),
    ("bar", "2:blue:0.70"),
    ("gap", "3"),
    ("code", "//:3:blue"),
    ("gap", "2"),
    ("bar", "3:text_faint:0.75"),
    ("gap", "2"),
    ("code", "->:3:text_muted"),
    ("gap", "2"),
    ("bar", "2:blue:0.85"),
    ("bar", "1:blue:0.30"),
    ("gap", "3"),
    ("code", "<>:3:blue"),
    ("gap", "2"),
    ("bar", "2:text_faint:0.70"),
    ("dot", "blue:c"),
    ("gap", "2"),
    ("code", ";;:3:text_muted"),
    ("gap", "2"),
    ("bar", "3:blue:0.55"),
    ("gap", "2"),
    ("code", "1010:5:text_muted"),
    ("gap", "2"),
    ("bar", "1:orange:0.85"),
    ("bar", "1:blue:0.65"),
    ("gap", "2"),
    ("code", "[OK]:5:blue"),
    ("gap", "3"),
    ("bar", "4:text_faint:0.65"),
    ("gap", "2"),
    ("code", "::3:text_muted"),
    ("gap", "2"),
    ("bar", "2:blue:0.75"),
    ("gap", "2"),
]

NARROW_STREAM_TOKENS = [
    ("code", "$:2:orange"),
    ("bar", "2:blue:0.85"),
    ("gap", "2"),
    ("code", "01:3:text_muted"),
    ("gap", "2"),
    ("bar", "2:text_faint:0.75"),
    ("dot", "orange:c"),
    ("gap", "2"),
    ("code", "{}:3:blue"),
    ("gap", "2"),
    ("bar", "3:blue:0.45"),
    ("gap", "2"),
    ("code", "->:3:text_muted"),
    ("gap", "2"),
    ("bar", "1:orange:0.85"),
    ("bar", "2:blue:0.70"),
    ("gap", "2"),
    ("code", "//:3:blue"),
    ("gap", "2"),
    ("bar", "2:text_faint:0.70"),
    ("gap", "2"),
    ("code", "10:3:text_muted"),
    ("gap", "2"),
    ("bar", "2:blue:0.65"),
    ("gap", "2"),
    ("code", "<>:3:blue"),
    ("gap", "2"),
    ("bar", "2:text_faint:0.60"),
    ("gap", "1"),
]


def _decorative_ticks(width: int, y: int, p: dict[str, str], count: int = 8) -> str:
    """Small crisp pixel ruler ticks inside the header/footer title or edge."""
    parts = []
    start_x = width - 16 - count * 12
    for i in range(count):
        col = p["orange"] if i == count - 1 else (p["blue"] if i >= count - 3 else p["border_active"])
        parts.append(f'<rect x="{start_x + i * 12}" y="{y}" width="6" height="6" fill="{col}"/>')
    return "".join(parts)


def _pixel_grid_pattern(pat_id: str, p: dict[str, str], opacity: float = 0.45) -> str:
    return (
        f'<pattern id="{pat_id}" width="{CELL}" height="{CELL}" patternUnits="userSpaceOnUse">'
        f'<rect x="0" y="0" width="1" height="1" fill="{p["text_faint"]}" opacity="{opacity:.2f}"/>'
        f"</pattern>"
    )


def build_header_wide(theme: str) -> str:
    p = PALETTE[theme]
    W, H = 1000, 226
    TITLE_H = 38
    STRIP_H = 24
    STRIP_Y = H - STRIP_H - 1  # 201 — wait let's snap to 200
    STRIP_Y = 200
    FIELD_Y = TITLE_H
    FIELD_H = STRIP_Y - FIELD_Y  # 162 -> snap 160
    FIELD_Y = 40
    FIELD_H = 160  # exact 20 * 8px

    # Sparse matrix strictly on left (x < 192) and right (x >= 808) flanks
    # Clear zone behind name & subtitle: x in [192, 808]
    cols = [
        # Left flank
        (24,  5, 11.0, -3.2, "blue",   ["BLOCK", "0", "1", "{", "BLOCK"]),
        (48,  4, 15.0, -9.1, "blue",   ["/", ";", "BLOCK", "1"]),
        (72,  5, 13.0, -5.8, "orange", ["BLOCK", "<", "0", "}", "BLOCK"]),
        (104, 4, 17.0, -11.4, "blue",  ["$", "1", "BLOCK", ">"]),
        (136, 5, 12.0, -1.6, "blue",   ["{", "BLOCK", "0", "/", "1"]),
        (168, 4, 16.0, -7.7, "blue",   [";", "1", "<", "BLOCK"]),
        # Right flank (mirrored sparse rhythm)
        (824, 4, 14.5, -6.3, "blue",   ["}", "BLOCK", "1", "/"]),
        (856, 5, 12.5, -10.2, "orange",["BLOCK", "0", "$", ">", "BLOCK"]),
        (888, 4, 16.5, -2.4, "blue",   ["1", ";", "BLOCK", "{"]),
        (920, 5, 13.5, -8.5, "blue",   ["BLOCK", "<", "1", "0", "BLOCK"]),
        (944, 4, 11.5, -4.9, "blue",   ["/", "}", "1", "BLOCK"]),
        (968, 5, 15.5, -12.0, "blue",  ["0", "BLOCK", ";", "{", "BLOCK"]),
    ]
    mat_css, mat_svg = _build_matrix_columns(cols, FIELD_Y, FIELD_H, p)
    ts_css, ts_svg = _build_terminal_stream(1000, STRIP_Y, 24, WIDE_STREAM_TOKENS, 34.0, p)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Aryan Kumar Gupta — Software Engineer" shape-rendering="crispEdges">
<defs>
  <clipPath id="panel-clip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="{PANEL_RADIUS - 0.5}"/></clipPath>
  <clipPath id="field-clip"><rect x="1" y="{FIELD_Y}" width="{W - 2}" height="{FIELD_H}"/></clipPath>
  <clipPath id="strip-clip"><rect x="10" y="{STRIP_Y + 1}" width="{W - 20}" height="{H - STRIP_Y - 2}"/></clipPath>
  {_pixel_grid_pattern("pxgrid", p, 0.55 if theme == "light" else 0.42)}
</defs>
<style>
  text {{ font-family: {FONT_MONO}; shape-rendering: auto; }}
  {mat_css}
  {ts_css}
  .blink {{ animation: blink 1.2s steps(2, start) infinite; }}
  @keyframes blink {{ to {{ opacity: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{
    * {{ animation: none !important; }}
    .blink {{ opacity: 1 !important; }}
  }}
</style>
{panel_rect(W, H, p)}
<g clip-path="url(#panel-clip)">
  <!-- Title bar -->
  <rect x="0" y="0" width="{W}" height="{FIELD_Y}" fill="{p["card"]}"/>
  <line x1="0" y1="{FIELD_Y}.5" x2="{W}" y2="{FIELD_Y}.5" stroke="{p["border"]}" stroke-width="1"/>
  <!-- Main subtle pixel dot grid -->
  <rect x="0" y="{FIELD_Y}" width="{W}" height="{FIELD_H}" fill="url(#pxgrid)"/>
  <!-- Code matrix strictly on left/right flanks -->
  <g clip-path="url(#field-clip)">
    {mat_svg}
  </g>
  <!-- Soft vertical framing rules inside clear zone edges -->
  <line x1="192.5" y1="{FIELD_Y + 12}" x2="192.5" y2="{FIELD_Y + FIELD_H - 12}" stroke="{p["border"]}" stroke-width="1"/>
  <line x1="{W - 192.5}" y1="{FIELD_Y + 12}" x2="{W - 192.5}" y2="{FIELD_Y + FIELD_H - 12}" stroke="{p["border"]}" stroke-width="1"/>
  <!-- Bottom terminal stream strip -->
  <rect x="0" y="{STRIP_Y}" width="{W}" height="{H - STRIP_Y}" fill="{p["card"]}"/>
  <line x1="0" y1="{STRIP_Y}.5" x2="{W}" y2="{STRIP_Y}.5" stroke="{p["border"]}" stroke-width="1"/>
  <g clip-path="url(#strip-clip)">
    {ts_svg}
  </g>
</g>
<!-- Outer 1px border re-stroked cleanly on top of clipped fills -->
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="{PANEL_RADIUS}" fill="none" stroke="{p["border"]}" stroke-width="1"/>
<!-- Title bar dots, prompt and decorative pixel indicator -->
{window_dots([24, 40, 56], 20, 4.5, p)}
<text x="80" y="25" font-size="13" fill="{p["text_muted"]}">aryan@github:~<tspan fill="{p["orange"]}" class="blink">_</tspan></text>
{_decorative_ticks(W, 17, p, count=5)}
<!-- Hero text (clear zone) -->
<text x="500" y="110" font-size="44" fill="{p["text"]}" text-anchor="middle" font-weight="700" letter-spacing="0.5">Aryan Kumar Gupta</text>
<text x="500" y="144" font-size="16" fill="{p["text_muted"]}" text-anchor="middle">Software Engineer  /  AI &amp; Computer Vision  /  Full-Stack</text>
</svg>
'''


def build_header_narrow(theme: str) -> str:
    p = PALETTE[theme]
    W, H = 400, 178
    FIELD_Y = 32
    STRIP_Y = 152
    FIELD_H = STRIP_Y - FIELD_Y  # 120 = 15 * 8px

    # Flank columns only; clear zone x in [56, 344]
    cols = [
        (8,   4, 10.5, -2.5, "blue",   ["BLOCK", "0", "1", "{"]),
        (24,  5, 13.5, -7.8, "orange", ["/", "BLOCK", "1", "0", "BLOCK"]),
        (40,  4, 16.0, -4.1, "blue",   ["$", ";", "BLOCK", "<"]),
        (352, 4, 15.0, -9.2, "blue",   [">", "BLOCK", "0", "}"]),
        (368, 5, 12.5, -3.4, "orange", ["BLOCK", "1", ";", "/", "BLOCK"]),
        (384, 4, 11.0, -6.9, "blue",   ["{", "0", "BLOCK", "1"]),
    ]
    mat_css, mat_svg = _build_matrix_columns(cols, FIELD_Y, FIELD_H, p)
    ts_css, ts_svg = _build_terminal_stream(400, STRIP_Y, 24, NARROW_STREAM_TOKENS, 20.0, p)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Aryan Kumar Gupta — Software Engineer" shape-rendering="crispEdges">
<defs>
  <clipPath id="panel-clip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="{PANEL_RADIUS - 0.5}"/></clipPath>
  <clipPath id="field-clip"><rect x="1" y="{FIELD_Y}" width="{W - 2}" height="{FIELD_H}"/></clipPath>
  <clipPath id="strip-clip"><rect x="10" y="{STRIP_Y + 1}" width="{W - 20}" height="{H - STRIP_Y - 2}"/></clipPath>
  {_pixel_grid_pattern("pxgrid", p, 0.50 if theme == "light" else 0.40)}
</defs>
<style>
  text {{ font-family: {FONT_MONO}; shape-rendering: auto; }}
  {mat_css}
  {ts_css}
  .blink {{ animation: blink 1.2s steps(2, start) infinite; }}
  @keyframes blink {{ to {{ opacity: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{
    * {{ animation: none !important; }}
    .blink {{ opacity: 1 !important; }}
  }}
</style>
{panel_rect(W, H, p)}
<g clip-path="url(#panel-clip)">
  <rect x="0" y="0" width="{W}" height="{FIELD_Y}" fill="{p["card"]}"/>
  <line x1="0" y1="{FIELD_Y}.5" x2="{W}" y2="{FIELD_Y}.5" stroke="{p["border"]}" stroke-width="1"/>
  <rect x="0" y="{FIELD_Y}" width="{W}" height="{FIELD_H}" fill="url(#pxgrid)"/>
  <g clip-path="url(#field-clip)">
    {mat_svg}
  </g>
  <rect x="0" y="{STRIP_Y}" width="{W}" height="{H - STRIP_Y}" fill="{p["card"]}"/>
  <line x1="0" y1="{STRIP_Y}.5" x2="{W}" y2="{STRIP_Y}.5" stroke="{p["border"]}" stroke-width="1"/>
  <g clip-path="url(#strip-clip)">
    {ts_svg}
  </g>
</g>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="{PANEL_RADIUS}" fill="none" stroke="{p["border"]}" stroke-width="1"/>
{window_dots([20, 34, 48], 16, 4.0, p)}
<text x="68" y="20" font-size="11.5" fill="{p["text_muted"]}">aryan@github:~<tspan fill="{p["orange"]}" class="blink">_</tspan></text>
{_decorative_ticks(W, 13, p, count=4)}
<text x="200" y="88" font-size="25" fill="{p["text"]}" text-anchor="middle" font-weight="700" letter-spacing="0.4">Aryan Kumar Gupta</text>
<text x="200" y="114" font-size="13" fill="{p["text_muted"]}" text-anchor="middle">Software Engineer</text>
</svg>
'''


def build_footer_wide(theme: str) -> str:
    p = PALETTE[theme]
    W, H = 1000, 120
    FIELD_Y = 0
    STRIP_Y = 96
    FIELD_H = 96  # exact 12 * 8px

    # Clear zone behind "// thanks for visiting": x in [336, 664]
    cols = [
        # Left flank
        (24,  4, 12.0, -2.0, "blue",   ["BLOCK", "0", "1", "{"]),
        (64,  4, 15.0, -7.5, "orange", ["/", "BLOCK", ";", "1"]),
        (104, 4, 13.5, -10.8, "blue",  ["<", "0", "BLOCK", "}"]),
        (144, 4, 16.5, -4.4, "blue",   ["$", "1", "BLOCK", "/"]),
        (192, 4, 14.0, -9.1, "blue",   ["BLOCK", "{", "0", ";"]),
        (240, 4, 11.5, -1.3, "orange", ["1", "BLOCK", ">", "0"]),
        (288, 4, 15.5, -6.2, "blue",   [";", "0", "BLOCK", "1"]),
        # Right flank
        (704, 4, 14.5, -5.0, "blue",   ["}", "BLOCK", "1", "<"]),
        (752, 4, 12.5, -9.6, "orange", ["0", "$", "BLOCK", "/"]),
        (800, 4, 16.0, -2.9, "blue",   ["BLOCK", "1", ";", "}"]),
        (848, 4, 13.0, -7.1, "blue",   ["/", "0", "BLOCK", "{"]),
        (888, 4, 15.0, -11.5, "blue",  ["1", "<", "0", "BLOCK"]),
        (928, 4, 12.0, -4.0, "orange", ["BLOCK", ";", "1", ">"]),
        (968, 4, 14.0, -8.3, "blue",   ["0", "1", "{", "BLOCK"]),
    ]
    mat_css, mat_svg = _build_matrix_columns(cols, FIELD_Y, FIELD_H, p)
    ts_css, ts_svg = _build_terminal_stream(1000, STRIP_Y, 24, WIDE_STREAM_TOKENS, 34.0, p)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Thanks for visiting" shape-rendering="crispEdges">
<defs>
  <clipPath id="panel-clip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="{PANEL_RADIUS - 0.5}"/></clipPath>
  <clipPath id="field-clip"><rect x="1" y="1" width="{W - 2}" height="{FIELD_H - 1}"/></clipPath>
  <clipPath id="strip-clip"><rect x="10" y="{STRIP_Y + 1}" width="{W - 20}" height="{H - STRIP_Y - 2}"/></clipPath>
  {_pixel_grid_pattern("pxgrid", p, 0.55 if theme == "light" else 0.42)}
</defs>
<style>
  text {{ font-family: {FONT_MONO}; shape-rendering: auto; }}
  {mat_css}
  {ts_css}
  @media (prefers-reduced-motion: reduce) {{
    * {{ animation: none !important; }}
  }}
</style>
{panel_rect(W, H, p)}
<g clip-path="url(#panel-clip)">
  <rect x="0" y="0" width="{W}" height="{FIELD_H}" fill="url(#pxgrid)"/>
  <g clip-path="url(#field-clip)">
    {mat_svg}
  </g>
  <!-- Matching subtle vertical rules framing the clear zone -->
  <line x1="336.5" y1="18" x2="336.5" y2="{FIELD_H - 18}" stroke="{p["border"]}" stroke-width="1"/>
  <line x1="{W - 336.5}" y1="18" x2="{W - 336.5}" y2="{FIELD_H - 18}" stroke="{p["border"]}" stroke-width="1"/>
  <!-- Matching terminal stream strip -->
  <rect x="0" y="{STRIP_Y}" width="{W}" height="{H - STRIP_Y}" fill="{p["card"]}"/>
  <line x1="0" y1="{STRIP_Y}.5" x2="{W}" y2="{STRIP_Y}.5" stroke="{p["border"]}" stroke-width="1"/>
  <g clip-path="url(#strip-clip)">
    {ts_svg}
  </g>
</g>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="{PANEL_RADIUS}" fill="none" stroke="{p["border"]}" stroke-width="1"/>
<text x="500" y="54" font-size="16" fill="{p["text"]}" text-anchor="middle" font-weight="600"><tspan fill="{p["orange"]}">//</tspan> thanks for visiting</text>
</svg>
'''


def build_footer_narrow(theme: str) -> str:
    p = PALETTE[theme]
    W, H = 400, 96
    FIELD_Y = 0
    STRIP_Y = 72
    FIELD_H = 72  # exact 9 * 8px

    # Clear zone x in [88, 312]
    cols = [
        (12,  3, 10.5, -2.1, "blue",   ["BLOCK", "0", "1"]),
        (36,  4, 13.0, -7.4, "orange", ["/", "BLOCK", ";", "0"]),
        (60,  3, 15.0, -4.6, "blue",   ["{", "1", "BLOCK"]),
        (332, 3, 14.0, -8.8, "blue",   ["}", "BLOCK", "0"]),
        (356, 4, 12.0, -3.2, "orange", ["BLOCK", "1", "$", "/"]),
        (380, 3, 11.0, -6.5, "blue",   ["0", "1", "BLOCK"]),
    ]
    mat_css, mat_svg = _build_matrix_columns(cols, FIELD_Y, FIELD_H, p)
    ts_css, ts_svg = _build_terminal_stream(400, STRIP_Y, 24, NARROW_STREAM_TOKENS, 20.0, p)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Thanks for visiting" shape-rendering="crispEdges">
<defs>
  <clipPath id="panel-clip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="{PANEL_RADIUS - 0.5}"/></clipPath>
  <clipPath id="field-clip"><rect x="1" y="1" width="{W - 2}" height="{FIELD_H - 1}"/></clipPath>
  <clipPath id="strip-clip"><rect x="10" y="{STRIP_Y + 1}" width="{W - 20}" height="{H - STRIP_Y - 2}"/></clipPath>
  {_pixel_grid_pattern("pxgrid", p, 0.50 if theme == "light" else 0.40)}
</defs>
<style>
  text {{ font-family: {FONT_MONO}; shape-rendering: auto; }}
  {mat_css}
  {ts_css}
  @media (prefers-reduced-motion: reduce) {{
    * {{ animation: none !important; }}
  }}
</style>
{panel_rect(W, H, p)}
<g clip-path="url(#panel-clip)">
  <rect x="0" y="0" width="{W}" height="{FIELD_H}" fill="url(#pxgrid)"/>
  <g clip-path="url(#field-clip)">
    {mat_svg}
  </g>
  <rect x="0" y="{STRIP_Y}" width="{W}" height="{H - STRIP_Y}" fill="{p["card"]}"/>
  <line x1="0" y1="{STRIP_Y}.5" x2="{W}" y2="{STRIP_Y}.5" stroke="{p["border"]}" stroke-width="1"/>
  <g clip-path="url(#strip-clip)">
    {ts_svg}
  </g>
</g>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="{PANEL_RADIUS}" fill="none" stroke="{p["border"]}" stroke-width="1"/>
<text x="200" y="42" font-size="14" fill="{p["text"]}" text-anchor="middle" font-weight="600"><tspan fill="{p["orange"]}">//</tspan> thanks for visiting</text>
</svg>
'''


# ---------------------------------------------------------------------------
# Recolour existing Typing & About SVGs (preserve exact animations & text!)
# ---------------------------------------------------------------------------

def build_typing(src_name: str, theme: str) -> str:
    p = PALETTE[theme]
    svg = (ASSETS / src_name).read_text(encoding="utf-8")
    is_narrow = "narrow" in src_name

    # Remove old gradient/pattern defs and keep clipPaths
    clips = re.findall(r'<clipPath id="tp\d+">.*?</clipPath>', svg)
    if is_narrow:
        w, h = 400, 78
        new_defs = (
            "<defs>\n"
            f'  <clipPath id="panel-clip"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{PANEL_RADIUS - 0.5}"/></clipPath>\n'
            + "".join(f"  {c}\n" for c in clips)
            + "</defs>"
        )
    else:
        w, h = 1000, 64
        new_defs = "<defs>\n" + "".join(f"  {c}\n" for c in clips) + "</defs>"

    svg = re.sub(r"<defs>.*?</defs>", new_defs, svg, count=1, flags=re.S)

    # Replace panel background + grid rects
    if is_narrow:
        new_chrome = (
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{PANEL_RADIUS}" fill="{p["bg"]}" stroke="{p["border"]}" stroke-width="1"/>\n'
            f'<g clip-path="url(#panel-clip)"><rect x="0" y="0" width="{w}" height="33" fill="{p["card"]}"/></g>\n'
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{PANEL_RADIUS}" fill="none" stroke="{p["border"]}" stroke-width="1"/>\n'
            f'{window_dots([20, 34, 48], 17, 3.8, p)}\n'
            f'<text x="64" y="21" font-size="11.5" fill="{p["text_muted"]}">role.sh</text>\n'
            f'<line x1="1" y1="33.5" x2="{w - 1}" y2="33.5" stroke="{p["border"]}" stroke-width="1"/>\n'
            f'<text x="22" y="58" font-size="16" fill="{p["orange"]}" font-weight="700">$</text>'
        )
        svg = re.sub(
            r'^<rect x="1" y="1" width="398".*?<text x="22" y="58"[^>]*>\$</text>',
            new_chrome,
            svg,
            count=1,
            flags=re.M | re.S,
        )
    else:
        new_chrome = (
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{PANEL_RADIUS}" fill="{p["bg"]}" stroke="{p["border"]}" stroke-width="1"/>\n'
            f'{window_dots([26, 42, 58], 32, 4.5, p)}\n'
            f'<line x1="78.5" y1="16" x2="78.5" y2="48" stroke="{p["border"]}" stroke-width="1"/>\n'
            f'<text x="98" y="39" font-size="21" fill="{p["orange"]}" font-weight="700">$</text>'
        )
        svg = re.sub(
            r'^<rect x="1" y="1" width="998".*?<text x="98" y="39"[^>]*>\$</text>',
            new_chrome,
            svg,
            count=1,
            flags=re.M | re.S,
        )

    # Recolour role text & cursor (keep exact keyframes & positions)
    svg = svg.replace('fill="#E6E6FF"', f'fill="{p["text"]}"')
    svg = svg.replace('fill="#22D3EE"', f'fill="{p["orange"]}"')
    return svg


def build_about(src_name: str, theme: str) -> str:
    p = PALETTE[theme]
    svg = (ASSETS / src_name).read_text(encoding="utf-8")
    is_narrow = "narrow" in src_name
    w, h = (400, 174) if is_narrow else (1000, 148)
    title_h = 36 if is_narrow else 38

    clips = re.findall(r'<clipPath id="cp-[^"]+">.*?</clipPath>', svg)
    new_defs = (
        "<defs>\n"
        f'  <clipPath id="panel-clip"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{PANEL_RADIUS - 0.5}"/></clipPath>\n'
        + "".join(f"  {c}\n" for c in clips)
        + "</defs>"
    )
    svg = re.sub(r"<defs>.*?</defs>", new_defs, svg, count=1, flags=re.S)

    dots_x = [22, 36, 50] if is_narrow else [26, 42, 58]
    dot_y = 19 if is_narrow else 20
    dot_r = 4.0 if is_narrow else 4.5
    title_x = 68 if is_narrow else 82
    title_y = 23 if is_narrow else 25
    title_fs = 12 if is_narrow else 13

    new_chrome = (
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{PANEL_RADIUS}" fill="{p["bg"]}" stroke="{p["border"]}" stroke-width="1"/>\n'
        f'<g clip-path="url(#panel-clip)"><rect x="0" y="0" width="{w}" height="{title_h}" fill="{p["card"]}"/></g>\n'
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{PANEL_RADIUS}" fill="none" stroke="{p["border"]}" stroke-width="1"/>\n'
        f'<line x1="1" y1="{title_h}.5" x2="{w - 1}" y2="{title_h}.5" stroke="{p["border"]}" stroke-width="1"/>\n'
        f'{window_dots(dots_x, dot_y, dot_r, p)}\n'
        f'<text x="{title_x}" y="{title_y}" font-size="{title_fs}" fill="{p["text_muted"]}">about.sh</text>'
    )
    svg = re.sub(
        r'^<rect x="1" y="1" width="(?:998|398)".*?<text[^>]*>about\.sh</text>',
        new_chrome,
        svg,
        count=1,
        flags=re.M | re.S,
    )

    # Prompt "$ " -> orange, command "whoami" -> blue, "Aryan" -> blue,
    # body -> text, secondary line -> text_muted, cursors -> orange
    svg = svg.replace('<tspan fill="#22D3EE" font-weight="700">$ </tspan>', f'<tspan fill="{p["orange"]}" font-weight="700">$ </tspan>')
    svg = svg.replace('<tspan fill="#A78BFA" font-weight="600">whoami</tspan>', f'<tspan fill="{p["blue"]}" font-weight="600">whoami</tspan>')
    svg = svg.replace('<tspan fill="#22D3EE" font-weight="700">Aryan</tspan>', f'<tspan fill="{p["blue"]}" font-weight="700">Aryan</tspan>')
    svg = svg.replace('fill="#E6E6FF"', f'fill="{p["text"]}"')
    svg = svg.replace('fill="#9A96C4"', f'fill="{p["text_muted"]}"')
    svg = svg.replace('fill="#22D3EE"', f'fill="{p["orange"]}"')
    return svg


# ---------------------------------------------------------------------------
# Skills SVG (recolour panel, pills, headings; keep brand logos; fix mono ink)
# ---------------------------------------------------------------------------

# Monochrome or neon-tinted skill icon overrides (by skill label)
SKILL_ICON_OVERRIDES = {
    "Next.js":        lambda p: [("fill", "#E6E6FF", p["text"])],
    "Shadcn/UI":      lambda p: [("fill", "#E6E6FF", p["text"])],
    "Framer Motion":  lambda p: [("fill", "#A78BFA", p["text"])],      # Framer mark is monochrome
    "Three.js":       lambda p: [("fill", "#E6E6FF", p["text"])],
    "REST APIs":      lambda p: [("stroke", "#38BDF8", p["blue"])],     # Lucide UI icon
    "JDBC":           lambda p: [("stroke", "#A78BFA", p["purple"])],   # Lucide UI icon
    "SQL":            lambda p: [("stroke", "#FBBF24", p["yellow"])],   # Lucide UI icon
    "Gemini":         lambda p: [("fill", "#A78BFA", p["purple"])],     # Replace old neon violet
    "OpenAI":         lambda p: [("fill", "white", p["text"])],
    "MediaPipe":      lambda p: [("fill", "#22D3EE", p["cyan"])],       # Replace old neon cyan
    "Whisper":        lambda p: [("stroke", "#E6E6FF", p["text"])],     # Lucide UI icon
    "GitHub":         lambda p: [("fill", "#E6E6FF", p["text"])],
    "Gradle":         lambda p: [("fill", "#F2B8B5", "#02303A" if p["bg"] == "#FFFCF0" else p["text"])],
    "Render":         lambda p: [("fill", "#E6E6FF", p["text"])],
}


def build_skills(src_name: str, theme: str) -> str:
    p = PALETTE[theme]
    svg = (ASSETS / src_name).read_text(encoding="utf-8")
    is_narrow = "narrow" in src_name
    w, h = (400, 888) if is_narrow else (1120, 520)
    title_h = 38 if is_narrow else 40

    # Replace old gradient/pattern defs with title bar clipPath
    new_defs = (
        "<defs>\n"
        f'  <clipPath id="panel-clip"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{PANEL_RADIUS - 0.5}"/></clipPath>\n'
        "</defs>"
    )
    svg = re.sub(r"<defs>.*?</defs>", new_defs, svg, count=1, flags=re.S)

    # Flat crisp style: keep gentle enter animation, remove pulsing border glow
    new_style = (
        "<style>\n"
        f"  text {{ font-family: {FONT_MONO}; }}\n"
        "  .skill { animation: enter 0.36s ease-out both; }\n"
        "  @keyframes enter {\n"
        "    from { opacity: 0; transform: translateY(6px); }\n"
        "    to { opacity: 1; transform: translateY(0); }\n"
        "  }\n"
        "  @media (prefers-reduced-motion: reduce) {\n"
        "    .skill { animation: none !important; opacity: 1 !important; transform: none !important; }\n"
        "  }\n"
        "</style>"
    )
    svg = re.sub(r"<style>.*?</style>", new_style, svg, count=1, flags=re.S)

    dots_x = [22, 37, 52] if is_narrow else [26, 41, 56]
    dot_y = 19 if is_narrow else 21
    title_x = 68 if is_narrow else 82
    title_y = 24 if is_narrow else 26

    new_chrome = (
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{PANEL_RADIUS}" fill="{p["bg"]}" stroke="{p["border"]}" stroke-width="1"/>\n'
        f'<g clip-path="url(#panel-clip)"><rect x="0" y="0" width="{w}" height="{title_h}" fill="{p["card"]}"/></g>\n'
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{PANEL_RADIUS}" fill="none" stroke="{p["border"]}" stroke-width="1"/>\n'
        f'<line x1="1" y1="{title_h}.5" x2="{w - 1}" y2="{title_h}.5" stroke="{p["border"]}" stroke-width="1"/>\n'
        f'{window_dots(dots_x, dot_y, 4.2, p)}\n'
        f'<text x="{title_x}" y="{title_y}" font-size="13" fill="{p["text_muted"]}">skills.sh</text>'
    )
    svg = re.sub(
        r'^<rect x="1" y="1" width="(?:1118|398)".*?<text[^>]*>skills\.sh</text>',
        new_chrome,
        svg,
        count=1,
        flags=re.M | re.S,
    )

    # Recolour section divider lines
    svg = re.sub(
        r'(<line[^>]*stroke=")#2E2A5E("[^>]*stroke-width="1" opacity="0\.55?")',
        rf'\1{p["border"]}" stroke-width="1"',
        svg,
    )
    # Remove opacity attribute leftover from row dividers
    svg = re.sub(
        rf'(stroke="{re.escape(p["border"])}" stroke-width="1)" opacity="0\.55?"',
        r'\1"',
        svg,
    )

    # Recolour category headings (FRONT-END, BACK-END, DATABASE, AI & CV, TOOLS)
    svg = svg.replace('fill="#22D3EE" font-weight="700"', f'fill="{p["blue"]}" font-weight="700"')

    # Process each skill card individually so brand colours stay intact
    def transform_skill(match: re.Match[str]) -> str:
        chunk = match.group(0)
        lbl_m = re.search(r'<text[^>]*>(.*?)</text>', chunk)
        label = lbl_m.group(1) if lbl_m else ""

        # Pill fill & 1px border (remove class="box" glow animation-delay)
        chunk = chunk.replace('fill="#15122E"', f'fill="{p["card"]}"')
        chunk = re.sub(
            r'stroke="#2E2A5E" stroke-width="1\.2" class="box" style="[^"]*"',
            f'stroke="{p["border"]}" stroke-width="1"',
            chunk,
        )
        # Snap pill border to half-pixel for crisp 1px rendering? Keep exact coords
        # Label text colour
        chunk = re.sub(
            r'(<text[^>]*font-size="[^"]*" )fill="#E6E6FF"',
            rf'\1fill="{p["text"]}"',
            chunk,
        )

        # Apply icon ink override only to the inner <svg>...</svg> block
        if label in SKILL_ICON_OVERRIDES:
            overrides = SKILL_ICON_OVERRIDES[label](p)
            def patch_icon(im: re.Match[str]) -> str:
                ic = im.group(0)
                for attr, old_val, new_val in overrides:
                    ic = ic.replace(f'{attr}="{old_val}"', f'{attr}="{new_val}"')
                return ic
            chunk = re.sub(r"<svg\b[^>]*>.*?</svg>", patch_icon, chunk, count=1, flags=re.S)

        return chunk

    svg = re.sub(r'<g class="skill"[^>]*>.*?</text></g>', transform_skill, svg, flags=re.S)
    return svg


# ---------------------------------------------------------------------------
# Contact buttons (incl. official Gmail 2020 SVG & monochrome portfolio mark)
# ---------------------------------------------------------------------------

def _load_gmail_inner() -> str:
    raw = (LOGOS / "gmail.svg").read_text(encoding="utf-8")
    m = re.search(r"<svg\b[^>]*>(.*)</svg>", raw, flags=re.S)
    if not m:
        raise ValueError("Invalid assets/logos/gmail.svg")
    vb_m = re.search(r'viewBox="([^"]+)"', raw)
    vb = vb_m.group(1) if vb_m else "52 42 88 66"
    inner = m.group(1).strip()
    return (
        f'<svg viewBox="{vb}" x="12" y="9" width="22" height="22" '
        f'preserveAspectRatio="xMidYMid meet">{inner}</svg>'
    )


def _load_portfolio_inner(ink: str) -> str:
    raw = (ASSETS / "white.svg").read_text(encoding="utf-8")
    m = re.search(r"<svg\b[^>]*>(.*)</svg>", raw, flags=re.S)
    if not m:
        raise ValueError("Invalid assets/white.svg")
    inner = m.group(1).strip()
    # Map all white/grey paths to crisp theme ink so mark is visible on both light & dark
    inner = re.sub(r'fill="#[0-9a-fA-F]{3,6}"', f'fill="{ink}"', inner)
    return (
        f'<svg viewBox="0 0 900 900" x="12" y="9" width="22" height="22" '
        f'preserveAspectRatio="xMidYMid meet">{inner}</svg>'
    )


def _extract_inner_svg(path: Path) -> str:
    raw = path.read_text(encoding="utf-8")
    root_end = raw.find(">")
    rest = raw[root_end + 1:]
    m = re.search(r"<svg\b[^>]*>.*?</svg>", rest, flags=re.S)
    if not m:
        raise ValueError(f"No inner <svg> in {path}")
    return m.group(0)


def build_contact_button(name: str, theme: str) -> str:
    p = PALETTE[theme]
    specs = {
        "linkedin":  (124, "LinkedIn"),
        "x":         (64,  "X"),
        "email":     (100, "Email"),
        "portfolio": (130, "Portfolio"),
    }
    w, label = specs[name]
    h = 40

    if name == "linkedin":
        icon = _extract_inner_svg(ASSETS / "contact-linkedin.svg")
    elif name == "x":
        icon = _extract_inner_svg(ASSETS / "contact-x.svg").replace('fill="#FFFFFF"', f'fill="{p["text"]}"')
    elif name == "email":
        icon = _load_gmail_inner()
    elif name == "portfolio":
        icon = _load_portfolio_inner(p["text"])
    else:
        raise ValueError(f"Unknown contact button: {name}")

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}" role="img" aria-label="{label}">\n'
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="8" '
        f'fill="{p["card"]}" stroke="{p["border"]}" stroke-width="1"/>\n'
        f'{icon}\n'
        f'<text x="42" y="25" font-family="{FONT_MONO}" font-size="14" '
        f'font-weight="600" fill="{p["text"]}">{label}</text>\n'
        f'</svg>\n'
    )


# ---------------------------------------------------------------------------
# Project tags (all 15 tag-*.svg files)
# ---------------------------------------------------------------------------

MONO_TAGS = {
    "tag-clip-4.svg",
    "tag-express-2.svg",
    "tag-express-4.svg",
    "tag-livekit-3.svg",
    "tag-socket-io-2.svg",
}


def build_tag(src_path: Path, theme: str) -> str:
    p = PALETTE[theme]
    raw = src_path.read_text(encoding="utf-8")

    # Replace background pill fill & 1px border (keep exact viewBox, width, height, rx="6")
    raw = re.sub(
        r'<rect x="0\.75" y="0\.75" width="([^"]+)" height="([^"]+)" rx="6" fill="#15122E" stroke="#2E2A5E" stroke-width="1\.2"/>',
        lambda m: (
            f'<rect x="0.5" y="0.5" width="{float(m.group(1)) + 0.5:g}" '
            f'height="{float(m.group(2)) + 0.5:g}" rx="6" '
            f'fill="{p["card"]}" stroke="{p["border"]}" stroke-width="1"/>'
        ),
        raw,
        count=1,
    )

    # Recolour label text
    raw = raw.replace('fill="#E6E6FF"', f'fill="{p["text"]}"')

    # Monochrome logo marks swap white -> theme ink
    if src_path.name in MONO_TAGS:
        raw = raw.replace('fill="#FFFFFF"', f'fill="{p["text"]}"')

    # Replace bright MediaPipe cyan if needed? Keep brand colour or Flexoki cyan
    if src_path.name == "tag-mediapipe-2.svg":
        raw = raw.replace('fill="#00B4D8"', f'fill="{p["cyan"]}"')

    return raw


# ---------------------------------------------------------------------------
# Main entrypoint
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build seasonal header & footer SVGs (and optionally all Flexoki assets)."
    )
    parser.add_argument(
        "--season",
        choices=("auto", "none", "christmas", "holi", "diwali"),
        default=SEASON,
        help="Season to render (default: auto, resolved via scripts/seasons.json in Asia/Kolkata).",
    )
    parser.add_argument(
        "--date",
        help="Optional ISO date YYYY-MM-DD used when --season is auto.",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=ASSETS,
        help="Output directory for generated SVGs (default: assets/).",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Also rebuild non-seasonal SVGs (typing, about, skills, contacts, tags).",
    )
    args = parser.parse_args()

    out_dir: Path = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.season == "auto":
        target_day = date.fromisoformat(args.date) if args.date else None
        active_season, warnings = resolve_season(target_day)
        emit_warnings(warnings)
    else:
        active_season = args.season

    season_mod = SEASONS.get(active_season)
    if season_mod is None:
        valid = ", ".join(sorted(SEASONS))
        raise SystemExit(f"Unknown season {active_season!r}. Valid options: {valid}")

    print(f"Building season: {active_season}")
    generated: list[Path] = []

    for theme in ("light", "dark"):
        p = PALETTE[theme]
        hf_builders = (
            (f"header-{theme}.svg", lambda t, _m=season_mod, _p=p: _m.build_header_wide(t, _p)),
            (f"header-narrow-{theme}.svg", lambda t, _m=season_mod, _p=p: _m.build_header_narrow(t, _p)),
            (f"footer-{theme}.svg", lambda t, _m=season_mod, _p=p: _m.build_footer_wide(t, _p)),
            (f"footer-narrow-{theme}.svg", lambda t, _m=season_mod, _p=p: _m.build_footer_narrow(t, _p)),
        )
        for out_name, builder in hf_builders:
            out = out_dir / out_name
            write_svg(out, builder(theme))
            generated.append(out)

        if args.all:
            # Typing & about (recoloured only, animations preserved)
            for base in ("typing", "typing-narrow"):
                out = out_dir / f"{base}-{theme}.svg"
                write_svg(out, build_typing(f"{base}.svg", theme))
                generated.append(out)

            for base in ("about", "about-narrow"):
                out = out_dir / f"{base}-{theme}.svg"
                write_svg(out, build_about(f"{base}.svg", theme))
                generated.append(out)

            # Skills
            for base in ("skills", "skills-narrow"):
                out = out_dir / f"{base}-{theme}.svg"
                write_svg(out, build_skills(f"{base}.svg", theme))
                generated.append(out)

            # Contact buttons
            for btn in ("linkedin", "x", "email", "portfolio"):
                out = out_dir / f"contact-{btn}-{theme}.svg"
                write_svg(out, build_contact_button(btn, theme))
                generated.append(out)

            # Project tags (exclude already-generated -light/-dark files)
            for tag_path in sorted(ASSETS.glob("tag-*.svg")):
                if tag_path.stem.endswith(("-light", "-dark")):
                    continue
                out = out_dir / f"{tag_path.stem}-{theme}.svg"
                write_svg(out, build_tag(tag_path, theme))
                generated.append(out)

    # Report sizes
    print(f"Generated {len(generated)} SVGs:")
    oversized = []
    for path in sorted(generated):
        sz = path.stat().st_size
        flag = "  [OVER 150KB!]" if sz > 150 * 1024 else ""
        if flag and path.name.startswith(("header-", "footer-")):
            oversized.append((path.name, sz))
        print(f"  {path.name:34s} {sz:7d} B{flag}")
    if oversized:
        raise SystemExit(f"Header/footer SVG exceeded 150KB: {oversized}")


if __name__ == "__main__":
    main()
