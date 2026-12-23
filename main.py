# SPDX-License-Identifier: MIT
"""Shiba Barista Latte Art Sprint.

Deterministic, stdlib-only illustration. A focused Shiba Inu barista in a
green apron and cap leans over the cafe counter, tongue poking out in
concentration, one paw tilting a steel milk pitcher so a thin stream of
milk lands exactly in a big ceramic cup. On the coffee surface a cream
rosetta blooms, and the steam curls up into a little heart.
"""
import math
import os
import struct
import zlib

W = H = 1024
SS = 2
SW, SH = W * SS, H * SS
buf = bytearray(SW * SH * 3)


def C(hexstr):
    return tuple(int(hexstr[i:i + 2], 16) for i in (0, 2, 4))


WALL = C("f2dfc0"); WALL_D = C("e6cda3"); TILE = C("7fb5a8"); TILE_D = C("639b8e")
WOOD = C("9a643c"); WOOD_D = C("7c4f2d"); WOOD_L = C("b07a4a")
SHIBA = C("e8973f"); SHIBA_D = C("cf7a28"); SHIBA_L = C("f4ab5c")
CREAM = C("fff3e0"); PINK = C("f2a0a8"); NOSE = C("3a2c28"); INK = C("33302b")
WHITE = C("ffffff"); APRON = C("2e6b5e"); APRON_D = C("245448")
CAP = C("2e6b5e"); SCARF = C("c94f42"); SCARF_D = C("a83e33")
STEEL = C("c9d2d8"); STEEL_D = C("93a3ad"); STEEL_L = C("e8eef2")
CUP = C("fdf8ef"); CUP_D = C("e3d5bd"); CUP_RIM = C("c94f42")
COFFEE = C("6b3f22"); COFFEE_L = C("8a5a33"); MILK = C("fff8ec")
LAMP = C("f7c948"); LEAF = C("4d9a4d"); LEAF_D = C("3a7d3c")
BOARD = C("3c4a44"); CHALK = C("e8f0e8"); SHADOW = C("000000")
STEAM = C("ffffff")


def _span(y, x0, x1, col, alpha=255):
    if y < 0 or y >= SH:
        return
    x0 = max(0, int(x0)); x1 = min(SW - 1, int(x1))
    if x1 < x0:
        return
    r, g, b = col
    base = (y * SW + x0) * 3
    if alpha == 255:
        buf[base:base + (x1 - x0 + 1) * 3] = bytes((r, g, b)) * (x1 - x0 + 1)
    else:
        a = alpha / 255.0; ia = 1.0 - a
        for x in range(x0, x1 + 1):
            i = (y * SW + x) * 3
            buf[i] = int(buf[i] * ia + r * a)
            buf[i + 1] = int(buf[i + 1] * ia + g * a)
            buf[i + 2] = int(buf[i + 2] * ia + b * a)


def rect(x0, y0, x1, y1, col, alpha=255):
    for y in range(int(y0 * SS), int(y1 * SS) + 1):
        _span(y, x0 * SS, x1 * SS, col, alpha)


def ellipse(cx, cy, rx, ry, col, alpha=255, rot=0.0):
    if rot == 0.0:
        for yy in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
            dy = (yy / SS - cy) / ry
            if abs(dy) > 1:
                continue
            dx = rx * math.sqrt(1 - dy * dy)
            _span(yy, (cx - dx) * SS, (cx + dx) * SS, col, alpha)
    else:
        cr, sr = math.cos(rot), math.sin(rot)
        R = max(rx, ry)
        for yy in range(int((cy - R) * SS), int((cy + R) * SS) + 1):
            for xx in range(int((cx - R) * SS), int((cx + R) * SS) + 1):
                px, py = xx / SS - cx, yy / SS - cy
                u = (px * cr + py * sr) / rx
                v = (-px * sr + py * cr) / ry
                if u * u + v * v <= 1:
                    _span(yy, xx, xx, col, alpha)


def circle(cx, cy, r, col, alpha=255):
    ellipse(cx, cy, r, r, col, alpha)


