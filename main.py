#!/usr/bin/env python3
"""Draw the world news of Monday 7 December 2026 as a newspaper front page.

Stdlib only, no network, fully deterministic: the same bytes on every run.
Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).

Page: masthead, one lead story (Gaza), four smaller stories in a 2x2 grid
(Pakistan, Gambia, MI6/AI, Canada football). Every story is dated
Monday 7 December 2026 and names its source on the page.
"""
import math
import os
import struct
import zlib

W, H = 1024, 1024

# --- palette ---
PAPER = (247, 243, 234)
INK = (22, 22, 28)
NAVY = (18, 38, 66)
RED = (178, 34, 34)
GREY = (96, 96, 102)
LIGHT = (232, 226, 212)
SKY = (198, 214, 228)
GREEN = (34, 110, 72)

# --- 5x7 bitmap font (7 rows of 5 chars each) ---
F = {}
def _g(ch, rows):
    F[ch] = rows

_g('A', ("01110","10001","10001","11111","10001","10001","10001"))
_g('B', ("11110","10001","10001","11110","10001","10001","11110"))
_g('C', ("01110","10001","10000","10000","10000","10001","01110"))
_g('D', ("11110","10001","10001","10001","10001","10001","11110"))
_g('E', ("11111","10000","10000","11110","10000","10000","11111"))
_g('F', ("11111","10000","10000","11110","10000","10000","10000"))
_g('G', ("01110","10001","10000","10111","10001","10001","01111"))
_g('H', ("10001","10001","10001","11111","10001","10001","10001"))
_g('I', ("01110","00100","00100","00100","00100","00100","01110"))
_g('J', ("00111","00010","00010","00010","00010","10010","01100"))
_g('K', ("10001","10010","10100","11000","10100","10010","10001"))
_g('L', ("10000","10000","10000","10000","10000","10000","11111"))
_g('M', ("10001","11011","10101","10101","10001","10001","10001"))
_g('N', ("10001","11001","10101","10011","10001","10001","10001"))
_g('O', ("01110","10001","10001","10001","10001","10001","01110"))
_g('P', ("11110","10001","10001","11110","10000","10000","10000"))
_g('Q', ("01110","10001","10001","10001","10101","10010","01101"))
_g('R', ("11110","10001","10001","11110","10100","10010","10001"))
_g('S', ("01111","10000","10000","01110","00001","00001","11110"))
_g('T', ("11111","00100","00100","00100","00100","00100","00100"))
_g('U', ("10001","10001","10001","10001","10001","10001","01110"))
_g('V', ("10001","10001","10001","10001","10001","01010","00100"))
_g('W', ("10001","10001","10001","10101","10101","10101","01010"))
_g('X', ("10001","10001","01010","00100","01010","10001","10001"))
_g('Y', ("10001","10001","01010","00100","00100","00100","00100"))
_g('Z', ("11111","00001","00010","00100","01000","10000","11111"))
_g('a', ("00000","00000","01110","00001","01111","10001","01111"))
_g('b', ("10000","10000","10110","11001","10001","10001","11110"))
_g('c', ("00000","00000","01110","10001","10000","10001","01110"))
_g('d', ("00001","00001","01101","10011","10001","10001","01111"))
_g('e', ("00000","00000","01110","10001","11111","10000","01110"))
_g('f', ("00110","01001","01000","11110","01000","01000","01000"))
_g('g', ("00000","01111","10001","10001","01111","00001","01110"))
_g('h', ("10000","10000","10110","11001","10001","10001","10001"))
_g('i', ("00100","00000","01100","00100","00100","00100","01110"))
_g('j', ("00010","00000","00110","00010","00010","10010","01100"))
_g('k', ("10000","10000","10010","10100","11000","10100","10010"))
_g('l', ("01100","00100","00100","00100","00100","00100","01110"))
_g('m', ("00000","00000","11010","10101","10101","10101","10101"))
_g('n', ("00000","00000","10110","11001","10001","10001","10001"))
_g('o', ("00000","00000","01110","10001","10001","10001","01110"))
_g('p', ("00000","10110","11001","10001","11110","10000","10000"))
_g('q', ("00000","00000","01101","10011","10001","01111","00001"))
_g('r', ("00000","00000","10110","11001","10000","10000","10000"))
_g('s', ("00000","00000","01111","10000","01110","00001","11110"))
_g('t', ("01000","01000","11100","01000","01000","01000","00110"))
_g('u', ("00000","00000","10001","10001","10001","10011","01101"))
_g('v', ("00000","00000","10001","10001","10001","01010","00100"))
_g('w', ("00000","00000","10001","10101","10101","10101","01010"))
_g('x', ("00000","00000","10001","01010","00100","01010","10001"))
_g('y', ("00000","00000","10001","10001","01111","00001","01110"))
_g('z', ("00000","00000","11111","00010","00100","01000","11111"))
_g('0', ("01110","10001","10011","10101","11001","10001","01110"))
_g('1', ("00100","01100","00100","00100","00100","00100","01110"))
_g('2', ("01110","10001","00001","00110","01000","10000","11111"))
_g('3', ("11111","00010","00100","00010","00001","10001","01110"))
_g('4', ("00010","00110","01010","10010","11111","00010","00010"))
_g('5', ("11111","10000","11110","00001","00001","10001","01110"))
_g('6', ("00110","01000","10000","11110","10001","10001","01110"))
_g('7', ("11111","00001","00010","00100","01000","01000","01000"))
_g('8', ("01110","10001","10001","01110","10001","10001","01110"))
_g('9', ("01110","10001","10001","01111","00001","00010","01100"))
_g('.', ("00000","00000","00000","00000","00000","01100","01100"))
_g(',', ("00000","00000","00000","00000","01100","00100","01000"))
_g(':', ("00000","01100","01100","00000","01100","01100","00000"))
_g(';', ("00000","01100","01100","00000","01100","00100","01000"))
_g('!', ("00100","00100","00100","00100","00100","00000","00100"))
_g('?', ("01110","10001","00001","00010","00100","00000","00100"))
_g("'", ("00100","00100","01000","00000","00000","00000","00000"))
_g('"', ("01010","01010","00000","00000","00000","00000","00000"))
_g('-', ("00000","00000","00000","01110","00000","00000","00000"))
_g('(', ("00010","00100","01000","01000","01000","00100","00010"))
_g(')', ("01000","00100","00010","00010","00010","00100","01000"))
_g('/', ("00001","00010","00010","00100","01000","01000","10000"))
_g('%', ("11001","11010","00010","00100","01000","01011","10011"))
_g('&', ("01100","10010","10100","01000","10101","10010","01101"))
_g('+', ("00000","00100","00100","11111","00100","00100","00000"))
_g('=', ("00000","00000","11111","00000","11111","00000","00000"))
_g('*', ("00000","10101","01110","10101","00000","00000","00000"))
_g(' ', ("00000","00000","00000","00000","00000","00000","00000"))
_g('\u2022', ("00000","00000","01100","01100","01100","00000","00000"))

