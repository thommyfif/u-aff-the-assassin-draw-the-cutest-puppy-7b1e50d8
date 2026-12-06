#!/usr/bin/env python3
"""Draw the Cutest Puppy -- make.fun bounty entry.

A pure-stdlib Python program: it draws one cute puppy entirely with code
(vector shapes rasterised by hand) and writes exactly one file,
/output/entry.png (1024x1024, deterministic, no network, no randomness).

The drawing: a big-headed cream puppy with floppy chocolate ears, one tan
eye-patch, huge glossy eyes, a pink tongue peeking out, rosy cheeks, front
paws tucked in front, a little pink bow and floating hearts -- the whole
picture built to make the viewer say "aww" at first glance.
"""

import math
import os
import struct
import zlib

# ---------------------------------------------------------------- canvas ----
W = H = 1024
SS = 2                      # supersample factor (anti-aliasing)
SW, SH = W * SS, H * SS
OUT = "/output/entry.png"

canvas = bytearray(SW * SH * 3)


def sc(v):
    """Scale a 1024-space coordinate into supersampled space."""
    return int(round(v * SS))


def _row_span(y, x0, x1, color):
    if y < 0 or y >= SH:
        return
    x0 = max(0, int(math.floor(x0)))
    x1 = min(SW - 1, int(math.ceil(x1)))
    if x1 < x0:
        return
    base = (y * SW + x0) * 3
    n = x1 - x0 + 1
    canvas[base:base + 3 * n] = bytes(color) * n


def fill_rect(x0, y0, x1, y1, color):
    for y in range(sc(y0), sc(y1) + 1):
        _row_span(y, sc(x0), sc(x1), color)


def fill_ellipse(cx, cy, rx, ry, color):
    cx, cy, rx, ry = sc(cx), sc(cy), sc(rx), sc(ry)
    if rx <= 0 or ry <= 0:
        return
    for y in range(max(0, cy - ry), min(SH - 1, cy + ry) + 1):
        t = (y - cy) / ry
        d = 1.0 - t * t
        if d < 0:
            continue
        dx = rx * math.sqrt(d)
        _row_span(y, cx - dx, cx + dx, color)


def fill_circle(cx, cy, r, color):
    fill_ellipse(cx, cy, r, r, color)


def fill_rot_ellipse(cx, cy, rx, ry, deg, color):
    """Filled ellipse rotated by deg degrees (clockwise positive)."""
    cx, cy, rx, ry = sc(cx), sc(cy), sc(rx), sc(ry)
    th = math.radians(deg)
    c, s = math.cos(th), math.sin(th)
    irx2, iry2 = 1.0 / (rx * rx), 1.0 / (ry * ry)
    a = c * c * irx2 + s * s * iry2
    y0 = int(cy - (abs(s) * rx + abs(c) * ry)) - 1
    y1 = int(cy + (abs(s) * rx + abs(c) * ry)) + 1
    for y in range(max(0, y0), min(SH - 1, y1) + 1):
        u = y - cy
        b = 2.0 * u * c * s * (irx2 - iry2)
        cc = u * u * (s * s * irx2 + c * c * iry2) - 1.0
        disc = b * b - 4.0 * a * cc
        if disc < 0:
            continue
        root = math.sqrt(disc) / (2.0 * a)
        mid = -b / (2.0 * a)
        _row_span(y, cx + mid - root, cx + mid + root, color)


def fill_poly(points, color):
    """Scanline fill of a polygon given in 1024-space points."""
    pts = [(sc(x), sc(y)) for x, y in points]
    ys = [p[1] for p in pts]
    y0, y1 = max(0, min(ys)), min(SH - 1, max(ys))
    n = len(pts)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x1, y1p = pts[i]
            x2, y2p = pts[(i + 1) % n]
            if (y1p <= y < y2p) or (y2p <= y < y1p):
                t = (y - y1p) / (y2p - y1p)
                xs.append(x1 + t * (x2 - x1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _row_span(y, xs[i], xs[i + 1], color)


def disc(x, y, r, color):
    fill_circle(x, y, r, color)


def chain(points, r, color):
    """Thick polyline drawn as a chain of discs (for mouth / toes)."""
    for i in range(len(points) - 1):
        x1, y1 = points[i]
        x2, y2 = points[i + 1]
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / (r * 0.7)) + 1)
        for k in range(steps + 1):
            t = k / steps
            disc(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, color)


