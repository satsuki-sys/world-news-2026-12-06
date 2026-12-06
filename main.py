#!/usr/bin/env python3
"""World News -- Sunday 6 December 2026.

A newspaper front page summing up the world's news of Sunday
6 December 2026, drawn in pure Python 3.13 (standard library only)
and written to /output/entry.png as a 1024x1024 PNG.

The day's stories were researched from the wire reports of
6 December 2026 and are baked into the program below; the program
takes no network and no input, so two runs write identical bytes.

Layout: a masthead and dateline, a lead story with a dusk scene over
the strait, six stories in a 2 x 3 grid, and a footer strip.
"""

import os
import struct
import zlib
from collections import namedtuple

SIZE = 1024

# Layout grid: outer frame inset, content margin, story columns.
FRAME_INSET = 10
MARGIN = 24
CONTENT_W = SIZE - 2 * MARGIN          # 976
COL_W = 476
COL_H = 136
GRID_GAP = 6
GRID_TOP = 532
SCENE_Y = 380
SCENE_H = 140
FOOTER_RULE_Y = 956
FOOTER_Y = 966

# Palette: newsprint paper, black ink, a red dateline, a dusk sea.
PAPER = (246, 241, 229)
INK = (26, 26, 26)
RED = (176, 42, 30)
GREY = (90, 86, 78)
SKY = (43, 58, 74)
SEA = (22, 50, 74)
WAVE = (120, 170, 205)
FLAME = (232, 116, 26)
EMBER = (244, 196, 48)
SMOKE = (120, 120, 118)


# ------------------------------------------------------------------ font

# A 5x7 pixel font, drawn from scratch: one row per string, "#" is ink.
# Glyphs are 5 pixels wide with a 1-pixel gap; text is upper-cased
# before drawing, so only upper-case glyphs are stored.
GLYPHS = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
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
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "\u2014": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "\u2022": ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),
}
BLANK_GLYPH = ("00000", "00000", "00000", "00000", "00000", "00000", "00000")


class BitmapFont:
    """Typesetting with the 5x7 pixel font above."""

    def width(self, text, scale):
        """Pixel width of text at a scale (glyphs are 5 wide, 1 gap)."""
        return len(text.upper()) * 6 * scale - scale

    def wrap(self, text, scale, max_width):
        """Greedy word wrap; returns a list of upper-case lines."""
        lines, current = [], ""
        for word in text.upper().split(" "):
            trial = (current + " " + word).strip()
            if self.width(trial, scale) <= max_width:
                current = trial
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines

    def draw_glyph(self, page, x, y, char, scale, colour):
        rows = GLYPHS.get(char, BLANK_GLYPH)
        for r in range(7):
            for c in range(5):
                if rows[r][c] == "1":
                    page.fill(x + c * scale, y + r * scale, scale, scale, colour)

    def draw(self, page, x, y, string, scale, colour):
        """Draw text left-aligned at (x, y); returns the end x."""
        cx = x
        for ch in string.upper():
            self.draw_glyph(page, cx, y, ch, scale, colour)
            cx += 6 * scale
        return cx

    def draw_centred(self, page, y, string, scale, colour):
        self.draw(page, (page.size - self.width(string, scale)) // 2,
                  y, string, scale, colour)

    def draw_lines(self, page, x, y, lines, scale, colour, leading):
        """Draw pre-wrapped lines top to bottom; returns the y below."""
        yy = y
        for line in lines:
            self.draw(page, x, yy, line, scale, colour)
            yy += leading
        return yy

    def draw_paragraph(self, page, x, y, string, scale, max_width, leading):
        """Wrapped paragraph in INK; returns the y below the last line."""
        return self.draw_lines(page, x, y,
                               self.wrap(string, scale, max_width),
                               scale, INK, leading)


FONT = BitmapFont()


# ---------------------------------------------------------------- canvas


