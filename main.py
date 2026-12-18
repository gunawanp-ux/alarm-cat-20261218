#!/usr/bin/env python3
"""World's worst alarm clock vs impossibly sleepy orange cat.
Caption-free procedural illustration (PIL only), 1024x1024.
Writes /output/entry.png when run by the grader, preview.png beside itself.
"""
import math
import os
from PIL import Image, ImageDraw

S = 3                      # supersample factor
W = H = 1024
INK = (74, 42, 32)         # warm dark-brown outline


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), (255, 240, 214))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def p(self, x, y):
        return (x * S, y * S)

    def box(self, x0, y0, x1, y1):
        return [x0 * S, y0 * S, x1 * S, y1 * S]

    def ell(self, x0, y0, x1, y1, fill, outline=INK, w=7):
        self.d.ellipse(self.box(x0, y0, x1, y1), fill=fill,
                       outline=outline, width=int(w * S) if outline else 1)

    def circ(self, x, y, r, fill, outline=INK, w=7):
        self.ell(x - r, y - r, x + r, y + r, fill, outline, w)

    def rrect(self, x0, y0, x1, y1, rad, fill, outline=INK, w=7):
        self.d.rounded_rectangle(self.box(x0, y0, x1, y1), radius=rad * S,
                                 fill=fill, outline=outline,
                                 width=int(w * S) if outline else 1)

    def poly(self, pts, fill, outline=INK, w=7, joint="curve"):
        pp = [self.p(x, y) for x, y in pts]
        self.d.polygon(pp, fill=fill)
        if outline:
            self.d.line(pp + [pp[0]], fill=outline, width=int(w * S), joint=joint)
            for x, y in pp:
                r = w * S / 2
                self.d.ellipse([x - r, y - r, x + r, y + r], fill=outline)

    def line(self, pts, fill=INK, w=8):
        pp = [self.p(x, y) for x, y in pts]
        self.d.line(pp, fill=fill, width=int(w * S), joint="curve")
        for x, y in (pp[0], pp[-1]):
            r = w * S / 2
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def arc(self, x0, y0, x1, y1, a0, a1, fill=INK, w=8):
        self.d.arc(self.box(x0, y0, x1, y1), a0, a1, fill=fill, width=int(w * S))

    def curve(self, pts, fill=INK, w=8, steps=60):
        """Quadratic/cubic bezier through control points (3 or 4)."""
        out = []
        for i in range(steps + 1):
            t = i / steps
            if len(pts) == 3:
                (ax, ay), (bx, by), (cx, cy) = pts
                x = (1 - t) ** 2 * ax + 2 * (1 - t) * t * bx + t * t * cx
                y = (1 - t) ** 2 * ay + 2 * (1 - t) * t * by + t * t * cy
            else:
                (ax, ay), (bx, by), (cx, cy), (dx, dy) = pts
                x = ((1 - t) ** 3 * ax + 3 * (1 - t) ** 2 * t * bx
                     + 3 * (1 - t) * t * t * cx + t ** 3 * dx)
                y = ((1 - t) ** 3 * ay + 3 * (1 - t) ** 2 * t * by
                     + 3 * (1 - t) * t * t * cy + t ** 3 * dy)
            out.append((x, y))
        self.line(out, fill, w)
        return out

    def star(self, x, y, r, fill, rot=-90):
        pts = []
        for i in range(10):
            ang = math.radians(rot + i * 36)
            rad = r if i % 2 == 0 else r * 0.45
            pts.append((x + rad * math.cos(ang), y + rad * math.sin(ang)))
        self.poly(pts, fill, INK, 5)

    def heart(self, x, y, r, fill):
        self.circ(x - r * 0.45, y - r * 0.25, r * 0.55, fill, None)
        self.circ(x + r * 0.45, y - r * 0.25, r * 0.55, fill, None)
        self.poly([(x - r * 0.95, y), (x + r * 0.95, y), (x, y + r * 1.15)], fill, None)

    def drop(self, x, y, r, fill=(110, 200, 240)):
        self.poly([(x, y - r * 1.5), (x - r * 0.8, y + r * 0.4),
                   (x + r * 0.8, y + r * 0.4)], fill, INK, 4)
        self.circ(x, y + r * 0.35, r * 0.8, fill, INK, 4)

    def save(self):
        out = self.img.resize((W, H), Image.LANCZOS)
        here = os.path.dirname(os.path.abspath(__file__))
        try:
            out.save(os.path.join(here, "preview.png"), optimize=True)
        except OSError:
            pass
        target = "/output/entry.png"
        try:
            os.makedirs("/output", exist_ok=True)
            out.save(target, optimize=True)
        except OSError:
            out.save(os.path.join(here, "entry.png"), optimize=True)


