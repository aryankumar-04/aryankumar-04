"""Holi festival retro pixel-art season for header and footer SVGs.

Uses the official Flexoki palette exclusively with darker accents on light
(#FFFCF0) and brighter accents on dark (#100F0F). All artwork is crisp
pixel <rect> elements animated with inline CSS keyframes (18s seamless loop,
no JavaScript or external resources, calm reduced-motion fallback).
"""

from __future__ import annotations

FONT_MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
PANEL_RADIUS = 12
LOOP_S = 18.0


# ---------------------------------------------------------------------------
# Semantic Holi palettes strictly derived from Flexoki
# ---------------------------------------------------------------------------

def _holi_colors(theme: str, p: dict[str, str]) -> dict[str, str]:
    if theme == "dark":
        return {
            "bg": p["bg"],                     # #100F0F
            "card": p["card"],                 # #1C1B1A
            "border": p["border"],             # #282726
            "border_hover": p["border_hover"], # #343331
            "border_active": p["border_active"],  # #403E3C
            "text": p["text"],                 # #CECDC3
            "text_muted": p["text_muted"],     # #878580
            "text_faint": p["text_faint"],     # #575653
            # All 8 Flexoki dark accents (brighter)
            "red": p["red"],                   # #D14D41
            "orange": p["orange"],             # #DA702C
            "yellow": p["yellow"],             # #D0A215
            "green": p["green"],               # #879A39
            "cyan": p["cyan"],                 # #3AA99F
            "blue": p["blue"],                 # #4385BE
            "purple": p["purple"],             # #8B7EC8
            "magenta": p["magenta"],           # #CE5D97
            # Character & prop tones (strictly Flexoki)
            "kurta": "#CECDC3",
            "kurta_sh": "#878580",
            "hair": "#343331",
            "skin": "#DA702C",
            "skin_sh": "#BC5215",
            "pants": "#403E3C",
            "shoe": "#575653",
            "pot": "#BC5215",
            "pot_dk": "#575653",
            "brass": "#D0A215",
            "wood": "#878580",
            "rope": "#CECDC3",
        }
    return {
        "bg": p["bg"],                         # #FFFCF0
        "card": p["card"],                     # #F2F0E5
        "border": p["border"],                 # #E6E4D9
        "border_hover": p["border_hover"],     # #DAD8CE
        "border_active": p["border_active"],   # #CECDC3
        "text": p["text"],                     # #100F0F
        "text_muted": p["text_muted"],         # #6F6E69
        "text_faint": p["text_faint"],         # #B7B5AC
        # All 8 Flexoki light accents (darker, high contrast on cream)
        "red": p["red"],                       # #AF3029
        "orange": p["orange"],                 # #BC5215
        "yellow": p["yellow"],                 # #AD8301
        "green": p["green"],                   # #66800B
        "cyan": p["cyan"],                     # #24837B
        "blue": p["blue"],                     # #205EA6
        "purple": p["purple"],                 # #5E409D
        "magenta": p["magenta"],               # #A02F6F
        # Character & prop tones (strictly Flexoki)
        "kurta": "#F2F0E5",
        "kurta_sh": "#CECDC3",
        "hair": "#1C1B1A",
        "skin": "#DA702C",
        "skin_sh": "#BC5215",
        "pants": "#403E3C",
        "shoe": "#282726",
        "pot": "#BC5215",
        "pot_dk": "#6F6E69",
        "brass": "#AD8301",
        "wood": "#575653",
        "rope": "#F2F0E5",
    }


def _sprite_cmap(c: dict[str, str]) -> dict[str, str]:
    return {
        "R": c["red"],
        "O": c["orange"],
        "Y": c["yellow"],
        "G": c["green"],
        "C": c["cyan"],
        "B": c["blue"],
        "P": c["purple"],
        "M": c["magenta"],
        "W": c["kurta"],
        "w": c["kurta_sh"],
        "H": c["hair"],
        "S": c["skin"],
        "s": c["skin_sh"],
        "K": c["pants"],
        "f": c["shoe"],
        "T": c["pot"],
        "t": c["pot_dk"],
        "D": c["brass"],
        "d": c["wood"],
        "L": c["rope"],
        "N": c["border_active"],
        "E": c["text_muted"],
    }


# ---------------------------------------------------------------------------
# Pixel renderer (run-length merged <rect> elements)
# ---------------------------------------------------------------------------

def _render_sprite(
    rows: list[str],
    cmap: dict[str, str],
    x0: float = 0,
    y0: float = 0,
    px: int = 2,
    flip_x: bool = False,
) -> str:
    if not rows:
        return ""
    width = len(rows[0])
    for i, r in enumerate(rows):
        if len(r) != width:
            raise ValueError(f"Sprite row {i} length {len(r)} != {width}: {r!r}")

    rects: list[str] = []
    for ry, row in enumerate(rows):
        src = row[::-1] if flip_x else row
        rx = 0
        while rx < width:
            ch = src[rx]
            if ch in (".", " "):
                rx += 1
                continue
            col = cmap[ch]
            run = 1
            while rx + run < width and src[rx + run] == ch:
                run += 1
            rects.append(
                f'<rect x="{x0 + rx * px:g}" y="{y0 + ry * px:g}" '
                f'width="{run * px}" height="{px}" fill="{col}"/>'
            )
            rx += run
    return "".join(rects)


def _window_dots(cx_list: list[float], cy: float, r: float, p: dict[str, str]) -> str:
    colors = (p["red"], p["yellow"], p["green"])
    return "\n".join(
        f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="{col}"/>'
        for cx, col in zip(cx_list, colors)
    )


def _panel_rect(width: int, height: int, c: dict[str, str]) -> str:
    return (
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" '
        f'rx="{PANEL_RADIUS}" fill="{c["bg"]}" stroke="{c["border"]}" stroke-width="1"/>'
    )


def _festive_ticks(width: int, y: int, c: dict[str, str], count: int = 5) -> str:
    seq = [c["magenta"], c["orange"], c["yellow"], c["cyan"], c["purple"]]
    start_x = width - 16 - count * 12
    return "".join(
        f'<rect x="{start_x + i * 12}" y="{y}" width="6" height="6" fill="{seq[i % len(seq)]}"/>'
        for i in range(count)
    )


# ---------------------------------------------------------------------------
# Holi Pixel-Art Sprites
# ---------------------------------------------------------------------------

# Pichkari character (facing right, nozzle on right edge) — 20 x 17 -> 40 x 34 px
def _pichkari_char_sprite(accent_a: str, accent_b: str, gun_col: str, recoil: bool = False) -> list[str]:
    g = gun_col
    if recoil:
        return [
            "....HHHHH...........",
            "...HHHHHHH..........",
            "...HSSSSSH..........",
            "...HSHSSH...........",
            "...HSSsSS...........",
            "....SSSS............",
            "...WWWWWW...........",
            "..WW" + accent_a + "WWWW...........",
            "..WWWWW" + accent_b + "WS" + g + g + g + g + g + g + g + "...",
            "..wWWWWWWS" + g + g + g + g + g + g + g + "D..",
            "...wW" + accent_b + "WWW.SS........",
            "...WWWWWW...........",
            "...KKKKKK...........",
            "...KK..KK...........",
            "..KKK..KKK..........",
            "..ff....ff..........",
            "..ff....ff..........",
        ]
    return [
        "....HHHHH...........",
        "...HHHHHHH..........",
        "...HSSSSSH..........",
        "...HSHSSH...........",
        "...HSSsSS...........",
        "....SSSS............",
        "...WWWWWW...........",
        "..WW" + accent_a + "WWWWW..........",
        "..WWWWW" + accent_b + "WWS" + g + g + g + g + g + g + g + "..",
        "..wWWWWWWWS" + g + g + g + g + g + g + g + "D.",
        "...wW" + accent_b + "WWW..SS.......",
        "...WWWWWW...........",
        "...KKKKKK...........",
        "...KK..KK...........",
        "..KKK..KKK..........",
        "..ff....ff..........",
        "..ff....ff..........",
    ]