def _text_width(s, scale):
    return len(s) * 6 * scale - scale

def _wrap(text, width_px, scale):
    """Greedy word wrap; returns list of lines fitting width_px."""
    max_chars = max(1, (width_px + scale) // (6 * scale))
    words = text.split(' ')
    lines, cur = [], ''
    for w in words:
        cand = w if not cur else cur + ' ' + w
        if len(cand) <= max_chars:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            while len(w) > max_chars:
                lines.append(w[:max_chars])
                w = w[max_chars:]
            cur = w
    if cur:
        lines.append(cur)
    return lines

class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def _set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i+3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.rect(x0 - t // 2, y0 - t // 2, t, t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d <= r * r:
                        self._set(xx, yy, c)
                else:
                    if abs(d - r * r) <= r:
                        self._set(xx, yy, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if y0 == y1:
                    continue
                if min(y0, y1) <= y < max(y0, y1):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            if len(xs) >= 2:
                xs.sort()
                self.rect(int(xs[0]), y, int(xs[-1]) - int(xs[0]) + 1, 1, c)

    def text(self, s, x, y, scale, c):
        cx = x
        for ch in s:
            glyph = F.get(ch, F['?'])
            for r, row in enumerate(glyph):
                for col, bit in enumerate(row):
                    if bit == '1':
                        self.rect(cx + col * scale, y + r * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_centred(self, s, cx, y, scale, c):
        self.text(s, cx - _text_width(s, scale) // 2, y, scale, c)

def _png_bytes(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        i = y * cv.w * 3
        raw += cv.px[i:i + cv.w * 3]
    comp = zlib.compress(bytes(raw), 6)
    def chunk(kind, data):
        out = struct.pack('>I', len(data)) + kind + data
        out += struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)
        return out
    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', comp) + chunk(b'IEND', b''))

# ---------- illustrations (drawn shapes only) ----------

def scene_gaza(cv, x, y, w, h):
    """City skyline at dusk with a blast burst above one tower."""
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + w - 52, y + 42, 26, (232, 190, 110))
    base = y + h - 26
    towers = [(0, 92, 46), (52, 130, 40), (98, 76, 52), (156, 118, 44),
              (206, 96, 48), (260, 140, 40), (306, 84, 46)]
    for tx, th, tw in towers:
        cv.rect(x + tx, base - th, tw, th + 26, NAVY)
        for wy in range(base - th + 10, base - 6, 18):
            for wx in range(x + tx + 8, x + tx + tw - 8, 16):
                cv.rect(wx, wy, 5, 6, (232, 190, 110))
    bx, by = x + 124, y + 46
    for ang in range(0, 360, 30):
        r = 34
        ex = bx + int(r * math.cos(math.radians(ang)))
        ey = by + int(r * math.sin(math.radians(ang)))
        cv.line(bx, by, ex, ey, RED, 5)
    cv.circle(bx, by, 15, RED)
    cv.circle(bx, by, 8, (255, 220, 120))
    cv.circle(x + 170, y + 92, 12, GREY)
    cv.circle(x + 196, y + 78, 9, GREY)
    cv.rect(x, base, w, 26, (52, 52, 60))
    cv.text("GAZA CITY", x + 10, base + 6, 2, PAPER)

def scene_mine(cv, x, y, w, h):
    """Mountains and a mine headframe."""
    cv.rect(x, y, w, h, SKY)
    cv.poly([(x, y + h), (x + 40, y + 8), (x + 95, y + h)], NAVY)
    cv.poly([(x + 70, y + h), (x + 140, y + 2), (x + 210, y + h)], (52, 72, 100))
    cv.rect(x, y + h - 8, w, 8, (52, 52, 60))
    tx = x + w - 62
    cv.line(tx, y + h - 8, tx + 18, y + 6, INK, 4)
    cv.line(tx + 36, y + h - 8, tx + 18, y + 6, INK, 4)
    cv.line(tx + 4, y + h - 16, tx + 32, y + h - 16, INK, 3)
    cv.circle(tx + 18, y + 6, 5, RED)
    cv.line(tx + 18, y + 11, tx + 18, y + h - 8, INK, 2)

def scene_ballot(cv, x, y, w, h):
    """Ballot box with a marble dropping in, Gambia flag stripes."""
    cv.rect(x, y, w, h, PAPER)
    cv.rect(x, y + 2, w, 5, RED)
    cv.rect(x, y + 10, w, 5, NAVY)
    cv.rect(x, y + 18, w, 5, GREEN)
    bx, by = x + 18, y + h - 12
    cv.rect(bx, by - 22, 58, 22, NAVY)
    cv.rect(bx - 4, by - 27, 66, 5, NAVY)
    cv.rect(bx + 24, by - 27, 10, 3, INK)
    cv.circle(bx + 96, y + 27, 6, RED)
    cv.line(bx + 96, y + 33, bx + 44, by - 28, INK, 2)
    cv.text("VOTE", bx + 112, y + h - 16, 2, RED)

def scene_ai(cv, x, y, w, h):
    """Robot head with circuit traces."""
    cv.rect(x, y, w, h, LIGHT)
    cv.line(x + 6, y + 8, x + 60, y + 8, NAVY, 2)
    cv.line(x + 6, y + 8, x + 6, y + h - 8, NAVY, 2)
    cv.line(x + w - 6, y + h - 8, x + w - 60, y + h - 8, NAVY, 2)
    cv.line(x + w - 6, y + h - 8, x + w - 6, y + 8, NAVY, 2)
    cv.circle(x + 6, y + 8, 4, RED)
    cv.circle(x + w - 6, y + h - 8, 4, RED)
    hx, hy = x + w // 2 - 34, y + 4
    cv.rect(hx, hy, 68, 34, NAVY)
    cv.rect(hx + 26, hy - 4, 16, 4, NAVY)
    cv.circle(hx + 34, hy - 6, 3, RED)
    cv.circle(hx + 18, hy + 14, 6, (120, 220, 255))
    cv.circle(hx + 50, hy + 14, 6, (120, 220, 255))
    cv.rect(hx + 14, hy + 25, 40, 3, (120, 220, 255))

def scene_ball(cv, x, y, w, h):
    """Football, goal posts and net."""
    cv.rect(x, y, w, h, (214, 232, 196))
    cv.line(x + 14, y + 6, x + 14, y + h - 6, INK, 3)
    cv.line(x + 14, y + 6, x + 92, y + 6, INK, 3)
    cv.line(x + 92, y + 6, x + 92, y + h - 6, INK, 3)
    for ny in range(y + 12, y + h - 6, 8):
        cv.hline(x + 16, ny, 74, (150, 160, 150), 1)
    bx, by = x + w - 52, y + h // 2 + 2
    cv.circle(bx, by, 15, PAPER)
    cv.circle(bx, by, 15, INK, fill=False)
    cv.poly([(bx, by - 6), (bx + 6, by - 2), (bx + 4, by + 5),
             (bx - 4, by + 5), (bx - 6, by - 2)], INK)
    cv.line(bx, by - 15, bx, by - 6, INK, 2)
    cv.line(bx + 14, by - 5, bx + 6, by - 2, INK, 2)
    cv.line(bx + 14, by + 5, bx + 4, by + 5, INK, 2)

# ---------- page ----------

def build():
    cv = Canvas(W, H, PAPER)
    M = 24  # margin

    # masthead
    cv.hline(M, 16, W - 2 * M, INK, 3)
    cv.text_centred("THE WORLD TODAY", W // 2, 30, 8, NAVY)
    cv.text_centred("MONDAY 7 DECEMBER 2026", W // 2, 96, 3, RED)
    cv.hline(M, 122, W - 2 * M, INK, 2)
    cv.hline(M, 127, W - 2 * M, INK, 5)

    # ---- lead story: Gaza ----
    ly = 140
    cv.text("GAZA  \u2022  LEAD STORY", M, ly, 2, RED)
    head = _wrap("ISRAEL KILLS HAMAS MILITARY CHIEF IN GAZA STRIKE",
                 600, 5)
    yy = ly + 26
    for ln in head:
        cv.text(ln, M, yy, 5, INK)
        yy += 38
    body = _wrap("Israel said it killed Nafiz Sobaih, head of Hamas's "
                 "armed wing, in an overnight strike on Gaza City. "
                 "Hamas confirmed his death; six were killed in all.",
                 600, 3)
    yy += 6
    for ln in body:
        cv.text(ln, M, yy, 3, INK)
        yy += 24
    cv.text("Source: Associated Press / Reuters, 7 Dec 2026",
            M, yy + 4, 2, GREY)
    # lead illustration
    scene_gaza(cv, 648, 150, 352, 250)

    cv.hline(M, 432, W - 2 * M, INK, 2)

    # ---- 2x2 grid of smaller stories ----
    cards = [
        dict(kicker="PAKISTAN  \u2022  ATTACK",
             head="MINE ATTACK: NINE DEAD, WORK HALTED",
             body="Barrick halted work at Reko Diq after gunmen stormed "
                  "the camp, killing nine and seizing 23 hostages.",
             source="Source: CNN, 7 Dec 2026",
             scene=scene_mine),
        dict(kicker="GAMBIA  \u2022  ELECTION",
             head="BARROW LEADS IN GAMBIA COUNT",
             body="Barrow leads the count toward a third term, ahead of "
                  "Darboe; the result is due today.",
             source="Source: Afrikeye, 7 Dec 2026",
             scene=scene_ballot),
        dict(kicker="BRITAIN  \u2022  SECURITY",
             head="MI6 CHIEF WARNS OF AI PERIL",
             body="Britain's MI6 chief warned AI brings serious cyber "
                  "peril, but said conflict with Russia is not "
                  "inevitable.",
             source="Source: Associated Press, 7 Dec 2026",
             scene=scene_ai),
        dict(kicker="SPORT  \u2022  FOOTBALL",
             head="CANADA WIN THIRD WOMEN'S TITLE",
             body="Canada beat Jamaica 3-1 to win the CONCACAF women's "
                  "championship, a third title for the Olympic "
                  "champions.",
             source="Source: The Daily Jagran, 7 Dec 2026",
             scene=scene_ball),
    ]
    cw, ch = 476, 272
    xs = [M, M + cw + 24]
    ys = [446, 446 + ch + 12]
    for i, card in enumerate(cards):
        x = xs[i % 2]
        y = ys[i // 2]
        # border (1px outline)
        cv.hline(x, y, cw, INK, 1)
        cv.hline(x, y + ch - 1, cw, INK, 1)
        cv.vline(x, y, ch, INK, 1)
        cv.vline(x + cw - 1, y, ch, INK, 1)
        cv.text(card['kicker'], x + 16, y + 10, 2, RED)
        hl = _wrap(card['head'], cw - 32, 4)
        yy = y + 32
        for ln in hl[:2]:
            cv.text(ln, x + 16, yy, 4, INK)
            yy += 30
        bl = _wrap(card['body'], cw - 32, 3)
        yy = y + 98
        for ln in bl[:5]:
            cv.text(ln, x + 16, yy, 3, INK)
            yy += 24
        # illustration strip + source line
        sy = y + ch - 54
        card['scene'](cv, x + 16, sy, 200, 40)
        sl = _wrap(card['source'], cw - 32 - 216, 2)
        syy = sy + 4
        for ln in sl[:2]:
            cv.text(ln, x + 232, syy, 2, GREY)
            syy += 17

    # footer
    cv.text_centred("ALL STORIES DATED MONDAY 7 DECEMBER 2026  \u2022  "
                    "SOURCES NAMED ON EACH CARD", W // 2, 1006, 2, GREY)
    return cv

def main():
    outdir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(outdir, exist_ok=True)
    data = _png_bytes(build())
    with open(os.path.join(outdir, 'entry.png'), 'wb') as f:
        f.write(data)

if __name__ == '__main__':
    main()