def mix(a, b, t):
    """Blend colour a towards b by t (0 = a, 1 = b)."""
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def soft_ellipse(cx, cy, rx, ry, color, bg, steps=5):
    """Soft-edged ellipse: concentric pre-blended rings, brightest at the
    centre fading to the background at the rim, no alpha needed."""
    for i in range(steps, 0, -1):
        t = i / steps
        fill_ellipse(cx, cy, rx * t, ry * t, mix(color, bg, t * t))


def arc_points(cx, cy, rx, ry, a0, a1, steps=24):
    pts = []
    for k in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * k / steps)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    return pts


def heart(cx, cy, s, color):
    """A small heart centred at (cx, cy), size s."""
    disc(cx - s * 0.32, cy - s * 0.18, s * 0.34, color)
    disc(cx + s * 0.32, cy - s * 0.18, s * 0.34, color)
    fill_poly([(cx - s * 0.62, cy - s * 0.05),
               (cx + s * 0.62, cy - s * 0.05),
               (cx, cy + s * 0.75)], color)


def paw_print(cx, cy, s, color):
    fill_ellipse(cx, cy + s * 0.28, s * 0.42, s * 0.32, color)
    for dx, dy in ((-0.42, -0.28), (0.0, -0.42), (0.42, -0.28)):
        fill_ellipse(cx + dx * s, cy + dy * s, s * 0.16, s * 0.20, color)


# ---------------------------------------------------------------- colours ---
CREAM = (247, 227, 195)     # puppy fur
CREAM_LT = (253, 243, 223)   # belly / muzzle
TAN = (216, 154, 91)         # eye patch
EAR = (107, 66, 38)          # floppy ears
EAR_IN = (138, 90, 51)       # inner ear
DARK = (43, 27, 18)          # eyes / nose outline
NOSE = (58, 33, 21)
TONGUE = (244, 154, 168)
TONGUE_DK = (232, 120, 138)
BLUSH = (246, 168, 168)
BOW = (232, 93, 117)
BOW_DK = (206, 62, 88)
BG_TOP = (255, 248, 236)
BG_BOT = (255, 227, 194)
GLOW = (255, 239, 214)
SHADOW = (233, 196, 158)
LINE = (94, 58, 34)          # mouth / toe lines
PAW_FAINT = (243, 214, 178)


