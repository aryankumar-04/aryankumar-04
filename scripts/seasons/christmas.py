"""Christmas / winter retro pixel-art season for header and footer SVGs.

Uses the Flexoki palette with high-contrast snow for both dark (#100F0F) and
light (#FFFCF0) themes. Rendered strictly with crisp pixel <rect> elements
and inline CSS keyframes (no JS, external images, or web fonts).
"""

from __future__ import annotations

FONT_MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
PANEL_RADIUS = 12


# ---------------------------------------------------------------------------
# Semantic Christmas palettes derived from Flexoki
# ---------------------------------------------------------------------------

def _christmas_colors(theme: str, p: dict[str, str]) -> dict[str, str]:
    if theme == "dark":
        return {
            "bg": p["bg"],               # #100F0F
            "card": p["card"],           # #1C1B1A
            "border": p["border"],       # #282726
            "text": p["text"],           # #CECDC3
            "text_muted": p["text_muted"],
            "text_faint": p["text_faint"],
            "orange": p["orange"],
            # Requested Flexoki dark festive colors
            "snow": "#CECDC3",
            "snow_alt": "#4385BE",
            "snow_bank": "#282726",
            "snow_deep": "#1C1B1A",
            "snow_cap": "#CECDC3",
            "blue": "#4385BE",
            "red": "#D14D41",
            "red_dark": "#AF3029",
            "green": "#879A39",
            "green_dark": "#66800B",
            "gold": "#D0A215",
            # Sprite details
            "fur": "#CECDC3",
            "fur_edge": "#878580",
            "skin": "#E8B898",
            "skin_dark": "#C68F6E",
            "boot": "#403E3C",
            "deer": "#A06840",
            "deer_dark": "#704628",
            "antler": "#CECDC3",
            "wood": "#7A5030",
            "sack": "#B8844E",
            "sack_dark": "#855932",
            "reins": "#878580",
        }
    return {
        "bg": p["bg"],                   # #FFFCF0
        "card": p["card"],               # #F2F0E5
        "border": p["border"],           # #E6E4D9
        "text": p["text"],               # #100F0F
        "text_muted": p["text_muted"],
        "text_faint": p["text_faint"],
        "orange": p["orange"],
        # Requested Flexoki light festive colors (blue snow visible on cream!)
        "snow": "#66A0C8",
        "snow_alt": "#3171B2",
        "snow_bank": "#C6DDE8",
        "snow_deep": "#DCEBF2",
        "snow_cap": "#66A0C8",
        "blue": "#3171B2",
        "red": "#AF3029",
        "red_dark": "#84221C",
        "green": "#66800B",
        "green_dark": "#4A5E08",
        "gold": "#AD8301",
        # Sprite details (high contrast on cream #FFFCF0)
        "fur": "#E6E4D9",
        "fur_edge": "#66A0C8",
        "skin": "#E6AE89",
        "skin_dark": "#C0825C",
        "boot": "#2C2724",
        "deer": "#8A542E",
        "deer_dark": "#5A341A",
        "antler": "#5A341A",
        "wood": "#6B4527",
        "sack": "#9B6B3E",
        "sack_dark": "#6B4727",
        "reins": "#6F6E69",
    }


# ---------------------------------------------------------------------------
# Pixel matrix renderer (merges horizontal runs of identical colors)
# ---------------------------------------------------------------------------

def _render_sprite(
    rows: list[str],
    color_map: dict[str, str],
    x0: float = 0,
    y0: float = 0,
    px: int = 2,
) -> str:
    """Convert an ASCII pixel matrix into run-length-merged <rect> tags."""
    if not rows:
        return ""
    width = len(rows[0])
    for i, r in enumerate(rows):
        if len(r) != width:
            raise ValueError(f"Sprite row {i} length {len(r)} != {width}: {r!r}")

    rects: list[str] = []
    for ry, row in enumerate(rows):
        rx = 0
        while rx < width:
            ch = row[rx]
            if ch == "." or ch == " ":
                rx += 1
                continue
            col = color_map[ch]
            run = 1
            while rx + run < width and row[rx + run] == ch:
                run += 1
            rects.append(
                f'<rect x="{x0 + rx * px:g}" y="{y0 + ry * px:g}" '
                f'width="{run * px}" height="{px}" fill="{col}"/>'
            )
            rx += run
    return "".join(rects)


def _sprite_cmap(c: dict[str, str]) -> dict[str, str]:
    return {
        "R": c["red"],
        "D": c["red_dark"],
        "E": c["green"],
        "F": c["green_dark"],
        "G": c["gold"],
        "B": c["deer"],
        "b": c["deer_dark"],
        "A": c["antler"],
        "W": c["fur"],
        "w": c["fur_edge"],
        "S": c["skin"],
        "s": c["skin_dark"],
        "K": c["boot"],
        "T": c["wood"],
        "C": c["sack"],
        "c": c["sack_dark"],
        "N": c["blue"],
        "I": c["snow"],
        "J": c["snow_alt"],
        "n": c["reins"],
    }


# ---------------------------------------------------------------------------
# Pixel-art sprites
# ---------------------------------------------------------------------------

# 15 x 20 -> 30 x 40 px
TREE_LARGE = [
    ".......G.......",
    "......GGG......",
    ".......I.......",
    "......EEE......",
    ".....IEEEE.....",
    "......EEF......",
    ".....EREEE.....",
    "....IEEEEEI....",
    "...EEEEGEEEE...",
    "....FFEEFFF....",
    "...IEEEEEEEI...",
    "..EEENEEEREEE..",
    ".IEEEEEEEEEEEI.",
    ".....FEGEE.....",
    "..IEEEEEEEEGI..",
    ".EEEREEEEENEEE.",
    "IEEFEEEEEFEEEEI",
    "FF.FFFFTFFFF.FF",
    "......TTT......",
    "......TTT......",
]

# 11 x 15 -> 22 x 30 px
TREE_MED = [
    ".....G.....",
    ".....I.....",
    "....EEE....",
    "...IEREE...",
    "....FEF....",
    "...EEEEE...",
    "..IEEGEEI..",
    ".EEENEEEEE.",
    "...FFEEF...",
    "..IEEEEEI..",
    ".EEEREEEE..",
    "IEEFEEGFEEI",
    "FF.FFTF..FF",
    "....TTT....",
    "....TTT....",
]