# Narrow pichkari character — 14 x 13 -> 28 x 26 px
def _pichkari_char_narrow(accent: str, gun_col: str) -> list[str]:
    g = gun_col
    return [
        "...HHHH.......",
        "..HHHHHH......",
        "..HSSSSH......",
        "..HSHSH.......",
        "...SSS........",
        "..WWWWW.......",
        ".WW" + accent + "WWS" + g + g + g + g + "D..",
        ".wWWWWS" + g + g + g + g + "D..",
        "..WWWWW.......",
        "..KKKKK.......",
        "..K...K.......",
        ".KK...KK......",
        ".ff...ff......",
    ]


# Gulal pot (matka filled with heaped coloured powder) — 9 x 7 -> 18 x 14 px
def _gulal_pot(color_ch: str) -> list[str]:
    p = color_ch
    return [
        f"...{p}{p}{p}...",
        f"..{p}{p}{p}{p}{p}..",
        f".{p}{p}{p}{p}{p}{p}{p}.",
        "tTTTTTTTt",
        ".TTTTTTT.",
        ".TTtTTTT.",
        "..ttttt..",
    ]


# Small gulal bowl — 7 x 5 -> 14 x 10 px
def _gulal_bowl(color_ch: str) -> list[str]:
    p = color_ch
    return [
        f"..{p}{p}{p}..",
        f".{p}{p}{p}{p}{p}.",
        "tTTTTTt",
        ".TTTTT.",
        "..ttt..",
    ]


# Colour bucket (balti with liquid rim + handle) — 8 x 8 -> 16 x 16 px
def _bucket(liquid_ch: str) -> list[str]:
    l = liquid_ch
    return [
        ".EEEEEE.",
        "E......E",
        "N" + l * 6 + "N",
        ".NNNNNN.",
        ".NE" + l * 2 + "EN.",
        ".NENNNN.",
        ".NNNNNN.",
        "..EEEE..",
    ]


# Small pixel balloon — 4 x 5 -> 8 x 10 px
def _balloon(col: str) -> list[str]:
    return [
        f".{col}{col}.",
        f"{col}{col}{col}{col}",
        f"{col}{col}{col}{col}",
        f".{col}{col}.",
        "..L.",
    ]


# Grounded balloon cluster (resting on ground) — 5 x 4 -> 10 x 8 px
def _ground_balloon(col_a: str, col_b: str) -> list[str]:
    return [
        f".{col_a}{col_a}..",
        f"{col_a}{col_a}.{col_b}.",
        f".{col_a}{col_b}{col_b}{col_b}",
        f"..{col_b}{col_b}.",
    ]


# Dhol (traditional double-headed barrel drum with rope lacing) — 15 x 11 -> 30 x 22 px
DHOL_WIDE = [
    "...OOOOOOO.....",
    "..OOODDOOOD....",
    ".LLORLRLRODL...",
    "LLOLRRLRRLROL..",
    "LLORLRLRLRROL..",
    "LLOLRRLRRLROL..",
    "LLORLRLRLRROL..",
    "LLOLRRLRRLROL..",
    ".LLORLRLRODL...",
    "..OOODDOOOD....",
    "...OOOOOOO.....",
]

# Mini dhol for narrow footer — 11 x 8 -> 22 x 16 px
DHOL_NARROW = [
    "..OOOOOOO..",
    ".LLORLROLL.",
    "LLOLRRLROLL",
    "LLORLRLROLL",
    "LLOLRRLROLL",
    "LLORLRLROLL",
    ".LLORLROLL.",
    "..OOOOOOO..",
]

# Plate of gujiya (crescent festive sweets on brass plate) — 16 x 8 -> 32 x 16 px
GUJIYA_WIDE = [
    "......YYYY......",
    "....YYO..OYY....",
    "..YYY..YY..YYY..",
    ".YYOYYO..OYYOYY.",
    ".YYYY.YYYY.YYYY.",
    "DDDDDDDDDDDDDDDD",
    ".DDDDDDDDdDDDDD.",
    "...dddddddddd...",
]

# Mini plate of gujiya for narrow footer — 10 x 5 -> 20 x 10 px
GUJIYA_NARROW = [
    "...YYYY...",
    ".YYYOOYYY.",
    ".YYOYYOYY.",
    ".DDDDDDDD.",
    "..dddddd..",
]

# Footer runner sprites (12 x 14 -> 24 x 28 px)
RUNNER_A = [
    "...HHHHH....",
    "..HHHHHHH...",
    "..HSSSSSH...",
    "..HSHSSH....",
    "...SSsSS....",
    "..WWWWWW....",
    ".WWWWWWM....",
    ".wWWWWWS.M..",
    "..WWWWW.....",
    "..KKKKK.....",
    ".KK...KK....",
    "KK.....KK...",
    "ff.....ff...",
    "............",
]

RUNNER_B = [
    "...HHHHH....",
    "..HHHHHHH...",
    "..HSSSSSH...",
    "..HSHSSH....",
    "...SSsSS....",
    "..WWWWWW....",
    ".WWWWWWM....",
    ".wWWWWWS.M..",
    "..WWWWW.....",
    "..KKKKK.....",
    "..KK.KK.....",
    "..KK.KK.....",
    "..ff.ff.....",
    "............",
]

RUNNER_THROW = [
    "...HHHHH....",
    "..HHHHHHH...",
    "..HSSSSSH...",
    "..HSHSSH....",
    "...SSsSS.MY.",
    "..WWWWWW.SC.",
    ".wWWWWWWS...",
    "..WWWWWW....",
    "..WWWWWW....",
    "..KKKKK.....",
    "..KK.KK.....",
    "..KK.KK.....",
    "..ff.ff.....",
    "............",
]

RUNNER_JUMP = [
    "...HHHHH....",
    "..HHHHHHH...",
    "..HSSSSSH...",
    "..HSHSSH.S..",
    "...SSsSS.W..",
    ".SWWWWWWW...",
    ".W.WWWWW....",
    "...WWWWW....",
    "...KKKKK....",
    "..KK...KK...",
    ".ff.....ff..",
    "............",
    "............",
    "............",
]

# Friend standing (clean kurta) — 12 x 14 -> 24 x 28 px
FRIEND_CLEAN = [
    "...HHHHH....",
    "..HHHHHHH...",
    "..HSSSSSH...",
    "..HSHSSH....",
    "...SSsSS....",
    "..WWWWWW....",
    ".wWWWWWWw...",
    ".SWWWWWWS...",
    "..WWWWWW....",
    "..KKKKK.....",
    "..KK.KK.....",
    "..KK.KK.....",
    "..ff.ff.....",
    "............",
]

# Friend covered in Holi colour! — 12 x 14 -> 24 x 28 px
FRIEND_COLORED = [
    "...HHHHH....",
    "..HMMHCHH...",
    "..HSSSSSH...",
    "..HSHSSH....",
    "...SMsYS....",
    "..WMWYCW....",
    ".wCWWPMWw...",
    ".SGWOYBMS...",
    "..WRWCGW....",
    "..KMKPK.....",
    "..KK.KK.....",
    "..KK.KK.....",
    "..ff.ff.....",
    "............",
]

# Friend covered in colour + jumping happily arms raised!
FRIEND_COLORED_JUMP = [
    "...HHHHH....",
    "..HMMHCHH...",
    "..HSSSSSH.S.",
    "..HSHSSH..W.",
    ".S.SMsYS.W..",
    ".WWMWYCWw...",
    "..CWWPMW....",
    "..GWOYBM....",
    "..WRWCGW....",
    "..KMKPK.....",
    ".KK...KK....",
    "ff.....ff...",
    "............",
    "............",
]

