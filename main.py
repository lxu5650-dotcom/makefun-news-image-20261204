#!/usr/bin/env python3
"""Deterministic one-image summary of the day's world news.

Renders the stories below to entry.png (1024x1024) in the directory
named by MAKEFUN_OUTPUT_DIR (default: ./output).

Pure standard library: the PNG is encoded by hand (zlib-compressed
scanlines) and the text is drawn with a small 5x7 bitmap font embedded
below, so the script needs nothing installed. No network, no clock,
no randomness: running it twice produces byte-identical output.
"""
import os
import struct
import zlib

DATE_LABEL = "4 DECEMBER 2026"
DAY_LABEL = "FRIDAY"

STORIES = [
    ("Houthis strike Saudi base, four killed",
     "Yemen's Iran-aligned Houthis hit a military base in Saudi Arabia, "
     "killing Syria's navy commander and three other Syrian officers."),
    ("Blast kills five at Russian nuclear centre",
     "Five staff die in a fire at the Sarov nuclear research facility. "
     "Officials say radiation levels are normal and there is no public risk."),
    ("Kremlin's fake call transcript denounced",
     "Moscow reads out a bogus transcript of a purported Burnham-Macron "
     "call; London and Paris dismiss it as a fabrication."),
    ("US hails Iran pressure campaign",
     "Treasury Secretary Bessent calls the Iran sanctions drive an "
     "'unequivocal success' as Tehran hosts a summit of neighbours."),
    ("DoorDash hit by AI-enabled breach",
     "DoorDash says hackers used AI tools to access customer data, "
     "the latest in a run of AI-aided cyberattacks on big firms."),
    ("OpenAI trails its own revenue targets",
     "OpenAI's revenue growth stalls in its year-end push, dragging "
     "AI stocks lower around the world."),
    ("EU frees EUR 1.8bn for Ukraine defence",
     "The European Union releases nearly 1.8 billion euros in extra "
     "defence funding, earmarked for air defence and other priorities."),
]

SOURCES = "Sources: AP, BBC, Reuters, WSJ, The Hindu, Al Jazeera"
TAGLINE = "One image. Seven stories. The day, at a glance."

W, H = 1024, 1024
BG = (13, 22, 38)        # deep navy
PANEL = (19, 32, 54)     # card navy
GOLD = (212, 175, 55)
WHITE = (245, 247, 250)
MUTED = (176, 190, 208)
LINE = (46, 64, 92)

# 5x7 bitmap font. Each glyph is 7 rows of 5 pixels ('#' = ink).
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".....", "..#.."),
    ",": (".....", ".....", ".....", ".....", "..#..", "..#..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    ":": (".....", "..#..", ".....", ".....", ".....", "..#..", "....."),
    ";": (".....", "..#..", ".....", ".....", "..#..", ".#...", "....."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "%": ("##..#", "##.#.", "....#", "...#.", "..#..", ".#...", "#..##"),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
}


def new_canvas():
    return bytearray(bytes(BG) * (W * H))


def rect(px, x, y, w, h, color):
    """Fill a solid rectangle, clipped to the canvas."""
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    if x0 >= x1 or y0 >= y1:
        return
    row = bytes(color) * (x1 - x0)
    for yy in range(y0, y1):
        off = (yy * W + x0) * 3
        px[off:off + len(row)] = row


def rect_outline(px, x, y, w, h, color):
    """Draw a 1px border around a rectangle."""
    rect(px, x, y, w, 1, color)
    rect(px, x, y + h - 1, w, 1, color)
    rect(px, x, y, 1, h, color)
    rect(px, x + w - 1, y, 1, h, color)


def text_width(text, scale):
    if not text:
        return 0
    return len(text) * 6 * scale - scale


def draw_text(px, x, y, text, scale, color):
    cx = x
    for ch in text.upper():
        glyph = FONT.get(ch, FONT[" "])
        for gy, row in enumerate(glyph):
            for gx, cell in enumerate(row):
                if cell == "#":
                    rect(px, cx + gx * scale, y + gy * scale, scale, scale, color)
        cx += 6 * scale
    return cx


def wrap(text, scale, max_w):
    """Word-wrap text to lines whose pixel width fits max_w."""
    max_chars = max(1, (max_w + scale) // (6 * scale))
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def render():
    px = new_canvas()
    mx = 56  # margin

    # Header
    draw_text(px, mx, 40, "THE WORLD IN ONE IMAGE", 3, GOLD)
    draw_text(px, mx, 74, DATE_LABEL, 8, WHITE)
    day_w = text_width(DAY_LABEL, 3)
    draw_text(px, W - mx - day_w, 46, DAY_LABEL, 3, MUTED)
    rect(px, mx, 170, W - 2 * mx, 3, GOLD)

    # Story cards
    y = 196
    card_h, gap = 100, 8
    tx = mx + 64
    tw = W - mx - tx - 20
    for i, (headline, summary) in enumerate(STORIES, 1):
        rect(px, mx, y, W - 2 * mx, card_h, PANEL)
        rect_outline(px, mx, y, W - 2 * mx, card_h, LINE)
        draw_text(px, mx + 18, y + 36, str(i), 4, GOLD)
        draw_text(px, tx, y + 10, headline, 3, WHITE)
        ly = y + 44
        for line in wrap(summary, 2, tw)[:3]:
            draw_text(px, tx, ly, line, 2, MUTED)
            ly += 18
        y += card_h + gap

    # Footer
    rect(px, mx, y + 6, W - 2 * mx, 1, LINE)
    draw_text(px, mx, y + 18, SOURCES, 2, MUTED)
    draw_text(px, mx, y + 40, TAGLINE, 2, MUTED)
    return px


def encode_png(px):
    raw = bytearray()
    stride = W * 3
    for yy in range(H):
        raw.append(0)  # filter: none
        raw += px[yy * stride:(yy + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(encode_png(render()))
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