# 9 x 11 -> 18 x 22 px
TREE_SMALL = [
    "....G....",
    "....I....",
    "...EEE...",
    "..IEGEI..",
    "...FEF...",
    "..EREEE..",
    ".IEEEEEI.",
    "EEEFENEEE",
    "FF.TTT.FF",
    "...TTT...",
    "...TTT...",
]


def _gift_sprite(style: str, size: str = "med") -> list[str]:
    """Return a pixel gift box sprite with crisp ribbon & bow."""
    palette = {
        "rg": ("R", "D", "G"),  # Red box, Gold ribbon
        "gg": ("E", "F", "G"),  # Green box, Gold ribbon
        "br": ("N", "J", "R"),  # Blue box, Red ribbon
        "gr": ("G", "s", "R"),  # Gold box, Red ribbon
        "rb": ("R", "D", "I"),  # Red box, Snow ribbon
    }
    b, d, r = palette[style]
    if size == "big":  # 9 x 8 -> 18 x 16 px
        return [
            f"..{r}.{r}.{r}..",
            f"...{r}{r}{r}...",
            f"{b}{b}{b}{r}{b}{b}{b}{b}{b}",
            f"{d}{d}{d}{r}{d}{d}{d}{d}{d}",
            f"{b}{b}{b}{r}{b}{b}{b}{b}{b}",
            f"{r}{r}{r}{r}{r}{r}{r}{r}{r}",
            f"{b}{b}{b}{r}{b}{b}{b}{b}{d}",
            f"{d}{d}{d}{r}{d}{d}{d}{d}{d}",
        ]
    if size == "small":  # 5 x 5 -> 10 x 10 px
        return [
            f".{r}.{r}.",
            f"{b}{b}{r}{b}{b}",
            f"{r}{r}{r}{r}{r}",
            f"{b}{b}{r}{b}{d}",
            f"{d}{d}{r}{d}{d}",
        ]
    if size == "mini":  # 4 x 4 -> 8 x 8 px (falling)
        return [
            f".{r}{r}.",
            f"{b}{r}{r}{b}",
            f"{r}{r}{r}{r}",
            f"{d}{r}{r}{d}",
        ]
    # med: 7 x 6 -> 14 x 12 px
    return [
        f"..{r}.{r}..",
        f".{b}{b}{r}{b}{b}.",
        f"{b}{b}{b}{r}{b}{b}{b}",
        f"{r}{r}{r}{r}{r}{r}{r}",
        f"{b}{b}{b}{r}{b}{b}{d}",
        f"{d}{d}{d}{r}{d}{d}{d}",
    ]


# Wide Santa in sleigh + harness + 2 prancing reindeer (Rudolph leads!)
# 56 x 12 -> 112 x 24 px
SLEIGH_WIDE = [
    ".......WR.......................A..A.............A..A...",
    "......RRR......................AA.AA............AA.AA...",
    "......WWWW......................ABBB.............ABBB...",
    "...CC..SwS......................BBBBb............BBBBb..",
    "..CCC..WWW......................B.BKB............B.BKBR.",
    ".cDRR.RRwRR....................BB.BB............BB.BB...",
    ".cDRR.RRRRR....G..........BBBBBBBBB........BBBBBBBBB....",
    "..DRRRRRRRRRRRRGnnnnnnnnnnBBBBBBBBbnnnnnnnnBBBBBBBBb....",
    "...DRRRRRRRRRRD..........bb......bb.......bb......bb....",
    "....GGGGGGGGGG..........b........b.......b........b.....",
    "..G..G......G..G.......K........K.......K........K......",
    ".GGGGGGGGGGGGGGG........................................",
]

# Narrow Santa in sleigh + 1 Rudolph reindeer
# 36 x 10 -> 72 x 20 px
SLEIGH_NARROW = [
    ".....WR....................A..A.....",
    "....WWWW..................AA.AA.....",
    "..CC.SwS...................ABBB.....",
    ".cDR.RRwR..................B.BKBR...",
    ".cDRRRRRRR...G........BBBBBBBBB.....",
    "..DRRRRRRRRRRGnnnnnnnnBBBBBBBBb.....",
    "...GGGGGGGGGG........bb......bb.....",
    "..G..G....G..G......b........b......",
    ".GGGGGGGGGGGGGG....K........K.......",
    "....................................",
]

# Wide footer walking Santa with sack (3 synchronized poses)
# 16 x 13 -> 32 x 26 px
SANTA_WALK_WIDE_A = [
    ".......WR.......",
    "......RRR.......",
    ".....WWWWWW.....",
    "......SSKSS.....",
    "..CC...WWW......",
    ".CCCC.wWWWw.....",
    ".CcCCRRRRRRR....",
    ".cCC.RRRGRRR....",
    "..c..RRRRRRR....",
    ".....DDDDDDD....",
    "....RR...RR.....",
    "...KK.....KK....",
    "..KKK......KK...",
]

SANTA_WALK_WIDE_B = [
    ".......WR.......",
    "......RRR.......",
    ".....WWWWWW.....",
    "......SSKSS.....",
    "..CC...WWW......",
    ".CCCC.wWWWw.....",
    ".CcCCRRRRRRR....",
    ".cCC.RRRGRRR....",
    "..c..RRRRRRR....",
    ".....DDDDDDD....",
    "......RR.RR.....",
    "......KK.KK.....",
    ".....KKK.KKK....",
]

SANTA_STAND_WIDE = [
    ".......WR.......",
    "......RRR.......",
    ".....WWWWWW.....",
    "......SSKSS.....",
    "..CC...WWW......",
    ".CCCC.wWWWw.....",
    ".CcCCRRRRRRRRW..",
    ".cCC.RRRGRRR.S..",
    "..c..RRRRRRR....",
    ".....DDDDDDD....",
    ".....RR...RR....",
    ".....KK...KK....",
    "....KKK...KKK...",
]

# Narrow footer walking Santa with sack (3 synchronized poses)
# 12 x 10 -> 24 x 20 px
SANTA_WALK_NARROW_A = [
    ".....WR.....",
    "....WWWWW...",
    ".....SKSS...",
    ".CC..WWW....",
    ".CcCRRRRR...",
    "..c.RRGRR...",
    "....DDDDD...",
    "...RR...R...",
    "..KK....KK..",
    "..K......K..",
]