# Narrow footer sprites (10 x 11 -> 20 x 22 px)
N_RUNNER_A = [
    "...HHHH...",
    "..HSSSSH..",
    "..HSHSH...",
    "...SSS....",
    "..WWWWW...",
    ".WWWWWM...",
    ".wWWWS.M..",
    "..KKKKK...",
    ".K....K...",
    ".ff..ff...",
    "..........",
]

N_RUNNER_B = [
    "...HHHH...",
    "..HSSSSH..",
    "..HSHSH...",
    "...SSS....",
    "..WWWWW...",
    ".WWWWWM...",
    ".wWWWS.M..",
    "..KKKKK...",
    "..K..K....",
    "..ff.ff...",
    "..........",
]

N_RUNNER_THROW = [
    "...HHHH...",
    "..HSSSSH..",
    "..HSHSH.MY",
    "...SSS..SC",
    "..WWWWW...",
    ".wWWWWS...",
    "..WWWWW...",
    "..KKKKK...",
    "..K..K....",
    "..ff.ff...",
    "..........",
]

N_RUNNER_JUMP = [
    "...HHHH...",
    "..HSSSSH..",
    "..HSHSH.S.",
    ".S.SSS..W.",
    ".WWWWWWW..",
    "..WWWWW...",
    "..KKKKK...",
    ".K....K...",
    "ff....ff..",
    "..........",
    "..........",
]

N_FRIEND_CLEAN = [
    "...HHHH...",
    "..HSSSSH..",
    "..HSHSH...",
    "...SSS....",
    "..WWWWW...",
    ".SWWWWWS..",
    "..WWWWW...",
    "..KKKKK...",
    "..K..K....",
    "..ff.ff...",
    "..........",
]

N_FRIEND_COLORED = [
    "...HHHH...",
    "..HMCSYH..",
    "..HSHSH...",
    "...SMS....",
    "..WMGYW...",
    ".SCWPMWS..",
    "..WBOCW...",
    "..KMKPK...",
    "..K..K....",
    "..ff.ff...",
    "..........",
]

N_FRIEND_JUMP = [
    "...HHHH...",
    "..HMCSYH..",
    "..HSHSH.S.",
    ".S.SMS..W.",
    ".WWMGYWW..",
    "..CWPMW...",
    "..WBOCW...",
    "..KMKPK...",
    ".K....K...",
    "ff....ff..",
    "..........",
]


# ---------------------------------------------------------------------------
# Reusable Holi animated layers
# ---------------------------------------------------------------------------

def _gulal_cloud_svg(x: int, y: int, w: int, h: int, col: str, op: float = 0.22) -> str:
    """Soft organic stepped pixel powder cloud (no boxy pyramid look)."""
    mid = max(12, w - 16)
    top = max(8, w - 28)
    return (
        f'<rect x="{x + 12}" y="{y - 2}" width="{top // 2}" height="4" fill="{col}" opacity="{op * 0.72:.2f}"/>'
        f'<rect x="{x + 16 + top // 2}" y="{y}" width="{max(6, top // 2 - 4)}" height="4" fill="{col}" opacity="{op * 0.65:.2f}"/>'
        f'<rect x="{x + 4}" y="{y + 2}" width="{mid}" height="4" fill="{col}" opacity="{op:.2f}"/>'
        f'<rect x="{x + 10}" y="{y + 4}" width="{w - 14}" height="4" fill="{col}" opacity="{op * 0.85:.2f}"/>'
        f'<rect x="{x}" y="{y + 6}" width="{w - 6}" height="4" fill="{col}" opacity="{op * 0.62:.2f}"/>'
        f'<rect x="{x + 8}" y="{y + 10}" width="{max(8, w - 20)}" height="2" fill="{col}" opacity="{op * 0.42:.2f}"/>'
        f'<rect x="{x - 4}" y="{y + 6}" width="2" height="2" fill="{col}" opacity="{op * 0.50:.2f}"/>'
        f'<rect x="{x + w}" y="{y + 4}" width="2" height="2" fill="{col}" opacity="{op * 0.50:.2f}"/>'
    )


def _build_clouds(
    clouds: list[tuple[int, int, int, int, str, float, int, float]],
    c: dict[str, str],
) -> tuple[str, str]:
    """Soft gulal powder clouds gently drifting in the sky.

    Each tuple: (x, y, w, h, color_key, opacity, drift_px, phase_s).
    """
    css_lines: list[str] = []
    parts: list[str] = []
    for idx, (x, y, w, h, col_k, op, drift, phase) in enumerate(clouds):
        cls = f"cl{idx}"
        kf = f"clk{idx}"
        css_lines.append(
            f".{cls}{{animation:{kf} {LOOP_S:.1f}s ease-in-out {phase:.1f}s infinite;}}"
            f"@keyframes {kf}{{0%,100%{{transform:translateX(0px);}}50%{{transform:translateX({drift}px);}}}}"
        )
        parts.append(f'<g class="{cls}">{_gulal_cloud_svg(x, y, w, h, c[col_k], op)}</g>')
    return "\n  ".join(css_lines), "".join(parts)


def _splash_burst_svg(cx: int, cy: int, col_a: str, col_b: str, sz: int = 2) -> str:
    """Crisp pixel splash burst radiating around (cx, cy)."""
    offsets = [
        (0, 0, col_a, sz * 2),
        (-sz * 3, -sz * 2, col_a, sz),
        (sz * 3, -sz * 2, col_b, sz),
        (-sz * 4, sz, col_b, sz),
        (sz * 4, sz, col_a, sz),
        (0, -sz * 4, col_b, sz),
        (0, sz * 3, col_a, sz),
        (-sz * 2, -sz * 4, col_a, sz),
        (sz * 2, sz * 3, col_b, sz),
        (-sz * 5, -sz, col_b, sz),
        (sz * 5, -sz, col_a, sz),
    ]
    parts = []
    for ox, oy, col, s in offsets:
        parts.append(f'<rect x="{cx + ox}" y="{cy + oy}" width="{s}" height="{s}" fill="{col}"/>')
    return "".join(parts)


