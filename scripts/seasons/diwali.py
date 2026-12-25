"""Diwali festival retro pixel-art season for header and footer SVGs.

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
# Semantic Diwali palettes strictly derived from Flexoki
# ---------------------------------------------------------------------------

def _diwali_colors(theme: str, p: dict[str, str]) -> dict[str, str]:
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
            # Brighter Flexoki dark accents
            "red": p["red"],                   # #D14D41
            "orange": p["orange"],             # #DA702C
            "yellow": p["yellow"],             # #D0A215
            "green": p["green"],               # #879A39
            "cyan": p["cyan"],                 # #3AA99F
            "blue": p["blue"],                 # #4385BE
            "purple": p["purple"],             # #8B7EC8
            "magenta": p["magenta"],           # #CE5D97
            # Architecture & sprites (strictly Flexoki)
            "house": "#282726",
            "house_roof": "#403E3C",
            "house_win": "#D0A215",
            "clay": "#BC5215",
            "clay_dk": "#6F6E69",
            "flame_in": "#D0A215",
            "flame_out": "#DA702C",
            "kurta": "#D14D41",
            "kurta_sh": "#AF3029",
            "hair": "#343331",
            "skin": "#DA702C",
            "pants": "#CECDC3",
            "shoe": "#575653",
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
        # Darker Flexoki light accents (high contrast on cream)
        "red": p["red"],                       # #AF3029
        "orange": p["orange"],                 # #BC5215
        "yellow": p["yellow"],                 # #AD8301
        "green": p["green"],                   # #66800B
        "cyan": p["cyan"],                     # #24837B
        "blue": p["blue"],                     # #205EA6
        "purple": p["purple"],                 # #5E409D
        "magenta": p["magenta"],               # #A02F6F
        # Architecture & sprites (strictly Flexoki)
        "house": "#DAD8CE",
        "house_roof": "#6F6E69",
        "house_win": "#AD8301",
        "clay": "#BC5215",
        "clay_dk": "#6F6E69",
        "flame_in": "#AD8301",
        "flame_out": "#BC5215",
        "kurta": "#AF3029",
        "kurta_sh": "#A02F6F",
        "hair": "#1C1B1A",
        "skin": "#BC5215",
        "pants": "#403E3C",
        "shoe": "#282726",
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
        "K": c["pants"],
        "f": c["shoe"],
        "T": c["clay"],
        "t": c["clay_dk"],
        "U": c["house"],
        "u": c["house_roof"],
        "I": c["house_win"],
        "L": c["flame_in"],
        "F": c["flame_out"],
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
    seq = [c["yellow"], c["orange"], c["red"], c["magenta"], c["yellow"]]
    start_x = width - 16 - count * 12
    return "".join(
        f'<rect x="{start_x + i * 12}" y="{y}" width="6" height="6" fill="{seq[i % len(seq)]}"/>'
        for i in range(count)
    )


# ---------------------------------------------------------------------------
# Diwali Pixel-Art Sprites
# ---------------------------------------------------------------------------

# Hanging Kandil (star paper lantern) — 9 x 16 -> 18 x 32 px
def _lantern_sprite(body_a: str, body_b: str, trim: str) -> list[str]:
    return [
        "....t....",
        "....t....",
        "....t....",
        "...YYY...",
        "..Y" + body_a + body_b + body_a + "Y..",
        ".Y" + body_a + body_b + trim + body_b + body_a + "Y.",
        "Y" + body_a + body_b + trim + "L" + trim + body_b + body_a + "Y",
        ".Y" + body_a + body_b + trim + body_b + body_a + "Y.",
        "..Y" + body_a + body_b + body_a + "Y..",
        "...YYY...",
        "..O.O.O..",
        "..O.Y.O..",
        "..t.O.t..",
        "....O....",
        "....Y....",
        "....t....",
    ]


# Compact narrow Kandil — 7 x 12 -> 14 x 24 px
def _lantern_narrow(body_a: str, body_b: str) -> list[str]:
    return [
        "...t...",
        "...t...",
        "..YYY..",
        ".Y" + body_a + body_b + body_a + "Y.",
        "Y" + body_a + body_b + "L" + body_b + body_a + "Y",
        ".Y" + body_a + body_b + body_a + "Y.",
        "..YYY..",
        ".O.O.O.",
        ".t.Y.t.",
        "...O...",
        "...t...",
        ".......",
    ]


# Clay diya base (wide: 7 x 3 -> 14 x 6 px)
DIYA_BASE_WIDE = [
    ".TTTTT.",
    "TTtTtTT",
    ".ttttt.",
]

# Diya flame (3 x 4 -> 6 x 8 px)
DIYA_FLAME_WIDE = [
    ".L.",
    "FLF",
    "FOF",
    ".O.",
]

# Compact diya base (narrow: 5 x 3 -> 10 x 6 px)
DIYA_BASE_NARROW = [
    "TTTTT",
    ".TtT.",
    "..t..",
]

# House silhouettes with lit windows (wide)
HOUSE_TALL = [
    "......uu......",
    ".....uuuu.....",
    "....uuuuuu....",
    "...uuuuuuuu...",
    "..uuuuuuuuuu..",
    ".uuuuuuuuuuuu.",
    "uuuuuuuuuuuuuu",
    ".UUUUUUUUUUUU.",
    ".UUIIUUUUIIUU.",
    ".UUIIUUUUIIUU.",
    ".UUUUUUUUUUUU.",
    ".UUUUuuuuUUUU.",
    ".UUUUuIIuUUUU.",
    ".UUUUuIIuUUUU.",
    ".UUUUuIIuUUUU.",
]

HOUSE_WIDE = [
    "........u.........",
    "..uuuuuuuuuuuuuu..",
    ".uuuuuuuuuuuuuuuu.",
    "uuuuuuuuuuuuuuuuuu",
    ".UUUUUUUUUUUUUUUU.",
    ".UUIIUUUIIUUUIIUU.",
    ".UUIIUUUIIUUUIIUU.",
    ".UUUUUUUUUUUUUUUU.",
    ".UUUUUUuuuuUUUUUU.",
    ".UUUUUUuIIuUUUUUU.",
    ".UUUUUUuIIuUUUUUU.",
]

# Mini house for narrow header
HOUSE_NARROW = [
    "....uu....",
    "...uuuu...",
    "..uuuuuu..",
    ".uuuuuuuu.",
    "uuuuuuuuuu",
    ".UUUUUUUU.",
    ".UIIUUIIU.",
    ".UUUUUUUU.",
    ".UUUuuUUU.",
    ".UUUuIuUU.",
]

# Rangoli lotus/diamond pattern (wide footer: 11 x 9 -> 22 x 18 px)
RANGOLI_WIDE = [
    ".....Y.....",
    "...M.O.M...",
    "..C.MYM.C..",
    ".P.GYYYGP..",
    "YOMCYCYCMOY",
    ".P.GYYYGP..",
    "..C.MYM.C..",
    "...M.O.M...",
    ".....Y.....",
]

# Compact rangoli (narrow footer: 7 x 7 -> 14 x 14 px)
RANGOLI_NARROW = [
    "...Y...",
    "..MOM..",
    ".CMYMC.",
    "YOCYCOY",
    ".CMYMC.",
    "..MOM..",
    "...Y...",
]

# Anar (conical fountain cracker) — 7 x 7 -> 14 x 14 px
ANAR_BODY = [
    "...Y...",
    "..ORO..",
    "..MYM..",
    ".GRORG.",
    ".CYOYC.",
    "PMRYRMP",
    "ttttttt",
]

# Chakri (ground spinning wheel cracker) — 9 x 4 -> 18 x 8 px (2 spin frames)
CHAKRI_A = [
    "..YOGOM..",
    ".O.GRG.O.",
    "Y.R.L.R.Y",
    "..tTtTt..",
]

CHAKRI_B = [
    "..MOGOY..",
    ".G.ORO.G.",
    "M.Y.L.Y.M",
    "..tTtTt..",
]

# Character walking & lighting diyas (12 x 14 -> 24 x 28 px)
LIGHTER_WALK_A = [
    "...HHHHH....",
    "..HHHHHHH...",
    "..HSSSSSH...",
    "..HSHSSH....",
    "...SSSS.....",
    "..WWWWWW....",
    ".WWWWWWWS...",
    ".wWWWWWW.O..",
    "..WWYWWW.L..",
    "..KKKKK.....",
    ".KK...KK....",
    "KK.....KK...",
    "ff.....ff...",
    "............",
]

LIGHTER_WALK_B = [
    "...HHHHH....",
    "..HHHHHHH...",
    "..HSSSSSH...",
    "..HSHSSH....",
    "...SSSS.....",
    "..WWWWWW....",
    ".WWWWWWWS...",
    ".wWWWWWW.O..",
    "..WWYWWW.L..",
    "..KKKKK.....",
    "..KK.KK.....",
    "..KK.KK.....",
    "..ff.ff.....",
    "............",
]

LIGHTER_STAND = [
    "...HHHHH....",
    "..HHHHHHH...",
    "..HSSSSSH...",
    "..HSHSSH....",
    "...SSSS.....",
    "..WWWWWW....",
    ".wWWWWWWS...",
    "..WWYWWW.OY.",
    "..WWWWWW..L.",
    "..KKKKK.....",
    "..KK.KK.....",
    "..KK.KK.....",
    "..ff.ff.....",
    "............",
]

# Narrow lighter character (9 x 11 -> 18 x 22 px)
N_LIGHTER_A = [
    "..HHHH...",
    ".HSSSSH..",
    ".HSHSH...",
    "..SSS....",
    ".WWWWW...",
    ".wWWWWS..",
    "..WYW.L..",
    ".KKKKK...",
    ".K...K...",
    ".ff.ff...",
    ".........",
]

N_LIGHTER_B = [
    "..HHHH...",
    ".HSSSSH..",
    ".HSHSH...",
    "..SSS....",
    ".WWWWW...",
    ".wWWWWS..",
    "..WYW.L..",
    ".KKKKK...",
    "..K.K....",
    "..ff.ff.." if False else "..f.f....",
    ".........",
]


# ---------------------------------------------------------------------------
# Reusable Diwali visual layers
# ---------------------------------------------------------------------------

def _pixel_glow(cx: int, cy: int, col: str, r: int = 8, op: float = 0.16) -> str:
    """Soft stepped pixel diamond halo (replaces harsh boxy rectangle halos)."""
    return (
        f'<rect x="{cx - r}" y="{cy - r // 2}" width="{r * 2}" height="{r}" fill="{col}" opacity="{op * 0.65:.2f}"/>'
        f'<rect x="{cx - r // 2}" y="{cy - r}" width="{r}" height="{r * 2}" fill="{col}" opacity="{op * 0.65:.2f}"/>'
        f'<rect x="{cx - r // 2}" y="{cy - r // 2}" width="{r}" height="{r}" fill="{col}" opacity="{op:.2f}"/>'
    )


def _build_toran(
    width: int,
    top_y: int,
    c: dict[str, str],
    step: int = 20,
    edge_only: tuple[int, int] | None = None,
) -> str:
    """Mango leaf & marigold toran draped along the top edge beneath title bar."""
    parts: list[str] = [
        f'<rect x="0" y="{top_y}" width="{width}" height="2" fill="{c["green"]}"/>',
    ]
    marigold = [c["orange"], c["yellow"], c["red"], c["orange"]]
    idx = 0
    for x in range(4, width - 8, step):
        if edge_only and edge_only[0] < x < edge_only[1]:
            continue
        # Scalloped droop deeper near sides
        dist_edge = min(x, width - x)
        droop = 6 if dist_edge < width * 0.2 else 2
        mcol = marigold[idx % len(marigold)]
        idx += 1
        # Green mango leaf pointing down
        parts.append(
            f'<rect x="{x}" y="{top_y + 2}" width="6" height="{4 + droop}" fill="{c["green"]}"/>'
            f'<rect x="{x + 2}" y="{top_y + 6 + droop}" width="2" height="2" fill="{c["green"]}"/>'
        )
        # Marigold blossom beside it
        parts.append(
            f'<rect x="{x + 9}" y="{top_y + 2}" width="6" height="4" fill="{mcol}"/>'
            f'<rect x="{x + 11}" y="{top_y + 6}" width="2" height="2" fill="{c["yellow"]}"/>'
        )
    return "".join(parts)


def _build_string_lights(
    points: list[tuple[int, int]],
    c: dict[str, str],
) -> tuple[str, str]:
    """Warm fairy lights along house roofs with gentle non-flashing shimmer."""
    css = (
        ".sl1{animation:slp 4.2s ease-in-out infinite;}"
        ".sl2{animation:slp 4.8s ease-in-out -1.8s infinite;}"
        ".sl3{animation:slp 5.4s ease-in-out -3.1s infinite;}"
        "@keyframes slp{0%,100%{opacity:0.95;}50%{opacity:0.42;}}"
    )
    cols = [c["yellow"], c["orange"], c["red"], c["cyan"]]
    classes = ("sl1", "sl2", "sl3")
    parts = []
    for i, (lx, ly) in enumerate(points):
        parts.append(
            f'<rect class="{classes[i % 3]}" x="{lx}" y="{ly}" width="4" height="4" fill="{cols[i % 4]}"/>'
        )
    return css, "".join(parts)


def _build_firework(
    fw_id: str,
    cx: int,
    cy: int,
    launch_y: int,
    col_a: str,
    col_b: str,
    t_launch: float,
    t_burst: float,
    radius: int = 20,
    static_visible: bool = False,
) -> tuple[str, str]:
    """Rocket rises cleanly from ``launch_y`` to ``cy`` and bursts into crisp pixel rays."""
    t_end = min(99.0, t_burst + 32.0)
    t_peak = min(98.0, t_burst + 6.0)
    t_fade = min(98.5, t_burst + 24.0)

    # Burst ring: inner cross + diagonal + outer sparkles
    r1 = max(4, radius // 2)
    r2 = radius
    rd = int(round(radius * 0.72 / 2.0) * 2)
    burst_pts = [
        # Center bright core
        (-2, -2, col_b, 4),
        # Inner ring
        (0, -r1, col_a, 4), (0, r1 - 2, col_a, 4),
        (-r1, 0, col_a, 4), (r1 - 2, 0, col_a, 4),
        (-r1 + 2, -r1 + 2, col_b, 2), (r1 - 2, -r1 + 2, col_b, 2),
        (-r1 + 2, r1 - 2, col_b, 2), (r1 - 2, r1 - 2, col_b, 2),
        # Outer rays
        (0, -r2, col_b, 4), (0, r2 - 2, col_b, 4),
        (-r2, 0, col_b, 4), (r2 - 2, 0, col_b, 4),
        (-rd, -rd, col_a, 4), (rd - 2, -rd, col_a, 4),
        (-rd, rd - 2, col_a, 4), (rd - 2, rd - 2, col_a, 4),
        # Outer delicate sparks
        (-2, -r2 - 6, col_a, 2), (2, r2 + 4, col_a, 2),
        (-r2 - 6, -2, col_a, 2), (r2 + 4, 2, col_a, 2),
    ]
    burst_rects = "".join(
        f'<rect x="{cx + ox}" y="{cy + oy}" width="{sz}" height="{sz}" fill="{col}"/>'
        for ox, oy, col, sz in burst_pts
    )
    burst_svg = (
        f'{_pixel_glow(cx, cy, col_a, r=max(6, r1 + 2), op=0.14)}'
        f"{burst_rects}"
    )

    rocket_svg = (
        f'<rect x="{cx - 1}" y="0" width="2" height="6" fill="{col_b}"/>'
        f'<rect x="{cx - 1}" y="6" width="2" height="6" fill="{col_a}" opacity="0.72"/>'
        f'<rect x="{cx - 1}" y="12" width="2" height="4" fill="{col_a}" opacity="0.35"/>'
    )

    static_op = "0.92" if static_visible else "0"
    css = (
        f".{fw_id}_r{{opacity:0;transform:translateY({cy}px);"
        f"animation:{fw_id}_rk {LOOP_S:.1f}s linear infinite;}}"
        f"@keyframes {fw_id}_rk{{"
        f"0%,{max(0.1, t_launch - 0.5):.1f}%{{opacity:0;transform:translateY({launch_y}px);}}"
        f"{t_launch:.1f}%{{opacity:1;transform:translateY({launch_y}px);}}"
        f"{max(t_launch + 0.5, t_burst - 0.4):.1f}%{{opacity:1;transform:translateY({cy}px);}}"
        f"{t_burst:.1f}%,100%{{opacity:0;transform:translateY({cy}px);}}"
        f"}}"
        f".{fw_id}_b{{opacity:{static_op};transform-origin:{cx}px {cy}px;"
        f"animation:{fw_id}_bk {LOOP_S:.1f}s ease-out infinite;}}"
        f"@keyframes {fw_id}_bk{{"
        f"0%,{max(0.1, t_burst - 0.2):.1f}%{{opacity:0;transform:scale(0.35);}}"
        f"{t_burst:.1f}%{{opacity:1;transform:scale(0.75);}}"
        f"{t_peak:.1f}%{{opacity:1;transform:scale(1.0);}}"
        f"{t_fade:.1f}%{{opacity:0.45;transform:scale(1.08);}}"
        f"{t_end:.1f}%,100%{{opacity:0;transform:scale(1.1);}}"
        f"}}"
    )
    return css, f'<g class="{fw_id}_r">{rocket_svg}</g><g class="{fw_id}_b">{burst_svg}</g>'


def _build_stars(stars: list[tuple[int, int, str, int]], c: dict[str, str]) -> tuple[str, str]:
    css = (
        ".dst1{animation:dtw 4.8s steps(2,end) infinite;}"
        ".dst2{animation:dtw 6.0s steps(2,end) -2.2s infinite;}"
        "@keyframes dtw{0%,100%{opacity:0.85;}50%{opacity:0.25;}}"
    )
    parts = [
        f'<rect class="dst{(i % 2) + 1}" x="{x}" y="{y}" width="{sz}" height="{sz}" fill="{c[col_k]}" opacity="0.72"/>'
        for i, (x, y, col_k, sz) in enumerate(stars)
    ]
    return css, "".join(parts)


def _build_diwali_ground(width: int, height: int, strip_y: int, c: dict[str, str]) -> str:
    strip_h = height - strip_y
    parts = [
        f'<rect x="0" y="{strip_y}" width="{width}" height="{strip_h}" fill="{c["card"]}"/>',
        f'<rect x="0" y="{strip_y}" width="{width}" height="2" fill="{c["yellow"]}" opacity="0.75"/>',
        f'<rect x="0" y="{strip_y + 2}" width="{width}" height="2" fill="{c["orange"]}" opacity="0.55"/>',
        f'<rect x="0" y="{strip_y + 4}" width="{width}" height="2" fill="{c["border"]}"/>',
    ]
    # Subtle warm brick / stone accents inside lower ground band
    for i, dx in enumerate(range(12, width - 12, 44)):
        col = c["orange"] if i % 2 == 0 else c["yellow"]
        parts.append(f'<rect x="{dx}" y="{strip_y + 12}" width="6" height="2" fill="{col}" opacity="0.45"/>')
        parts.append(f'<rect x="{dx + 18}" y="{strip_y + 18}" width="4" height="2" fill="{c["border_active"]}" opacity="0.65"/>')
    return "".join(parts)


# ---------------------------------------------------------------------------
# Header builders (Wide & Narrow)
# ---------------------------------------------------------------------------

def build_header_wide(theme: str, p: dict[str, str]) -> str:
    c = _diwali_colors(theme, p)
    cmap = _sprite_cmap(c)
    W, H = 1000, 226
    FIELD_Y = 40
    STRIP_Y = 200
    FIELD_H = 160

    stars_css, stars_svg = _build_stars([
        (140, 62, "yellow", 2), (240, 56, "orange", 2),
        (360, 52, "yellow", 2), (496, 54, "cyan", 2),
        (640, 52, "yellow", 2), (760, 58, "orange", 2),
        (860, 64, "yellow", 2), (168, 128, "yellow", 2),
        (830, 120, "yellow", 2),
    ], c)

    toran_svg = _build_toran(W, FIELD_Y, c, step=22)

    # Hanging lanterns (kandils) at top edges with soft warm glow + gentle sway
    lantern_css = (
        ".ln_a{animation:lsway 6.0s ease-in-out infinite;}"
        ".ln_b{animation:lsway 6.0s ease-in-out -3.0s infinite;}"
        "@keyframes lsway{0%,100%{transform:translateX(-1px);}50%{transform:translateX(1px);}}"
    )
    lanterns_svg = "".join([
        # Left edge pair (hanging cleanly from top border below toran)
        f'<g class="ln_a">'
        f'<rect x="33" y="40" width="2" height="12" fill="{c["clay_dk"]}"/>'
        f'{_pixel_glow(34, 65, c["yellow"], r=10, op=0.16)}'
        f'{_render_sprite(_lantern_sprite("M", "O", "C"), cmap, x0=25, y0=52, px=2)}'
        f'</g>',
        f'<g class="ln_b">'
        f'<rect x="88" y="40" width="2" height="16" fill="{c["clay_dk"]}"/>'
        f'{_pixel_glow(89, 69, c["orange"], r=9, op=0.15)}'
        f'{_render_sprite(_lantern_sprite("P", "R", "Y"), cmap, x0=80, y0=56, px=2)}'
        f'</g>',
        # Right edge pair
        f'<g class="ln_b">'
        f'<rect x="910" y="40" width="2" height="16" fill="{c["clay_dk"]}"/>'
        f'{_pixel_glow(911, 69, c["orange"], r=9, op=0.15)}'
        f'{_render_sprite(_lantern_sprite("C", "B", "Y"), cmap, x0=902, y0=56, px=2)}'
        f'</g>',
        f'<g class="ln_a">'
        f'<rect x="965" y="40" width="2" height="12" fill="{c["clay_dk"]}"/>'
        f'{_pixel_glow(966, 65, c["yellow"], r=10, op=0.16)}'
        f'{_render_sprite(_lantern_sprite("R", "M", "Y"), cmap, x0=957, y0=52, px=2)}'
        f'</g>',
    ])

    # Staggered fireworks (1-2 visible at a time, flanks & high sky only — never over text!)
    fw1_css, fw1_svg = _build_firework(
        "fw1", 178, 92, 188, c["yellow"], c["orange"], 6.0, 16.0, radius=22, static_visible=True,
    )
    fw2_css, fw2_svg = _build_firework(
        "fw2", 822, 86, 188, c["magenta"], c["cyan"], 14.0, 26.0, radius=22, static_visible=True,
    )
    fw3_css, fw3_svg = _build_firework(
        "fw3", 282, 66, 190, c["blue"], c["yellow"], 48.0, 58.0, radius=16, static_visible=False,
    )
    fw4_css, fw4_svg = _build_firework(
        "fw4", 718, 66, 190, c["orange"], c["red"], 64.0, 74.0, radius=16, static_visible=False,
    )

    # Small house silhouettes with string lights on left & right flanks
    houses_svg = "".join([
        _render_sprite(HOUSE_TALL, cmap, x0=16, y0=STRIP_Y - 30, px=2),
        _render_sprite(HOUSE_WIDE, cmap, x0=48, y0=STRIP_Y - 22, px=2),
        _render_sprite(HOUSE_TALL, cmap, x0=90, y0=STRIP_Y - 30, px=2),
        _render_sprite(HOUSE_TALL, cmap, x0=882, y0=STRIP_Y - 30, px=2),
        _render_sprite(HOUSE_WIDE, cmap, x0=914, y0=STRIP_Y - 22, px=2),
        _render_sprite(HOUSE_TALL, cmap, x0=954, y0=STRIP_Y - 30, px=2),
    ])
    light_pts = [
        # Left rooftops string lights
        (16, 182), (24, 180), (32, 180), (40, 182),
        (50, 180), (58, 182), (66, 180), (74, 182),
        (90, 182), (98, 180), (106, 180), (114, 182),
        # Right rooftops string lights
        (882, 182), (890, 180), (898, 180), (906, 182),
        (916, 180), (924, 182), (932, 180), (940, 182),
        (954, 182), (962, 180), (970, 180), (978, 182),
    ]
    sl_css, sl_svg = _build_string_lights(light_pts, c)

    # Row of glowing diyas along the ground horizon
    flame_css = (
        ".dfl_a{animation:dflk 1.8s steps(2,end) infinite;}"
        ".dfl_b{animation:dflk 2.2s steps(2,end) -0.9s infinite;}"
        "@keyframes dflk{0%,100%{transform:translateY(0px);opacity:1;}50%{transform:translateY(-1px);opacity:0.86;}}"
    )
    diya_xs = [152, 198, 250, 306, 364, 422, 480, 538, 596, 654, 712, 768, 822, 858]
    diyas_parts = []
    for i, dx in enumerate(diya_xs):
        fcls = "dfl_a" if i % 2 == 0 else "dfl_b"
        diyas_parts.append(
            f'{_pixel_glow(dx + 7, STRIP_Y - 11, c["yellow"], r=8, op=0.18)}'
            f'{_render_sprite(DIYA_BASE_WIDE, cmap, x0=dx, y0=STRIP_Y - 6, px=2)}'
            f'<g class="{fcls}">{_render_sprite(DIYA_FLAME_WIDE, cmap, x0=dx + 4, y0=STRIP_Y - 14, px=2)}</g>'
        )
    diyas_svg = "".join(diyas_parts)

    ground_svg = _build_diwali_ground(W, H, STRIP_Y, c)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Aryan Kumar Gupta — Software Engineer" shape-rendering="crispEdges">
<defs>
  <clipPath id="panel-clip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="{PANEL_RADIUS - 0.5}"/></clipPath>
  <clipPath id="field-clip"><rect x="1" y="{FIELD_Y}" width="{W - 2}" height="{FIELD_H}"/></clipPath>
</defs>
<style>
  text {{ font-family: {FONT_MONO}; shape-rendering: auto; }}
  {stars_css}
  {lantern_css}
  {fw1_css}
  {fw2_css}
  {fw3_css}
  {fw4_css}
  {sl_css}
  {flame_css}
  .blink {{ animation: blink 1.2s steps(2, start) infinite; }}
  @keyframes blink {{ to {{ opacity: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{
    * {{ animation: none !important; }}
    .blink {{ opacity: 1 !important; }}
    .fw1_r, .fw2_r, .fw3_r, .fw4_r {{ opacity: 0 !important; }}
    .fw1_b, .fw2_b {{ opacity: 0.92 !important; transform: scale(1) !important; }}
  }}
</style>
{_panel_rect(W, H, c)}
<g clip-path="url(#panel-clip)">
  <!-- Title bar -->
  <rect x="0" y="0" width="{W}" height="{FIELD_Y}" fill="{c["card"]}"/>
  <line x1="0" y1="{FIELD_Y}.5" x2="{W}" y2="{FIELD_Y}.5" stroke="{c["border"]}" stroke-width="1"/>
  <!-- Festive night/cream sky & fireworks -->
  <g clip-path="url(#field-clip)">
    {stars_svg}
    {fw1_svg}
    {fw2_svg}
    {fw3_svg}
    {fw4_svg}
    {toran_svg}
    {lanterns_svg}
  </g>
  <!-- Ground, houses with string lights, and glowing diyas -->
  {ground_svg}
  {houses_svg}
  {sl_svg}
  {diyas_svg}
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
    c = _diwali_colors(theme, p)
    cmap = _sprite_cmap(c)
    W, H = 400, 178
    FIELD_Y = 32
    STRIP_Y = 152
    FIELD_H = 120

    stars_css, stars_svg = _build_stars([
        (76, 48, "yellow", 2), (200, 44, "orange", 2),
        (320, 48, "yellow", 2),
    ], c)
    toran_svg = _build_toran(W, FIELD_Y, c, step=20)

    lantern_css = (
        ".ln_a{animation:lsway 6.0s ease-in-out infinite;}"
        ".ln_b{animation:lsway 6.0s ease-in-out -3.0s infinite;}"
        "@keyframes lsway{0%,100%{transform:translateX(-1px);}50%{transform:translateX(1px);}}"
    )
    lanterns_svg = "".join([
        f'<g class="ln_a">'
        f'<rect x="18" y="32" width="2" height="10" fill="{c["clay_dk"]}"/>'
        f'{_pixel_glow(19, 51, c["yellow"], r=8, op=0.16)}'
        f'{_render_sprite(_lantern_narrow("M", "O"), cmap, x0=12, y0=42, px=2)}'
        f'</g>',
        f'<g class="ln_b">'
        f'<rect x="380" y="32" width="2" height="10" fill="{c["clay_dk"]}"/>'
        f'{_pixel_glow(381, 51, c["yellow"], r=8, op=0.16)}'
        f'{_render_sprite(_lantern_narrow("C", "B"), cmap, x0=374, y0=42, px=2)}'
        f'</g>',
    ])

    fw1_css, fw1_svg = _build_firework(
        "nfw1", 46, 78, 144, c["yellow"], c["orange"], 8.0, 18.0, radius=14, static_visible=True,
    )
    fw2_css, fw2_svg = _build_firework(
        "nfw2", 354, 78, 144, c["magenta"], c["cyan"], 18.0, 28.0, radius=14, static_visible=True,
    )

    houses_svg = "".join([
        _render_sprite(HOUSE_NARROW, cmap, x0=8, y0=STRIP_Y - 20, px=2),
        _render_sprite(HOUSE_NARROW, cmap, x0=372, y0=STRIP_Y - 20, px=2),
    ])
    sl_css, sl_svg = _build_string_lights([
        (10, 140), (18, 138), (24, 140),
        (374, 140), (382, 138), (388, 140),
    ], c)

    flame_css = (
        ".dfl_a{animation:dflk 1.8s steps(2,end) infinite;}"
        ".dfl_b{animation:dflk 2.2s steps(2,end) -0.9s infinite;}"
        "@keyframes dflk{0%,100%{transform:translateY(0px);opacity:1;}50%{transform:translateY(-1px);opacity:0.86;}}"
    )
    diya_xs = [64, 114, 164, 214, 264, 314]
    diyas_svg = "".join(
        f'{_pixel_glow(dx + 5, STRIP_Y - 11, c["yellow"], r=7, op=0.18)}'
        f'{_render_sprite(DIYA_BASE_NARROW, cmap, x0=dx, y0=STRIP_Y - 6, px=2)}'
        f'<g class="{"dfl_a" if i % 2 == 0 else "dfl_b"}">'
        f'{_render_sprite(DIYA_FLAME_WIDE, cmap, x0=dx + 2, y0=STRIP_Y - 14, px=2)}</g>'
        for i, dx in enumerate(diya_xs)
    )

    ground_svg = _build_diwali_ground(W, H, STRIP_Y, c)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Aryan Kumar Gupta — Software Engineer" shape-rendering="crispEdges">
<defs>
  <clipPath id="panel-clip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="{PANEL_RADIUS - 0.5}"/></clipPath>
  <clipPath id="field-clip"><rect x="1" y="{FIELD_Y}" width="{W - 2}" height="{FIELD_H}"/></clipPath>
</defs>
<style>
  text {{ font-family: {FONT_MONO}; shape-rendering: auto; }}
  {stars_css}
  {lantern_css}
  {fw1_css}
  {fw2_css}
  {sl_css}
  {flame_css}
  .blink {{ animation: blink 1.2s steps(2, start) infinite; }}
  @keyframes blink {{ to {{ opacity: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{
    * {{ animation: none !important; }}
    .blink {{ opacity: 1 !important; }}
    .nfw1_r, .nfw2_r {{ opacity: 0 !important; }}
    .nfw1_b, .nfw2_b {{ opacity: 0.92 !important; transform: scale(1) !important; }}
  }}
</style>
{_panel_rect(W, H, c)}
<g clip-path="url(#panel-clip)">
  <rect x="0" y="0" width="{W}" height="{FIELD_Y}" fill="{c["card"]}"/>
  <line x1="0" y1="{FIELD_Y}.5" x2="{W}" y2="{FIELD_Y}.5" stroke="{c["border"]}" stroke-width="1"/>
  <g clip-path="url(#field-clip)">
    {stars_svg}
    {fw1_svg}
    {fw2_svg}
    {toran_svg}
    {lanterns_svg}
  </g>
  {ground_svg}
  {houses_svg}
  {sl_svg}
  {diyas_svg}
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
# Footer story CSS: walk & light diyas one by one -> anar + chakri light up!
# ---------------------------------------------------------------------------

def _build_diwali_footer_css(
    start_x: int,
    end_x: int,
    light_pcts: list[float],
    cracker_pct: float,
) -> str:
    """18s synchronized sequence:
      0% -> cracker_pct: Character walks from start_x to end_x, lighting each diya
                         one by one (each flame turns on and STAYS ON).
      cracker_pct -> 92%: Character stands by the end; anar & chakri light up!
      92% -> 100%: Clean fade reset for seamless loop.
    Static reduced-motion fallback shows ALL diyas, anar, and chakri glowing!
    """
    def walk_steps(parity: int) -> str:
        frames: list[str] = []
        step = 3
        end_i = int(cracker_pct)
        for i, pct in enumerate(range(0, end_i, step)):
            frames.append(f"{pct}%{{opacity:{1 if i % 2 == parity else 0};}}")
        frames.append(f"{cracker_pct:.1f}%,100%{{opacity:0;}}")
        return "".join(frames)

    diya_css_lines: list[str] = []
    for i, lp in enumerate(light_pcts):
        diya_css_lines.append(
            f".df{i}{{opacity:1;animation:dfk{i} {LOOP_S:.1f}s steps(1,end) infinite;}}"
            f"@keyframes dfk{i}{{"
            f"0%,{max(0.1, lp - 0.1):.1f}%{{opacity:0;}}"
            f"{lp:.1f}%,93.9%{{opacity:1;}}"
            f"94%,100%{{opacity:0;}}"
            f"}}"
        )

    return (
        f".lwalk{{transform:translateX({end_x}px);"
        f"animation:lwk {LOOP_S:.1f}s linear infinite;}}"
        f"@keyframes lwk{{"
        f"0%{{transform:translateX({start_x}px);}}"
        f"{cracker_pct:.1f}%,92%{{transform:translateX({end_x}px);}}"
        f"96%,100%{{transform:translateX({start_x}px);}}"
        f"}}"
        f".lpa{{opacity:0;animation:lpak {LOOP_S:.1f}s steps(1,end) infinite;}}"
        f".lpb{{opacity:0;animation:lpbk {LOOP_S:.1f}s steps(1,end) infinite;}}"
        f".lps{{opacity:1;animation:lpsk {LOOP_S:.1f}s steps(1,end) infinite;}}"
        f"@keyframes lpak{{{walk_steps(0)}}}"
        f"@keyframes lpbk{{{walk_steps(1)}}}"
        f"@keyframes lpsk{{0%,{cracker_pct - 0.1:.1f}%{{opacity:0;}}{cracker_pct:.1f}%,92%{{opacity:1;}}93%,100%{{opacity:0;}}}}"
        + "\n  ".join(diya_css_lines)
        + f"\n  .crk{{opacity:1;animation:crkk {LOOP_S:.1f}s ease-out infinite;}}"
        f"@keyframes crkk{{"
        f"0%,{cracker_pct - 0.5:.1f}%{{opacity:0;}}"
        f"{cracker_pct + 1.0:.1f}%,92%{{opacity:1;}}"
        f"95%,100%{{opacity:0;}}"
        f"}}"
        f".an_sp1{{animation:ansp 0.6s steps(2,end) infinite;}}"
        f".an_sp2{{animation:ansp 0.6s steps(2,end) -0.3s infinite;}}"
        f"@keyframes ansp{{0%,100%{{opacity:1;transform:translateY(0px);}}50%{{opacity:0.45;transform:translateY(-3px);}}}}"
        f".ck_a{{opacity:1;animation:cka 0.4s steps(1,end) infinite;}}"
        f".ck_b{{opacity:0;animation:ckb 0.4s steps(1,end) infinite;}}"
        f"@keyframes cka{{0%,49%{{opacity:1;}}50%,100%{{opacity:0;}}}}"
        f"@keyframes ckb{{0%,49%{{opacity:0;}}50%,100%{{opacity:1;}}}}"
    )


def _anar_sparks_svg(cx: int, top_y: int, c: dict[str, str], tall: int = 34) -> str:
    """Fountain of warm pixel sparks shooting upward from an anar cracker."""
    pts1 = [
        (0, -4, "yellow", 4), (-4, -10, "orange", 2), (4, -12, "yellow", 2),
        (-8, -18, "yellow", 2), (8, -20, "orange", 2), (0, -22, "red", 2),
        (-12, -26, "orange", 2), (10, -28, "yellow", 2), (-2, -tall, "yellow", 2),
    ]
    pts2 = [
        (-2, -6, "orange", 4), (4, -8, "yellow", 2), (-6, -14, "red", 2),
        (2, -16, "yellow", 2), (10, -16, "yellow", 2), (-10, -22, "yellow", 2),
        (6, -24, "orange", 2), (-6, -30, "orange", 2), (4, -tall + 2, "red", 2),
    ]
    g1 = "".join(
        f'<rect x="{cx + ox}" y="{top_y + oy}" width="{sz}" height="{sz}" fill="{c[ck]}"/>'
        for ox, oy, ck, sz in pts1
    )
    g2 = "".join(
        f'<rect x="{cx + ox}" y="{top_y + oy}" width="{sz}" height="{sz}" fill="{c[ck]}"/>'
        for ox, oy, ck, sz in pts2
    )
    return f'<g class="an_sp1">{g1}</g><g class="an_sp2">{g2}</g>'


# ---------------------------------------------------------------------------
# Footer builders (Wide & Narrow)
# ---------------------------------------------------------------------------

def build_footer_wide(theme: str, p: dict[str, str]) -> str:
    c = _diwali_colors(theme, p)
    cmap = _sprite_cmap(c)
    W, H = 1000, 120
    STRIP_Y = 96

    stars_css, stars_svg = _build_stars([
        (118, 16, "yellow", 2), (242, 22, "orange", 2),
        (760, 18, "yellow", 2), (888, 14, "orange", 2),
    ], c)

    # Rangoli patterns at both ends
    rangolis = "".join([
        _render_sprite(RANGOLI_WIDE, cmap, x0=22, y0=STRIP_Y - 18, px=2),
        _render_sprite(RANGOLI_WIDE, cmap, x0=956, y0=STRIP_Y - 18, px=2),
    ])

    # Tiny decorative lanterns hanging cleanly from top border on outer flanks
    mini_lanterns = "".join([
        f'<rect x="74" y="0" width="2" height="4" fill="{c["clay_dk"]}"/>'
        f'{_pixel_glow(75, 13, c["yellow"], r=8, op=0.14)}'
        f'{_render_sprite(_lantern_narrow("M", "O"), cmap, x0=68, y0=4, px=2)}',
        f'<rect x="924" y="0" width="2" height="4" fill="{c["clay_dk"]}"/>'
        f'{_pixel_glow(925, 13, c["yellow"], r=8, op=0.14)}'
        f'{_render_sprite(_lantern_narrow("C", "B"), cmap, x0=918, y0=4, px=2)}',
    ])

    # 6 diyas across the path (lit one by one by the walking character!)
    diya_xs = [250, 336, 422, 508, 594, 680]
    start_x = 186
    end_x = 744
    cracker_pct = 62.0
    light_pcts = [
        round(((dx - start_x) / (end_x - start_x)) * cracker_pct, 1)
        for dx in diya_xs
    ]

    diyas_svg = "".join(
        f'{_render_sprite(DIYA_BASE_WIDE, cmap, x0=dx, y0=STRIP_Y - 6, px=2)}'
        f'<g class="df{i}">'
        f'{_pixel_glow(dx + 7, STRIP_Y - 11, c["yellow"], r=8, op=0.18)}'
        f'{_render_sprite(DIYA_FLAME_WIDE, cmap, x0=dx + 4, y0=STRIP_Y - 14, px=2)}'
        f'</g>'
        for i, dx in enumerate(diya_xs)
    )

    # Anar (fountain cracker) & Chakri (spinning cracker) near the right end
    anar_x = 804
    chakri_x = 856
    crackers_svg = (
        f'{_render_sprite(ANAR_BODY, cmap, x0=anar_x, y0=STRIP_Y - 14, px=2)}'
        f'<g class="crk">'
        f'{_pixel_glow(anar_x + 7, STRIP_Y - 28, c["yellow"], r=14, op=0.15)}'
        f'{_anar_sparks_svg(anar_x + 7, STRIP_Y - 14, c, tall=34)}'
        f'</g>'
        f'<g class="ck_a">{_render_sprite(CHAKRI_A, cmap, x0=chakri_x, y0=STRIP_Y - 8, px=2)}</g>'
        f'<g class="ck_b">{_render_sprite(CHAKRI_B, cmap, x0=chakri_x, y0=STRIP_Y - 8, px=2)}</g>'
        f'<g class="crk">'
        f'{_pixel_glow(chakri_x + 9, STRIP_Y - 6, c["orange"], r=10, op=0.15)}'
        f'<rect x="{chakri_x - 8}" y="{STRIP_Y - 14}" width="4" height="4" fill="{c["orange"]}"/>'
        f'<rect x="{chakri_x + 22}" y="{STRIP_Y - 14}" width="4" height="4" fill="{c["yellow"]}"/>'
        f'<rect x="{chakri_x - 4}" y="{STRIP_Y - 22}" width="2" height="2" fill="{c["yellow"]}"/>'
        f'<rect x="{chakri_x + 18}" y="{STRIP_Y - 22}" width="2" height="2" fill="{c["red"]}"/>'
        f'<rect x="{chakri_x - 14}" y="{STRIP_Y - 8}" width="2" height="2" fill="{c["yellow"]}"/>'
        f'<rect x="{chakri_x + 28}" y="{STRIP_Y - 8}" width="2" height="2" fill="{c["orange"]}"/>'
        f'</g>'
    )

    # Character walking & lighting diyas (top y=68, clear below text y=54!)
    char_y = STRIP_Y - 28
    l_a = _render_sprite(LIGHTER_WALK_A, cmap, x0=0, y0=char_y, px=2)
    l_b = _render_sprite(LIGHTER_WALK_B, cmap, x0=0, y0=char_y, px=2)
    l_s = _render_sprite(LIGHTER_STAND, cmap, x0=0, y0=char_y, px=2)

    story_css = _build_diwali_footer_css(start_x, end_x, light_pcts, cracker_pct)
    ground_svg = _build_diwali_ground(W, H, STRIP_Y, c)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Thanks for visiting" shape-rendering="crispEdges">
<defs>
  <clipPath id="panel-clip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="{PANEL_RADIUS - 0.5}"/></clipPath>
</defs>
<style>
  text {{ font-family: {FONT_MONO}; shape-rendering: auto; }}
  {stars_css}
  {story_css}
  @media (prefers-reduced-motion: reduce) {{
    * {{ animation: none !important; }}
    .lpa, .lpb, .ck_b {{ opacity: 0 !important; }}
    .lps, .ck_a, .crk, .df0, .df1, .df2, .df3, .df4, .df5 {{ opacity: 1 !important; }}
  }}
</style>
{_panel_rect(W, H, c)}
<g clip-path="url(#panel-clip)">
  {stars_svg}
  {mini_lanterns}
  {ground_svg}
  {rangolis}
  {diyas_svg}
  {crackers_svg}
  <g class="lwalk">
    <g class="lpa">{l_a}</g>
    <g class="lpb">{l_b}</g>
    <g class="lps">{l_s}</g>
  </g>
</g>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="{PANEL_RADIUS}" fill="none" stroke="{c["border"]}" stroke-width="1"/>
<text x="500" y="54" font-size="16" fill="{c["text"]}" text-anchor="middle" font-weight="600"><tspan fill="{c["orange"]}">//</tspan> thanks for visiting</text>
</svg>
'''


def build_footer_narrow(theme: str, p: dict[str, str]) -> str:
    c = _diwali_colors(theme, p)
    cmap = _sprite_cmap(c)
    W, H = 400, 96
    STRIP_Y = 72

    stars_css, stars_svg = _build_stars([
        (36, 12, "yellow", 2), (362, 12, "orange", 2),
    ], c)

    rangolis = "".join([
        _render_sprite(RANGOLI_NARROW, cmap, x0=10, y0=STRIP_Y - 14, px=2),
        _render_sprite(RANGOLI_NARROW, cmap, x0=376, y0=STRIP_Y - 14, px=2),
    ])

    diya_xs = [86, 134, 182, 230]
    start_x = 46
    end_x = 264
    cracker_pct = 62.0
    light_pcts = [
        round(((dx - start_x) / (end_x - start_x)) * cracker_pct, 1)
        for dx in diya_xs
    ]

    diyas_svg = "".join(
        f'{_render_sprite(DIYA_BASE_NARROW, cmap, x0=dx, y0=STRIP_Y - 6, px=2)}'
        f'<g class="df{i}">'
        f'{_pixel_glow(dx + 5, STRIP_Y - 11, c["yellow"], r=7, op=0.18)}'
        f'{_render_sprite(DIYA_FLAME_WIDE, cmap, x0=dx + 2, y0=STRIP_Y - 14, px=2)}'
        f'</g>'
        for i, dx in enumerate(diya_xs)
    )

    anar_x = 304
    chakri_x = 336
    crackers_svg = (
        f'{_render_sprite(ANAR_BODY, cmap, x0=anar_x, y0=STRIP_Y - 14, px=2)}'
        f'<g class="crk">{_anar_sparks_svg(anar_x + 7, STRIP_Y - 14, c, tall=24)}</g>'
        f'<g class="ck_a">{_render_sprite(CHAKRI_A, cmap, x0=chakri_x, y0=STRIP_Y - 8, px=2)}</g>'
        f'<g class="ck_b">{_render_sprite(CHAKRI_B, cmap, x0=chakri_x, y0=STRIP_Y - 8, px=2)}</g>'
        f'<g class="crk">'
        f'<rect x="{chakri_x - 4}" y="{STRIP_Y - 12}" width="2" height="2" fill="{c["orange"]}"/>'
        f'<rect x="{chakri_x + 18}" y="{STRIP_Y - 12}" width="2" height="2" fill="{c["yellow"]}"/>'
        f'</g>'
    )

    char_y = STRIP_Y - 22
    l_a = _render_sprite(N_LIGHTER_A, cmap, x0=0, y0=char_y, px=2)
    l_b = _render_sprite(N_LIGHTER_B, cmap, x0=0, y0=char_y, px=2)
    l_s = _render_sprite(N_LIGHTER_A, cmap, x0=0, y0=char_y, px=2)

    story_css = _build_diwali_footer_css(start_x, end_x, light_pcts, cracker_pct)
    ground_svg = _build_diwali_ground(W, H, STRIP_Y, c)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Thanks for visiting" shape-rendering="crispEdges">
<defs>
  <clipPath id="panel-clip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="{PANEL_RADIUS - 0.5}"/></clipPath>
</defs>
<style>
  text {{ font-family: {FONT_MONO}; shape-rendering: auto; }}
  {stars_css}
  {story_css}
  @media (prefers-reduced-motion: reduce) {{
    * {{ animation: none !important; }}
    .lpa, .lpb, .ck_b {{ opacity: 0 !important; }}
    .lps, .ck_a, .crk, .df0, .df1, .df2, .df3 {{ opacity: 1 !important; }}
  }}
</style>
{_panel_rect(W, H, c)}
<g clip-path="url(#panel-clip)">
  {stars_svg}
  {ground_svg}
  {rangolis}
  {diyas_svg}
  {crackers_svg}
  <g class="lwalk">
    <g class="lpa">{l_a}</g>
    <g class="lpb">{l_b}</g>
    <g class="lps">{l_s}</g>
  </g>
</g>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="{PANEL_RADIUS}" fill="none" stroke="{c["border"]}" stroke-width="1"/>
<text x="200" y="42" font-size="14" fill="{c["text"]}" text-anchor="middle" font-weight="600"><tspan fill="{c["orange"]}">//</tspan> thanks for visiting</text>
</svg>
'''