SANTA_WALK_NARROW_B = [
    ".....WR.....",
    "....WWWWW...",
    ".....SKSS...",
    ".CC..WWW....",
    ".CcCRRRRR...",
    "..c.RRGRR...",
    "....DDDDD...",
    "....RR.RR...",
    "....KK.KK...",
    "....K..K....",
]

SANTA_STAND_NARROW = [
    ".....WR.....",
    "....WWWWW...",
    ".....SKSS...",
    ".CC..WWW....",
    ".CcCRRRRRW..",
    "..c.RRGRRS..",
    "....DDDDD...",
    "....RR.RR...",
    "....KK.KK...",
    "...KK..KK...",
]


# ---------------------------------------------------------------------------
# Reusable scene layers
# ---------------------------------------------------------------------------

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
    palette_seq = [c["green"], c["red"], c["gold"], c["blue"], c["snow"]]
    start_x = width - 16 - count * 12
    parts = []
    for i in range(count):
        col = palette_seq[i % len(palette_seq)]
        parts.append(
            f'<rect x="{start_x + i * 12}" y="{y}" width="6" height="6" fill="{col}"/>'
        )
    return "".join(parts)


def _pixel_stars(stars: list[tuple[int, int, str, float, float]], c: dict[str, str]) -> tuple[str, str]:
    """Static tiny pixel stars with gentle staggered twinkle."""
    css = (
        ".st{animation:twinkle 4.8s steps(2,end) infinite;}"
        ".st2{animation:twinkle 6.4s steps(2,end) -2.1s infinite;}"
        ".st3{animation:twinkle 5.6s steps(2,end) -3.7s infinite;}"
        "@keyframes twinkle{0%,100%{opacity:0.9;}50%{opacity:0.25;}}"
    )
    classes = ("st", "st2", "st3")
    parts = []
    for i, (x, y, col_key, sz, op) in enumerate(stars):
        cls = classes[i % len(classes)]
        parts.append(
            f'<rect class="{cls}" x="{x}" y="{y}" width="{sz:g}" height="{sz:g}" '
            f'fill="{c[col_key]}" opacity="{op:.2f}"/>'
        )
    return css, "".join(parts)


def _build_snow_layers(
    flakes_by_layer: list[tuple[str, float, list[tuple[int, int, int, str, float]]]],
    tile_h: int,
    field_y: int,
    c: dict[str, str],
) -> tuple[str, str]:
    """Create seamlessly looping dual-tile falling snow layers.

    Each layer is (class_name, duration_s, flakes) where each flake is
    (x, y_in_tile, size_kind, color_key, opacity):
      - size_kind 1: 2x2 pixel dot
      - size_kind 2: 4x4 pixel square
      - size_kind 3: 6x6 pixel cross snowflake
    """
    css_lines: list[str] = []
    svg_groups: list[str] = []

    for cls, dur, flakes in flakes_by_layer:
        kf = f"kf_{cls}"
        css_lines.append(
            f".{cls}{{transform:translateY(0px);"
            f"animation:{kf} {dur:.1f}s linear infinite;}}"
            f"@keyframes {kf}{{0%{{transform:translateY(0px);}}"
            f"100%{{transform:translateY({tile_h}px);}}}}"
        )
        tile_parts: list[str] = []
        for fx, fy, kind, col_k, op in flakes:
            col = c[col_k]
            if kind == 1:
                tile_parts.append(
                    f'<rect x="{fx}" y="{fy}" width="2" height="2" fill="{col}" opacity="{op:.2f}"/>'
                )
            elif kind == 2:
                tile_parts.append(
                    f'<rect x="{fx}" y="{fy}" width="4" height="4" fill="{col}" opacity="{op:.2f}"/>'
                )
            else:
                # Crisp 6x6 pixel '+' cross snowflake
                tile_parts.append(
                    f'<rect x="{fx + 2}" y="{fy}" width="2" height="6" fill="{col}" opacity="{op:.2f}"/>'
                    f'<rect x="{fx}" y="{fy + 2}" width="6" height="2" fill="{col}" opacity="{op:.2f}"/>'
                )
        tile_svg = "".join(tile_parts)
        svg_groups.append(
            f'<g class="{cls}">'
            f'<g transform="translate(0,{field_y - tile_h})">{tile_svg}</g>'
            f'<g transform="translate(0,{field_y})">{tile_svg}</g>'
            f"</g>"
        )

    return "\n  ".join(css_lines), "\n  ".join(svg_groups)


def _build_falling_gifts(
    drops: list[tuple[int, str, str, float, float]],
    field_y: int,
    field_h: int,
    c: dict[str, str],
) -> tuple[str, str]:
    """Generate small pixel gifts drifting softly down the flanks.

    Each tuple: (x, style, size, duration_s, delay_s).
    """
    cmap = _sprite_cmap(c)
    css_lines: list[str] = []
    groups: list[str] = []
    start_y = field_y - 16
    total_dist = field_h + 24

    for idx, (gx, style, size, dur, delay) in enumerate(drops):
        cls = f"fg{idx}"
        kf = f"fgk{idx}"
        # Static resting spot visible on prefers-reduced-motion
        rest_y = int(field_h * (0.28 + (idx % 3) * 0.22))
        css_lines.append(
            f".{cls}{{transform:translateY({rest_y}px);"
            f"animation:{kf} {dur:.1f}s linear {delay:.1f}s infinite;}}"
            f"@keyframes {kf}{{0%{{transform:translateY(0px);}}"
            f"100%{{transform:translateY({total_dist}px);}}}}"
        )
        sprite = _render_sprite(_gift_sprite(style, size), cmap, x0=gx, y0=start_y, px=2)
        groups.append(f'<g class="{cls}">{sprite}</g>')

    return "\n  ".join(css_lines), "\n  ".join(groups)


