#!/usr/bin/env python3
"""Deterministic, standard-library-only front page for 29 November 2026.

Renders one PNG to $OUT_DIR/entry.png (default /output/entry.png).
No randomness, no clock reads, no network access, no third-party packages.
"""

from __future__ import annotations

import os
import struct
import zlib

W = H = 1024

INK = (19, 23, 29)
PAPER = (245, 242, 234)
WHITE = (255, 253, 247)
MUTED = (86, 95, 104)
RULE = (176, 169, 156)
RED = (163, 38, 44)
DATE_RED = (148, 28, 36)

# ---------------------------------------------------------------------------
# 5x7 bitmap font. Character advance is 6 columns; 0 is slashed so that it can
# never be confused with the letter O.
# ---------------------------------------------------------------------------

FONT: dict[str, tuple[str, ...]] = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01110"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "10000", "11110", "00001", "00001", "11110"),
    "6": ("01111", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000",) * 7,
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "/": ("00001", "00001", "00010", "00100", "01000", "10000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "\u00b7": ("00000", "00000", "00000", "01100", "00000", "00000", "00000"),
}


def text_width(text: str, scale: int) -> int:
    if not text:
        return 0
    return (len(text) * 6 - 1) * scale


def draw_text(
    canvas: "Canvas",
    text: str,
    x: int,
    y: int,
    scale: int,
    color: tuple[int, int, int],
    max_width: int | None = None,
) -> None:
    width = text_width(text, scale)
    if max_width is not None and width > max_width:
        raise ValueError(
            f"text too wide by {width - max_width}px: {text!r} ({width} > {max_width})"
        )
    if x < 0 or y < 0 or x + width > W or y + 7 * scale > H:
        raise ValueError(f"text outside canvas: {text!r} at ({x}, {y})")
    for idx, char in enumerate(text):
        if char not in FONT:
            raise ValueError(f"missing glyph for {char!r} in {text!r}")
        glyph = FONT[char]
        gx = x + idx * 6 * scale
        for row, bits in enumerate(glyph):
            for col, bit in enumerate(bits):
                if bit == "1":
                    canvas.rect(gx + col * scale, y + row * scale, scale, scale, color)


class Canvas:
    def __init__(self) -> None:
        self.buf = bytearray(W * H * 3)

    def px(self, x: int, y: int, color: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.buf[i] = color[0]
            self.buf[i + 1] = color[1]
            self.buf[i + 2] = color[2]

    def rect(self, x: int, y: int, w: int, h: int, color: tuple[int, int, int]) -> None:
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(W, x + w), min(H, y + h)
        if x0 >= x1 or y0 >= y1:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            off = (yy * W + x0) * 3
            self.buf[off : off + len(row)] = row

    def polygon(
        self, points: list[tuple[int, int]], color: tuple[int, int, int]
    ) -> None:
        ys = [p[1] for p in points]
        for yy in range(max(0, min(ys)), min(H - 1, max(ys)) + 1):
            sample = yy + 0.5
            xs: list[float] = []
            for i in range(len(points)):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % len(points)]
                if y0 == y1:
                    continue
                if min(y0, y1) <= sample < max(y0, y1):
                    xs.append(x0 + (sample - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                a, b = int(xs[k] + 0.5), int(xs[k + 1] + 0.5)
                self.rect(a, yy, b - a, 1, color)

    def circle(
        self,
        cx: int,
        cy: int,
        radius: int,
        color: tuple[int, int, int],
        width: int = 0,
    ) -> None:
        r2 = radius * radius
        inner = (radius - width) ** 2 if width else 0
        for yy in range(cy - radius, cy + radius + 1):
            for xx in range(cx - radius, cx + radius + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if d2 <= r2 and d2 >= inner:
                    self.px(xx, yy, color)

    def line(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        color: tuple[int, int, int],
        thickness: int,
    ) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0))
        if steps == 0:
            self.rect(x0 - thickness // 2, y0 - thickness // 2, thickness, thickness, color)
            return
        half = thickness // 2
        for i in range(steps + 1):
            xx = round(x0 + (x1 - x0) * i / steps)
            yy = round(y0 + (y1 - y0) * i / steps)
            self.rect(xx - half, yy - half, thickness, thickness, color)


def write_png(path: str, canvas: Canvas) -> None:
    scanlines = bytearray()
    for y in range(H):
        scanlines.append(0)  # filter type 0 (None)
        scanlines.extend(canvas.buf[y * W * 3 : (y + 1) * W * 3])
    compressed = zlib.compress(bytes(scanlines), 9)

    def chunk(kind: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + kind
            + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        )

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", compressed)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)


def tint(color: tuple[int, int, int]) -> tuple[int, int, int]:
    return tuple((c + 7 * p) // 8 for c, p in zip(color, PAPER))


# ---------------------------------------------------------------------------
# Flat pictograms. Each occupies an 84x80 box and uses only rectangles,
# polygons, thick lines and circles.
# ---------------------------------------------------------------------------


def icon_drone(c: Canvas, x: int, y: int, accent: tuple[int, int, int]) -> None:
    for a, b, d, e in ((32, 38, 14, 20), (52, 38, 70, 20), (32, 44, 14, 64), (52, 44, 70, 64)):
        c.line(x + a, y + b, x + d, y + e, INK, 5)
    c.rect(x + 4, y + 14, 22, 6, accent)
    c.rect(x + 60, y + 14, 22, 6, accent)
    c.rect(x + 4, y + 60, 22, 6, accent)
    c.rect(x + 60, y + 60, 22, 6, accent)
    c.rect(x + 31, y + 34, 22, 14, INK)
    c.rect(x + 37, y + 38, 10, 6, accent)


def icon_rocket(c: Canvas, x: int, y: int, accent: tuple[int, int, int]) -> None:
    c.line(x + 16, y + 70, x + 58, y + 22, INK, 10)
    c.polygon([(x + 66, y + 10), (x + 62, y + 30), (x + 47, y + 19)], accent)
    c.line(x + 30, y + 53, x + 16, y + 60, accent, 5)
    c.line(x + 43, y + 38, x + 39, y + 22, accent, 5)
    c.polygon([(x + 14, y + 69), (x + 6, y + 78), (x + 22, y + 75)], accent)


def icon_clinic(c: Canvas, x: int, y: int, accent: tuple[int, int, int]) -> None:
    c.rect(x + 12, y + 18, 60, 58, WHITE)
    c.rect(x + 12, y + 18, 60, 2, INK)
    c.rect(x + 12, y + 74, 60, 2, INK)
    c.rect(x + 12, y + 18, 2, 58, INK)
    c.rect(x + 70, y + 18, 2, 58, INK)
    c.rect(x + 8, y + 13, 68, 5, INK)
    c.rect(x + 37, y + 25, 10, 30, accent)
    c.rect(x + 27, y + 35, 30, 10, accent)
    c.rect(x + 37, y + 59, 10, 17, INK)


def icon_shield(c: Canvas, x: int, y: int, accent: tuple[int, int, int]) -> None:
    pts = [
        (x + 42, y + 6),
        (x + 72, y + 18),
        (x + 68, y + 50),
        (x + 42, y + 76),
        (x + 16, y + 50),
        (x + 12, y + 18),
    ]
    c.polygon(pts, WHITE)
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        c.line(a[0], a[1], b[0], b[1], INK, 3)
    c.line(x + 4, y + 78, x + 36, y + 44, accent, 9)
    c.polygon([(x + 46, y + 34), (x + 40, y + 54), (x + 27, y + 42)], accent)
    c.line(x + 48, y + 42, x + 62, y + 42, INK, 4)
    c.line(x + 36, y + 28, x + 36, y + 17, INK, 4)


def icon_barrel(c: Canvas, x: int, y: int, accent: tuple[int, int, int]) -> None:
    c.rect(x + 8, y + 24, 34, 50, INK)
    c.rect(x + 8, y + 36, 34, 5, WHITE)
    c.rect(x + 8, y + 58, 34, 5, WHITE)
    c.rect(x + 6, y + 19, 38, 6, accent)
    c.line(x + 50, y + 66, x + 59, y + 50, accent, 5)
    c.line(x + 59, y + 50, x + 68, y + 56, accent, 5)
    c.line(x + 68, y + 56, x + 80, y + 24, accent, 5)
    c.polygon([(x + 80, y + 16), (x + 84, y + 31), (x + 71, y + 25)], accent)


def icon_chip(c: Canvas, x: int, y: int, accent: tuple[int, int, int]) -> None:
    for k in range(3):
        c.rect(x + 26 + k * 14, y + 12, 8, 8, INK)
        c.rect(x + 26 + k * 14, y + 64, 8, 8, INK)
        c.rect(x + 12, y + 26 + k * 14, 8, 8, INK)
        c.rect(x + 64, y + 26 + k * 14, 8, 8, INK)
    c.rect(x + 20, y + 20, 44, 44, INK)
    c.rect(x + 28, y + 28, 28, 28, WHITE)
    c.rect(x + 34, y + 34, 16, 16, accent)


def icon_ballot(c: Canvas, x: int, y: int, accent: tuple[int, int, int]) -> None:
    c.rect(x + 24, y + 8, 36, 24, WHITE)
    c.rect(x + 24, y + 8, 36, 2, INK)
    c.rect(x + 30, y + 15, 24, 3, MUTED)
    c.rect(x + 30, y + 23, 18, 3, MUTED)
    c.rect(x + 12, y + 32, 60, 44, INK)
    c.rect(x + 16, y + 36, 52, 36, WHITE)
    c.rect(x + 30, y + 28, 28, 5, accent)
    c.line(x + 24, y + 54, x + 36, y + 66, accent, 7)
    c.line(x + 36, y + 66, x + 62, y + 38, accent, 7)


def icon_ball(c: Canvas, x: int, y: int, accent: tuple[int, int, int]) -> None:
    c.circle(x + 40, y + 40, 28, INK, width=4)
    c.polygon(
        [(x + 40, y + 29), (x + 50, y + 37), (x + 46, y + 49), (x + 34, y + 49), (x + 30, y + 37)],
        accent,
    )
    for a, b, d, e in (
        (40, 29, 40, 12),
        (50, 37, 67, 30),
        (46, 49, 57, 63),
        (34, 49, 23, 63),
        (30, 37, 13, 30),
    ):
        c.line(x + a, y + b, x + d, y + e, INK, 3)


# ---------------------------------------------------------------------------
# Front page composition
# ---------------------------------------------------------------------------

CARDS = [
    {
        "tag": "UKRAINE",
        "color": (31, 62, 94),
        "icon": icon_drone,
        "hero": "1,246",
        "hero_label": "DRONES",
        "headline": ["DRONE WAVE", "KILLS NINE", "IN UKRAINE"],
        "sub": [
            "AT LEAST NINE",
            "CIVILIANS KILLED",
            "RUSSIA CLAIMS",
            "1,246 INTERCEPTS",
            "AFP: BRIDGE HITS",
            "AT RECORD HIGH",
        ],
    },
    {
        "tag": "IRAN",
        "color": (108, 40, 64),
        "icon": icon_rocket,
        "hero": "WEEK",
        "hero_scale": 4,
        "hero_label": "CAMPAIGN",
        "headline": ["US, ISRAEL", "WEIGH IRAN", "CAMPAIGN"],
        "sub": [
            "AXIOS: WEEK-LONG",
            "IF DIPLOMACY FAILS",
            "TARGETS: LEADERS,",
            "ENERGY, NUCLEAR",
            "IRGC SAYS RANGE",
            "LIMITS LIFTED",
            "CONTINGENCY ONLY",
        ],
    },
    {
        "tag": "GAZA",
        "color": (162, 52, 45),
        "icon": icon_clinic,
        "hero": "1,600",
        "hero_label": "CEASEFIRE",
        "headline": ["CLINIC HIT", "KILLS TWO", "AID WORKERS"],
        "sub": [
            "TWO MSF WORKERS",
            "KILLED IN CLINIC",
            "WHO: ATTACKS ON",
            "HEALTH STAFF",
            "UNACCEPTABLE",
            "IDF: PAIR WERE",
            "HAMAS MEMBERS",
            "PALESTINIANS",
            "SAY 1,600 DEATHS",
        ],
    },
    {
        "tag": "SAUDI-YEMEN",
        "color": (52, 92, 62),
        "icon": icon_shield,
        "hero": "MISSILE",
        "hero_label": "DOWNED",
        "headline": ["RIYADH", "INTERCEPTS", "MISSILE"],
        "sub": [
            "SAUDI DEFENCES",
            "HOUTHIS CLAIM",
            "KING KHALID",
            "AIRPORT HIT",
            "JAZAN REFINERY",
            "HAWIYAH GAS",
            "PLANT, COALITION",
            "STRIKES HOUTHI",
            "TARGETS",
        ],
    },
    {
        "tag": "MARKETS",
        "color": (40, 82, 122),
        "icon": icon_barrel,
        "hero": "$95",
        "hero_label": "BRENT OIL",
        "headline": ["OPEC+ MEETS", "ON OUTPUT", "FRAMEWORK"],
        "sub": [
            "BRENT NEAR $95",
            "AFTER HOUTHI",
            "ATTACKS, TANKER",
            "INCIDENTS",
            "STOXX 600 UP 1%",
            "TO ONE-WEEK HIGH",
            "SPAIN SNAP VOTE",
        ],
    },
    {
        "tag": "CHINA TECH",
        "color": (94, 55, 128),
        "icon": icon_chip,
        "hero": "17.6%",
        "hero_label": "CSI CHIPS",
        "headline": ["CHIP STOCKS", "POST RECORD", "ONE-DAY GAIN"],
        "sub": [
            "STAR INDEX +14%",
            "CSI SEMIS +17.6%",
            "STATE COUNCIL",
            "PLEDGES BIGGER",
            "STABILISATION FUND",
            "LI QIANG CHAIRS",
            "US TIGHTENS AI",
            "CHIP EXPORT RULES",
        ],
    },
    {
        "tag": "AUSTRALIA",
        "color": (124, 77, 33),
        "icon": icon_ballot,
        "hero": "LIB-NAT",
        "hero_label": "LANDSLIDE",
        "headline": ["COALITION", "LANDSLIDE", "IN VICTORIA"],
        "sub": [
            "LIBERAL-NATIONAL",
            "WIN STATE VOTE",
            "JESS WILSON SET",
            "TO BE PREMIER",
            "LABOR OUSTED",
            "AFTER ONE TERM",
        ],
    },
    {
        "tag": "SPORT",
        "color": (33, 74, 110),
        "icon": icon_ball,
        "hero": "EVERTON",
        "hero_label": "DERBY HOST",
        "headline": ["MERSEYSIDE", "DERBY TODAY", "IN FOOTBALL"],
        # Five short lines only: the venue, the NFL opener and the Serie A tie.
        "sub": [
            "AT HILL DICKINSON",
            "NFL W12",
            "VIKINGS V FALCONS",
            "SERIE A: NAPOLI",
            "V ROMA",
        ],
        "sub_step": 26,
        "sub_checked": True,
    },
]


def draw_masthead(c: Canvas) -> None:
    c.rect(0, 0, W, 7, RED)
    draw_text(c, "THE GLOBAL EDITION", 24, 21, 2, MUTED, W - 48)
    draw_text(c, "FRONT PAGE", W - 24 - text_width("FRONT PAGE", 2), 21, 2, MUTED, W - 48)

    title = "WORLD NEWS"
    tw = text_width(title, 9)
    draw_text(c, title, (W - tw) // 2, 37, 9, INK, W - 32)
    c.rect(24, 69, 202, 4, RED)
    c.rect(W - 226, 69, 202, 4, RED)

    date_text = "29 NOVEMBER 2026"
    c.rect(0, 116, W, 48, DATE_RED)
    dw = text_width(date_text, 5)
    draw_text(c, date_text, (W - dw) // 2, 123, 5, WHITE, W - 16)
    c.rect(0, 170, W, 3, INK)
    c.rect(0, 176, W, 1, RULE)


# Sub-copy geometry: five 5x7 glyphs at 2x occupy 14 rows, so a 26px cadence
# leaves 12px of clear paper between consecutive glyph rows.
SUB_SCALE = 2
SUB_GLYPH_H = 7 * SUB_SCALE
MIN_SUB_GAP = 2
MIN_SUB_BOTTOM_MARGIN = 16


def draw_checked_sub_stack(
    c: Canvas,
    lines: list[str],
    x: int,
    y: int,
    step: int,
    max_width: int,
    inner_bottom: int,
) -> None:
    """Draw a short sub-stack, proving row clearance and bottom margin first."""
    assert 0 < len(lines) <= 5, f"sub-stack has {len(lines)} lines, expected 1-5"
    last_bottom = 0
    for idx, line in enumerate(lines):
        row_top = y + idx * step
        row_bottom = row_top + SUB_GLYPH_H
        if idx:
            clear = row_top - last_bottom
            assert clear >= MIN_SUB_GAP, (
                f"sub-line {idx} has only {clear}px clearance from the previous row"
            )
        draw_text(c, line, x, row_top, SUB_SCALE, MUTED, max_width)
        last_bottom = row_bottom
    margin = inner_bottom - last_bottom
    assert margin >= MIN_SUB_BOTTOM_MARGIN, (
        f"sub-stack ends {margin}px above the card border, need {MIN_SUB_BOTTOM_MARGIN}px"
    )


def draw_card(c: Canvas, cx: int, cy: int, spec: dict) -> None:
    iw, ih = 239, 358
    c.rect(cx, cy, iw, ih, INK)
    c.rect(cx + 2, cy + 2, iw - 4, ih - 4, PAPER)
    ix, iy = cx + 2, cy + 2

    color = spec["color"]
    c.rect(ix, iy, iw - 4, 34, color)
    draw_text(c, spec["tag"], ix + 10, iy + 7, 3, WHITE, iw - 4 - 20)

    panel_y = iy + 38
    c.rect(ix, panel_y, iw - 4, 96, tint(color))
    spec["icon"](c, ix + 10, panel_y + 7, color)
    c.rect(ix + 96, panel_y + 10, 1, 76, RULE)

    hero = spec["hero"]
    hero_scale = spec.get("hero_scale", 3)
    draw_text(c, hero, ix + 103, panel_y + 15, hero_scale, color, iw - 4 - 103 - 8)
    draw_text(c, spec["hero_label"], ix + 103, panel_y + 58, 2, INK, iw - 4 - 103 - 8)
    c.rect(ix, panel_y + 96, iw - 4, 2, INK)

    hy = iy + 140
    for line in spec["headline"]:
        draw_text(c, line, ix + 10, hy, 3, INK, iw - 4 - 20)
        hy += 24

    # Nine-line sub-stacks need a 15px cadence; shorter stacks use 16px. The
    # SPORT card uses the checked five-line stack so no rows collide and the
    # final glyph keeps a verified margin above the card border.
    sy = iy + 216
    if spec.get("sub_checked"):
        draw_checked_sub_stack(
            c,
            spec["sub"],
            ix + 10,
            sy,
            spec["sub_step"],
            iw - 4 - 20,
            iy + ih - 4,
        )
    else:
        step = 15 if len(spec["sub"]) >= 9 else 16
        for line in spec["sub"]:
            draw_text(c, line, ix + 10, sy, 2, MUTED, iw - 4 - 20)
            sy += step


def draw_ticker(c: Canvas) -> None:
    c.rect(0, 922, W, 3, INK)
    c.rect(0, 928, W, 80, INK)
    lines = [
        "SPAIN SNAP ELECTION TODAY \u00b7 GOLD REBOUND AS DOLLAR SOFTENS",
        "INDIA DELIMITATION BILL GAINS DMK BACKING \u00b7 BRICS MINISTERS MEET IN NEW DELHI",
        "NFL WEEK 12 UNDERWAY",
    ]
    for idx, line in enumerate(lines):
        if idx == 2:
            x = (W - text_width(line, 2)) // 2
            draw_text(c, line, x, 936 + idx * 22, 2, WHITE, W - 48)
            c.rect(24, 945 + idx * 22, x - 48, 3, RULE)
            c.rect(x + text_width(line, 2) + 24, 945 + idx * 22, W - 24 - (x + text_width(line, 2) + 24), 3, RULE)
        else:
            draw_text(c, line, 24, 936 + idx * 22, 2, WHITE, W - 48)
    c.rect(0, 1013, W, 3, INK)


def render() -> Canvas:
    c = Canvas()
    c.rect(0, 0, W, H, PAPER)
    draw_masthead(c)
    xs = (16, 267, 518, 769)
    ys = (186, 556)
    for index, spec in enumerate(CARDS):
        draw_card(c, xs[index % 4], ys[index // 4], spec)
    draw_ticker(c)
    return c


def main() -> None:
    out_dir = os.environ.get("OUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    write_png(target, render())
    print(f"wrote {target}")


if __name__ == "__main__":
    main()