def poly(pts, col, alpha=255):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        y = yy / SS
        nodes = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            _span(yy, nodes[i] * SS, nodes[i + 1] * SS, col, alpha)


def line(x1, y1, x2, y2, w, col, alpha=255):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * SS))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, col, alpha)


def bez(p0, p1, p2, p3, w, col, alpha=255, taper=1.0):
    steps = 90
    for i in range(steps + 1):
        t = i / steps; u = 1 - t
        x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
        circle(x, y, (w / 2) * (1 - (1 - taper) * t), col, alpha)


def outline_ellipse(cx, cy, rx, ry, w, col, a0=0.0, a1=2 * math.pi, alpha=255):
    steps = 420
    for i in range(steps + 1):
        t = a0 + (a1 - a0) * i / steps
        circle(cx + rx * math.cos(t), cy + ry * math.sin(t), w / 2, col, alpha)


def heart(cx, cy, s, col, alpha=255):
    circle(cx - 0.42 * s, cy - 0.25 * s, 0.48 * s, col, alpha)
    circle(cx + 0.42 * s, cy - 0.25 * s, 0.48 * s, col, alpha)
    poly([(cx - 0.86 * s, cy - 0.05 * s), (cx + 0.86 * s, cy - 0.05 * s),
          (cx, cy + 1.0 * s)], col, alpha)


def leaf(cx, cy, length, width, ang, col):
    pts = []
    for i in range(21):
        t = i / 20
        wdt = width * math.sin(math.pi * t)
        pts.append((cx + math.cos(ang) * length * (t - 0.5) - math.sin(ang) * wdt,
                    cy + math.sin(ang) * length * (t - 0.5) + math.cos(ang) * wdt))
    for i in range(20, -1, -1):
        t = i / 20
        wdt = width * math.sin(math.pi * t)
        pts.append((cx + math.cos(ang) * length * (t - 0.5) + math.sin(ang) * wdt,
                    cy + math.sin(ang) * length * (t - 0.5) - math.cos(ang) * wdt))
    poly(pts, col)