def _build_snow_ground(
    width: int,
    height: int,
    strip_y: int,
    c: dict[str, str],
    flat_range: tuple[int, int] | None = None,
) -> str:
    """Crisp layered pixel snow bank replacing the bottom code strip.

    When ``flat_range`` is given (e.g. footer Santa walking path), the top rim
    stays flush at ``strip_y`` inside that span so Santa's feet stay planted.
    """
    strip_h = height - strip_y
    parts: list[str] = [
        # Deep base fill
        f'<rect x="0" y="{strip_y}" width="{width}" height="{strip_h}" fill="{c["snow_deep"]}"/>',
        # Soft mid-bank snow body
        f'<rect x="0" y="{strip_y + 4}" width="{width}" height="{strip_h - 4}" fill="{c["snow_bank"]}"/>',
        # Crisp continuous snow horizon line
        f'<rect x="0" y="{strip_y}" width="{width}" height="2" fill="{c["snow_cap"]}"/>',
        f'<rect x="0" y="{strip_y + 2}" width="{width}" height="2" fill="{c["snow_alt"]}" opacity="0.45"/>',
    ]

    # Gentle pixel snow mounds rising along the top edge (outside flat_range)
    step = 16
    pattern = [2, 4, 2, 0, 0, 2, 2, 0, 4, 2, 0, 2]
    idx = 0
    for x in range(0, width, step):
        h = pattern[idx % len(pattern)]
        idx += 1
        if flat_range and x + step > flat_range[0] and x < flat_range[1]:
            continue
        if h >= 2:
            parts.append(
                f'<rect x="{x}" y="{strip_y - h}" width="{min(step, width - x)}" height="{h}" fill="{c["snow_cap"]}"/>'
            )
        if h >= 4:
            parts.append(
                f'<rect x="{x + 4}" y="{strip_y - h - 2}" width="8" height="2" fill="{c["snow_cap"]}"/>'
            )

    # Subtle layered frost specks & shadow ridges inside the ground strip
    spark_positions = [
        (18, 8, 4, "snow"),
        (54, 14, 2, "snow_alt"),
        (96, 10, 6, "snow"),
        (142, 16, 4, "snow_alt"),
        (198, 8, 2, "snow"),
        (246, 14, 6, "snow"),
        (312, 10, 4, "snow_alt"),
        (366, 16, 4, "snow"),
    ]
    tile_w = 400
    for tx in range(0, width, tile_w):
        for sx, sy_off, sw, col_k in spark_positions:
            px = tx + sx
            if px + sw <= width and strip_y + sy_off + 2 <= height - 2:
                parts.append(
                    f'<rect x="{px}" y="{strip_y + sy_off}" width="{sw}" height="2" '
                    f'fill="{c[col_k]}" opacity="0.55"/>'
                )

    # Tiny festive dot accents along the lower bank edge
    dot_y = height - 6
    for dx in range(28, width - 20, 64):
        parts.append(
            f'<rect x="{dx}" y="{dot_y}" width="2" height="2" fill="{c["snow_alt"]}" opacity="0.65"/>'
        )
    return "".join(parts)


# ---------------------------------------------------------------------------
# Header builders (Wide & Narrow)
# ---------------------------------------------------------------------------

def build_header_wide(theme: str, p: dict[str, str]) -> str:
    c = _christmas_colors(theme, p)
    cmap = _sprite_cmap(c)
    W, H = 1000, 226
    FIELD_Y = 40
    STRIP_Y = 200
    FIELD_H = 160

    # Quiet twinkling sky stars strictly in top band / flanks
    stars_css, stars_svg = _pixel_stars([
        (48, 52, "gold", 2, 0.85),
        (118, 64, "snow", 2, 0.75),
        (240, 48, "snow_alt", 2, 0.65),
        (340, 56, "gold", 2, 0.70),
        (468, 46, "snow", 2, 0.60),
        (596, 52, "snow_alt", 2, 0.70),
        (718, 48, "gold", 2, 0.80),
        (860, 58, "snow", 2, 0.75),
        (942, 50, "gold", 2, 0.85),
        (968, 86, "snow", 2, 0.60),
        (26, 94, "snow_alt", 2, 0.60),
    ], c)

    # Falling snow strictly on left (x < 186) & right (x > 814) flanks
    snow_layers = [
        ("sn_s", 16.0, [
            (16, 12, 1, "snow", 0.55), (56, 68, 1, "snow_alt", 0.50),
            (108, 118, 1, "snow", 0.55), (156, 36, 1, "snow_alt", 0.50),
            (182, 146, 1, "snow", 0.45),
            (826, 26, 1, "snow", 0.50), (866, 88, 1, "snow_alt", 0.55),
            (912, 136, 1, "snow", 0.50), (956, 54, 1, "snow_alt", 0.55),
            (984, 108, 1, "snow", 0.50),
        ]),
        ("sn_m", 11.0, [
            (32, 40, 2, "snow", 0.78), (88, 132, 2, "snow_alt", 0.70),
            (142, 82, 2, "snow", 0.75),
            (844, 62, 2, "snow", 0.75), (900, 18, 2, "snow_alt", 0.70),
            (948, 124, 2, "snow", 0.78),
        ]),
        ("sn_l", 8.5, [
            (64, 20, 3, "snow", 0.90), (164, 110, 3, "snow_alt", 0.80),
            (880, 96, 3, "snow", 0.90), (968, 14, 3, "snow_alt", 0.80),
        ]),
    ]
    snow_css, snow_svg = _build_snow_layers(snow_layers, FIELD_H, FIELD_Y, c)

    # Small falling gifts strictly on the flanks
    gift_css, gift_svg = _build_falling_gifts([
        (40, "rg", "mini", 14.0, -3.5),
        (132, "gg", "mini", 17.5, -10.2),
        (856, "br", "mini", 15.5, -7.8),
        (932, "gr", "mini", 18.0, -1.9),
    ], FIELD_Y, FIELD_H, c)

    # Santa sleigh flying across the clear sky band y = 45..69 (well above name top y ≈ 78!)
    sleigh_svg = _render_sprite(SLEIGH_WIDE, cmap, x0=0, y0=45, px=2)
    trail_svg = (
        f'<rect class="trl" x="-10" y="61" width="4" height="2" fill="{c["gold"]}" opacity="0.75"/>'
        f'<rect class="trl2" x="-20" y="57" width="2" height="2" fill="{c["snow"]}" opacity="0.65"/>'
        f'<rect class="trl" x="-28" y="63" width="2" height="2" fill="{c["snow_alt"]}" opacity="0.65"/>'
    )
    # 18s cycle: straight smooth glide across 0% -> 58%, calm sky pause 58% -> 100%
    # Static resting position (for prefers-reduced-motion) shows sleigh peacefully on upper-left sky
    sleigh_css = (
        ".sleigh{transform:translateX(120px);"
        "animation:sleigh-fly 18.0s linear infinite;}"
        "@keyframes sleigh-fly{"
        "0%{transform:translateX(-140px);}"
        "58%{transform:translateX(1040px);}"
        "100%{transform:translateX(1040px);}"
        "}"
        ".trl{animation:twinkle 1.6s steps(2,end) infinite;}"
        ".trl2{animation:twinkle 2.1s steps(2,end) -0.8s infinite;}"
    )

    # Grounded pixel pine trees & gifts (flanks + tiny low gifts below subtitle y ≈ 150)
    scenery = "".join([
        # Left flank forest
        _render_sprite(TREE_LARGE, cmap, x0=22, y0=STRIP_Y - 40, px=2),
        _render_sprite(TREE_MED, cmap, x0=64, y0=STRIP_Y - 30, px=2),
        _render_sprite(TREE_LARGE, cmap, x0=102, y0=STRIP_Y - 40, px=2),
        _render_sprite(TREE_SMALL, cmap, x0=148, y0=STRIP_Y - 22, px=2),
        # Left flank gifts
        _render_sprite(_gift_sprite("rg", "big"), cmap, x0=48, y0=STRIP_Y - 16, px=2),
        _render_sprite(_gift_sprite("gg", "small"), cmap, x0=88, y0=STRIP_Y - 10, px=2),
        _render_sprite(_gift_sprite("br", "med"), cmap, x0=132, y0=STRIP_Y - 12, px=2),
        # Low calm gifts underneath subtitle area (top y >= 186, 36px below subtitle!)
        _render_sprite(_gift_sprite("gr", "small"), cmap, x0=276, y0=STRIP_Y - 10, px=2),
        _render_sprite(_gift_sprite("rg", "med"), cmap, x0=290, y0=STRIP_Y - 12, px=2),
        _render_sprite(_gift_sprite("gg", "med"), cmap, x0=704, y0=STRIP_Y - 12, px=2),
        _render_sprite(_gift_sprite("rb", "small"), cmap, x0=722, y0=STRIP_Y - 10, px=2),
        # Right flank forest
        _render_sprite(TREE_SMALL, cmap, x0=830, y0=STRIP_Y - 22, px=2),
        _render_sprite(TREE_LARGE, cmap, x0=866, y0=STRIP_Y - 40, px=2),
        _render_sprite(TREE_MED, cmap, x0=912, y0=STRIP_Y - 30, px=2),
        _render_sprite(TREE_LARGE, cmap, x0=948, y0=STRIP_Y - 40, px=2),
        # Right flank gifts
        _render_sprite(_gift_sprite("rg", "med"), cmap, x0=848, y0=STRIP_Y - 12, px=2),
        _render_sprite(_gift_sprite("br", "big"), cmap, x0=894, y0=STRIP_Y - 16, px=2),
        _render_sprite(_gift_sprite("gr", "small"), cmap, x0=936, y0=STRIP_Y - 10, px=2),
    ])

    ground_svg = _build_snow_ground(W, H, STRIP_Y, c)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Aryan Kumar Gupta — Software Engineer" shape-rendering="crispEdges">