def _build_pichkari_jet(
    jet_id: str,
    start: tuple[float, float],
    apex: tuple[float, float],
    end: tuple[float, float],
    color_keys: list[str],
    c: dict[str, str],
    n_dots: int = 12,
    phase_pct: float = 0.0,
    dot_size: int = 4,
) -> tuple[str, str]:
    """Build a curved parabolic pichkari colour jet animated seamlessly over 18s.

    Static resting state shows the droplets visible along the curve so
    ``prefers-reduced-motion`` displays a lively frozen spray.
    """
    sx, sy = start
    ax, ay = apex
    ex, ey = end
    # Quadratic Bezier control point chosen so curve passes through apex at t=0.5
    cx_pt = 2 * ax - 0.5 * (sx + ex)
    cy_pt = 2 * ay - 0.5 * (sy + ey)

    css_lines: list[str] = []
    parts: list[str] = []

    for i in range(n_dots):
        t = (i + 0.5) / n_dots
        x = (1 - t) ** 2 * sx + 2 * (1 - t) * t * cx_pt + t ** 2 * ex
        y = (1 - t) ** 2 * sy + 2 * (1 - t) * t * cy_pt + t ** 2 * ey
        # Snap to 2px pixel grid for ultra-crisp rendering
        px_x = int(round(x / 2.0) * 2)
        px_y = int(round(y / 2.0) * 2)
        col = c[color_keys[i % len(color_keys)]]
        sz = dot_size if i % 3 != 2 else max(2, dot_size - 2)

        # Travelling wave along the arc (two clean pulses per 18s cycle)
        cls = f"{jet_id}_{i}"
        kf = f"jk_{jet_id}_{i}"
        p_on = (phase_pct + t * 28.0) % 50.0
        p1 = p_on
        p2 = p_on + 12.0
        p3 = p_on + 50.0
        p4 = (p_on + 62.0)

        def _kf_wave(start_p: float, end_p: float) -> str:
            a = start_p % 100.0
            b = min(99.5, a + 2.5)
            c_end = end_p % 100.0
            d = min(99.9, c_end + 3.0)
            return a, b, c_end, d

        # Use clean sorted keyframes for 0%..100% double-pulse with rich visible stream
        s1 = (phase_pct + t * 26.0) % 50.0
        s2 = s1 + 50.0
        stops = [
            (0.0, 0.58),
            (max(0.1, s1), 0.58),
            (min(99.0, s1 + 3.0), 1.0),
            (min(99.2, s1 + 19.0), 0.96),
            (min(99.4, s1 + 24.0), 0.58),
            (max(0.2, s2), 0.58),
            (min(99.6, s2 + 3.0), 1.0),
            (min(99.7, min(100.0, s2 + 19.0)), 0.96),
            (min(99.9, min(100.0, s2 + 24.0)), 0.58),
            (100.0, 0.58),
        ]
        stops.sort(key=lambda item: item[0])
        kf_body = "".join(f"{pct:.1f}%{{opacity:{op:.2f};}}" for pct, op in stops)
        css_lines.append(
            f".{cls}{{opacity:0.92;animation:{kf} {LOOP_S:.1f}s linear infinite;}}"
            f"@keyframes {kf}{{{kf_body}}}"
        )
        parts.append(
            f'<rect class="{cls}" x="{px_x}" y="{px_y}" width="{sz}" height="{sz}" fill="{col}"/>'
        )
        # Occasional tiny spray droplet off the main stream
        if i % 3 == 1:
            parts.append(
                f'<rect class="{cls}" x="{px_x + 2}" y="{px_y + sz + 2}" width="2" height="2" fill="{col}"/>'
            )

    # Tiny landing splash ripple at end point
    end_x, end_y = int(round(ex / 2.0) * 2), int(round(ey / 2.0) * 2)
    sc_col = c[color_keys[0]]
    sc_col2 = c[color_keys[-1]]
    sp_cls = f"{jet_id}_sp"
    css_lines.append(
        f".{sp_cls}{{opacity:0.85;animation:{sp_cls}k {LOOP_S:.1f}s steps(2,end) infinite;}}"
        f"@keyframes {sp_cls}k{{"
        f"0%,20%{{opacity:0.15;}}26%,42%{{opacity:0.95;}}48%,70%{{opacity:0.15;}}76%,92%{{opacity:0.95;}}100%{{opacity:0.15;}}"
        f"}}"
    )
    parts.append(
        f'<g class="{sp_cls}">'
        f'<rect x="{end_x - 4}" y="{end_y - 4}" width="2" height="2" fill="{sc_col}"/>'
        f'<rect x="{end_x + 4}" y="{end_y - 6}" width="2" height="2" fill="{sc_col2}"/>'
        f'<rect x="{end_x + 8}" y="{end_y - 2}" width="2" height="2" fill="{sc_col}"/>'
        f"</g>"
    )
    return "\n  ".join(css_lines), "".join(parts)


def _build_flying_balloon(
    b_id: str,
    start: tuple[int, int],
    apex: tuple[int, int],
    burst: tuple[int, int],
    col_key: str,
    splash_key: str,
    t_start_pct: float,
    t_burst_pct: float,
    c: dict[str, str],
    cmap: dict[str, str],
) -> tuple[str, str]:
    """Balloon flies along a clean arc and bursts into a pixel colour splash."""
    sx, sy = start
    ax, ay = apex
    bx, by = burst
    b_ch_map = {
        "red": "R", "orange": "O", "yellow": "Y", "green": "G",
        "cyan": "C", "blue": "B", "purple": "P", "magenta": "M",
    }
    sprite = _render_sprite(_balloon(b_ch_map[col_key]), cmap, x0=0, y0=0, px=2)
    splash = _splash_burst_svg(bx, by, c[col_key], c[splash_key], sz=2)

    mid_pct = (t_start_pct + t_burst_pct) / 2.0
    fade_end = min(99.0, t_burst_pct + 14.0)

    # Static reduced-motion state shows the burst visible cleanly
    css = (
        f".{b_id}_f{{opacity:0;transform:translate({ax}px,{ay}px);"
        f"animation:{b_id}_fk {LOOP_S:.1f}s linear infinite;}}"
        f"@keyframes {b_id}_fk{{"
        f"0%,{max(0.1, t_start_pct - 0.5):.1f}%{{opacity:0;transform:translate({sx}px,{sy}px);}}"
        f"{t_start_pct:.1f}%{{opacity:1;transform:translate({sx}px,{sy}px);}}"
        f"{mid_pct:.1f}%{{opacity:1;transform:translate({ax}px,{ay}px);}}"
        f"{max(mid_pct + 0.5, t_burst_pct - 0.3):.1f}%{{opacity:1;transform:translate({bx - 4}px,{by - 4}px);}}"
        f"{t_burst_pct:.1f}%,100%{{opacity:0;transform:translate({bx - 4}px,{by - 4}px);}}"
        f"}}"
        f".{b_id}_s{{opacity:0.9;"
        f"animation:{b_id}_sk {LOOP_S:.1f}s ease-out infinite;}}"
        f"@keyframes {b_id}_sk{{"
        f"0%,{max(0.1, t_burst_pct - 0.2):.1f}%{{opacity:0;}}"
        f"{t_burst_pct:.1f}%{{opacity:1;}}"
        f"{min(98.5, t_burst_pct + 6.0):.1f}%{{opacity:0.9;}}"
        f"{fade_end:.1f}%,100%{{opacity:0;}}"
        f"}}"
    )
    svg = f'<g class="{b_id}_f">{sprite}</g><g class="{b_id}_s">{splash}</g>'
    return css, svg


def _build_holi_ground(
    width: int,
    height: int,
    strip_y: int,
    c: dict[str, str],
    puddles: list[tuple[int, int, str, int]],
) -> str:
    """Festive Flexoki ground strip covered with bright Holi colour puddles."""
    strip_h = height - strip_y
    parts = [
        f'<rect x="0" y="{strip_y}" width="{width}" height="{strip_h}" fill="{c["card"]}"/>',
        f'<rect x="0" y="{strip_y}" width="{width}" height="2" fill="{c["border_active"]}"/>',
        f'<rect x="0" y="{strip_y + 2}" width="{width}" height="2" fill="{c["border"]}"/>',
    ]
    # Overlapping colourful pixel puddles across the ground strip
    for px, pw, col_k, py_off in puddles:
        col = c[col_k]
        parts.append(
            f'<rect x="{px}" y="{strip_y + py_off}" width="{pw}" height="4" fill="{col}" opacity="0.88"/>'
            f'<rect x="{px + 4}" y="{strip_y + py_off + 4}" width="{max(6, pw - 8)}" height="2" fill="{col}" opacity="0.62"/>'
        )
        # Tiny splash droplet on top horizon
        if py_off <= 4:
            parts.append(
                f'<rect x="{px + 2}" y="{strip_y - 2}" width="{max(4, min(14, pw - 10))}" height="2" fill="{col}" opacity="0.80"/>'
            )

    # Subtle bottom confetti/colour flecks for texture
    hue_seq = ["magenta", "cyan", "yellow", "orange", "purple", "green", "blue", "red"]
    for i, dx in enumerate(range(16, width - 16, 38)):
        col = c[hue_seq[i % len(hue_seq)]]
        dy = strip_y + strip_h - 6 - (i % 2) * 2
        parts.append(f'<rect x="{dx}" y="{dy}" width="4" height="2" fill="{col}" opacity="0.72"/>')
    return "".join(parts)


# ---------------------------------------------------------------------------
# Header builders (Wide & Narrow)
# ---------------------------------------------------------------------------

