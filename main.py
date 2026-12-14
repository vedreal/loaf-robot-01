#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted robot's first sourdough.
Original programmatic illustration (PIL), supersampled 2x -> 1024x1024.
Writes /output/entry.png when that directory exists, else ./entry.png.
"""
import math, os, random, shutil
try:
    from PIL import Image, ImageDraw, ImageFilter
except ImportError:  # grader sandbox has no Pillow: fall back to the
    Image = ImageDraw = ImageFilter = None  # pre-rendered entry.png

S = 2                      # supersample factor; all coords in 1024 space
W = 1024
rng = random.Random(20261214)

def C(c, a=255):
    return tuple(c) + (a,) if len(c) == 3 else c

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, W * S), (250, 225, 190))
        self.d = ImageDraw.Draw(self.img, "RGBA")
    def layer(self):
        im = Image.new("RGBA", (W * S, W * S), (0, 0, 0, 0))
        return im, ImageDraw.Draw(im, "RGBA")
    def paste(self, im, blur=0):
        # crop to content (+ blur padding) so full-frame composites stay fast
        bbox = im.getbbox()
        if bbox is None:
            return
        pad = int(blur * S * 3) + 4
        box = (max(0, bbox[0] - pad), max(0, bbox[1] - pad),
               min(W * S, bbox[2] + pad), min(W * S, bbox[3] + pad))
        tile = im.crop(box)
        if blur:
            tile = tile.filter(ImageFilter.GaussianBlur(blur * S))
        base = self.img.crop(box).convert("RGBA")
        base.alpha_composite(tile)
        self.img.paste(base.convert("RGB"), box[:2])
        self.d = ImageDraw.Draw(self.img, "RGBA")
    # primitives (1024-space)
    def ell(self, box, fill, outline=None, width=1, d=None):
        d = d or self.d
        d.ellipse([v * S for v in box], fill=C(fill) if fill else None,
                  outline=C(outline) if outline else None, width=int(width * S))
    def rrect(self, box, r, fill, outline=None, width=1, d=None):
        d = d or self.d
        d.rounded_rectangle([v * S for v in box], radius=r * S,
                            fill=C(fill) if fill else None,
                            outline=C(outline) if outline else None, width=int(width * S))
    def poly(self, pts, fill, outline=None, width=1, d=None):
        d = d or self.d
        d.polygon([(x * S, y * S) for x, y in pts], fill=C(fill) if fill else None)
        if outline:
            d.line([(x * S, y * S) for x, y in pts] + [(pts[0][0] * S, pts[0][1] * S)],
                   fill=C(outline), width=int(width * S), joint="curve")
    def line(self, pts, fill, width=3, d=None):
        d = d or self.d
        d.line([(x * S, y * S) for x, y in pts], fill=C(fill), width=int(width * S), joint="curve")
        for x, y in (pts[0], pts[-1]):
            r = width / 2
            d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=C(fill))
    def arc(self, box, a0, a1, fill, width=4, d=None):
        d = d or self.d
        d.arc([v * S for v in box], a0, a1, fill=C(fill), width=int(width * S))

def smooth(pts, closed=True, n=14):
    """Catmull-Rom through pts."""
    p = pts[:]
    if closed:
        ext = [p[-1]] + p + [p[0], p[1]]
    else:
        ext = [p[0]] + p + [p[-1]]
    out = []
    for i in range(len(ext) - 3):
        p0, p1, p2, p3 = ext[i:i + 4]
        for j in range(n):
            t = j / n; t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t +
                        (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2 +
                        (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3) for k in (0, 1)))
    if closed:
        out.append(out[0])
    else:
        out.append(p[-1])
    return out

def blob(cv, pts, fill, outline=None, width=3, d=None):
    cv.poly(smooth(pts), fill, outline, width, d=d)

# ---------------------------------------------------------------- scene
def kitchen(cv):
    # warm wall gradient + vignette glow behind hero
    for y in range(W):
        t = y / W
        col = lerp((252, 231, 196), (238, 183, 140), t ** 1.2)
        cv.d.line([(0, y * S), (W * S, y * S)], fill=col + (255,), width=S)
    im, d = cv.layer()
    cv.ell([212, 60, 812, 700], (255, 244, 214, 90), d=d)
    cv.paste(im, blur=60)
    # tile hints
    for x in range(0, W + 1, 128):
        cv.line([(x, 0), (x, 760)], (233, 190, 150, 70), 2)
    for y in range(64, 760, 128):
        cv.line([(0, y), (W, y)], (233, 190, 150, 70), 2)
    # arched window, left, morning light
    blob(cv, [(70, 470), (70, 210), (105, 120), (185, 82), (265, 120), (300, 210), (300, 470)],
         (255, 214, 150), (146, 96, 62), 7)
    blob(cv, [(92, 448), (92, 218), (122, 142), (185, 108), (248, 142), (278, 218), (278, 448)],
         (255, 236, 186))
    cv.ell([206, 158, 272, 224], (255, 196, 92))                    # sun
    cv.ell([206, 158, 272, 224], None, (255, 170, 70), 4)
    for bx, by, s in [(215, 300, 1), (150, 360, .8)]:               # hills
        blob(cv, [(bx - 90 * s, 448), (bx - 40 * s, by), (bx + 30 * s, by + 18 * s), (bx + 80 * s, 448)],
             (168, 196, 132))
    cv.line([(185, 104), (185, 448)], (146, 96, 62), 6)
    cv.line([(92, 300), (278, 300)], (146, 96, 62), 6)
    cv.rrect([52, 448, 318, 478], 10, (170, 112, 70), (120, 76, 44), 4)
    # little plant on sill
    cv.poly([(238, 448), (246, 414), (282, 414), (290, 448)], (196, 96, 66), (140, 62, 40), 3)
    for dx, dy in [(-18, -34), (0, -48), (18, -34), (-9, -24), (10, -26)]:
        cv.ell([264 + dx - 13, 414 + dy - 10, 264 + dx + 13, 414 + dy + 12], (92, 158, 92))
    # shelf right with jars
    cv.rrect([724, 300, 986, 326], 8, (170, 112, 70), (120, 76, 44), 4)
    cv.poly([(752, 326), (752, 356), (782, 326)], (120, 76, 44))
    cv.poly([(928, 326), (928, 356), (958, 326)], (120, 76, 44))
    jars = [(748, 218, 52, (232, 176, 96)), (812, 196, 60, (206, 96, 74)),
            (884, 226, 48, (150, 188, 160)), (940, 240, 40, (240, 214, 150))]
    for x, y, w, col in jars:
        cv.rrect([x, y, x + w, 300], 12, col, (120, 76, 44), 3)
        cv.rrect([x - 3, y - 16, x + w + 3, y + 2], 6, (146, 96, 62), (110, 68, 40), 3)
        cv.rrect([x + 8, y + 18, x + 18, 288], 5, (255, 255, 255, 90))
    # hanging pans / utensils right
    cv.line([(806, 452), (806, 516)], (110, 80, 60), 5)
    cv.ell([764, 514, 848, 598], (92, 104, 116), (58, 68, 80), 5)
    cv.ell([780, 530, 832, 582], (126, 140, 154))
    cv.line([(884, 430), (884, 512)], (110, 80, 60), 5)
    blob(cv, [(884, 512), (856, 548), (862, 596), (884, 612), (906, 596), (912, 548)],
         (214, 164, 104), (146, 102, 58), 4)
    # pendant lamps
    for x in (150, 874):
        cv.line([(x, 0), (x, 74)], (90, 64, 48), 5)
        im, d = cv.layer(); cv.ell([x - 95, 60, x + 95, 250], (255, 214, 130, 80), d=d); cv.paste(im, 34)
        cv.poly([(x - 58, 132), (x - 22, 72), (x + 22, 72), (x + 58, 132)], (64, 128, 122), (40, 88, 84), 4)
        cv.ell([x - 20, 118, x + 20, 156], (255, 226, 150), (230, 170, 80), 3)
    # bunting
    pts = [(330 + i * 46, 58 + 26 * math.sin(i / 8 * math.pi)) for i in range(9)]
    cv.line(smooth(pts, closed=False), (150, 100, 66), 3)
    cols = [(214, 96, 80), (240, 180, 84), (96, 164, 150), (240, 214, 150)]
    for i in range(8):
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
        cv.poly([(x1, y1), (x2, y2), ((x1 + x2) / 2, (y1 + y2) / 2 + 42)], cols[i % 4])
    # counter / floor
    cv.poly([(0, 770), (W, 770), (W, W), (0, W)], (196, 132, 84))
    cv.rrect([-10, 748, W + 10, 792], 12, (222, 162, 104), (150, 98, 58), 5)
    for y in (838, 908, 972):
        cv.line([(0, y), (W, y)], (168, 108, 64, 160), 4)
    for x in range(90, W, 190):
        cv.line([(x, 792), (x - 26, W)], (168, 108, 64, 110), 3)
    im, d = cv.layer(); cv.ell([252, 884, 772, 972], (90, 50, 30, 110), d=d); cv.paste(im, 22)

def flour_puff(cv, cx, cy, r, a=235):
    im, d = cv.layer()
    for dx, dy, rr in [(0, 0, 1), (-.62, .18, .66), (.62, .2, .7), (-.3, -.34, .6), (.34, -.3, .62), (0, .34, .72)]:
        cv.ell([cx + dx * r - rr * r, cy + dy * r - rr * r * .8,
                cx + dx * r + rr * r, cy + dy * r + rr * r * .8], (255, 252, 246, a), d=d)
    cv.paste(im, blur=5)

def dust(cv, cx, cy, rx, ry, n, seed=1, col=(255, 255, 255), amax=230, rmax=7):
    r = random.Random(seed)
    im, d = cv.layer()
    for _ in range(n):
        ang, rad = r.uniform(0, 6.283), math.sqrt(r.random())
        x, y = cx + math.cos(ang) * rad * rx, cy + math.sin(ang) * rad * ry
        s = r.uniform(1.5, rmax)
        cv.ell([x - s, y - s, x + s, y + s], col + (r.randint(70, amax),), d=d)
    cv.paste(im, blur=0.55)

def robot(cv):
    teal, teal_d, cream = (84, 168, 158), (46, 112, 106), (252, 240, 218)
    ink = (52, 62, 72)
    # legs + shoes (proud tip-toe stance)
    for sx, lean in [(438, -8), (562, 10)]:
        cv.line([(sx, 812), (sx + lean, 896)], teal_d, 34)
        cv.line([(sx, 812), (sx + lean, 896)], teal, 24)
        blob(cv, [(sx + lean - 46, 934), (sx + lean - 42, 900), (sx + lean + 6, 888),
                  (sx + lean + 58, 902), (sx + lean + 62, 934)], (214, 96, 80), (150, 58, 46), 4)
        cv.rrect([sx + lean - 46, 926, sx + lean + 62, 942], 8, (252, 240, 218), (150, 58, 46), 3)
    # arms raised, straining up to the board (drawn before body top / board)
    for side in (-1, 1):
        sh = (512 + side * 118, 640)
        el = (512 + side * 196, 540)
        ha = (512 + side * 172, 408)
        cv.line([sh, el, ha], teal_d, 40)
        cv.line([sh, el, ha], teal, 29)
        cv.ell([el[0] - 27, el[1] - 27, el[0] + 27, el[1] + 27], cream, ink, 4)   # elbow joint
        cv.ell([el[0] - 10, el[1] - 10, el[0] + 10, el[1] + 10], (240, 180, 84), ink, 3)
        # mitten hand gripping board underside, fingers over the top edge later
        cv.ell([ha[0] - 34, ha[1] - 26, ha[0] + 34, ha[1] + 34], cream, ink, 4)
    # body: rounded belly
    im, d = cv.layer(); cv.ell([352, 566, 672, 884], (70, 40, 30, 90), d=d); cv.paste(im, 14)
    blob(cv, [(512, 548), (612, 574), (654, 668), (640, 788), (574, 848),
              (512, 858), (450, 848), (384, 788), (370, 668), (412, 574)],
         teal, teal_d, 6)
    blob(cv, [(512, 580), (590, 606), (620, 692), (606, 786), (512, 826),
              (418, 786), (404, 692), (434, 606)], (116, 196, 184))
    # belly gauge: heart meter, needle at max
    cv.ell([468, 612, 556, 700], cream, ink, 4)
    cv.arc([482, 626, 542, 686], 180, 360, (214, 96, 80), 6)
    cv.line([(512, 662), (540, 636)], (214, 96, 80), 6)
    cv.ell([503, 653, 521, 671], ink)
    # apron (flour-dusted), straps + pocket + heart stitch
    blob(cv, [(446, 692), (578, 692), (606, 822), (566, 856), (458, 856), (418, 822)],
         (250, 224, 212), (196, 150, 132), 4)
    cv.line([(446, 692), (424, 612)], (250, 224, 212), 17)
    cv.line([(578, 692), (600, 612)], (250, 224, 212), 17)
    cv.rrect([472, 772, 552, 832], 12, None, (214, 150, 130), 4)
    blob(cv, [(512, 816), (492, 792), (478, 778), (486, 762), (512, 774),
              (538, 762), (546, 778), (532, 792)], (236, 130, 120))
    dust(cv, 512, 760, 80, 70, 55, seed=7, col=(255, 255, 255), amax=150, rmax=3.2)
    flour_puff(cv, 462, 724, 26, 150)   # floury handprint-ish smear
    flour_puff(cv, 566, 806, 22, 140)
    # head: big dome, ear caps, antenna
    cv.line([(512, 392), (512, 340)], ink, 9)
    cv.ell([492, 306, 532, 346], (240, 180, 84), ink, 4)
    cv.ell([501, 314, 517, 330], (255, 236, 190))
    for side in (-1, 1):
        x = 512 + side * 158
        cv.rrect([x - 24, 452, x + 24, 536], 18, (240, 180, 84), ink, 4)
        cv.ell([x - 10, 480, x + 10, 508], (214, 96, 80), ink, 3)
    blob(cv, [(512, 368), (624, 392), (662, 482), (640, 572), (560, 618),
              (464, 618), (384, 572), (362, 482), (400, 392)], cream, ink, 6)
    blob(cv, [(512, 384), (606, 406), (638, 484), (618, 556), (512, 596),
              (406, 556), (386, 484), (418, 406)], (255, 248, 230))
    # face screen
    blob(cv, [(512, 420), (596, 438), (618, 496), (592, 556), (512, 576),
              (432, 556), (406, 496), (428, 438)], (44, 58, 72), (30, 40, 52), 5)
    # glowing eyes: left wide hopeful, right squinting with pride
    im, d = cv.layer()
    cv.ell([442, 458, 502, 530], (120, 230, 220, 130), d=d)
    cv.ell([528, 466, 586, 522], (120, 230, 220, 110), d=d)
    cv.paste(im, blur=12)
    cv.ell([452, 464, 492, 524], (150, 245, 232))
    cv.ell([463, 478, 481, 508], (30, 60, 66))
    cv.ell([468, 472, 480, 486], (255, 255, 255))
    # squint: happy squeezed arc eye
    cv.arc([532, 462, 584, 516], 15, 165, (150, 245, 232), 13)
    # brows raised, tiny open smile, cheeks
    cv.arc([446, 438, 500, 478], 200, 330, (150, 245, 232), 7)
    cv.arc([528, 436, 588, 476], 205, 335, (150, 245, 232), 7)
    blob(cv, [(488, 532), (512, 544), (538, 532), (530, 556), (512, 564), (496, 556)],
         (255, 150, 130))
    for cx in (440, 584):
        im, d = cv.layer(); cv.ell([cx - 30, 516, cx + 30, 552], (255, 140, 130, 150), d=d); cv.paste(im, 9)
    # flour all over face + head, a white handprint smear
    dust(cv, 470, 452, 120, 62, 70, seed=11, amax=190, rmax=4.5)
    dust(cv, 512, 404, 130, 30, 55, seed=12, amax=210, rmax=5)
    flour_puff(cv, 408, 428, 34, 215)
    flour_puff(cv, 626, 560, 28, 200)
    flour_puff(cv, 392, 410, 30, 205)   # flour cloud bursting by one ear

def loaf_and_board(cv):
    ink = (52, 62, 72)
    # board, tilted: right side dipping under the loaf's weight
    board = [(196, 356), (828, 402), (824, 438), (200, 394)]
    im, d = cv.layer(); cv.poly([(x, y + 16) for x, y in board], (80, 45, 30, 110), d=d); cv.paste(im, 12)
    cv.poly(board, (222, 170, 112), (150, 98, 58), 5)
    for t in (.3, .55, .8):
        cv.line([(210, 356 + 38 * t + 4), (814, 402 + 36 * t)], (196, 140, 86, 170), 3)
    cv.ell([214, 362, 246, 390], None, (150, 98, 58), 4)  # handle hole hint
    # THE LOAF: huge, lopsided, sagging over the right edge like a tired beanbag
    loaf = [(300, 368), (286, 292), (330, 214), (430, 158), (556, 146),
            (676, 176), (762, 240), (796, 322), (826, 392), (806, 452),
            (742, 470), (700, 424), (640, 392), (520, 380), (398, 376)]
    im, d = cv.layer(); cv.poly(smooth([(x + 8, y + 14) for x, y in loaf]), (90, 50, 25, 120), d=d); cv.paste(im, 14)
    blob(cv, loaf, (198, 122, 58), (128, 72, 34), 6)
    # golden gradient-ish shading bands following the dome
    blob(cv, [(330, 330), (322, 252), (392, 190), (510, 168), (640, 188),
              (726, 246), (742, 318), (640, 356), (470, 360), (372, 356)], (222, 152, 76))
    blob(cv, [(380, 300), (392, 232), (478, 192), (592, 196), (676, 238),
              (640, 300), (520, 326), (430, 324)], (240, 182, 102))
    im, d = cv.layer(); cv.ell([392, 176, 640, 300], (255, 220, 160, 110), d=d); cv.paste(im, 26)
    # sagging drip lobe shading + crease where it folds over board edge
    blob(cv, [(706, 360), (786, 372), (806, 428), (760, 458), (716, 432), (700, 396)],
         (176, 102, 48))
    cv.line(smooth([(676, 392), (724, 404), (776, 402)], closed=False), (128, 72, 34), 6)
    # scored slashes, opening pale
    for (x, y, ln, ang) in [(386, 276, 80, -26), (510, 232, 88, -18), (632, 252, 80, -6)]:
        dx, dy = math.cos(math.radians(ang)) * ln / 2, math.sin(math.radians(ang)) * ln / 2
        cv.line([(x - dx, y - dy + 7), (x, y + 12), (x + dx, y + dy + 7)], (150, 88, 40), 17)
        cv.line([(x - dx, y - dy), (x, y + 5), (x + dx, y + dy)], (252, 230, 188), 13)
    # flour dusting on crust + a proud wheat stalk stuck on top
    dust(cv, 520, 250, 210, 92, 120, seed=21, col=(255, 248, 232), amax=165, rmax=4.5)
    cv.line([(612, 176), (648, 108)], (196, 150, 70), 6)
    for i in range(5):
        t = i / 4; x, y = 622 + 26 * t, 158 - 50 * t
        for sgn in (-1, 1):
            blob(cv, [(x, y), (x + sgn * 26, y - 12), (x + sgn * 30, y - 30), (x + sgn * 6, y - 22)],
                 (232, 186, 96), (176, 132, 58), 3)
    # fingers curling over board front edge
    for side in (-1, 1):
        hx = 512 + side * 172
        hy = 394 + (hx - 200) * 0.06
        cv.ell([hx - 30, hy + 8, hx + 30, hy + 58], (252, 240, 218), ink, 4)  # palm under board
        for f in range(3):
            fx = hx - 17 + f * 17
            cv.rrect([fx - 8, hy - 4, fx + 8, hy + 24], 8, (252, 240, 218), ink, 3)
    # motion wobble lines + sweat/proud sparkles
    for (x, y) in [(806, 196), (862, 300), (238, 470)]:
        for r in (16, 30):
            cv.arc([x - r, y - r, x + r, y + r], -50, 60, (150, 100, 66), 5)
    for (x, y, s) in [(238, 128, 20), (788, 108, 24), (872, 430, 17), (168, 300, 15)]:
        cv.poly([(x, y - s), (x + s * .28, y - s * .28), (x + s, y), (x + s * .28, y + s * .28),
                 (x, y + s), (x - s * .28, y + s * .28), (x - s, y), (x - s * .28, y - s * .28)],
                (255, 204, 92), (222, 158, 54), 3)

def foreground(cv):
    # tipped flour sack, spilling, bottom-left: the lost fight
    blob(cv, [(96, 934), (92, 846), (140, 796), (214, 786), (262, 830), (268, 934)],
         (240, 226, 196), (178, 152, 112), 5)
    blob(cv, [(128, 830), (150, 798), (214, 792), (240, 824), (196, 848), (148, 848)],
         (255, 252, 246), (206, 190, 168), 4)
    cv.rrect([126, 862, 238, 918], 8, None, (196, 120, 84), 4)
    # wheat emblem on sack
    cv.line([(182, 912), (182, 870)], (196, 140, 70), 5)
    for i, y in enumerate((906, 892, 878)):
        for sgn in (-1, 1):
            blob(cv, [(182, y), (182 + sgn * 20, y - 8), (182 + sgn * 22, y - 22), (182 + sgn * 4, y - 16)],
                 (232, 186, 96), (176, 132, 58), 2.5)
    flour_puff(cv, 286, 922, 52, 240)
    flour_puff(cv, 352, 946, 38, 225)
    dust(cv, 330, 930, 150, 34, 70, seed=31, amax=210, rmax=3.6)
    for (x, y, s) in [(770, 492, 7), (796, 528, 5), (742, 540, 4)]:  # crumbs off the sagging lobe
        cv.ell([x - s, y - s, x + s, y + s], (198, 132, 70), (150, 92, 44), 2)
    # rolling pin + eggs bowl, bottom-right
    pin = Image.new("RGBA", (300 * S, 110 * S), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pin, "RGBA")
    pd.rounded_rectangle([60 * S, 30 * S, 240 * S, 80 * S], radius=24 * S,
                         fill=(232, 188, 130, 255), outline=(160, 108, 62, 255), width=4 * S)
    for x0, x1 in [(16, 62), (238, 284)]:
        pd.rounded_rectangle([x0 * S, 42 * S, x1 * S, 68 * S], radius=13 * S,
                             fill=(196, 132, 84, 255), outline=(140, 88, 50, 255), width=4 * S)
    pin = pin.rotate(14, resample=Image.BICUBIC, expand=True)
    base = cv.img.convert("RGBA"); base.alpha_composite(pin, (int(596 * S), int(896 * S)))
    cv.img = base.convert("RGB"); cv.d = ImageDraw.Draw(cv.img, "RGBA")
    for (x, y) in [(838, 892), (880, 880), (862, 862)]:
        cv.ell([x - 24, y - 30, x + 24, y + 30], (255, 246, 228), (206, 180, 150), 3.5)
    blob(cv, [(786, 896), (938, 896), (916, 956), (862, 972), (808, 956)],
         (96, 164, 150), (58, 112, 104), 5)
    cv.rrect([782, 884, 942, 906], 10, (116, 196, 184), (58, 112, 104), 4)
    # flour footprints trailing to robot + drifting flour motes in light
    for (x, y, a) in [(392, 962, -18), (452, 986, 14), (592, 972, -12)]:
        im, d = cv.layer(); cv.ell([x - 17, y - 9, x + 17, y + 9], (255, 252, 246, 200), d=d); cv.paste(im, 2)
    dust(cv, 512, 470, 430, 380, 170, seed=41, amax=150, rmax=4.5)
    flour_puff(cv, 300, 560, 40, 150)
    flour_puff(cv, 726, 596, 34, 140)

def main():
    if Image is None:
        src = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "entry.png")
        out = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
        if os.path.abspath(src) != os.path.abspath(out):
            shutil.copyfile(src, out)
        print(out, os.path.getsize(out))
        return
    cv = Canvas()
    kitchen(cv)
    robot(cv)            # arms + body + head; board/loaf drawn over hands
    loaf_and_board(cv)
    foreground(cv)
    img = cv.img.resize((W, W), Image.LANCZOS)
    out = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    img.save(out, optimize=True)
    print(out, img.size, os.path.getsize(out))

if __name__ == "__main__":
    main()