<defs>
  <clipPath id="panel-clip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="{PANEL_RADIUS - 0.5}"/></clipPath>
  <clipPath id="field-clip"><rect x="1" y="{FIELD_Y}" width="{W - 2}" height="{FIELD_H}"/></clipPath>
</defs>
<style>
  text {{ font-family: {FONT_MONO}; shape-rendering: auto; }}
  {stars_css}
  {snow_css}
  {gift_css}
  {sleigh_css}
  .blink {{ animation: blink 1.2s steps(2, start) infinite; }}
  @keyframes blink {{ to {{ opacity: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{
    * {{ animation: none !important; }}
    .blink {{ opacity: 1 !important; }}
  }}
</style>
{_panel_rect(W, H, c)}
<g clip-path="url(#panel-clip)">
  <!-- Title bar -->
  <rect x="0" y="0" width="{W}" height="{FIELD_Y}" fill="{c["card"]}"/>
  <line x1="0" y1="{FIELD_Y}.5" x2="{W}" y2="{FIELD_Y}.5" stroke="{c["border"]}" stroke-width="1"/>
  <!-- Winter sky & animated layers -->
  <g clip-path="url(#field-clip)">
    {stars_svg}
    {snow_svg}
    {gift_svg}
    <g class="sleigh">{trail_svg}{sleigh_svg}</g>
  </g>
  <!-- Snowy ground strip + pixel trees & gifts -->
  {ground_svg}
  {scenery}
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
    c = _christmas_colors(theme, p)
    cmap = _sprite_cmap(c)
    W, H = 400, 178
    FIELD_Y = 32
    STRIP_Y = 152
    FIELD_H = 120

    stars_css, stars_svg = _pixel_stars([
        (24, 42, "gold", 2, 0.85),
        (110, 38, "snow", 2, 0.65),
        (268, 40, "snow_alt", 2, 0.70),
        (366, 44, "gold", 2, 0.85),
        (378, 72, "snow", 2, 0.55),
    ], c)

    # Flanks strictly outside [62, 338]
    snow_layers = [
        ("sn_s", 14.0, [
            (10, 18, 1, "snow", 0.55), (36, 76, 1, "snow_alt", 0.55),
            (54, 44, 1, "snow", 0.50),
            (346, 26, 1, "snow", 0.50), (368, 86, 1, "snow_alt", 0.55),
            (388, 52, 1, "snow", 0.55),
        ]),
        ("sn_m", 10.0, [
            (22, 54, 2, "snow", 0.80), (46, 102, 2, "snow_alt", 0.70),
            (356, 68, 2, "snow", 0.80), (378, 14, 2, "snow_alt", 0.70),
        ]),
        ("sn_l", 8.0, [
            (14, 92, 3, "snow", 0.88),
            (372, 100, 3, "snow", 0.88),
        ]),
    ]
    snow_css, snow_svg = _build_snow_layers(snow_layers, FIELD_H, FIELD_Y, c)

    gift_css, gift_svg = _build_falling_gifts([
        (28, "rg", "mini", 14.5, -4.0),
        (360, "gg", "mini", 16.5, -9.0),
    ], FIELD_Y, FIELD_H, c)

    # Sleigh flies in sky band y = 39..59 (clean 11px gap above name top y ≈ 70!)
    sleigh_svg = _render_sprite(SLEIGH_NARROW, cmap, x0=0, y0=39, px=2)
    trail_svg = (
        f'<rect class="trl" x="-8" y="51" width="4" height="2" fill="{c["gold"]}" opacity="0.75"/>'
        f'<rect class="trl2" x="-16" y="47" width="2" height="2" fill="{c["snow"]}" opacity="0.65"/>'
    )
    sleigh_css = (
        ".sleigh{transform:translateX(164px);"
        "animation:sleigh-fly 17.0s linear infinite;}"
        "@keyframes sleigh-fly{"
        "0%{transform:translateX(-92px);}"
        "58%{transform:translateX(424px);}"
        "100%{transform:translateX(424px);}"
        "}"
        ".trl{animation:twinkle 1.6s steps(2,end) infinite;}"
        ".trl2{animation:twinkle 2.1s steps(2,end) -0.8s infinite;}"
    )

    scenery = "".join([
        _render_sprite(TREE_MED, cmap, x0=10, y0=STRIP_Y - 30, px=2),
        _render_sprite(TREE_SMALL, cmap, x0=38, y0=STRIP_Y - 22, px=2),
        _render_sprite(_gift_sprite("rg", "small"), cmap, x0=58, y0=STRIP_Y - 10, px=2),
        _render_sprite(_gift_sprite("gg", "small"), cmap, x0=102, y0=STRIP_Y - 10, px=2),
        _render_sprite(_gift_sprite("br", "small"), cmap, x0=286, y0=STRIP_Y - 10, px=2),
        _render_sprite(_gift_sprite("gr", "small"), cmap, x0=326, y0=STRIP_Y - 10, px=2),
        _render_sprite(TREE_SMALL, cmap, x0=344, y0=STRIP_Y - 22, px=2),
        _render_sprite(TREE_MED, cmap, x0=368, y0=STRIP_Y - 30, px=2),
    ])

    ground_svg = _build_snow_ground(W, H, STRIP_Y, c)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Aryan Kumar Gupta — Software Engineer" shape-rendering="crispEdges">
<defs>
  <clipPath id="panel-clip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="{PANEL_RADIUS - 0.5}"/></clipPath>
  <clipPath id="field-clip"><rect x="1" y="{FIELD_Y}" width="{W - 2}" height="{FIELD_H}"/></clipPath>
</defs>
<style>
  text {{ font-family: {FONT_MONO}; shape-rendering: auto; }}
  {stars_css}
  {snow_css}
  {gift_css}
  {sleigh_css}
  .blink {{ animation: blink 1.2s steps(2, start) infinite; }}
  @keyframes blink {{ to {{ opacity: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{
    * {{ animation: none !important; }}
    .blink {{ opacity: 1 !important; }}
  }}
</style>
{_panel_rect(W, H, c)}
<g clip-path="url(#panel-clip)">
  <rect x="0" y="0" width="{W}" height="{FIELD_Y}" fill="{c["card"]}"/>
  <line x1="0" y1="{FIELD_Y}.5" x2="{W}" y2="{FIELD_Y}.5" stroke="{c["border"]}" stroke-width="1"/>
  <g clip-path="url(#field-clip)">
    {stars_svg}
    {snow_svg}
    {gift_svg}
    <g class="sleigh">{trail_svg}{sleigh_svg}</g>
  </g>
  {ground_svg}
  {scenery}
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
# Footer walking Santa synchronized CSS helper
# ---------------------------------------------------------------------------

def _build_walker_css(
    stop_x: int,
    start_x: int,
    end_x: int,
    gift_x: int,
    gift_drop_h: int,
    duration_s: float = 18.0,
) -> str:
    """Build synchronized CSS keyframes for Santa walk -> stop -> drop gift -> walk off.

    Default (static) transforms show Santa standing beside his dropped gift so
    ``prefers-reduced-motion: reduce`` renders a calm, complete Christmas frame.
    """
    # Build crisp alternating step segments strictly during walking intervals:
    # Walk in: 0% -> 36% (step toggle every 3%)
    # Stand & drop gift: 36% -> 62%
    # Walk out: 62% -> 94% (step toggle every 3%)
    # Gift fade out while Santa offscreen: 94% -> 100%
    def step_keyframes(active_parity: int) -> str:
        frames: list[str] = []
        # Walk in
        pcts = list(range(0, 36, 3))
        for i, pct in enumerate(pcts):
            val = 1 if (i % 2 == active_parity) else 0
            frames.append(f"{pct}%{{opacity:{val};}}")
        # Pause / stand
        frames.append("36%{opacity:0;}")
        frames.append("61.9%{opacity:0;}")
        # Walk out
        pcts_out = [62, 65, 68, 71, 74, 77, 80, 83, 86, 89, 92]
        for i, pct in enumerate(pcts_out):
            val = 1 if (i % 2 == active_parity) else 0
            frames.append(f"{pct}%{{opacity:{val};}}")
        frames.append("95%,100%{opacity:0;}")
        return "".join(frames)

    stand_kf = (
        "0%,35.9%{opacity:0;}"
        "36%,61.9%{opacity:1;}"
        "62%,100%{opacity:0;}"
    )
    walk_a_kf = step_keyframes(0)
    walk_b_kf = step_keyframes(1)

    return (
        f".walker{{transform:translateX({stop_x}px);"
        f"animation:swalk {duration_s:.1f}s linear infinite;}}"
        f"@keyframes swalk{{"
        f"0%{{transform:translateX({start_x}px);}}"
        f"36%,62%{{transform:translateX({stop_x}px);}}"
        f"94%,100%{{transform:translateX({end_x}px);}}"
        f"}}"
        f".pose-a{{opacity:0;animation:pa {duration_s:.1f}s steps(1,end) infinite;}}"
        f".pose-b{{opacity:0;animation:pb {duration_s:.1f}s steps(1,end) infinite;}}"
        f".pose-s{{opacity:1;animation:ps {duration_s:.1f}s steps(1,end) infinite;}}"
        f"@keyframes pa{{{walk_a_kf}}}"
        f"@keyframes pb{{{walk_b_kf}}}"
        f"@keyframes ps{{{stand_kf}}}"
        f".dgift{{opacity:1;transform:translate({gift_x}px,0px);"
        f"animation:dg {duration_s:.1f}s ease-out infinite;}}"
        f"@keyframes dg{{"
        f"0%,44%{{opacity:0;transform:translate({gift_x}px,-{gift_drop_h}px);}}"
        f"46%{{opacity:1;transform:translate({gift_x}px,-{gift_drop_h}px);}}"
        f"52%{{opacity:1;transform:translate({gift_x}px,0px);}}"
        f"54%{{opacity:1;transform:translate({gift_x}px,-2px);}}"
        f"56%,93%{{opacity:1;transform:translate({gift_x}px,0px);}}"
        f"99%,100%{{opacity:0;transform:translate({gift_x}px,0px);}}"
        f"}}"
        f".gspark{{opacity:0.85;"
        f"animation:gs {duration_s:.1f}s steps(2,end) infinite;}}"
        f"@keyframes gs{{"
        f"0%,51%{{opacity:0;}}"
        f"53%,60%{{opacity:0.95;}}"
        f"62%,100%{{opacity:0;}}"
        f"}}"
    )


# ---------------------------------------------------------------------------
# Footer builders (Wide & Narrow)
# ---------------------------------------------------------------------------

def build_footer_wide(theme: str, p: dict[str, str]) -> str:
    c = _christmas_colors(theme, p)
    cmap = _sprite_cmap(c)
    W, H = 1000, 120
    FIELD_Y = 0
    STRIP_Y = 96
    FIELD_H = 96

    stars_css, stars_svg = _pixel_stars([
        (78, 14, "gold", 2, 0.85),
        (192, 22, "snow", 2, 0.65),
        (364, 12, "snow_alt", 2, 0.60),
        (508, 16, "gold", 2, 0.75),
        (652, 12, "snow", 2, 0.65),
        (802, 20, "snow_alt", 2, 0.65),
        (920, 14, "gold", 2, 0.85),
    ], c)

    # Flanks strictly outside [336, 664] so "// thanks for visiting" stays calm & readable
    snow_layers = [
        ("sn_s", 14.0, [
            (18, 16, 1, "snow", 0.55), (84, 58, 1, "snow_alt", 0.55),
            (156, 30, 1, "snow", 0.50), (228, 72, 1, "snow_alt", 0.55),
            (304, 22, 1, "snow", 0.50),
            (694, 18, 1, "snow", 0.50), (766, 64, 1, "snow_alt", 0.55),
            (842, 34, 1, "snow", 0.50), (918, 78, 1, "snow_alt", 0.55),
            (974, 26, 1, "snow", 0.55),
        ]),
        ("sn_m", 10.0, [
            (48, 42, 2, "snow", 0.80), (190, 12, 2, "snow_alt", 0.70),
            (282, 62, 2, "snow", 0.75),
            (722, 48, 2, "snow", 0.75), (874, 16, 2, "snow_alt", 0.70),
            (954, 68, 2, "snow", 0.80),
        ]),
        ("sn_l", 7.5, [
            (120, 26, 3, "snow", 0.90),
            (804, 52, 3, "snow", 0.90),
        ]),
    ]
    snow_css, snow_svg = _build_snow_layers(snow_layers, FIELD_H, FIELD_Y, c)

    gift_css, gift_svg = _build_falling_gifts([
        (60, "rg", "mini", 13.0, -2.5),
        (248, "gg", "mini", 16.0, -8.5),
        (748, "br", "mini", 14.5, -5.0),
        (932, "gr", "mini", 17.0, -11.0),
    ], FIELD_Y, FIELD_H, c)

    # Scenery strictly outside the center drop zone [330, 670]
    scenery = "".join([
        _render_sprite(TREE_MED, cmap, x0=24, y0=STRIP_Y - 30, px=2),
        _render_sprite(TREE_SMALL, cmap, x0=84, y0=STRIP_Y - 22, px=2),
        _render_sprite(_gift_sprite("gg", "small"), cmap, x0=58, y0=STRIP_Y - 10, px=2),
        _render_sprite(TREE_MED, cmap, x0=182, y0=STRIP_Y - 30, px=2),
        _render_sprite(_gift_sprite("br", "med"), cmap, x0=216, y0=STRIP_Y - 12, px=2),
        _render_sprite(TREE_SMALL, cmap, x0=294, y0=STRIP_Y - 22, px=2),
        _render_sprite(TREE_SMALL, cmap, x0=688, y0=STRIP_Y - 22, px=2),
        _render_sprite(_gift_sprite("rg", "med"), cmap, x0=720, y0=STRIP_Y - 12, px=2),
        _render_sprite(TREE_MED, cmap, x0=792, y0=STRIP_Y - 30, px=2),
        _render_sprite(_gift_sprite("gr", "small"), cmap, x0=878, y0=STRIP_Y - 10, px=2),
        _render_sprite(TREE_SMALL, cmap, x0=896, y0=STRIP_Y - 22, px=2),
        _render_sprite(TREE_MED, cmap, x0=952, y0=STRIP_Y - 30, px=2),
    ])

    # Walking Santa (feet at STRIP_Y=96, top y=70 -> 12px clear gap below text!)
    santa_y = STRIP_Y - 26
    pose_a = _render_sprite(SANTA_WALK_WIDE_A, cmap, x0=0, y0=santa_y, px=2)
    pose_b = _render_sprite(SANTA_WALK_WIDE_B, cmap, x0=0, y0=santa_y, px=2)
    pose_s = _render_sprite(SANTA_STAND_WIDE, cmap, x0=0, y0=santa_y, px=2)
    dropped_gift = _render_sprite(_gift_sprite("rg", "med"), cmap, x0=0, y0=STRIP_Y - 12, px=2)
    gift_x = 500
    spark_svg = (
        f'<rect x="{gift_x + 6}" y="{STRIP_Y - 18}" width="2" height="2" fill="{c["gold"]}"/>'
        f'<rect x="{gift_x - 2}" y="{STRIP_Y - 14}" width="2" height="2" fill="{c["snow"]}"/>'
        f'<rect x="{gift_x + 14}" y="{STRIP_Y - 14}" width="2" height="2" fill="{c["gold"]}"/>'
    )
    walker_css = _build_walker_css(
        stop_x=470, start_x=-44, end_x=1024, gift_x=gift_x, gift_drop_h=10, duration_s=18.0
    )

    ground_svg = _build_snow_ground(W, H, STRIP_Y, c, flat_range=(326, 674))

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Thanks for visiting" shape-rendering="crispEdges">
<defs>
  <clipPath id="panel-clip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="{PANEL_RADIUS - 0.5}"/></clipPath>
  <clipPath id="field-clip"><rect x="1" y="1" width="{W - 2}" height="{FIELD_H - 1}"/></clipPath>
</defs>
<style>
  text {{ font-family: {FONT_MONO}; shape-rendering: auto; }}
  {stars_css}
  {snow_css}
  {gift_css}
  {walker_css}
  @media (prefers-reduced-motion: reduce) {{
    * {{ animation: none !important; }}
  }}
</style>
{_panel_rect(W, H, c)}
<g clip-path="url(#panel-clip)">
  <g clip-path="url(#field-clip)">
    {stars_svg}
    {snow_svg}
    {gift_svg}
  </g>
  {ground_svg}
  {scenery}
  <g class="dgift">{dropped_gift}</g>
  <g class="gspark">{spark_svg}</g>
  <g class="walker">
    <g class="pose-a">{pose_a}</g>
    <g class="pose-b">{pose_b}</g>
    <g class="pose-s">{pose_s}</g>
  </g>
</g>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="{PANEL_RADIUS}" fill="none" stroke="{c["border"]}" stroke-width="1"/>
<text x="500" y="54" font-size="16" fill="{c["text"]}" text-anchor="middle" font-weight="600"><tspan fill="{c["orange"]}">//</tspan> thanks for visiting</text>
</svg>
'''


def build_footer_narrow(theme: str, p: dict[str, str]) -> str:
    c = _christmas_colors(theme, p)
    cmap = _sprite_cmap(c)
    W, H = 400, 96
    FIELD_Y = 0
    STRIP_Y = 72
    FIELD_H = 72

    stars_css, stars_svg = _pixel_stars([
        (26, 12, "gold", 2, 0.85),
        (110, 10, "snow", 2, 0.65),
        (286, 12, "snow_alt", 2, 0.65),
        (372, 14, "gold", 2, 0.85),
    ], c)

    # Flanks strictly outside [78, 322]
    snow_layers = [
        ("sn_s", 13.0, [
            (14, 14, 1, "snow", 0.55), (44, 48, 1, "snow_alt", 0.55),
            (68, 28, 1, "snow", 0.50),
            (334, 20, 1, "snow", 0.50), (358, 52, 1, "snow_alt", 0.55),
            (384, 34, 1, "snow", 0.55),
        ]),
        ("sn_m", 9.5, [
            (28, 36, 2, "snow", 0.80),
            (366, 16, 2, "snow", 0.80),
        ]),
        ("sn_l", 7.5, [
            (54, 12, 3, "snow", 0.88),
            (342, 42, 3, "snow", 0.88),
        ]),
    ]
    snow_css, snow_svg = _build_snow_layers(snow_layers, FIELD_H, FIELD_Y, c)

    gift_css, gift_svg = _build_falling_gifts([
        (20, "rg", "mini", 14.0, -3.5),
        (372, "gg", "mini", 15.5, -8.0),
    ], FIELD_Y, FIELD_H, c)

    scenery = "".join([
        _render_sprite(TREE_SMALL, cmap, x0=10, y0=STRIP_Y - 22, px=2),
        _render_sprite(_gift_sprite("gg", "small"), cmap, x0=36, y0=STRIP_Y - 10, px=2),
        _render_sprite(_gift_sprite("br", "small"), cmap, x0=352, y0=STRIP_Y - 10, px=2),
        _render_sprite(TREE_SMALL, cmap, x0=372, y0=STRIP_Y - 22, px=2),
    ])

    # Walking Santa (feet at STRIP_Y=72, top y=52 -> 6px clear gap below text y ≈ 46!)
    santa_y = STRIP_Y - 20
    pose_a = _render_sprite(SANTA_WALK_NARROW_A, cmap, x0=0, y0=santa_y, px=2)
    pose_b = _render_sprite(SANTA_WALK_NARROW_B, cmap, x0=0, y0=santa_y, px=2)
    pose_s = _render_sprite(SANTA_STAND_NARROW, cmap, x0=0, y0=santa_y, px=2)
    dropped_gift = _render_sprite(_gift_sprite("rg", "small"), cmap, x0=0, y0=STRIP_Y - 10, px=2)
    gift_x = 198
    spark_svg = (
        f'<rect x="{gift_x + 4}" y="{STRIP_Y - 15}" width="2" height="2" fill="{c["gold"]}"/>'
        f'<rect x="{gift_x - 2}" y="{STRIP_Y - 12}" width="2" height="2" fill="{c["snow"]}"/>'
    )
    walker_css = _build_walker_css(
        stop_x=178, start_x=-34, end_x=420, gift_x=gift_x, gift_drop_h=8, duration_s=18.0
    )

    ground_svg = _build_snow_ground(W, H, STRIP_Y, c, flat_range=(70, 330))

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Thanks for visiting" shape-rendering="crispEdges">
<defs>
  <clipPath id="panel-clip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="{PANEL_RADIUS - 0.5}"/></clipPath>
  <clipPath id="field-clip"><rect x="1" y="1" width="{W - 2}" height="{FIELD_H - 1}"/></clipPath>
</defs>
<style>
  text {{ font-family: {FONT_MONO}; shape-rendering: auto; }}
  {stars_css}
  {snow_css}
  {gift_css}
  {walker_css}
  @media (prefers-reduced-motion: reduce) {{
    * {{ animation: none !important; }}
  }}
</style>
{_panel_rect(W, H, c)}
<g clip-path="url(#panel-clip)">
  <g clip-path="url(#field-clip)">
    {stars_svg}
    {snow_svg}
    {gift_svg}
  </g>
  {ground_svg}
  {scenery}
  <g class="dgift">{dropped_gift}</g>
  <g class="gspark">{spark_svg}</g>
  <g class="walker">
    <g class="pose-a">{pose_a}</g>
    <g class="pose-b">{pose_b}</g>
    <g class="pose-s">{pose_s}</g>
  </g>
</g>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="{PANEL_RADIUS}" fill="none" stroke="{c["border"]}" stroke-width="1"/>
<text x="200" y="42" font-size="14" fill="{c["text"]}" text-anchor="middle" font-weight="600"><tspan fill="{c["orange"]}">//</tspan> thanks for visiting</text>
</svg>
'''