def draw():
    # ---------- cafe backdrop ----------
    rect(0, 0, W, 700, WALL)
    # teal tile band behind the counter
    rect(0, 470, W, 700, TILE)
    for x in range(0, W, 86):
        rect(x, 470, x + 4, 700, TILE_D)
    for y in range(470, 700, 58):
        rect(0, y, W, y + 4, TILE_D)
    rect(0, 462, W, 474, TILE_D)

    # menu chalkboard (shapes only, no lettering) top-right
    rect(688, 64, 972, 300, WOOD_D)
    rect(702, 78, 958, 286, BOARD)
    # chalk cup doodle + menu lines
    outline_ellipse(770, 140, 34, 12, 5, CHALK, alpha=200)
    poly([(736, 140), (742, 184), (798, 184), (804, 140)], CHALK, alpha=60)
    outline_ellipse(818, 160, 16, 18, 5, CHALK, alpha=200)
    bez((756, 118), (748, 100), (764, 92), (756, 76), 5, CHALK, alpha=170)
    bez((786, 118), (778, 100), (794, 92), (786, 76), 5, CHALK, alpha=170)
    for i, (y, wdt) in enumerate([(112, 92), (146, 74), (180, 98), (214, 66), (248, 86)]):
        rect(848, y, 848 + wdt, y + 9, CHALK, alpha=190)
        circle(830, y + 5, 6, LAMP, alpha=220)
    rect(726, 226, 800, 234, CHALK, alpha=150)
    rect(726, 250, 776, 258, CHALK, alpha=150)

    # shelf with cups and jars, top-left
    rect(48, 252, 372, 268, WOOD)
    rect(48, 252, 372, 258, WOOD_L)
    for (x, col) in [(84, CUP_RIM), (148, TILE), (212, LAMP)]:
        poly([(x, 206), (x + 6, 252), (x + 46, 252), (x + 52, 206)], col)
        ellipse(x + 26, 206, 26, 8, WHITE, alpha=200)
        outline_ellipse(x + 60, 228, 13, 15, 7, col)
    # jar of coffee beans
    rect(292, 182, 348, 252, C("d8e6e2"), alpha=210)
    rect(288, 172, 352, 186, WOOD_D)
    for (x, y) in [(308, 216), (330, 228), (314, 238), (336, 206), (322, 196)]:
        ellipse(x, y, 10, 7, COFFEE, rot=0.6)
        line(x - 6, y - 3, x + 6, y + 3, 3, COFFEE_L)

    # hanging pendant lamps
    for x in (150, 512):
        line(x, 0, x, 62, 6, INK)
        poly([(x - 52, 118), (x + 52, 118), (x + 24, 62), (x - 24, 62)], APRON)
        ellipse(x, 118, 52, 12, APRON_D)
        circle(x, 126, 17, LAMP)
        circle(x, 150, 62, LAMP, alpha=36)

    # ---------- counter ----------
    rect(0, 700, W, H, WOOD)
    rect(0, 700, W, 736, WOOD_L)
    rect(0, 736, W, 746, WOOD_D)
    for y in range(790, H, 64):
        rect(0, y, W, y + 4, WOOD_D, alpha=160)
    for x in range(120, W, 300):
        rect(x, 746, x + 4, H, WOOD_D, alpha=110)

    # scattered coffee beans + a small spoon on the counter
    for (x, y, a) in [(128, 952, 0.5), (176, 976, -0.4), (918, 958, 0.8), (962, 928, 0.2)]:
        ellipse(x, y, 15, 10, COFFEE, rot=a)
        line(x - 9, y - 4, x + 9, y + 4, 3, COFFEE_L)
    ellipse(872, 892, 34, 15, STEEL, rot=-0.35)
    line(842, 906, 770, 940, 11, STEEL_D)
    line(842, 906, 770, 940, 6, STEEL)

    # ================= THE CUP (foreground right) =================
    ellipse(690, 902, 238, 42, SHADOW, alpha=55)
    # saucer
    ellipse(690, 884, 232, 46, CUP_D)
    ellipse(690, 876, 232, 46, CUP)
    ellipse(690, 876, 168, 32, CUP_D, alpha=140)
    # cup body: big ceramic, slightly tapered, red band
    poly([(512, 716), (868, 716), (828, 876), (552, 876)], CUP)
    poly([(512, 716), (868, 716), (862, 764), (518, 764)], CUP_RIM)
    poly([(522, 800), (858, 800), (852, 830), (528, 830)], CUP_RIM, alpha=90)
    poly([(512, 716), (580, 716), (586, 876), (552, 876)], WHITE, alpha=90)  # sheen
    # handle on the right
    outline_ellipse(892, 792, 58, 66, 30, CUP)
    outline_ellipse(892, 792, 58, 66, 30, CUP_D, a0=0.5, a1=1.6, alpha=160)
    # coffee surface (seen from slightly above)
    ellipse(690, 716, 178, 52, CUP_D)
    ellipse(690, 712, 168, 46, COFFEE)
    ellipse(690, 712, 150, 40, COFFEE_L, alpha=120)
    # --- latte art: cream rosetta with a heart on top ---
    # rosetta leaves fanning from centre toward the barista (left)
    for i in range(5):
        t = i / 4
        cx = 648 - t * 82
        spread = 34 - t * 15
        ellipse(cx, 712 - spread * 0.66, 23 - t * 7, 9 - t * 2.5, MILK, rot=-0.6 + t * 0.3)
        ellipse(cx, 712 + spread * 0.66, 23 - t * 7, 9 - t * 2.5, MILK, rot=0.6 - t * 0.3)
    line(548, 712, 676, 712, 6, MILK)  # rosetta stem
    heart(724, 708, 27, MILK)          # heart crowning the rosetta
    # tiny milk dots around the art
    for (x, y, r) in [(596, 684, 6), (640, 678, 5), (776, 692, 6), (792, 724, 5), (612, 740, 5)]:
        circle(x, y, r, MILK, alpha=220)

    # ================= THE SHIBA BARISTA (left) =================
    ellipse(330, 912, 240, 40, SHADOW, alpha=45)
    # curled tail peeking behind, left
    outline_ellipse(112, 640, 62, 84, 54, SHIBA, a0=0.4, a1=5.4)
    outline_ellipse(112, 640, 62, 84, 30, CREAM, a0=2.4, a1=4.2)
    # body leaning toward the cup
    poly([(168, 900), (186, 560), (268, 452), (420, 452), (486, 580), (500, 900)], SHIBA)
    ellipse(338, 680, 168, 238, SHIBA)
    ellipse(392, 700, 96, 190, CREAM)  # cream chest
    # apron over the chest, with straps, pocket and a paw-print badge
    poly([(268, 900), (292, 566), (452, 566), (478, 900)], APRON)
    poly([(292, 566), (452, 566), (458, 626), (288, 626)], APRON_D)
    line(316, 566, 344, 478, 17, APRON_D)   # neck straps
    line(428, 566, 402, 478, 17, APRON_D)
    rect(332, 742, 430, 830, APRON_D)       # pocket
    rect(332, 742, 430, 758, APRON)
    # little cup peeking from the pocket
    poly([(362, 724), (368, 758), (398, 758), (404, 724)], CUP)
    ellipse(383, 724, 21, 7, COFFEE)
    # paw-print badge on the apron bib
    ellipse(374, 598, 15, 12, LAMP)
    for (dx, dy) in [(-20, -14), (-7, -20), (7, -20), (20, -14)]:
        ellipse(374 + dx, 598 + dy, 6, 8, LAMP)
    # waist tie bow at the side of the apron
    ellipse(272, 664, 26, 15, APRON_D, rot=-0.5)
    ellipse(272, 694, 24, 14, APRON_D, rot=0.6)
    circle(282, 678, 12, APRON_D)

    # left paw planted on the counter, steadying everything
    bez((238, 640), (196, 740), (188, 820), (206, 884), 62, SHIBA)
    ellipse(216, 892, 52, 26, CREAM)
    for x in (192, 216, 240):
        line(x, 880, x, 902, 5, SHIBA_D)

    # ---- head, tilted down in fierce concentration ----
    # ears: tall triangles, tips slightly folded with effort
    poly([(196, 330), (176, 168), (300, 258)], SHIBA)
    poly([(452, 330), (478, 168), (356, 258)], SHIBA)
    poly([(208, 300), (198, 204), (268, 262)], PINK)
    poly([(440, 300), (454, 204), (386, 262)], PINK)
    ellipse(328, 372, 162, 142, SHIBA)
    ellipse(328, 330, 150, 108, SHIBA_L, alpha=90)
    # cream cheeks + muzzle thrust toward the cup
    ellipse(262, 438, 78, 62, CREAM)
    ellipse(404, 438, 78, 62, CREAM)
    ellipse(352, 452, 88, 62, CREAM)
    # forehead cream blaze
    poly([(312, 252), (352, 252), (344, 330), (320, 330)], CREAM, alpha=200)
    # barista cap worn at a jaunty angle, between the ears
    ellipse(330, 240, 118, 52, CAP, rot=-0.06)
    poly([(214, 252), (446, 238), (452, 272), (220, 286)], CAP)
    ellipse(438, 258, 56, 17, APRON_D, rot=0.1)  # cap brim toward the cup
    circle(330, 196, 17, SCARF)                  # cap button
    # red neckerchief knot under the chin
    poly([(292, 508), (368, 508), (330, 572)], SCARF)
    circle(330, 512, 20, SCARF_D)
    ellipse(330, 512, 20, 20, SCARF)
    circle(330, 512, 9, SCARF_D)

    # eyes locked DOWN-RIGHT on the pour: big, glossy, unblinking
    ellipse(272, 384, 30, 36, WHITE)
    ellipse(398, 384, 30, 36, WHITE)
    circle(286, 400, 16, INK)   # pupils low + toward cup
    circle(412, 400, 16, INK)
    circle(292, 392, 5.5, WHITE); circle(418, 392, 5.5, WHITE)
    circle(280, 408, 3, WHITE, alpha=200); circle(406, 408, 3, WHITE, alpha=200)
    # determined brows angled down toward the nose
    bez((238, 338), (268, 330), (296, 338), (306, 352), 11, SHIBA_D)
    bez((432, 338), (402, 330), (374, 338), (364, 352), 11, SHIBA_D)
    # nose + mouth, tongue poking out sideways with concentration
    ellipse(382, 448, 30, 22, NOSE)
    ellipse(372, 440, 11, 7, WHITE, alpha=160)
    bez((382, 470), (382, 486), (364, 494), (346, 488), 7, INK)
    bez((382, 470), (384, 488), (402, 496), (420, 490), 7, INK)
    # the tongue: small pink tip escaping at the corner of the mouth
    ellipse(428, 502, 20, 26, PINK, rot=0.35)
    line(424, 486, 434, 516, 4, C("d96a76"))
    # blush + a sweat drop of pure focus
    ellipse(232, 452, 26, 14, PINK, alpha=120)
    ellipse(468, 452, 22, 12, PINK, alpha=100)
    poly([(500, 300), (522, 344), (478, 344)], C("8fd0e8"))
    circle(500, 344, 22, C("8fd0e8"))
    circle(492, 338, 7, WHITE, alpha=200)

    # ---- pouring arm: right paw gripping the tilted steel pitcher ----
    bez((452, 620), (540, 600), (596, 556), (626, 506), 60, SHIBA)
    # pitcher: tilted trapezoid, spout aimed at the cup centre
    poly([(596, 470), (726, 418), (768, 532), (648, 592)], STEEL)
    poly([(596, 470), (726, 418), (738, 452), (612, 508)], STEEL_L)
    poly([(648, 592), (768, 532), (756, 560), (664, 612)], STEEL_D)
    ellipse(662, 444, 72, 24, STEEL_D, rot=-0.38)   # pitcher mouth
    ellipse(662, 444, 58, 17, MILK, rot=-0.38)      # milk inside
    # spout lip
    poly([(716, 424), (764, 452), (726, 470)], STEEL_L)
    # pitcher handle, paw wrapped over it
    outline_ellipse(612, 540, 34, 52, 17, STEEL_D, a0=1.2, a1=4.6)
    circle(636, 520, 40, SHIBA)                     # paw over the handle
    ellipse(636, 520, 34, 34, CREAM)
    for (x, y) in [(616, 496), (636, 490), (656, 498)]:
        line(x, y, x + 4, y + 22, 6, SHIBA_D)
    # trembling focus lines around the pitcher
    for (x1, y1, x2, y2) in [(566, 428, 540, 402), (782, 486, 812, 470), (600, 632, 578, 660)]:
        line(x1, y1, x2, y2, 7, INK, alpha=140)

    # ---- the milk stream: thin, steady, landing dead-centre ----
    bez((742, 458), (736, 560), (720, 640), (714, 700), 11, MILK)
    bez((742, 458), (736, 560), (720, 640), (714, 700), 5, WHITE)
    circle(714, 706, 13, MILK)  # splash where it lands
    circle(696, 698, 6, MILK); circle(732, 700, 5, MILK)

    # steam curling up from the cup into a heart
    bez((612, 664), (588, 612), (632, 578), (606, 524), 13, STEAM, alpha=170, taper=0.5)
    bez((792, 664), (818, 610), (772, 574), (800, 520), 13, STEAM, alpha=170, taper=0.5)
    heart(842, 478, 27, STEAM, alpha=215)
    heart(842, 478, 27, PINK, alpha=80)

    # potted plant on the counter, far left, for cafe charm
    poly([(52, 828), (132, 828), (120, 900), (64, 900)], C("c45f3d"))
    rect(46, 812, 138, 834, C("a34c2f"))
    leaf(92, 762, 104, 26, -1.35, LEAF)
    leaf(62, 780, 88, 22, -2.0, LEAF_D)
    leaf(124, 780, 88, 22, -0.75, LEAF)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * SW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += buf[i]; g += buf[i + 1]; b += buf[i + 2]
            n = SS * SS
            raw += bytes((r // n, g // n, b // n))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)


if __name__ == "__main__":
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    write_png(os.path.join(out_dir, "entry.png"))