def build_header_wide(theme: str, p: dict[str, str]) -> str:
    c = _holi_colors(theme, p)
    cmap = _sprite_cmap(c)
    W, H = 1000, 226
    FIELD_Y = 40
    STRIP_Y = 200
    FIELD_H = 160

    # Soft gulal powder clouds drifting across the sky (above text & flanks)
    cloud_css, cloud_svg = _build_clouds([
        (36, 50, 56, 14, "magenta", 0.24, 18, 0.0),
        (170, 58, 48, 12, "yellow", 0.22, -14, -4.0),
        (360, 48, 64, 12, "cyan", 0.20, 22, -7.0),
        (560, 50, 58, 12, "orange", 0.20, -20, -2.0),
        (760, 56, 50, 12, "purple", 0.22, 16, -9.0),
        (884, 48, 60, 14, "green", 0.23, -18, -5.0),
        (18, 96, 44, 12, "cyan", 0.16, 14, -6.0),
        (932, 100, 48, 12, "magenta", 0.16, -14, -11.0),
    ], c)

    # Two characters with pichkaris — one on each flank, well clear of center text
    char_y = STRIP_Y - 34
    left_a = _render_sprite(_pichkari_char_sprite("M", "C", "Y", recoil=False), cmap, x0=96, y0=char_y, px=2)
    left_b = _render_sprite(_pichkari_char_sprite("M", "C", "Y", recoil=True), cmap, x0=96, y0=char_y, px=2)
    right_a = _render_sprite(_pichkari_char_sprite("G", "P", "C", recoil=False), cmap, x0=864, y0=char_y, px=2, flip_x=True)
    right_b = _render_sprite(_pichkari_char_sprite("G", "P", "C", recoil=True), cmap, x0=864, y0=char_y, px=2, flip_x=True)

    pump_css = (
        ".pc_a{opacity:1;animation:pca 1.8s steps(1,end) infinite;}"
        ".pc_b{opacity:0;animation:pcb 1.8s steps(1,end) infinite;}"
        "@keyframes pca{0%,62%{opacity:1;}63%,100%{opacity:0;}}"
        "@keyframes pcb{0%,62%{opacity:0;}63%,100%{opacity:1;}}"
    )

    # Curved jets of colour strictly on flanks / below subtitle height
    j1_css, j1_svg = _build_pichkari_jet(
        "jl1", (134, 184), (190, 128), (242, 196),
        ["magenta", "orange", "yellow", "red"], c, n_dots=15, phase_pct=2.0, dot_size=4,
    )
    j2_css, j2_svg = _build_pichkari_jet(
        "jl2", (134, 184), (178, 92), (218, 194),
        ["cyan", "blue", "purple"], c, n_dots=13, phase_pct=18.0, dot_size=4,
    )
    j3_css, j3_svg = _build_pichkari_jet(
        "jr1", (864, 184), (808, 128), (756, 196),
        ["green", "cyan", "blue", "yellow"], c, n_dots=15, phase_pct=10.0, dot_size=4,
    )
    j4_css, j4_svg = _build_pichkari_jet(
        "jr2", (864, 184), (820, 92), (780, 194),
        ["purple", "magenta", "red"], c, n_dots=13, phase_pct=26.0, dot_size=4,
    )

    # Flying water balloons bursting into colour splashes (flanks + high sky clear of text)
    b1_css, b1_svg = _build_flying_balloon(
        "wb1", (32, 148), (112, 74), (196, 86), "magenta", "yellow", 4.0, 18.0, c, cmap,
    )
    b2_css, b2_svg = _build_flying_balloon(
        "wb2", (956, 152), (878, 76), (796, 88), "blue", "cyan", 10.0, 22.0, c, cmap,
    )
    b3_css, b3_svg = _build_flying_balloon(
        "wb3", (220, 66), (340, 48), (420, 60), "orange", "red", 48.0, 62.0, c, cmap,
    )
    b4_css, b4_svg = _build_flying_balloon(
        "wb4", (780, 66), (660, 48), (582, 60), "purple", "green", 64.0, 78.0, c, cmap,
    )

    # Ground scenery: pots of gulal, buckets, and balloons (flanks + low center edge)
    scenery = "".join([
        # Left flank
        _render_sprite(_gulal_pot("M"), cmap, x0=18, y0=STRIP_Y - 14, px=2),
        _render_sprite(_gulal_pot("Y"), cmap, x0=40, y0=STRIP_Y - 14, px=2),
        _render_sprite(_bucket("C"), cmap, x0=64, y0=STRIP_Y - 16, px=2),
        _render_sprite(_ground_balloon("R", "O"), cmap, x0=84, y0=STRIP_Y - 8, px=2),
        _render_sprite(_gulal_bowl("G"), cmap, x0=146, y0=STRIP_Y - 10, px=2),
        _render_sprite(_gulal_bowl("P"), cmap, x0=166, y0=STRIP_Y - 10, px=2),
        # Low center decorations (top y >= 188, well below subtitle bottom y ≈ 150)
        _render_sprite(_gulal_bowl("O"), cmap, x0=294, y0=STRIP_Y - 10, px=2),
        _render_sprite(_ground_balloon("M", "Y"), cmap, x0=314, y0=STRIP_Y - 8, px=2),
        _render_sprite(_gulal_bowl("B"), cmap, x0=486, y0=STRIP_Y - 10, px=2),
        _render_sprite(_gulal_bowl("R"), cmap, x0=504, y0=STRIP_Y - 10, px=2),
        _render_sprite(_ground_balloon("C", "G"), cmap, x0=676, y0=STRIP_Y - 8, px=2),
        _render_sprite(_gulal_bowl("Y"), cmap, x0=694, y0=STRIP_Y - 10, px=2),
        # Right flank
        _render_sprite(_gulal_bowl("R"), cmap, x0=818, y0=STRIP_Y - 10, px=2),
        _render_sprite(_gulal_bowl("B"), cmap, x0=838, y0=STRIP_Y - 10, px=2),
        _render_sprite(_ground_balloon("P", "M"), cmap, x0=906, y0=STRIP_Y - 8, px=2),
        _render_sprite(_bucket("O"), cmap, x0=920, y0=STRIP_Y - 16, px=2),
        _render_sprite(_gulal_pot("C"), cmap, x0=942, y0=STRIP_Y - 14, px=2),
        _render_sprite(_gulal_pot("G"), cmap, x0=964, y0=STRIP_Y - 14, px=2),
    ])

    ground_svg = _build_holi_ground(W, H, STRIP_Y, c, [
        (10, 48, "magenta", 2),
        (54, 40, "cyan", 10),
        (132, 62, "orange", 2),
        (214, 56, "yellow", 8),
        (288, 52, "purple", 4),
        (370, 68, "green", 12),
        (466, 72, "red", 2),
        (560, 64, "blue", 10),
        (654, 54, "magenta", 4),
        (736, 62, "cyan", 2),
        (812, 58, "yellow", 10),
        (898, 44, "purple", 2),
        (940, 50, "orange", 12),
    ])

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Aryan Kumar Gupta — Software Engineer" shape-rendering="crispEdges">
<defs>
  <clipPath id="panel-clip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="{PANEL_RADIUS - 0.5}"/></clipPath>
  <clipPath id="field-clip"><rect x="1" y="{FIELD_Y}" width="{W - 2}" height="{FIELD_H}"/></clipPath>