def draw():
    # ---- background: warm vertical gradient in soft bands ----
    bands = 48
    for i in range(bands):
        y0 = i * H / bands
        y1 = (i + 1) * H / bands
        fill_rect(0, y0, W, y1, mix(BG_TOP, BG_BOT, i / (bands - 1)))

    # ---- soft glow behind the puppy ----
    soft_ellipse(512, 430, 400, 380, GLOW, mix(BG_TOP, BG_BOT, 0.42), 6)

    # ---- faint paw prints drifting in the background ----
    for cx, cy, s, rot in ((150, 210, 34, -20), (880, 190, 30, 18),
                           (120, 700, 28, 12), (905, 690, 34, -15),
                           (255, 120, 24, 25)):
        paw_print(cx, cy, s, PAW_FAINT)

    # ---- ground shadow ----
    soft_ellipse(512, 918, 270, 44, SHADOW, mix(BG_TOP, BG_BOT, 0.9), 5)

    # ---- tail wagging out to the right, behind the body ----
    fill_rot_ellipse(712, 800, 78, 34, -38, TAN)
    disc(760, 742, 40, TAN)
    disc(760, 742, 24, CREAM_LT)

    # ---- body: sitting puppy, belly patch ----
    fill_ellipse(512, 770, 212, 192, CREAM)
    fill_ellipse(512, 812, 142, 128, CREAM_LT)

    # ---- head ----
    fill_circle(512, 430, 265, CREAM)

    # ---- tan patch over the left eye ----
    fill_ellipse(412, 348, 112, 96, TAN)

    # ---- floppy ears, hanging beside the head ----
    fill_rot_ellipse(268, 448, 92, 178, 24, EAR)
    fill_rot_ellipse(756, 448, 92, 178, -24, EAR)
    fill_rot_ellipse(288, 462, 52, 118, 24, EAR_IN)
    fill_rot_ellipse(736, 462, 52, 118, -24, EAR_IN)

    # ---- little pink bow on the right ear: two loops + a knot ----
    fill_rot_ellipse(694, 292, 34, 20, -28, BOW)
    fill_rot_ellipse(764, 292, 34, 20, 28, BOW)
    fill_rot_ellipse(694, 292, 20, 11, -28, BOW_DK)
    fill_rot_ellipse(764, 292, 20, 11, 28, BOW_DK)
    disc(729, 292, 15, BOW_DK)

    # ---- blush cheeks (soft, under the eyes) ----
    soft_ellipse(330, 545, 58, 34, BLUSH, CREAM, 4)
    soft_ellipse(694, 545, 58, 34, BLUSH, CREAM, 4)

    # ---- muzzle bumps ----
    fill_circle(468, 588, 40, CREAM_LT)
    fill_circle(556, 588, 40, CREAM_LT)

    # ---- tongue peeking out below the mouth ----
    fill_ellipse(512, 648, 44, 58, TONGUE)
    fill_ellipse(512, 648, 44, 58, TONGUE)  # solid core
    chain([(512, 622), (512, 668)], 3, TONGUE_DK)

    # ---- nose: soft rounded triangle with a shine ----
    fill_poly([(512, 512), (472, 548), (552, 548)], NOSE)
    disc(512, 524, 26, NOSE)
    disc(480, 540, 18, NOSE)
    disc(544, 540, 18, NOSE)
    fill_ellipse(496, 526, 12, 8, (255, 255, 255))

    # ---- mouth: two gentle curves meeting under the nose ----
    chain(arc_points(478, 566, 34, 26, 15, 165, 18), 5, LINE)
    chain(arc_points(546, 566, 34, 26, 15, 165, 18), 5, LINE)

    # ---- huge glossy eyes ----
    for ex in (420, 604):
        disc(ex, 420, 54, DARK)
        disc(ex, 420, 54, DARK)
        disc(ex - 17, 400, 17, (255, 255, 255))   # big sparkle
        disc(ex + 19, 440, 8, (255, 255, 255))    # small sparkle
        disc(ex + 2, 424, 5, (120, 90, 70))       # warm glint
    # ---- happy eyebrow arcs ----
    chain(arc_points(420, 392, 52, 26, 205, 335, 14), 6, TAN)
    chain(arc_points(604, 392, 52, 26, 205, 335, 14), 6, TAN)

    # ---- whisker dots on the muzzle ----
    for dx in (-1, 1):
        for dy, dd in ((576, 66), (596, 92), (586, 116)):
            disc(512 + dx * dd, dy, 4, (190, 150, 110))

    # ---- front paws tucked in front of the body ----
    fill_ellipse(418, 898, 88, 62, CREAM)
    fill_ellipse(606, 898, 88, 62, CREAM)
    for px in (418, 606):
        chain([(px - 26, 872), (px - 26, 922)], 4, LINE)
        chain([(px + 26, 872), (px + 26, 922)], 4, LINE)

    # ---- floating hearts ----
    heart(196, 178, 30, (244, 150, 160))
    heart(848, 148, 24, (244, 150, 160))
    heart(884, 330, 18, (248, 178, 182))


def downsample():
    """Box-average the 2x supersampled canvas down to 1024x1024 RGB."""
    out = bytearray(W * H * 3)
    for oy in range(H):
        r0 = canvas[(oy * 2) * SW * 3:(oy * 2 + 1) * SW * 3]
        r1 = canvas[(oy * 2 + 1) * SW * 3:(oy * 2 + 2) * SW * 3]
        o = oy * W * 3
        for ox in range(W):
            i = ox * 6
            out[o + ox * 3] = (r0[i] + r0[i + 3] + r1[i] + r1[i + 3] + 2) // 4
            out[o + ox * 3 + 1] = (r0[i + 1] + r0[i + 4] + r1[i + 1] + r1[i + 4] + 2) // 4
            out[o + ox * 3 + 2] = (r0[i + 2] + r0[i + 5] + r1[i + 2] + r1[i + 5] + 2) // 4
    return out


def write_png(rgb, path):
    """Write 1024x1024 RGB bytes as a PNG (stdlib only, adaptive filter)."""
    raw = bytearray()
    prev = bytes(W * 3)
    for y in range(H):
        row = bytes(rgb[y * W * 3:(y + 1) * W * 3])
        up = bytes((b - p) & 0xFF for b, p in zip(row, prev))
        cost_none = sum(abs(b if b < 128 else b - 256) for b in row)
        cost_up = sum(abs(b if b < 128 else b - 256) for b in up)
        if cost_up < cost_none:
            raw.append(2)
            raw.extend(up)
        else:
            raw.append(0)
            raw.extend(row)
        prev = row
    data = zlib.compress(bytes(raw), 9)

    def chunk(typ, payload):
        c = struct.pack(">I", len(payload)) + typ + payload
        return c + struct.pack(">I", zlib.crc32(typ + payload) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", data)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    rgb = downsample()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    size = write_png(rgb, OUT)
    print(f"wrote {OUT}: {W}x{H}, {size} bytes")


if __name__ == "__main__":
    main()
