#!/usr/bin/env python3
"""Wordless cartoon: a proud guard dog lifts a raccoon to the snack jar.

Procedural PIL drawing, supersampled 2x then downscaled to 1024x1024.
No text anywhere in the picture.
"""
import math
import os

from PIL import Image, ImageDraw

S = 2  # supersample factor
W = H = 1024
INK = (43, 32, 40)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), (255, 240, 214))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def ellipse(self, x0, y0, x1, y1, fill, outline=INK, width=6):
        self.d.ellipse(box(x0, y0, x1, y1), fill=fill,
                       outline=outline, width=sc(width) if outline else 1)

    def circle(self, cx, cy, r, fill, outline=INK, width=6):
        self.ellipse(cx - r, cy - r, cx + r, cy + r, fill, outline, width)

    def blob(self, cx, cy, rx, ry, rot_deg, fill, outline=INK, width=6):
        rot = math.radians(rot_deg)
        ring = []
        for i in range(72):
            t = 2 * math.pi * i / 72
            x, y = rx * math.cos(t), ry * math.sin(t)
            ring.append((cx + x * math.cos(rot) - y * math.sin(rot),
                         cy + x * math.sin(rot) + y * math.cos(rot)))
        self.d.polygon(pts(ring), fill=fill)
        if outline:
            self.d.line(pts(ring + [ring[0]]), fill=outline,
                        width=sc(width), joint="curve")

    def capsule(self, x0, y0, x1, y1, r, fill, outline=INK, width=6):
        if outline:
            self.d.line(pts([(x0, y0), (x1, y1)]), fill=outline,
                        width=int(sc(2 * r + 2 * width)))
            self.circle(x0, y0, r + width, outline, None)
            self.circle(x1, y1, r + width, outline, None)
        self.d.line(pts([(x0, y0), (x1, y1)]), fill=fill,
                    width=int(sc(2 * r)))
        self.circle(x0, y0, r, fill, None)
        self.circle(x1, y1, r, fill, None)

    def poly(self, seq, fill, outline=INK, width=6):
        self.d.polygon(pts(seq), fill=fill)
        if outline:
            self.d.line(pts(list(seq) + [seq[0]]), fill=outline,
                        width=sc(width), joint="curve")

    def rrect(self, x0, y0, x1, y1, rad, fill, outline=INK, width=6):
        self.d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(rad),
                                 fill=fill, outline=outline,
                                 width=sc(width) if outline else 1)

    def line(self, seq, fill=INK, width=6):
        self.d.line(pts(seq), fill=fill, width=sc(width), joint="curve")
        for x, y in (seq[0], seq[-1]):
            self.circle(x, y, width / 2, fill, None)

    def arc(self, x0, y0, x1, y1, start, end, fill=INK, width=6):
        self.d.arc(box(x0, y0, x1, y1), start, end, fill=fill,
                   width=sc(width))


# ---------------------------------------------------------------- palette
WALL = (246, 210, 154)
WALL2 = (255, 244, 214)
TILE = (168, 216, 205)
TILE_LINE = (128, 186, 176)
FLOOR = (196, 124, 78)
FLOOR_D = (170, 100, 60)
CABINET = (38, 128, 140)
CABINET_D = (28, 102, 114)
COUNTER = (250, 244, 230)
DOG = (240, 170, 84)
DOG_D = (214, 132, 58)
DOG_CREAM = (255, 232, 196)
EAR = (146, 84, 48)
COLLAR = (214, 48, 64)
GOLD = (255, 199, 64)
RAC = (140, 148, 164)
RAC_D = (74, 78, 96)
RAC_CREAM = (238, 240, 246)
COOKIE = (222, 158, 92)
CHIP = (92, 52, 34)
PINK = (244, 114, 158)


def cookie(c, cx, cy, r, seed=0):
    c.circle(cx, cy, r, COOKIE, INK, 5)
    for i in range(6):
        a = seed + i * 2.4
        rr = r * (0.35 + 0.13 * (i % 3))
        c.circle(cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.85,
                 max(3.5, r * 0.13), CHIP, None)