class Page:
    """An RGB canvas with the few primitives a front page needs."""

    def __init__(self, size, background):
        self.size = size
        self.buf = bytearray(background * (size * size))

    def pixel(self, x, y, colour):
        if 0 <= x < self.size and 0 <= y < self.size:
            i = (y * self.size + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = colour

    def fill(self, x, y, w, h, colour):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.pixel(xx, yy, colour)

    def rule(self, x, y, w, colour, thick=1):
        self.fill(x, y, w, thick, colour)

    def frame(self, x, y, w, h, colour, thick=1):
        self.rule(x, y, w, colour, thick)
        self.rule(x, y + h - thick, w, colour, thick)
        self.fill(x, y, thick, h, colour)
        self.fill(x + w - thick, y, thick, h, colour)

    def disc(self, cx, cy, r, colour):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.pixel(xx, yy, colour)

    def _scanline_hits(self, points, y):
        """X coordinates where scanline y crosses the polygon edges."""
        hits = []
        for i, (x1, y1) in enumerate(points):
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                hits.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        hits.sort()
        return hits

    def polygon(self, points, colour):
        rows = [p[1] for p in points]
        for y in range(min(rows), max(rows) + 1):
            hits = self._scanline_hits(points, y)
            for j in range(0, len(hits) - 1, 2):
                for x in range(int(hits[j]), int(hits[j + 1]) + 1):
                    self.pixel(x, y, colour)


# ---------------------------------------------------------------- stories

Story = namedtuple("Story", ["kicker", "headline", "body"])

LEAD_KICKER = "THE STRAIT OF HORMUZ"
LEAD_HEAD = ["FIVE TANKERS ABLAZE", "IN THE STRAIT OF HORMUZ"]
LEAD_BODY = (
    "Iran says five oil tankers exploded and caught fire during "
    "ship-to-ship transfers east of the strait. A US F-16 went down "
    "nearby on Friday and its pilot was rescued. A missile aimed at "
    "Riyadh was shot down."
)

# Every body is trimmed to three wrapped lines at scale 2.
STORIES = [
    Story("TEXAS, USA", "FORT HOOD GUNMAN EXECUTED",
          "Nidal Hasan, who killed 13 in 2009, was put to death by firing "
          "squad on Saturday. Trump called it justice."),
    Story("CHINA", "26 KILLED IN TUNNEL FIRE",
          "A blaze in an expressway tunnel in Fujian, eastern China, killed "
          "26 people, state media reported."),
    Story("PAKISTAN", "8 HOSTAGES KILLED AT GOLD MINE",
          "Gunmen stormed Barrick's Reko Diq mine. An Australian and two "
          "South Africans were among the eight dead."),
    Story("WASHINGTON", "WALTZ NAMED PRESS SECRETARY",
          "President Trump picked UN ambassador Mike Waltz as his next "
          "White House press secretary, starting 1 January."),
    Story("ISRAEL", "EISENKOT'S DEADLINE DAY",
          "His mandate to form a government expires today. Six lawmakers "
          "quit Bennett's party to join his Yashar party."),
    Story("SPORT", "HADJAR TAKES MAIDEN F1 POLE",
          "Isack Hadjar claimed his first pole at the Abu Dhabi Grand Prix. "
          "In football, Brentford held Manchester City 1-1."),
]

FOOTER = (
    "ALSO TODAY \u2022 MISSILE AIMED AT RIYADH SHOT DOWN \u2022 UK SPY "
    "CHIEF: 600,000 RUSSIAN TROOPS KILLED IN UKRAINE \u2022 JAPAN COURT "
    "RECOGNISES OVERSEAS SAME-SEX MARRIAGE"
)


# ---------------------------------------------------------------- drawing


def draw_flames(page, x, y):
    """Flame tongues, embers and smoke rising from a burning tanker."""
    page.polygon([(x, y), (x + 18, y - 46), (x + 30, y - 18),
                  (x + 44, y - 58), (x + 58, y - 20), (x + 76, y - 40),
                  (x + 92, y)], FLAME)
    page.polygon([(x + 22, y), (x + 34, y - 26), (x + 46, y - 8),
                  (x + 60, y - 30), (x + 72, y)], EMBER)
    page.disc(x + 30, y - 62, 12, SMOKE)
    page.disc(x + 48, y - 78, 15, SMOKE)
    page.disc(x + 66, y - 96, 12, SMOKE)


def draw_tanker(page, x, y, w, burning):
    """One tanker silhouette on the waterline; burning ones carry flames."""
    page.fill(x, y, w, 26, INK)
    page.polygon([(x, y + 26), (x + w, y + 26),
                  (x + w - 14, y + 38), (x + 14, y + 38)], INK)
    page.fill(x + w - 70, y - 22, 34, 22, INK)   # bridge
    page.fill(x + w - 30, y - 34, 12, 34, INK)   # funnel
    if burning:
        draw_flames(page, x + 40, y)


def draw_scene(page, x, y, w, h):
    """Dusk over the strait: two tankers burning, one sailing on."""
    page.fill(x, y, w, h, SKY)
    page.disc(x + w - 90, y + 42, 26, EMBER)
    sea = y + int(h * 0.55)
    page.fill(x, sea, w, h - int(h * 0.55), SEA)
    page.rule(x, sea, w, PAPER, 2)
    draw_tanker(page, x + 30, sea + 18, 250, True)
    draw_tanker(page, x + 330, sea + 34, 220, True)
    draw_tanker(page, x + 620, sea + 26, 260, False)
    for wx in range(x + 12, x + w - 12, 46):
        page.rule(wx, sea + 78, 26, WAVE, 2)


def draw_kicker_bar(page, x, y, w, kicker):
    """Inverted kicker bar at the top of a story box."""
    page.fill(x, y, w, 26, INK)
    FONT.draw(page, x + 10, y + 6, kicker, 2, PAPER)


def draw_story(page, x, y, w, h, story):
    page.frame(x, y, w, h, INK, 1)
    draw_kicker_bar(page, x, y, w, story.kicker)
    yy = FONT.draw_lines(page, x + 10, y + 34,
                         FONT.wrap(story.headline, 3, w - 20),
                         3, INK, 23)
    yy += 4
    FONT.draw_lines(page, x + 10, yy,
                    FONT.wrap(story.body, 2, w - 20)[:3],
                    2, GREY, 16)


def draw_masthead(page):
    """Nameplate, dateline and the line under them."""
    FONT.draw_centred(page, 30, "THE WORLD", 10, INK)
    page.rule(MARGIN, 112, SIZE - 2 * MARGIN, INK, 3)
    FONT.draw_centred(page, 126, "SUNDAY 6 DECEMBER 2026", 5, RED)
    FONT.draw_centred(page, 168, "THE WORLD'S NEWS IN ONE PICTURE", 2, GREY)
    page.rule(MARGIN, 190, SIZE - 2 * MARGIN, INK, 2)


def draw_lead(page):
    """Lead kicker, two-line headline, body copy and the scene."""
    FONT.draw(page, MARGIN, 202, LEAD_KICKER, 2, RED)
    yy = FONT.draw_lines(page, MARGIN, 222, LEAD_HEAD, 6, INK, 44)
    FONT.draw_paragraph(page, MARGIN, 316, LEAD_BODY, 2, CONTENT_W, 17)
    draw_scene(page, MARGIN, SCENE_Y, CONTENT_W, SCENE_H)


def draw_story_grid(page):
    """Six stories in a 2 x 3 grid."""
    for i, story in enumerate(STORIES):
        x = MARGIN + (i % 2) * (COL_W + MARGIN)
        y = GRID_TOP + (i // 2) * (COL_H + GRID_GAP)
        draw_story(page, x, y, COL_W, COL_H, story)


def draw_footer(page):
    """Rule and the 'also today' strip along the bottom."""
    page.rule(MARGIN, FOOTER_RULE_Y, CONTENT_W, INK, 2)
    FONT.draw_paragraph(page, MARGIN, FOOTER_Y, FOOTER, 2, CONTENT_W, 16)


def render():
    page = Page(SIZE, PAPER)
    page.frame(FRAME_INSET, FRAME_INSET, SIZE - 2 * FRAME_INSET,
               SIZE - 2 * FRAME_INSET, INK, 3)
    draw_masthead(page)
    draw_lead(page)
    draw_story_grid(page)
    draw_footer(page)
    return page


# ---------------------------------------------------------------- png


class PngEncoder:
    """Minimal PNG writer: 8-bit RGB, one zlib stream, no ancillary chunks."""

    @staticmethod
    def _chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    def encode(self, page):
        raw = bytearray()
        for y in range(page.size):
            raw.append(0)  # filter: none
            raw += page.buf[y * page.size * 3:(y + 1) * page.size * 3]
        blob = zlib.compress(bytes(raw), 9)
        header = struct.pack(">IIBBBBB", page.size, page.size, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + self._chunk(b"IHDR", header)
                + self._chunk(b"IDAT", blob) + self._chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as handle:
        handle.write(PngEncoder().encode(render()))


if __name__ == "__main__":
    main()