</defs>
<style>
  text {{ font-family: {FONT_MONO}; shape-rendering: auto; }}
  {cloud_css}
  {pump_css}
  {j1_css}
  {j2_css}
  {j3_css}
  {j4_css}
  {b1_css}
  {b2_css}
  {b3_css}
  {b4_css}
  .blink {{ animation: blink 1.2s steps(2, start) infinite; }}
  @keyframes blink {{ to {{ opacity: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{
    * {{ animation: none !important; }}
    .blink {{ opacity: 1 !important; }}
    .pc_a {{ opacity: 1 !important; }}
    .pc_b {{ opacity: 0 !important; }}
    .wb1_f, .wb2_f, .wb3_f, .wb4_f {{ opacity: 0 !important; }}
    .wb1_s, .wb2_s, .wb3_s, .wb4_s {{ opacity: 0.9 !important; }}
  }}
</style>
{_panel_rect(W, H, c)}
<g clip-path="url(#panel-clip)">
  <!-- Title bar -->
  <rect x="0" y="0" width="{W}" height="{FIELD_Y}" fill="{c["card"]}"/>
  <line x1="0" y1="{FIELD_Y}.5" x2="{W}" y2="{FIELD_Y}.5" stroke="{c["border"]}" stroke-width="1"/>
  <!-- Holi sky & action -->
  <g clip-path="url(#field-clip)">
    {cloud_svg}
    {b1_svg}
    {b2_svg}
    {b3_svg}
    {b4_svg}
    {j1_svg}
    {j2_svg}
    {j3_svg}
    {j4_svg}
  </g>
  <!-- Colourful ground & props -->
  {ground_svg}
  {scenery}
  <!-- Left & right pichkari characters -->
  <g class="pc_a">{left_a}{right_a}</g>
  <g class="pc_b">{left_b}{right_b}</g>
</g>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="{PANEL_RADIUS}" fill="none" stroke="{c["border"]}" stroke-width="1"/>
{_window_dots([24, 40, 56], 20, 4.5, p)}
<text x="80" y="25" font-size="13" fill="{c["text_muted"]}">aryan@github:~<tspan fill="{c["orange"]}" class="blink">_</tspan></text>
{_festive_ticks(W, 17, c, count=5)}
<!-- Hero text (clear zone) -->
<text x="500" y="110" font-size="44" fill="{c["text"]}" text-anchor="middle" font-weight="700" letter-spacing="0.5">Aryan Kumar Gupta</text>
<text x="500" y="144" font-size="16" fill="{c["text_muted"]}" text-anchor="middle">Software Engineer  /  AI &amp; Computer Vision  /  Full-Stack</text>
</svg>
'''


def build_header_narrow(theme: str, p: dict[str, str]) -> str:
    c = _holi_colors(theme, p)
    cmap = _sprite_cmap(c)
    W, H = 400, 178
    FIELD_Y = 32
    STRIP_Y = 152
    FIELD_H = 120

    cloud_css, cloud_svg = _build_clouds([
        (16, 40, 44, 10, "magenta", 0.24, 14, 0.0),
        (140, 38, 52, 10, "cyan", 0.20, -14, -4.0),
        (274, 40, 46, 10, "yellow", 0.22, 12, -8.0),
        (338, 42, 46, 10, "purple", 0.22, -12, -2.0),
    ], c)

    left_char = _render_sprite(_pichkari_char_narrow("M", "Y"), cmap, x0=10, y0=STRIP_Y - 26, px=2)
    right_char = _render_sprite(_pichkari_char_narrow("G", "C"), cmap, x0=362, y0=STRIP_Y - 26, px=2, flip_x=True)

    jl_css, jl_svg = _build_pichkari_jet(
        "njl", (38, 138), (54, 118), (68, 148),
        ["magenta", "orange", "yellow"], c, n_dots=8, phase_pct=2.0, dot_size=3,
    )
    jr_css, jr_svg = _build_pichkari_jet(
        "njr", (360, 138), (344, 118), (330, 148),
        ["cyan", "blue", "purple"], c, n_dots=8, phase_pct=14.0, dot_size=3,
    )

    b1_css, b1_svg = _build_flying_balloon(
        "nwb1", (20, 102), (42, 58), (58, 54), "orange", "magenta", 6.0, 24.0, c, cmap,
    )
    b2_css, b2_svg = _build_flying_balloon(
        "nwb2", (376, 102), (354, 58), (340, 54), "green", "cyan", 52.0, 70.0, c, cmap,
    )

    scenery = "".join([
        _render_sprite(_gulal_bowl("Y"), cmap, x0=44, y0=STRIP_Y - 10, px=2),
        _render_sprite(_ground_balloon("R", "B"), cmap, x0=88, y0=STRIP_Y - 8, px=2),
        _render_sprite(_gulal_bowl("M"), cmap, x0=192, y0=STRIP_Y - 10, px=2),
        _render_sprite(_ground_balloon("G", "Y"), cmap, x0=300, y0=STRIP_Y - 8, px=2),
        _render_sprite(_gulal_bowl("C"), cmap, x0=340, y0=STRIP_Y - 10, px=2),
    ])

    ground_svg = _build_holi_ground(W, H, STRIP_Y, c, [
        (8, 38, "magenta", 2),
        (60, 42, "orange", 10),
        (118, 46, "yellow", 2),
        (182, 48, "cyan", 8),
        (246, 46, "purple", 2),
        (308, 44, "green", 10),
        (356, 36, "blue", 2),
    ])

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Aryan Kumar Gupta — Software Engineer" shape-rendering="crispEdges">
<defs>
  <clipPath id="panel-clip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="{PANEL_RADIUS - 0.5}"/></clipPath>
  <clipPath id="field-clip"><rect x="1" y="{FIELD_Y}" width="{W - 2}" height="{FIELD_H}"/></clipPath>
</defs>
<style>
  text {{ font-family: {FONT_MONO}; shape-rendering: auto; }}
  {cloud_css}
  {jl_css}
  {jr_css}
  {b1_css}
  {b2_css}
  .blink {{ animation: blink 1.2s steps(2, start) infinite; }}
  @keyframes blink {{ to {{ opacity: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{
    * {{ animation: none !important; }}
    .blink {{ opacity: 1 !important; }}
    .nwb1_f, .nwb2_f {{ opacity: 0 !important; }}
    .nwb1_s, .nwb2_s {{ opacity: 0.9 !important; }}
  }}
</style>
{_panel_rect(W, H, c)}
<g clip-path="url(#panel-clip)">
  <rect x="0" y="0" width="{W}" height="{FIELD_Y}" fill="{c["card"]}"/>
  <line x1="0" y1="{FIELD_Y}.5" x2="{W}" y2="{FIELD_Y}.5" stroke="{c["border"]}" stroke-width="1"/>
  <g clip-path="url(#field-clip)">
    {cloud_svg}
    {b1_svg}
    {b2_svg}
    {jl_svg}
    {jr_svg}
  </g>
  {ground_svg}
  {scenery}
  {left_char}
  {right_char}
</g>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="{PANEL_RADIUS}" fill="none" stroke="{c["border"]}" stroke-width="1"/>
{_window_dots([20, 34, 48], 16, 4.0, p)}
<text x="68" y="20" font-size="11.5" fill="{c["text_muted"]}">aryan@github:~<tspan fill="{c["orange"]}" class="blink">_</tspan></text>
{_festive_ticks(W, 13, c, count=4)}
<text x="200" y="88" font-size="25" fill="{c["text"]}" text-anchor="middle" font-weight="700" letter-spacing="0.4">Aryan Kumar Gupta</text>
<text x="200" y="114" font-size="13" fill="{c["text_muted"]}" text-anchor="middle">Software Engineer</text>
</svg>
'''


# ---------------------------------------------------------------------------
# Footer story CSS: run in -> throw gulal -> friend gets coloured -> both jump!
# ---------------------------------------------------------------------------

def _build_holi_footer_css(
    start_x: int,
    stop_x: int,
    end_x: int,
    jump_h: int = 5,
) -> str:
    """18s synchronized sequence:
      0%-28%:  Runner runs in from left
      28%-38%: Runner throws gulal puff on friend
      38%-52%: Friend gets covered in vibrant colours
      52%-72%: Both jump happily twice!
      72%-94%: Runner runs out to right
      94%-100%: Scene resets cleanly offscreen
    Static fallback (prefers-reduced-motion) shows runner beside coloured friend mid-celebration.
    """
    def run_steps(parity: int) -> str:
        frames: list[str] = []
        for i, pct in enumerate(range(0, 28, 4)):
            frames.append(f"{pct}%{{opacity:{1 if i % 2 == parity else 0};}}")
        frames.append("28%,71.9%{opacity:0;}")
        for i, pct in enumerate(range(72, 96, 4)):
            frames.append(f"{pct}%{{opacity:{1 if i % 2 == parity else 0};}}")
        frames.append("96%,100%{opacity:0;}")
        return "".join(frames)

    return (
        f".runner{{transform:translate({stop_x}px,0px);"
        f"animation:hrun {LOOP_S:.1f}s linear infinite;}}"
        f"@keyframes hrun{{"
        f"0%{{transform:translate({start_x}px,0px);}}"
        f"28%,51.9%{{transform:translate({stop_x}px,0px);}}"
        f"56%{{transform:translate({stop_x}px,-{jump_h}px);}}"
        f"60%{{transform:translate({stop_x}px,0px);}}"
        f"65%{{transform:translate({stop_x}px,-{jump_h}px);}}"
        f"70%,72%{{transform:translate({stop_x}px,0px);}}"
        f"94%,100%{{transform:translate({end_x}px,0px);}}"
        f"}}"
        f".rpa{{opacity:0;animation:rpak {LOOP_S:.1f}s steps(1,end) infinite;}}"
        f".rpb{{opacity:0;animation:rpbk {LOOP_S:.1f}s steps(1,end) infinite;}}"
        f".rpt{{opacity:0;animation:rptk {LOOP_S:.1f}s steps(1,end) infinite;}}"
        f".rpj{{opacity:1;animation:rpjk {LOOP_S:.1f}s steps(1,end) infinite;}}"
        f"@keyframes rpak{{{run_steps(0)}}}"
        f"@keyframes rpbk{{{run_steps(1)}}}"
        f"@keyframes rptk{{0%,27.9%{{opacity:0;}}28%,51.9%{{opacity:1;}}52%,100%{{opacity:0;}}}}"
        f"@keyframes rpjk{{0%,51.9%{{opacity:0;}}52%,71.9%{{opacity:1;}}72%,100%{{opacity:0;}}}}"
        f".friend{{transform:translateY(0px);animation:hfr {LOOP_S:.1f}s ease-out infinite;}}"
        f"@keyframes hfr{{"
        f"0%,51.9%{{transform:translateY(0px);}}"
        f"56%{{transform:translateY(-{jump_h}px);}}"
        f"60%{{transform:translateY(0px);}}"
        f"65%{{transform:translateY(-{jump_h}px);}}"
        f"70%,100%{{transform:translateY(0px);}}"
        f"}}"
        f".fcl{{opacity:0;animation:fclk {LOOP_S:.1f}s steps(1,end) infinite;}}"
        f".fco{{opacity:0;animation:fcok {LOOP_S:.1f}s steps(1,end) infinite;}}"
        f".fjp{{opacity:1;animation:fjpk {LOOP_S:.1f}s steps(1,end) infinite;}}"
        f"@keyframes fclk{{0%,39.9%{{opacity:1;}}40%,93.9%{{opacity:0;}}94%,100%{{opacity:1;}}}}"
        f"@keyframes fcok{{0%,39.9%{{opacity:0;}}40%,51.9%{{opacity:1;}}52%,71.9%{{opacity:0;}}72%,93.9%{{opacity:1;}}94%,100%{{opacity:0;}}}}"
        f"@keyframes fjpk{{0%,51.9%{{opacity:0;}}52%,71.9%{{opacity:1;}}72%,100%{{opacity:0;}}}}"
        f".gpuff{{opacity:0.85;transform:translate(0px,0px);"
        f"animation:gpk {LOOP_S:.1f}s ease-out infinite;}}"
        f"@keyframes gpk{{"
        f"0%,29%{{opacity:0;transform:translate(-14px,2px);}}"
        f"34%{{opacity:0.95;transform:translate(4px,-2px);}}"
        f"42%{{opacity:0.9;transform:translate(20px,-4px);}}"
        f"52%{{opacity:0.5;transform:translate(28px,-6px);}}"
        f"62%,100%{{opacity:0;transform:translate(34px,-8px);}}"
        f"}}"
    )


# ---------------------------------------------------------------------------
# Footer builders (Wide & Narrow)
# ---------------------------------------------------------------------------

def build_footer_wide(theme: str, p: dict[str, str]) -> str:
    c = _holi_colors(theme, p)
    cmap = _sprite_cmap(c)
    W, H = 1000, 120
    STRIP_Y = 96

    # Soft ambient sky clouds strictly on outer flanks
    cloud_css, cloud_svg = _build_clouds([
        (36, 16, 48, 12, "magenta", 0.20, 14, 0.0),
        (188, 22, 42, 10, "cyan", 0.18, -12, -5.0),
        (760, 18, 46, 10, "yellow", 0.20, 12, -3.0),
        (908, 16, 52, 12, "purple", 0.20, -14, -8.0),
    ], c)

    # Scenery: dhol on left, plate of gujiya on right, plus gulal bowls & fresh splashes
    scenery = "".join([
        _render_sprite(_gulal_pot("M"), cmap, x0=36, y0=STRIP_Y - 14, px=2),
        _render_sprite(_gulal_bowl("Y"), cmap, x0=62, y0=STRIP_Y - 10, px=2),
        _render_sprite(DHOL_WIDE, cmap, x0=120, y0=STRIP_Y - 22, px=2),
        _render_sprite(_ground_balloon("C", "G"), cmap, x0=162, y0=STRIP_Y - 8, px=2),
        _render_sprite(_gulal_bowl("P"), cmap, x0=252, y0=STRIP_Y - 10, px=2),
        _render_sprite(_ground_balloon("R", "O"), cmap, x0=720, y0=STRIP_Y - 8, px=2),
        _render_sprite(GUJIYA_WIDE, cmap, x0=804, y0=STRIP_Y - 16, px=2),
        _render_sprite(_gulal_bowl("B"), cmap, x0=866, y0=STRIP_Y - 10, px=2),
        _render_sprite(_gulal_pot("G"), cmap, x0=936, y0=STRIP_Y - 14, px=2),
        _render_sprite(_gulal_bowl("O"), cmap, x0=912, y0=STRIP_Y - 10, px=2),
    ])

    # Runner & Friend positioned safely below "// thanks for visiting" (y=54)
    sprite_y = STRIP_Y - 28  # y=68; jump -5px -> top y=63 (clear of text!)
    r_a = _render_sprite(RUNNER_A, cmap, x0=0, y0=sprite_y, px=2)
    r_b = _render_sprite(RUNNER_B, cmap, x0=0, y0=sprite_y, px=2)
    r_t = _render_sprite(RUNNER_THROW, cmap, x0=0, y0=sprite_y, px=2)
    r_j = _render_sprite(RUNNER_JUMP, cmap, x0=0, y0=sprite_y, px=2)

    f_clean = _render_sprite(FRIEND_CLEAN, cmap, x0=524, y0=sprite_y, px=2)
    f_col = _render_sprite(FRIEND_COLORED, cmap, x0=524, y0=sprite_y, px=2)
    f_jump = _render_sprite(FRIEND_COLORED_JUMP, cmap, x0=524, y0=sprite_y, px=2)

    # Airy sparkly gulal powder throw puff between runner (x=466) & friend (x=524)
    gulal_puff = (
        f'<rect x="494" y="72" width="6" height="4" fill="{c["magenta"]}" opacity="0.88"/>'
        f'<rect x="502" y="68" width="4" height="4" fill="{c["yellow"]}" opacity="0.90"/>'
        f'<rect x="508" y="70" width="6" height="4" fill="{c["orange"]}" opacity="0.85"/>'
        f'<rect x="498" y="78" width="6" height="4" fill="{c["cyan"]}" opacity="0.86"/>'
        f'<rect x="506" y="76" width="4" height="4" fill="{c["magenta"]}" opacity="0.80"/>'
        f'<rect x="490" y="68" width="2" height="2" fill="{c["purple"]}" opacity="0.90"/>'
        f'<rect x="514" y="66" width="2" height="2" fill="{c["green"]}" opacity="0.92"/>'
        f'<rect x="516" y="74" width="2" height="2" fill="{c["yellow"]}" opacity="0.90"/>'
        f'<rect x="496" y="84" width="2" height="2" fill="{c["red"]}" opacity="0.85"/>'
        f'<rect x="504" y="82" width="2" height="2" fill="{c["blue"]}" opacity="0.85"/>'
        f'<rect x="512" y="80" width="2" height="2" fill="{c["cyan"]}" opacity="0.88"/>'
    )

    story_css = _build_holi_footer_css(start_x=-36, stop_x=466, end_x=1024, jump_h=5)

    ground_svg = _build_holi_ground(W, H, STRIP_Y, c, [
        (20, 56, "magenta", 2),
        (106, 62, "orange", 10),
        (210, 58, "yellow", 2),
        (312, 60, "cyan", 8),
        (428, 72, "purple", 2),
        (510, 68, "magenta", 4),
        (610, 58, "green", 10),
        (706, 64, "blue", 2),
        (802, 56, "yellow", 8),
        (896, 68, "red", 2),
    ])

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Thanks for visiting" shape-rendering="crispEdges">
<defs>
  <clipPath id="panel-clip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="{PANEL_RADIUS - 0.5}"/></clipPath>
</defs>
<style>
  text {{ font-family: {FONT_MONO}; shape-rendering: auto; }}
  {cloud_css}
  {story_css}
  @media (prefers-reduced-motion: reduce) {{
    * {{ animation: none !important; }}
    .rpa, .rpb, .rpt, .fcl, .fco {{ opacity: 0 !important; }}
    .rpj, .fjp {{ opacity: 1 !important; }}
    .gpuff {{ opacity: 0.78 !important; transform: translate(12px,-2px) !important; }}
  }}
</style>
{_panel_rect(W, H, c)}
<g clip-path="url(#panel-clip)">
  {cloud_svg}
  {ground_svg}
  {scenery}
  <g class="friend">
    <g class="fcl">{f_clean}</g>
    <g class="fco">{f_col}</g>
    <g class="fjp">{f_jump}</g>
  </g>
  <g class="gpuff">{gulal_puff}</g>
  <g class="runner">
    <g class="rpa">{r_a}</g>
    <g class="rpb">{r_b}</g>
    <g class="rpt">{r_t}</g>
    <g class="rpj">{r_j}</g>
  </g>
</g>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="{PANEL_RADIUS}" fill="none" stroke="{c["border"]}" stroke-width="1"/>
<text x="500" y="54" font-size="16" fill="{c["text"]}" text-anchor="middle" font-weight="600"><tspan fill="{c["orange"]}">//</tspan> thanks for visiting</text>
</svg>
'''


def build_footer_narrow(theme: str, p: dict[str, str]) -> str:
    c = _holi_colors(theme, p)
    cmap = _sprite_cmap(c)
    W, H = 400, 96
    STRIP_Y = 72

    cloud_css, cloud_svg = _build_clouds([
        (16, 12, 36, 8, "magenta", 0.20, 10, 0.0),
        (344, 12, 38, 8, "cyan", 0.20, -10, -4.0),
    ], c)

    scenery = "".join([
        _render_sprite(DHOL_NARROW, cmap, x0=18, y0=STRIP_Y - 16, px=2),
        _render_sprite(_gulal_bowl("Y"), cmap, x0=46, y0=STRIP_Y - 10, px=2),
        _render_sprite(_gulal_bowl("P"), cmap, x0=332, y0=STRIP_Y - 10, px=2),
        _render_sprite(GUJIYA_NARROW, cmap, x0=356, y0=STRIP_Y - 10, px=2),
    ])

    sprite_y = STRIP_Y - 22  # y=50; jump -4px -> top y=46 (safely below text y=42)
    r_a = _render_sprite(N_RUNNER_A, cmap, x0=0, y0=sprite_y, px=2)
    r_b = _render_sprite(N_RUNNER_B, cmap, x0=0, y0=sprite_y, px=2)
    r_t = _render_sprite(N_RUNNER_THROW, cmap, x0=0, y0=sprite_y, px=2)
    r_j = _render_sprite(N_RUNNER_JUMP, cmap, x0=0, y0=sprite_y, px=2)

    f_clean = _render_sprite(N_FRIEND_CLEAN, cmap, x0=216, y0=sprite_y, px=2)
    f_col = _render_sprite(N_FRIEND_COLORED, cmap, x0=216, y0=sprite_y, px=2)
    f_jump = _render_sprite(N_FRIEND_JUMP, cmap, x0=216, y0=sprite_y, px=2)

    gulal_puff = (
        f'<rect x="190" y="54" width="6" height="4" fill="{c["magenta"]}" opacity="0.88"/>'
        f'<rect x="198" y="50" width="4" height="4" fill="{c["yellow"]}" opacity="0.90"/>'
        f'<rect x="196" y="58" width="6" height="4" fill="{c["cyan"]}" opacity="0.86"/>'
        f'<rect x="204" y="52" width="2" height="2" fill="{c["green"]}" opacity="0.92"/>'
        f'<rect x="188" y="50" width="2" height="2" fill="{c["purple"]}" opacity="0.88"/>'
        f'<rect x="204" y="60" width="2" height="2" fill="{c["orange"]}" opacity="0.88"/>'
    )

    story_css = _build_holi_footer_css(start_x=-28, stop_x=166, end_x=420, jump_h=4)

    ground_svg = _build_holi_ground(W, H, STRIP_Y, c, [
        (10, 48, "magenta", 2),
        (78, 44, "yellow", 10),
        (146, 52, "cyan", 2),
        (214, 54, "orange", 4),
        (288, 46, "purple", 10),
        (344, 48, "green", 2),
    ])

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Thanks for visiting" shape-rendering="crispEdges">
<defs>
  <clipPath id="panel-clip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="{PANEL_RADIUS - 0.5}"/></clipPath>
</defs>
<style>
  text {{ font-family: {FONT_MONO}; shape-rendering: auto; }}
  {cloud_css}
  {story_css}
  @media (prefers-reduced-motion: reduce) {{
    * {{ animation: none !important; }}
    .rpa, .rpb, .rpt, .fcl, .fco {{ opacity: 0 !important; }}
    .rpj, .fjp {{ opacity: 1 !important; }}
    .gpuff {{ opacity: 0.78 !important; transform: translate(8px,-2px) !important; }}
  }}
</style>
{_panel_rect(W, H, c)}
<g clip-path="url(#panel-clip)">
  {cloud_svg}
  {ground_svg}
  {scenery}
  <g class="friend">
    <g class="fcl">{f_clean}</g>
    <g class="fco">{f_col}</g>
    <g class="fjp">{f_jump}</g>
  </g>
  <g class="gpuff">{gulal_puff}</g>
  <g class="runner">
    <g class="rpa">{r_a}</g>
    <g class="rpb">{r_b}</g>
    <g class="rpt">{r_t}</g>
    <g class="rpj">{r_j}</g>
  </g>
</g>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="{PANEL_RADIUS}" fill="none" stroke="{c["border"]}" stroke-width="1"/>
<text x="200" y="42" font-size="14" fill="{c["text"]}" text-anchor="middle" font-weight="600"><tspan fill="{c["orange"]}">//</tspan> thanks for visiting</text>
</svg>
'''