def donut(c, cx, cy, r):
    c.circle(cx, cy, r, (238, 186, 116), INK, 5)
    c.blob(cx, cy - r * 0.12, r * 0.88, r * 0.8, 0, PINK, None)
    for dx, dy, col in [(-0.4, -0.3, (255, 255, 255)), (0.35, -0.45, GOLD),
                        (0.1, 0.25, (90, 200, 220)), (-0.55, 0.3, GOLD)]:
        c.line([(cx + dx * r - 6, cy + dy * r), (cx + dx * r + 6, cy + dy * r + 3)],
               col, 5)
    c.circle(cx, cy, r * 0.34, (238, 186, 116), INK, 4)


def background(c):
    # wall with a soft vertical glow
    for i in range(64):
        t = i / 63
        col = tuple(int(WALL2[k] + (WALL[k] - WALL2[k]) * t) for k in range(3))
        c.d.rectangle(box(0, i * 12, W, i * 12 + 12), fill=col)
    # window, top left, night sky + moon (the intruder's way in)
    c.rrect(56, 56, 316, 356, 18, (34, 52, 96), INK, 8)
    for x, y, r in [(110, 110, 5), (250, 90, 4), (150, 210, 4), (280, 250, 5),
                    (90, 300, 4), (210, 160, 3)]:
        c.circle(x, y, r, (255, 244, 190), None)
    c.circle(238, 128, 38, (255, 236, 160), INK, 5)
    c.circle(222, 116, 32, (34, 52, 96), None)
    c.line([(186, 56), (186, 356)], INK, 8)
    c.line([(56, 206), (316, 206)], INK, 8)
    c.rrect(40, 348, 332, 378, 10, (250, 244, 230), INK, 6)
    # hanging lamp, top right
    c.line([(852, 0), (852, 92)], INK, 7)
    c.poly([(776, 168), (928, 168), (884, 88), (820, 88)], (232, 84, 72), INK, 7)
    c.circle(852, 182, 26, (255, 224, 130), INK, 5)
    glow = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.polygon(pts([(800, 190), (904, 190), (1024, 560), (640, 560)]),
               fill=(255, 214, 110, 46))
    c.img.paste(Image.alpha_composite(c.img.convert("RGBA"), glow).convert("RGB"), (0, 0))
    c.d = ImageDraw.Draw(c.img, "RGBA")
    # floor, graded darker toward the viewer
    for i in range(24):
        t = i / 23
        col = tuple(int((208, 138, 90)[k] + ((166, 96, 56)[k] - (208, 138, 90)[k]) * t)
                    for k in range(3))
        c.d.rectangle(box(0, 856 + i * 7, W, 856 + i * 7 + 7), fill=col)
    c.line([(0, 856), (W, 856)], INK, 7)
    for x in range(-200, 1200, 190):
        c.line([(x, 856), (x - 70, H)], FLOOR_D, 6)
    c.line([(0, 936), (W, 936)], FLOOR_D, 5)
    # rug
    c.blob(380, 946, 320, 58, 0, (214, 84, 92), INK, 6)
    c.blob(380, 946, 252, 40, 0, (240, 150, 120), None)
    c.blob(380, 946, 180, 26, 0, (255, 214, 170), None)


def counter(c):
    # backsplash tiles behind the counter
    c.d.rectangle(box(560, 252, W, 470), fill=TILE)
    for x in range(560, W + 1, 92):
        c.line([(x, 252), (x, 470)], TILE_LINE, 4)
    for y in (326, 400):
        c.line([(560, y), (W, y)], TILE_LINE, 4)
    c.line([(560, 252), (W, 252)], INK, 6)
    # cabinet body, graded darker toward the right and the floor
    for i in range(32):
        t = i / 31
        col = tuple(int((46, 140, 152)[k] + ((24, 92, 104)[k] - (46, 140, 152)[k]) * t)
                    for k in range(3))
        c.d.rectangle(box(588 + i * 14, 470, 588 + i * 14 + 14, 884), fill=col)
    c.d.rectangle(box(588, 828, W, 884), fill=(20, 76, 88, 70))
    c.line([(588, 470), (588, 884)], INK, 7)
    for x0 in (616, 800):
        c.rrect(x0, 516, x0 + 168, 716, 14, CABINET_D, INK, 6)
        c.rrect(x0 + 16, 532, x0 + 152, 700, 10, CABINET, None)
        c.line([(x0 + 58, 552), (x0 + 110, 552)], GOLD, 11)
        c.rrect(x0, 744, x0 + 168, 856, 14, CABINET_D, INK, 6)
        c.rrect(x0 + 16, 758, x0 + 152, 842, 10, CABINET, None)
    # countertop slab with a front lip
    c.poly([(556, 470), (W, 470), (W, 512), (556, 512)], COUNTER, INK, 7)
    c.poly([(556, 470), (596, 428), (W, 428), (W, 470)], (255, 252, 244), INK, 7)