def background(c):
    top, mid, bot = (255, 196, 140), (255, 226, 178), (255, 243, 214)
    for y in range(H):
        t = y / H
        col = lerp(top, mid, t * 2) if t < 0.5 else lerp(mid, bot, (t - 0.5) * 2)
        c.d.line([(0, y * S), (W * S, y * S)], fill=col, width=S)
    # dawn window, top-left, sun half up
    c.rrect(368, 40, 646, 316, 26, (255, 214, 150), INK, 9)
    c.rrect(390, 62, 624, 294, 16, (255, 236, 196), None)
    c.circ(507, 248, 66, (255, 178, 84), INK, 7)
    for ang in range(195, 346, 25):                     # sun rays
        a = math.radians(ang)
        c.line([(507 + 84 * math.cos(a), 248 + 84 * math.sin(a)),
                (507 + 112 * math.cos(a), 248 + 112 * math.sin(a))],
               (240, 140, 60), 9)
    c.line([(507, 62), (507, 294)], INK, 8)
    c.line([(390, 178), (624, 178)], INK, 8)
    # floor + big round rug under the cat
    c.d.rectangle(c.box(0, 806, W, H), fill=(232, 164, 116))
    c.line([(0, 806), (W, 806)], INK, 7)
    for x in range(60, W, 170):
        c.line([(x, 806), (x - 70, H)], (205, 138, 92), 5)
    c.ell(318, 742, 1006, 986, (124, 180, 196), INK, 8)
    c.ell(372, 776, 952, 952, (160, 205, 216), None)
    c.ell(440, 806, 884, 922, (124, 180, 196), None)


