"""Default ("none") retro pixel terminal-stream + code-matrix header and footer.

Extracted verbatim from scripts/build-theme.py so every season lives in its own
module with identical output.
"""

from __future__ import annotations

FONT_MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
PANEL_RADIUS = 12
CELL = 8  # Retro pixel grid size (px)


def _xml_esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _panel_rect(width: int, height: int, p: dict[str, str], rx: int = PANEL_RADIUS) -> str:
    return (
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" '
        f'rx="{rx}" fill="{p["bg"]}" stroke="{p["border"]}" stroke-width="1"/>'
    )


def _window_dots(cx_list: list[float], cy: float, r: float, p: dict[str, str]) -> str:
    colors = (p["red"], p["yellow"], p["green"])
    return "\n".join(
        f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="{col}"/>'
        for cx, col in zip(cx_list, colors)
    )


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


def _build_matrix_columns(
    cols_spec: list[tuple[int, int, float, float, str, list[str]]],
    field_y: int,
    field_h: int,
    p: dict[str, str],
) -> tuple[str, str]:
    """Generate CSS rules and SVG markup for stepping code-matrix columns."""
    css_lines: list[str] = []
    groups: list[str] = []
    opacities = [0.90, 0.62, 0.40, 0.24, 0.13]

    for idx, (col_x, trail_len, dur, delay, accent, chars) in enumerate(cols_spec):
        sprite_h = trail_len * CELL
        total_dist = field_h + sprite_h
        steps = total_dist // CELL
        start_y = field_y - sprite_h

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

        items: list[str] = []
        for t in range(trail_len):
            dist_from_head = (trail_len - 1) - t
            cy = start_y + t * CELL
            op = opacities[min(dist_from_head, len(opacities) - 1)]
            ch = chars[t % len(chars)]

            if dist_from_head == 0:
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


def _build_terminal_stream(
    tile_w: int,
    strip_y: int,
    strip_h: int,
    tokens: list[tuple[str, str]],
    duration_s: float,
    p: dict[str, str],
) -> tuple[str, str]:
    """Straight horizontal pixel-stream strip along the bottom sliding left."""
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
                col_k, lane = val.split(":")
                py = mid_y - 3 if lane == "c" else (strip_y + 5 if lane == "t" else strip_y + strip_h - 9)
                if x + CELL <= tile_w:
                    parts.append(
                        f'<rect x="{x + 1}" y="{py}" width="6" height="4" '
                        f'fill="{p[col_k]}" opacity="0.85"/>'
                    )
                x += CELL
            elif kind == "code":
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


def build_header_wide(theme: str, p: dict[str, str]) -> str:
    W, H = 1000, 226
    STRIP_Y = 200
    FIELD_Y = 40
    FIELD_H = 160  # exact 20 * 8px

    cols = [
        (24,  5, 11.0, -3.2, "blue",   ["BLOCK", "0", "1", "{", "BLOCK"]),
        (48,  4, 15.0, -9.1, "blue",   ["/", ";", "BLOCK", "1"]),
        (72,  5, 13.0, -5.8, "orange", ["BLOCK", "<", "0", "}", "BLOCK"]),
        (104, 4, 17.0, -11.4, "blue",  ["$", "1", "BLOCK", ">"]),
        (136, 5, 12.0, -1.6, "blue",   ["{", "BLOCK", "0", "/", "1"]),
        (168, 4, 16.0, -7.7, "blue",   [";", "1", "<", "BLOCK"]),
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
{_panel_rect(W, H, p)}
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
{_window_dots([24, 40, 56], 20, 4.5, p)}
<text x="80" y="25" font-size="13" fill="{p["text_muted"]}">aryan@github:~<tspan fill="{p["orange"]}" class="blink">_</tspan></text>
{_decorative_ticks(W, 17, p, count=5)}
<!-- Hero text (clear zone) -->
<text x="500" y="110" font-size="44" fill="{p["text"]}" text-anchor="middle" font-weight="700" letter-spacing="0.5">Aryan Kumar Gupta</text>
<text x="500" y="144" font-size="16" fill="{p["text_muted"]}" text-anchor="middle">Software Engineer  /  AI &amp; Computer Vision  /  Full-Stack</text>
</svg>
'''


def build_header_narrow(theme: str, p: dict[str, str]) -> str:
    W, H = 400, 178
    FIELD_Y = 32
    STRIP_Y = 152
    FIELD_H = STRIP_Y - FIELD_Y  # 120 = 15 * 8px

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
{_panel_rect(W, H, p)}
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
{_window_dots([20, 34, 48], 16, 4.0, p)}
<text x="68" y="20" font-size="11.5" fill="{p["text_muted"]}">aryan@github:~<tspan fill="{p["orange"]}" class="blink">_</tspan></text>
{_decorative_ticks(W, 13, p, count=4)}
<text x="200" y="88" font-size="25" fill="{p["text"]}" text-anchor="middle" font-weight="700" letter-spacing="0.4">Aryan Kumar Gupta</text>
<text x="200" y="114" font-size="13" fill="{p["text_muted"]}" text-anchor="middle">Software Engineer</text>
</svg>
'''


def build_footer_wide(theme: str, p: dict[str, str]) -> str:
    W, H = 1000, 120
    FIELD_Y = 0
    STRIP_Y = 96
    FIELD_H = 96  # exact 12 * 8px

    cols = [
        (24,  4, 12.0, -2.0, "blue",   ["BLOCK", "0", "1", "{"]),
        (64,  4, 15.0, -7.5, "orange", ["/", "BLOCK", ";", "1"]),
        (104, 4, 13.5, -10.8, "blue",  ["<", "0", "BLOCK", "}"]),
        (144, 4, 16.5, -4.4, "blue",   ["$", "1", "BLOCK", "/"]),
        (192, 4, 14.0, -9.1, "blue",   ["BLOCK", "{", "0", ";"]),
        (240, 4, 11.5, -1.3, "orange", ["1", "BLOCK", ">", "0"]),
        (288, 4, 15.5, -6.2, "blue",   [";", "0", "BLOCK", "1"]),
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
{_panel_rect(W, H, p)}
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


def build_footer_narrow(theme: str, p: dict[str, str]) -> str:
    W, H = 400, 96
    FIELD_Y = 0
    STRIP_Y = 72
    FIELD_H = 72  # exact 9 * 8px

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
{_panel_rect(W, H, p)}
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