def jar_and_snacks(c):
    # soft contact shadow under the jar on the countertop
    c.blob(894, 440, 92, 16, 0, (120, 84, 60, 80), None)
    # big glass cookie jar on the counter, wide open; the cookies stay
    # inside, below the rim, so the mouth reads clearly
    c.rrect(812, 282, 972, 434, 34, (196, 232, 240, 110), INK, 7)
    cookie(c, 862, 398, 38, 1.0)
    cookie(c, 928, 402, 34, 2.2)
    cookie(c, 894, 348, 36, 0.4)
    c.rrect(812, 282, 972, 434, 34, None, INK, 7)
    # glass shading: bright streak left, cool shade down the right side
    c.line([(838, 316), (838, 402)], (255, 255, 255, 180), 12)
    c.line([(950, 316), (950, 404)], (120, 180, 200, 110), 16)
    c.blob(892, 424, 72, 14, 0, (90, 60, 40, 70), None)
    # open mouth of the jar: a bright transparent glass rim (pale cyan
    # with a white highlight), NOT a brown ellipse; the interior is a
    # cool glass shadow so the paw can disappear into it
    c.d.rectangle(box(826, 284, 958, 316), fill=(196, 236, 244, 90))
    c.line([(826, 284), (826, 316)], INK, 6)
    c.line([(958, 284), (958, 316)], INK, 6)
    c.blob(892, 282, 68, 21, 0, (168, 222, 234), INK, 6)
    c.blob(892, 281, 54, 15, 0, (96, 158, 182), None)
    c.blob(892, 279, 40, 10, 0, (72, 128, 156), None)
    c.arc(830, 264, 954, 302, 190, 330, (255, 255, 255, 230), 7)
    c.line([(828, 310), (956, 310)], (220, 248, 252, 200), 7)
    # cookies tossed out of the jar, falling in the AIR PLANE in front
    # of the cabinet toward the sack mouth: a smooth dotted motion arc
    # bowing away from the cabinet face, each cookie with an offset
    # cast shadow on the cabinet behind it and tangent speed ticks,
    # so none of them reads as stuck onto the cabinet doors
    arc_pts = []
    for i in range(29):
        t = i / 28
        x = (1 - t) ** 2 * 930 + 2 * (1 - t) * t * 982 + t * t * 906
        y = (1 - t) ** 2 * 306 + 2 * (1 - t) * t * 570 + t * t * 822
        arc_pts.append((x, y))
    for i in range(0, 28, 2):
        c.circle(arc_pts[i][0], arc_pts[i][1], 6, (146, 88, 58, 210), None)
    for cx, cy, r, seed in [(954, 472, 28, 0.7), (940, 612, 27, 1.9),
                            (918, 742, 26, 2.8)]:
        # cast shadow well offset down-right on the cabinet face:
        # the gap between cookie and shadow is the air it falls through
        c.circle(cx + 26, cy + 34, r * 0.95, (10, 44, 56, 150), None)
        cookie(c, cx, cy, r, seed)
    # the lid, knocked flat onto the floor in front of the cabinet
    c.blob(702, 924, 68, 15, 0, (90, 50, 34, 90), None)
    c.blob(702, 912, 62, 20, 0, (168, 36, 52), INK, 6)
    c.blob(702, 902, 62, 21, 0, COLLAR, INK, 6)
    c.blob(702, 898, 44, 13, 0, (232, 96, 110), None)
    c.arc(656, 888, 748, 916, 150, 250, (255, 255, 255, 170), 6)
    c.circle(702, 886, 12, GOLD, INK, 5)
    # soft shadow the boosted raccoon casts on the cabinet front
    c.blob(652, 552, 118, 24, 0, (16, 60, 70, 80), None)
    # spilled cookies + crumbs on the countertop
    cookie(c, 664, 452, 30, 0.9)
    cookie(c, 612, 470, 24, 2.6)
    for x, y in [(700, 478), (640, 438), (760, 486), (590, 452), (720, 424)]:
        c.circle(x, y, 6, COOKIE, INK, 3)
    # a loot sack on the floor, already half filled, drawstring loose
    c.blob(902, 1002, 100, 20, 0, (90, 50, 34, 100), None)
    c.blob(902, 938, 92, 72, 0, (176, 128, 84), INK, 7)
    c.blob(952, 946, 40, 58, 0, (146, 102, 64, 120), None)
    c.poly([(838, 900), (966, 900), (938, 852), (866, 852)],
           (196, 148, 100), INK, 6)
    c.blob(902, 884, 66, 20, 0, (146, 102, 64), INK, 5)
    c.line([(852, 884), (820, 912)], (120, 82, 50), 7)
    c.line([(952, 884), (982, 910)], (120, 82, 50), 7)
    c.line([(852, 952), (884, 984)], (146, 102, 64), 6)
    c.line([(952, 952), (922, 984)], (146, 102, 64), 6)
    cookie(c, 866, 862, 32, 1.3)
    donut(c, 936, 856, 30)
    cookie(c, 904, 838, 28, 2.9)
    for x, y in [(790, 968), (760, 930), (820, 1000)]:
        c.circle(x, y, 7, COOKIE, INK, 3)