def cat(c):
    OR, ORD, CRM = (246, 150, 62), (214, 106, 38), (255, 232, 200)
    # tail curling round the front, striped, tip twitching in its sleep
    c.curve([(880, 800), (980, 860), (930, 950), (800, 940)], OR, 62)
    c.curve([(880, 800), (980, 860), (930, 950), (800, 940)], INK, 70)
    c.curve([(880, 800), (980, 860), (930, 950), (800, 940)], OR, 54)
    for t in (0.55, 0.72, 0.88):
        x = 880 + (800 - 880) * t + 90 * math.sin(t * math.pi)
        y = 800 + 140 * t
        c.line([(x - 16, y - 22), (x + 20, y + 16)], ORD, 13)
    # plump body, sunk into the rug like a loaf of bread
    c.ell(452, 470, 972, 918, OR, INK, 10)
    c.ell(560, 640, 880, 906, CRM, None)                # cream belly
    for i, x in enumerate((540, 640, 740, 840)):        # back stripes
        c.arc(x - 46, 486 + (i % 2) * 14, x + 46, 620, 200, 340, ORD, 15)
    # hind paw sticking out, utterly relaxed, toe beans up
    c.ell(812, 812, 962, 922, OR, INK, 9)
    c.ell(856, 842, 922, 900, (250, 170, 170), INK, 5)
    for dx, dy in ((-38, -6), (0, -20), (38, -6)):
        c.circ(889 + dx, 856 + dy, 15, (250, 170, 170), INK, 4)
    # head resting on a pillow, squished cheek
    c.rrect(408, 640, 700, 800, 60, (150, 196, 232), INK, 9)
    c.rrect(436, 664, 672, 776, 46, (186, 220, 244), None)
    # ears: one flopped flat over the noise
    c.poly([(500, 430), (452, 300), (592, 356)], OR, INK, 9)
    c.poly([(512, 404), (488, 338), (556, 368)], (250, 170, 170), None)
    c.poly([(726, 392), (856, 330), (812, 486)], OR, INK, 9)   # flopped ear
    c.poly([(740, 404), (816, 368), (788, 452)], (250, 170, 170), None)
    c.circ(648, 552, 196, OR, INK, 10)                  # head
    c.ell(548, 560, 760, 726, CRM, None)                # muzzle patch
    for x in (590, 648, 706):                           # forehead stripes
        c.line([(x, 372), (x + (x - 648) // 6, 430)], ORD, 14)
    # blissfully shut eyes (happy downward curves), raised dreamy brows
    c.arc(516, 496, 606, 566, 15, 165, INK, 11)
    c.arc(690, 496, 780, 566, 15, 165, INK, 11)
    c.arc(524, 462, 598, 512, 200, 340, ORD, 8)
    c.arc(698, 462, 772, 512, 200, 340, ORD, 8)
    # pink nose, tiny contented smile, one fang, drool bubble
    c.poly([(624, 592), (674, 592), (649, 622)], (240, 110, 130), INK, 6)
    c.arc(596, 600, 652, 656, 20, 160, INK, 8)
    c.arc(646, 600, 702, 656, 20, 160, INK, 8)
    c.poly([(668, 640), (688, 640), (678, 672)], (255, 255, 255), INK, 4)
    c.circ(716, 668, 26, (190, 230, 250, 170), (120, 180, 220), 5)
    c.circ(706, 656, 8, (255, 255, 255, 220), None)
    for sx in (-1, 1):                                  # whiskers, drooping
        for i, dy in enumerate((-14, 8, 30)):
            c.curve([(649 + sx * 84, 606 + dy),
                     (649 + sx * 190, 596 + dy * 2),
                     (649 + sx * 268, 640 + dy * 3)], (255, 250, 240), 6)
    c.circ(528, 612, 30, (250, 160, 140, 150), None)    # blush
    c.circ(768, 612, 30, (250, 160, 140, 150), None)
    # front paw clamped over the near ear: not hearing a thing
    c.curve([(560, 760), (470, 660), (486, 520)], INK, 86)
    c.curve([(560, 760), (470, 660), (486, 520)], OR, 74)
    c.ell(424, 448, 556, 566, OR, INK, 9)               # paw pad over ear
    for i in range(3):
        c.line([(458 + i * 34, 466), (458 + i * 34, 500)], ORD, 7)
    # other paw hugging the pillow edge
    c.ell(600, 724, 742, 822, OR, INK, 9)
    for i in range(3):
        c.line([(640 + i * 34, 742), (640 + i * 34, 778)], ORD, 7)
    # dream bubble: fish + moon, the only thing on its mind
    c.circ(858, 452, 17, (255, 255, 255, 200), (170, 200, 220), 5)
    c.circ(896, 404, 26, (255, 255, 255, 200), (170, 200, 220), 5)
    c.ell(796, 168, 1012, 372, (255, 255, 255, 215), (150, 190, 215), 7)
    c.poly([(852, 270), (806, 224), (806, 316)], (110, 180, 225), INK, 6)
    c.ell(842, 222, 962, 318, (140, 205, 240), INK, 6)  # dream fish
    c.circ(928, 258, 10, INK, None)
    c.arc(872, 238, 922, 302, 270, 90, INK, 6)
    c.star(986, 206, 20, (255, 205, 80))
    # sleep sparkles drifting up (shapes, no letters)
    c.star(806, 520, 22, (255, 205, 80))
    c.star(742, 438, 15, (255, 220, 130))
    c.heart(884, 566, 20, (250, 140, 160))


def alarm_clock(c):
    RED, REDD, CRM = (226, 62, 62), (176, 38, 44), (255, 246, 226)
    # legs straining on tiptoe, leaning its whole body at the cat
    c.line([(196, 700), (150, 812)], INK, 30)
    c.line([(282, 706), (330, 800)], INK, 30)
    c.ell(96, 800, 206, 848, REDD, INK, 8)              # shoes
    c.ell(288, 788, 398, 836, REDD, INK, 8)
    # arm windmilling a cymbal (left), arm thrusting megaphone (right)
    c.curve([(150, 640), (52, 640), (62, 566)], INK, 34)
    c.curve([(150, 640), (52, 640), (62, 566)], RED, 24)
    c.ell(2, 478, 164, 588, (248, 196, 72), INK, 8)    # cymbal
    c.ell(34, 506, 132, 558, (255, 220, 120), None)
    c.circ(83, 533, 15, REDD, INK, 5)
    for r in (104, 140):                                # cymbal clang arcs
        c.arc(83 - r, 533 - r, 83 + r, 533 + r, 150, 250, (240, 140, 60), 9)
    c.curve([(338, 580), (420, 520), (452, 452)], INK, 34)
    c.curve([(338, 580), (420, 520), (452, 452)], RED, 24)
    # megaphone aimed point-blank at the cat's ear, clear of its shut eye
    c.poly([(428, 416), (428, 486), (548, 528), (548, 374)], (250, 204, 72), INK, 9)
    c.ell(520, 368, 576, 534, (255, 226, 130), INK, 9)
    c.ell(538, 404, 564, 498, (214, 140, 44), None)
    c.rrect(406, 426, 448, 478, 12, REDD, INK, 7)
    c.circ(442, 460, 30, CRM, INK, 7)                   # gripping hand
    for r, col in ((38, (226, 62, 62)), (68, (240, 140, 60))):
        c.arc(576 - r, 451 - r, 576 + r, 451 + r, -48, 48, col, 11)  # shout waves
    # twin bells, hammer mid-rattle, motion arcs
    c.line([(168, 372), (128, 300)], INK, 20)
    c.line([(316, 372), (362, 296)], INK, 20)
    c.ell(48, 238, 212, 340, (248, 196, 72), INK, 9)
    c.ell(282, 232, 446, 334, (248, 196, 72), INK, 9)
    c.ell(76, 258, 150, 300, (255, 230, 150), None)
    c.ell(310, 252, 384, 294, (255, 230, 150), None)
    c.line([(247, 348), (247, 282)], INK, 16)           # hammer stalk
    c.circ(247, 268, 27, REDD, INK, 7)
    for cx in (130, 364):
        for r in (96, 132):
            c.arc(cx - r, 289 - r, cx + r, 289 + r, 205, 335, (240, 140, 60), 9)
    c.line([(196, 206), (182, 162)], (226, 62, 62), 11)  # rattle ticks
    c.line([(247, 196), (247, 148)], (226, 62, 62), 11)
    c.line([(298, 206), (314, 162)], (226, 62, 62), 11)
    # body: round red clock, tilted effort written all over its face
    c.circ(247, 552, 188, RED, INK, 11)
    c.circ(247, 552, 156, CRM, INK, 7)
    for i in range(12):                                 # tick marks, no numerals
        a = math.radians(i * 30)
        r0 = 128 if i % 3 == 0 else 138
        c.line([(247 + r0 * math.cos(a), 552 + r0 * math.sin(a)),
                (247 + 148 * math.cos(a), 552 + 148 * math.sin(a))], INK,
               10 if i % 3 == 0 else 6)
    # hands: both pointing accusingly at the cat, way past wake-up
    c.line([(247, 552), (352, 500)], INK, 17)
    c.line([(247, 552), (330, 612)], REDD, 12)
    c.circ(247, 552, 17, REDD, INK, 5)
    # panicked eyes straining sideways at the cat, brows up
    c.ell(158, 448, 232, 528, (255, 255, 255), INK, 7)
    c.ell(258, 448, 332, 528, (255, 255, 255), INK, 7)
    c.circ(212, 492, 17, INK, None)
    c.circ(312, 492, 17, INK, None)
    c.circ(218, 485, 6, (255, 255, 255), None)
    c.circ(318, 485, 6, (255, 255, 255), None)
    c.line([(156, 434), (226, 414)], INK, 11)
    c.line([(264, 414), (334, 434)], INK, 11)
    # wide-open shouting mouth
    c.ell(196, 612, 300, 706, (120, 34, 40), INK, 8)
    c.ell(216, 656, 282, 700, (240, 120, 130), None)
    c.rrect(212, 612, 284, 638, 8, (255, 255, 255), INK, 5)
    c.circ(150, 592, 24, (250, 150, 140, 160), None)    # strained cheeks
    c.circ(346, 592, 24, (250, 150, 140, 160), None)
    # sweat flying off: this clock has been at it for hours
    c.drop(96, 452, 20)
    c.drop(404, 420, 17)
    c.drop(428, 540, 14)
    c.drop(64, 580, 15)


def props(c):
    """Evidence of everything already tried, strewn on the floor."""
    # tipped empty coffee pot
    c.poly([(120, 918), (238, 918), (216, 982), (142, 982)], (120, 150, 170), INK, 7)
    c.poly([(216, 930), (272, 906), (240, 946)], (120, 150, 170), INK, 6)
    c.arc(96, 922, 150, 976, 90, 270, INK, 10)
    c.ell(252, 966, 356, 996, (110, 70, 44, 200), None)  # spilt coffee puddle
    # feather that tickled nothing
    c.curve([(420, 972), (486, 930), (540, 936)], INK, 7)
    for i in range(5):
        x = 448 + i * 20
        c.line([(x, 956 - i * 4), (x + 8, 918 - i * 2)], (170, 210, 235), 9)
        c.line([(x, 956 - i * 4), (x + 22, 982 - i * 2)], (140, 195, 225), 9)
    # bucket of water, undrunk and un-splashed, fish still in it
    c.poly([(596, 906), (716, 906), (696, 990), (616, 990)], (110, 170, 210), INK, 7)
    c.ell(596, 888, 716, 926, (170, 220, 245), INK, 7)
    c.poly([(648, 906), (622, 884), (622, 924)], (250, 150, 90), INK, 5)
    c.ell(644, 888, 696, 922, (250, 170, 100), INK, 5)
    c.circ(682, 902, 5, INK, None)
    # party horn, long deflated
    c.poly([(60, 884), (150, 856), (156, 884)], (200, 120, 200), INK, 6)
    c.curve([(156, 870), (206, 852), (196, 822), (164, 830)], (240, 170, 220), 10)


def main():
    c = Canvas()
    background(c)
    cat(c)
    props(c)
    alarm_clock(c)
    c.save()


if __name__ == "__main__":
    main()
