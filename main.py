#!/usr/bin/env python3
"""Draw the Cutest Puppy — pure stdlib procedural drawing.

Program draws ONE image of a cute puppy to /output/entry.png.
No network, no extra files, no Pillow — own PNG encoder (zlib + struct).
Variant is chosen by env PUPPY_VARIANT (1..6); default 1.
"""
import os
import struct
import zlib
import math

W, H = 1024, 1024

VARIANT = int(os.environ.get("PUPPY_VARIANT", "1"))

# ---------------------------------------------------------------- pixel buffer
img = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        img[i:i + 3] = bytes(c)


def clamp(v, lo=0, hi=255):
    return max(lo, min(hi, int(v)))


def blend(x, y, c, a):
    """Alpha-blend colour c (0..1 alpha) over existing pixel."""
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            img[i + k] = clamp(img[i + k] * (1 - a) + c[k] * a)


def circle(cx, cy, r, c, a=1.0):
    r2 = r * r
    for y in range(int(cy - r), int(cy + r) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            dx, dy = x - cx, y - cy
            if dx * dx + dy * dy <= r2:
                if a >= 1.0:
                    px(x, y, c)
                else:
                    blend(x, y, c, a)


def ellipse(cx, cy, rx, ry, c, a=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            dx, dy = (x - cx) / rx, (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                if a >= 1.0:
                    px(x, y, c)
                else:
                    blend(x, y, c, a)


def poly(points, c, a=1.0):
    """Scanline fill of a simple polygon."""
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                t = (y - y1) / (y2 - y1)
                xs.append(x1 + t * (x2 - x1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                if a >= 1.0:
                    px(x, y, c)
                else:
                    blend(x, y, c, a)


def disc_aa(cx, cy, r, c):
    """Filled circle with soft 2px anti-aliased edge."""
    for y in range(int(cy - r - 2), int(cy + r + 3)):
        for x in range(int(cx - r - 2), int(cx + r + 3)):
            d = math.hypot(x - cx, y - cy)
            if d <= r - 1:
                px(x, y, c)
            elif d <= r + 1:
                blend(x, y, c, (r + 1 - d) / 2.0)


def ellipse_aa(cx, cy, rx, ry, c):
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if d <= 0.985:
                px(x, y, c)
            elif d <= 1.02:
                blend(x, y, c, (1.02 - d) / 0.035)


# ---------------------------------------------------------------- palette
def variant_palette(v):
    """(fur, fur_dark, ear, bg_top, bg_bot, accent) per variant."""
    return {
        1: ((245, 205, 140), (214, 164, 96), (150, 96, 52),
            (255, 236, 200), (255, 214, 178), (255, 150, 170)),
        2: ((232, 190, 150), (198, 148, 106), (120, 74, 44),
            (214, 240, 255), (255, 226, 214), (255, 170, 120)),
        3: ((250, 222, 170), (226, 182, 120), (176, 118, 66),
            (255, 220, 232), (255, 240, 214), (255, 120, 150)),
        4: ((210, 170, 130), (176, 132, 92), (96, 60, 36),
            (224, 248, 220), (255, 244, 200), (140, 210, 160)),
        5: ((248, 214, 160), (220, 172, 104), (140, 88, 48),
            (232, 226, 255), (255, 222, 232), (190, 150, 255)),
        6: ((240, 198, 138), (206, 154, 90), (128, 80, 42),
            (255, 244, 214), (255, 204, 190), (255, 190, 80)),
    }[v]


FUR, FUR_D, EAR, BG_TOP, BG_BOT, ACCENT = variant_palette(VARIANT)

CREAM = (255, 248, 235)
WHITE = (255, 255, 255)
BLACK = (40, 30, 28)
DARK = (58, 42, 34)
NOSE = (52, 36, 36)
PINK = (255, 150, 165)
PINK_D = (235, 110, 130)
TONGUE = (255, 130, 150)
BLUSH = (255, 140, 150)
EYE_BROWN = (92, 58, 32)
GRASS = (150, 205, 130)
GRASS_D = (120, 185, 105)

# ---------------------------------------------------------------- background
for y in range(H):
    t = y / (H - 1)
    for k in range(3):
        v = BG_TOP[k] * (1 - t) + BG_BOT[k] * t
        # fill row
    # faster: write whole row
    row = bytes([clamp(BG_TOP[k] * (1 - t) + BG_BOT[k] * t) for k in range(3)])
    img[y * W * 3:(y + 1) * W * 3] = row * W

# soft sun glow top-left
for y in range(0, 420):
    for x in range(0, 420):
        d = math.hypot(x - 150, y - 140)
        if d < 260:
            blend(x, y, (255, 250, 210), max(0.0, (260 - d) / 260) * 0.55)
circle(150, 140, 78, (255, 244, 180))
circle(150, 140, 62, (255, 250, 205))

# fluffy clouds
for (cx, cy, s) in [(820, 130, 1.0), (880, 165, 0.75), (120, 330, 0.8),
                    (880, 320, 0.6), (700, 90, 0.55)]:
    for (ox, oy, r) in [(-55, 8, 34), (0, -6, 44), (55, 10, 36), (-20, 14, 38),
                        (25, 16, 34)]:
        disc_aa(cx + ox * s, cy + oy * s, r * s, (255, 255, 255))

# grass hill at bottom
poly([(0, 1024), (0, 880), (240, 850), (512, 872), (780, 848), (1024, 878),
      (1024, 1024)], GRASS)
poly([(0, 1024), (0, 930), (300, 905), (620, 928), (1024, 902), (1024, 1024)],
     GRASS_D)

# flowers on the grass
for (fx, fy, petal) in [(90, 930, (255, 170, 190)), (180, 962, (255, 220, 120)),
                        (920, 940, (255, 170, 190)), (840, 968, (190, 170, 255)),
                        (700, 950, (255, 220, 120)), (300, 945, (255, 255, 255))]:
    for ang in range(0, 360, 72):
        a = math.radians(ang)
        disc_aa(fx + int(13 * math.cos(a)), fy + int(13 * math.sin(a)), 9, petal)
    disc_aa(fx, fy, 8, (255, 200, 60))

# butterflies
def butterfly(bx, by, s, c1, c2):
    for (ox, oy, rx, ry, c) in [(-16, -8, 20, 13, c1), (16, -8, 20, 13, c1),
                                (-14, 12, 15, 10, c2), (14, 12, 15, 10, c2)]:
        ellipse(bx + ox * s, by + oy * s, rx * s, ry * s, c)
    ellipse(bx, by, 4 * s, 12 * s, DARK)


butterfly(830, 250, 0.9, (255, 170, 200), (255, 200, 220))
butterfly(160, 470, 0.75, (170, 200, 255), (200, 220, 255))

# ---------------------------------------------------------------- puppy body
# tail (wagging, smooth curved tail behind body)
def _bez(p0, p1, p2, t):
    return ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])


for _i in range(41):
    _t = _i / 40
    _x, _y = _bez((700, 740), (790, 700), (800, 560), _t)
    _r = 30 - 8 * _t
    disc_aa(int(_x), int(_y), int(_r), FUR)
disc_aa(800, 560, 14, CREAM)
# back paws / haunches
ellipse_aa(330, 880, 95, 62, FUR)
ellipse_aa(694, 880, 95, 62, FUR)
ellipse_aa(330, 900, 70, 34, CREAM)
ellipse_aa(694, 900, 70, 34, CREAM)
# body
ellipse_aa(512, 800, 205, 165, FUR)
ellipse_aa(512, 830, 150, 120, CREAM)  # chest patch
# front paws
ellipse_aa(410, 930, 62, 40, FUR)
ellipse_aa(614, 930, 62, 40, FUR)
for px_ in (388, 410, 432):
    circle(px_, 946, 3, FUR_D)
for px_ in (592, 614, 636):
    circle(px_, 946, 3, FUR_D)

# ---------------------------------------------------------------- head
# floppy ears (behind head, wide so they show beside the head)
poly([(300, 300), (222, 470), (268, 560), (360, 540), (400, 430), (392, 320)], EAR)
poly([(724, 300), (802, 470), (756, 560), (664, 540), (624, 430), (632, 320)], EAR)
ellipse_aa(300, 470, 58, 100, EAR)
ellipse_aa(724, 470, 58, 100, EAR)
# ear inner highlight
ellipse_aa(300, 480, 28, 58, (176, 118, 66))
ellipse_aa(724, 480, 28, 58, (176, 118, 66))

# head base
ellipse_aa(512, 470, 225, 205, FUR)
# forehead patch
ellipse_aa(512, 330, 120, 80, CREAM)
# eye patches (variant 2/4: darker patches)
if VARIANT in (2, 4):
    ellipse_aa(415, 430, 78, 62, FUR_D)
    ellipse_aa(609, 430, 78, 62, FUR_D)

# muzzle
ellipse_aa(512, 600, 150, 105, CREAM)
ellipse_aa(512, 615, 118, 78, WHITE)

# ---- eyes: huge, glossy, the cuteness anchor
def eye(cx, cy):
    disc_aa(cx, cy, 52, WHITE)                       # white of eye
    disc_aa(cx, cy, 40, EYE_BROWN)                   # iris
    disc_aa(cx, cy, 30, (52, 30, 20))                # pupil
    disc_aa(cx - 14, cy - 16, 15, WHITE)             # big highlight
    disc_aa(cx + 12, cy + 12, 7, WHITE)              # small highlight
    # lashes
    for ang in (200, 230, 260):
        a = math.radians(ang)
        x1 = cx + int(48 * math.cos(a)); y1 = cy + int(48 * math.sin(a))
        x2 = cx + int(62 * math.cos(a)); y2 = cy + int(62 * math.sin(a))
        for t in range(11):
            tt = t / 10
            px(int(x1 + (x2 - x1) * tt), int(y1 + (y2 - y1) * tt), DARK)


eye(415, 445)
eye(609, 445)

# blush cheeks
ellipse_aa(345, 560, 42, 26, BLUSH, )
ellipse_aa(679, 560, 42, 26, BLUSH)
# soft blush (alpha overlay)
for (bx, by) in [(345, 560), (679, 560)]:
    for y in range(by - 26, by + 27):
        for x in range(bx - 42, bx + 43):
            if ((x - bx) / 42) ** 2 + ((y - by) / 26) ** 2 <= 1:
                blend(x, y, (255, 120, 135), 0.45)

# ---- nose + mouth + tongue
# nose (rounded triangle)
poly([(462, 560), (562, 560), (540, 600), (512, 612), (484, 600)], NOSE)
disc_aa(492, 568, 8, (120, 90, 90))
# philtrum + mouth
for t in range(21):
    tt = t / 20
    px(512, 612 + int(2 * tt), NOSE)
    # mouth curves
    for (sx, ex) in [(512, 452), (512, 572)]:
        pass
# mouth: two arcs (2px thick)
for ang in range(0, 181, 2):
    a = math.radians(ang)
    for (cxm, sgn) in [(512, -1), (512, 1)]:
        x = cxm + sgn * (58 - 58 * math.cos(a)) if sgn > 0 else cxm - 58 + 58 * math.cos(a)
        y = 622 + int(30 * math.sin(a))
        disc_aa(int(x), y, 2, DARK)
# tongue (happy, sticking out)
ellipse_aa(512, 670, 42, 38, TONGUE)
ellipse_aa(512, 660, 30, 26, (255, 160, 175))
for t in range(9):
    px(512, 640 + t * 3, (235, 110, 130))

# head top tuft
for (tx, ty, r) in [(470, 268, 26), (512, 252, 30), (554, 268, 26)]:
    disc_aa(tx, ty, r, FUR)
disc_aa(512, 258, 20, CREAM)

# tiny hearts floating near head
def heart(hx, hy, s, c):
    for (ox, oy, r) in [(-9, -4, 11), (9, -4, 11)]:
        disc_aa(hx + ox * s, hy + oy * s, r * s, c)
    poly([(hx - 19 * s, hy - 2 * s), (hx + 19 * s, hy - 2 * s),
          (hx, hy + 20 * s)], c)


heart(210, 250, 0.9, PINK)
heart(820, 420, 0.8, PINK)
heart(905, 600, 0.65, (255, 190, 200))

# soft vignette (warm, subtle)
for y in range(H):
    for x in range(W):
        d = math.hypot((x - 512) / 512, (y - 512) / 512)
        if d > 0.92:
            blend(x, y, (255, 230, 200), min(0.18, (d - 0.92) * 1.2))

# ---------------------------------------------------------------- PNG encode
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    c += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return c


raw = bytearray()
for y in range(H):
    raw.append(0)
    raw += img[y * W * 3:(y + 1) * W * 3]

png = b"\x89PNG\r\n\x1a\n"
png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
png += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
png += chunk(b"IEND", b"")

out = os.environ.get("ENTRY_OUT", "/output/entry.png")
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
with open(out, "wb") as f:
    f.write(png)
print("wrote", out, len(png), "bytes, variant", VARIANT)