def raccoon(c):
    # big striped tail dangling in front of the teal cabinet: short
    # alternating rings along a curve so the stripes read at a glance
    curve = []
    for i in range(41):
        t = i / 40
        x = (1 - t) ** 2 * 716 + 2 * (1 - t) * t * 820 + t * t * 652
        y = (1 - t) ** 2 * 420 + 2 * (1 - t) * t * 640 + t * t * 618
        curve.append((x, y))
    for i in range(len(curve) - 1):
        col = (176, 184, 200) if (i // 4) % 2 == 0 else RAC_D
        c.capsule(curve[i][0], curve[i][1], curve[i + 1][0], curve[i + 1][1],
                  36 - i * 0.40, col, INK if i % 4 == 0 else None, 4)
    c.circle(648, 616, 19, RAC_D, INK, 5)
    # dangling legs + feet, just above the counter edge it is boosted onto
    c.capsule(618, 420, 604, 478, 24, RAC, INK, 6)
    c.capsule(676, 424, 686, 482, 24, RAC, INK, 6)
    c.blob(596, 490, 34, 18, -12, RAC_D, INK, 5)
    c.blob(694, 494, 34, 18, 12, RAC_D, INK, 5)
    # round body, leaning toward the jar, shaded down its right side
    c.blob(652, 356, 92, 102, -14, RAC, INK, 7)
    c.blob(706, 372, 40, 82, -14, (104, 112, 130, 130), None)
    c.blob(668, 388, 58, 70, -14, RAC_CREAM, None)
    # belly shading: cool shade low on the cream belly + a soft
    # contact shadow where the body meets the dog's paws below
    c.blob(690, 428, 44, 30, -14, (168, 178, 198, 120), None)
    c.blob(640, 452, 62, 18, 0, (74, 78, 96, 90), None)
    # far arm reaching into the jar mouth, pulling a cookie OUT: the
    # paw grips the cookie at the rim, half of both still inside
    c.capsule(712, 322, 788, 278, 22, RAC, INK, 6)
    c.capsule(788, 278, 856, 290, 21, RAC, INK, 6)
    cookie(c, 906, 284, 24, 0.5)
    c.circle(874, 292, 23, RAC_D, INK, 5)
    for dx in (-13, 1, 15):
        c.circle(882 + dx, 276, 9, RAC_D, INK, 4)
    # front glass wall + bright rim redrawn OVER the lower half of the
    # paw and cookie: a translucent cyan veil with a white streak, so
    # the paw is partly BEHIND the front glass while pulling the
    # cookie out over the rim
    c.d.pieslice(box(824, 262, 960, 306), 8, 172,
                 fill=(178, 228, 240, 120))
    c.d.rectangle(box(828, 292, 956, 318), fill=(178, 228, 240, 90))
    c.line([(846, 296), (846, 316)], (255, 255, 255, 190), 8)
    c.arc(824, 261, 960, 305, 6, 174, INK, 7)
    c.arc(834, 266, 950, 300, 18, 162, (255, 255, 255, 230), 6)
    for x, y in [(812, 330), (790, 362)]:
        c.circle(x, y, 6, COOKIE, INK, 3)
    # small round ears with pale tips (not a cat)
    c.blob(606, 196, 34, 40, -18, RAC, INK, 6)
    c.blob(618, 200, 16, 32, -18, (104, 112, 130, 130), None)
    c.blob(604, 208, 16, 21, -18, PINK, None)
    c.blob(610, 214, 9, 13, -18, (214, 84, 128, 150), None)
    c.blob(736, 188, 34, 40, 18, RAC, INK, 6)
    c.blob(748, 192, 16, 32, 18, (104, 112, 130, 130), None)
    c.blob(734, 200, 16, 21, 18, PINK, None)
    c.blob(740, 206, 9, 13, 18, (214, 84, 128, 150), None)
    # head: grey forehead, only a bandit band across the eyes
    c.blob(676, 244, 90, 80, 0, RAC, INK, 7)
    c.blob(676, 204, 52, 34, 0, (176, 184, 200), None)
    c.blob(676, 240, 88, 34, -3, RAC_D, None)
    c.blob(622, 238, 34, 30, 0, RAC_D, None)
    c.blob(732, 234, 34, 30, 0, RAC_D, None)
    # one cheek visibly stuffed, crumbs on the chin
    c.blob(612, 292, 42, 36, 0, RAC_CREAM, INK, 5)
    c.blob(740, 286, 46, 40, 0, RAC_CREAM, INK, 5)
    c.blob(678, 294, 48, 38, 0, RAC_CREAM, None)
    c.blob(678, 274, 20, 14, 0, INK, None)
    c.arc(636, 282, 722, 344, 12, 168, INK, 8)          # big smug grin
    c.line([(644, 300), (626, 288)], INK, 6)
    c.line([(714, 298), (732, 284)], INK, 6)
    for x, y in [(656, 326), (692, 334), (716, 318)]:
        c.circle(x, y, 5, COOKIE, INK, 3)
    # one eye winking shut in delight, the other gleaming at the jar
    c.arc(606, 222, 654, 258, 195, 345, (255, 255, 255), 10)
    c.blob(716, 234, 21, 25, 0, (255, 255, 255), INK, 5)
    c.circle(724, 228, 11, INK, None)
    c.circle(728, 223, 4, (255, 255, 255), None)
    # near arm hugging a single cookie against its belly,
    # well clear of the dog's face; cookie drawn over the forearm
    # so the loot reads, paw gripping its top edge
    c.capsule(644, 362, 676, 400, 21, RAC, INK, 6)
    cookie(c, 666, 434, 34, 0.2)
    c.circle(688, 406, 21, RAC_D, INK, 5)
    for dx in (-16, -2, 12):
        c.circle(672 + dx, 408, 8, RAC_D, INK, 4)
    # the dog's fingers curling OVER the raccoon's feet/ankles (drawn
    # last so they wrap in front): the boost is a grip, not a plank
    for fx, fy in [(596, 490), (694, 494)]:
        c.capsule(fx - 32, fy + 12, fx - 24, fy - 10, 8, DOG_CREAM, INK, 4)
        c.capsule(fx + 26, fy + 14, fx + 28, fy - 8, 8, DOG_CREAM, INK, 4)


def dog(c):
    # soft contact shadow anchoring the dog to the rug
    c.blob(384, 932, 238, 38, 0, (120, 44, 52, 80), None)
    # wagging tail with motion arcs
    c.capsule(238, 700, 128, 606, 34, DOG, INK, 7)
    c.blob(118, 598, 40, 30, -42, DOG_CREAM, INK, 6)
    for r in (86, 122):
        c.arc(150 - r, 640 - r, 150 + r, 640 + r, 130, 215, (150, 96, 70), 7)
    # hind legs + big feet planted proudly
    c.capsule(300, 756, 282, 884, 46, DOG, INK, 7)
    c.capsule(446, 756, 470, 884, 46, DOG, INK, 7)
    c.blob(272, 908, 74, 34, 0, DOG, INK, 7)
    c.blob(486, 908, 74, 34, 0, DOG, INK, 7)
    for x in (238, 272, 306, 452, 486, 520):
        c.line([(x, 886), (x, 904)], INK, 5)
    # torso leaning back with effort and pride, shaded on the far side
    c.blob(376, 640, 158, 212, 8, DOG, INK, 8)
    c.blob(258, 656, 52, 168, 8, (214, 132, 58, 120), None)
    c.blob(400, 656, 104, 156, 8, DOG_CREAM, None)      # chest puffed up
    c.blob(400, 548, 72, 52, 8, (255, 242, 214, 160), None)
    c.blob(300, 560, 52, 40, 30, DOG_D, None)           # patch
    # THE BOOST: two clearly separate forelegs with a real elbow bend
    # each, shoulders planted apart on the chest (not one plank pair).
    # Far arm (darker): shoulder high on the chest, upper arm dropping
    # out to a low elbow, forearm rising steeply to the left foot.
    c.circle(474, 544, 40, DOG_D, INK, 7)               # far shoulder
    c.capsule(474, 544, 512, 614, 32, DOG_D, INK, 7)    # upper arm down
    c.circle(512, 614, 33, DOG_D, INK, 6)               # far elbow, clear
    c.capsule(512, 614, 596, 522, 30, DOG_D, INK, 7)    # forearm up
    c.capsule(524, 620, 600, 540, 12, (186, 108, 44, 130), None)
    c.blob(600, 512, 48, 30, -10, DOG_CREAM, INK, 6)
    # Near arm: shoulder lower and further out on the belly edge,
    # upper arm reaching down-forward to a bent elbow well clear of
    # the far arm, then a long forearm climbing to the right foot.
    c.circle(496, 664, 42, DOG, INK, 7)                 # near shoulder
    c.capsule(496, 664, 612, 728, 35, DOG, INK, 7)      # upper arm
    c.circle(612, 728, 36, DOG, INK, 6)                 # near elbow, low
    c.capsule(612, 728, 686, 532, 33, DOG, INK, 7)      # forearm up
    c.capsule(628, 724, 694, 552, 13, (214, 132, 58, 130), None)
    c.blob(692, 516, 50, 30, -8, DOG_CREAM, INK, 6)
    # shoulder seams where each arm leaves the chest, so both origins
    # read as separate joints, not one merged mass
    c.arc(438, 508, 514, 584, 300, 80, INK, 6)
    c.arc(458, 624, 538, 708, 300, 80, INK, 6)
    # contact shadows: the raccoon's weight pressing on both forearms
    c.blob(598, 544, 46, 16, -18, (146, 84, 40, 110), None)
    c.blob(672, 556, 48, 16, -32, (146, 84, 40, 110), None)
    # toe lines on both cupping paws
    for x, y in [(578, 494), (604, 492), (670, 498), (698, 496)]:
        c.line([(x, y), (x + 3, y + 15)], INK, 5)
    # strain / tremble lines around the bent elbows and paws
    for cx, cy, r in [(512, 614, 52), (612, 728, 58)]:
        c.arc(cx - r, cy - r, cx + r, cy + r, 96, 190, (150, 96, 70), 7)
        c.arc(cx - r - 22, cy - r - 22, cx + r + 22, cy + r + 22,
              108, 180, (150, 96, 70), 6)
    for x, y in [(556, 470), (736, 462)]:
        c.line([(x, y), (x - 8, y - 26)], (150, 96, 70), 7)
        c.line([(x + 26, y + 4), (x + 24, y - 24)], (150, 96, 70), 7)
    # floppy ears flying
    c.blob(238, 330, 58, 128, 24, EAR, INK, 7)
    c.blob(516, 316, 56, 118, -28, EAR, INK, 7)
    # head, tilted up toward its partner in crime
    c.blob(378, 348, 152, 138, -6, DOG, INK, 8)
    c.blob(262, 392, 42, 92, 12, (214, 132, 58, 110), None)   # cheek shade
    c.blob(300, 300, 56, 44, -24, DOG_D, None)          # eye patch spot
    # muzzle lifted, chin up: a calm proud grin, not a manic one --
    # shallower mouth, small tongue tip, tiny fangs
    c.blob(404, 412, 104, 72, -4, DOG_CREAM, INK, 6)
    c.blob(452, 374, 42, 30, -8, INK, None)
    c.circle(438, 362, 11, (255, 255, 255), None)
    c.d.pieslice(box(322, 368, 494, 478), 8, 172, fill=(120, 44, 52),
                 outline=INK, width=sc(6))
    c.arc(312, 384, 506, 484, 24, 156, INK, 9)
    # upturned cheek creases: beaming with pride
    c.arc(284, 394, 346, 456, 96, 196, INK, 8)
    c.arc(468, 386, 528, 448, -18, 82, INK, 8)
    c.blob(412, 456, 18, 23, 8, (244, 120, 140), INK, 5)
    c.line([(412, 438), (415, 470)], (200, 80, 104), 5)
    for x in (346, 456):                                 # small guard-dog fangs
        c.poly([(x, 426), (x + 16, 426), (x + 8, 444)], (255, 255, 255), INK, 4)
    # confident eyes, pupils glancing up-right at the raccoon partner;
    # relaxed upper lids keep it smug and proud, never manic
    for cx, cy in [(316, 320), (428, 304)]:
        c.blob(cx, cy, 30, 36, 0, (255, 255, 255), INK, 6)
        c.circle(cx + 14, cy - 8, 13, INK, None)
        c.circle(cx + 19, cy - 14, 5, (255, 255, 255), None)
        c.arc(cx - 30, cy - 38, cx + 30, cy + 16, 205, 335, INK, 9)
    # (raised brows are drawn after the cap, below, so they show)
    c.blob(268, 408, 30, 20, 0, (244, 150, 140, 160), None)   # blush
    # spiked guard collar with a blank round tag
    c.arc(262, 420, 494, 600, 18, 162, COLLAR, 40)
    c.arc(262, 420, 494, 600, 18, 162, INK, 5)
    for ang in (45, 70, 95, 120, 145):
        a = math.radians(ang)
        x, y = 378 + 116 * math.cos(a), 510 + 90 * math.sin(a)
        c.poly([(x - 13, y - 6), (x + 13, y - 6), (x, y + 30)], (220, 226, 236), INK, 4)
    c.circle(378, 612, 30, GOLD, INK, 6)
    c.circle(378, 612, 17, (255, 224, 130), None)
    # a guard cap worn at a proud, useless tilt, blank gold badge,
    # pushed up so the raised brows show underneath
    c.blob(352, 208, 112, 58, -13, (38, 64, 110), INK, 7)
    c.blob(352, 236, 118, 26, -13, (26, 44, 82), INK, 6)
    c.blob(462, 246, 66, 18, -6, (26, 44, 82), INK, 6)
    c.circle(344, 200, 21, GOLD, INK, 5)
    c.circle(344, 200, 11, (255, 224, 130), None)
    # confident brows: raised but nearly level, inner ends firm --
    # drawn over the cap band so they read clearly
    c.line([(282, 284), (352, 278)], INK, 12)
    c.line([(394, 266), (466, 262)], INK, 12)
    # hearts of pure pride
    for cx, cy, r in [(540, 128, 20), (478, 178, 15)]:
        c.circle(cx - r * 0.45, cy - r * 0.3, r * 0.55, (232, 84, 110), INK, 5)
        c.circle(cx + r * 0.45, cy - r * 0.3, r * 0.55, (232, 84, 110), INK, 5)
        c.poly([(cx - r * 0.95, cy - r * 0.05), (cx + r * 0.95, cy - r * 0.05),
                (cx, cy + r * 1.15)], (232, 84, 110), INK, 5)
        c.line([(cx - r * 0.8, cy), (cx + r * 0.8, cy)], (232, 84, 110), 8)


def main():
    c = Canvas()
    background(c)
    counter(c)
    jar_and_snacks(c)
    dog(c)
    raccoon(c)
    img = c.img.resize((W, H), Image.LANCZOS)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    img.save(path, format="PNG", optimize=True)
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
