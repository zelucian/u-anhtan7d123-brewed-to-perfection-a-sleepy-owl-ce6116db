#!/usr/bin/env python3
"""Brewed to Perfection: a sleepy owl barista's first latte art.

Deterministic PIL drawing, 1024x1024. Drawn at 2x and downscaled
for smooth edges. No network, no randomness.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersample factor
W = H = 1024


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


def font(size, bold=True):
    names = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for n in names:
        if os.path.exists(n):
            return ImageFont.truetype(n, sc(size))
    return ImageFont.load_default()


# palette
WALL = (250, 226, 188)
WALL_D = (243, 205, 155)
WOOD = (146, 94, 58)
WOOD_D = (110, 68, 40)
OWL = (150, 102, 66)
OWL_D = (116, 76, 46)
CREAM = (255, 243, 214)
APRON = (43, 133, 128)
APRON_D = (30, 100, 97)
COFFEE = (122, 72, 38)
MILK = (255, 250, 235)
PINK = (244, 164, 150)
INK = (62, 40, 26)


def heart_points(cx, cy, size, tilt_deg, left_scale, right_scale, wobble=0.0):
    """Parametric heart, deliberately lopsided: lobes scaled differently."""
    out = []
    tilt = math.radians(tilt_deg)
    for i in range(121):
        t = 2 * math.pi * i / 120
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t) - math.cos(4 * t))
        x *= left_scale if x < 0 else right_scale
        # wobbly hand-poured edge
        x += wobble * math.sin(5 * t)
        y += wobble * 0.6 * math.cos(4 * t)
        px, py = x * size / 16.0, -y * size / 16.0
        rx = px * math.cos(tilt) - py * math.sin(tilt)
        ry = px * math.sin(tilt) + py * math.cos(tilt)
        out.append((cx + rx, cy + ry))
    return out


def main():
    img = Image.new("RGB", (sc(W), sc(H)), WALL)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- cafe background ----
    for y in range(0, H, 4):  # warm vertical gradient
        f = y / H
        c = tuple(int(WALL[i] + (WALL_D[i] - WALL[i]) * f) for i in range(3))
        d.rectangle(box(0, y, W, y + 4), fill=c)
    # morning window, left
    d.rounded_rectangle(box(56, 70, 330, 470), radius=sc(90),
                        fill=(255, 238, 190), outline=WOOD, width=sc(14))
    d.ellipse(box(110, 120, 230, 240), fill=(255, 205, 92))  # sun
    d.line(pts([(193, 78), (193, 462)]), fill=WOOD, width=sc(10))
    d.line(pts([(64, 270), (322, 270)]), fill=WOOD, width=sc(10))
    for i, (x0, y0) in enumerate([(250, 300), (290, 360), (240, 420)]):
        d.polygon(pts([(x0, y0), (760, y0 + 210), (700, y0 + 300), (x0, y0 + 70)]),
                  fill=(255, 220, 140, 60))  # light rays
    # shelf with cups, right
    d.rectangle(box(660, 205, 980, 228), fill=WOOD)
    for i, cx in enumerate((715, 800, 885)):
        col = [(214, 96, 77), (43, 133, 128), (240, 180, 84)][i]
        d.rounded_rectangle(box(cx - 34, 150, cx + 34, 205), radius=sc(10), fill=col)
        d.arc(box(cx + 24, 158, cx + 58, 196), -80, 80, fill=col, width=sc(9))
    # hanging lamps
    for cx in (470, 830):
        d.line(pts([(cx, 0), (cx, 88)]), fill=INK, width=sc(6))
        d.polygon(pts([(cx - 52, 140), (cx + 52, 140), (cx + 24, 86), (cx - 24, 86)]),
                  fill=(214, 96, 77))
        d.ellipse(box(cx - 20, 132, cx + 20, 168), fill=(255, 224, 130))
    # chalkboard menu
    d.rounded_rectangle(box(700, 300, 975, 470), radius=sc(16),
                        fill=(58, 74, 66), outline=WOOD_D, width=sc(10))
    d.text((sc(958), sc(338)), "TODAY", font=font(30), fill=CREAM, anchor="rm")
    d.text((sc(958), sc(392)), "first", font=font(34), fill=(255, 224, 130),
           anchor="rm")
    d.text((sc(958), sc(436)), "latte!", font=font(34), fill=(255, 224, 130),
           anchor="rm")

    # counter
    d.rectangle(box(0, 830, W, H), fill=WOOD)
    d.rectangle(box(0, 830, W, 862), fill=WOOD_D)
    for x in range(60, W, 150):
        d.line(pts([(x, 880), (x - 30, 1010)]), fill=(128, 80, 48), width=sc(6))

    # ---- owl (center-left, big) ----
    ox, oy = 400, 560  # body centre
    # feet on counter
    for fx in (320, 470):
        for toe in (-26, 0, 26):
            d.line(pts([(fx, 838), (fx + toe, 868)]), fill=(240, 160, 60), width=sc(13))
    # tail feathers peeking right
    for i, dy in enumerate((-30, 10, 50)):
        d.polygon(pts([(575, 700 + dy), (665, 735 + dy), (575, 765 + dy)]), fill=OWL_D)
    # body
    d.ellipse(box(ox - 215, oy - 300, ox + 215, oy + 300), fill=OWL)
    # ruffled feather tufts: two ear tufts + one floppy cowlick
    for (tx, ty, ang) in [(268, 308, -38), (532, 308, 38)]:
        tip = (tx + 62 * math.sin(math.radians(ang)), ty - 78)
        d.polygon(pts([(tx - 40, ty + 30), tip, (tx + 40, ty + 30)]), fill=OWL_D)
    # floppy cowlick falling over forehead (sleepy bed-head)
    d.polygon(pts([(368, 272), (428, 196), (452, 268), (486, 214),
                   (478, 292), (420, 252), (392, 300)]), fill=OWL_D)
    # stray ruffled feathers sticking out sideways
    for (x0, y0, x1, y1) in [(196, 430, 128, 400), (200, 500, 138, 505),
                             (604, 430, 672, 398)]:
        d.polygon(pts([(x0, y0 - 20), (x1, y1), (x0, y0 + 24)]), fill=OWL)
    # belly
    d.ellipse(box(ox - 140, oy + 40, ox + 140, oy + 290), fill=CREAM)
    # face disc
    d.ellipse(box(ox - 168, oy - 268, ox + 168, oy + 30), fill=(255, 238, 205))
    # apron over belly
    d.polygon(pts([(ox - 130, oy + 55), (ox + 130, oy + 55),
                   (ox + 165, oy + 285), (ox - 165, oy + 285)]), fill=APRON)
    d.line(pts([(ox - 95, oy + 58), (ox - 72, oy + 6)]), fill=APRON_D, width=sc(16))
    d.line(pts([(ox + 95, oy + 58), (ox + 72, oy + 6)]), fill=APRON_D, width=sc(16))
    d.rounded_rectangle(box(ox - 62, oy + 185, ox + 62, oy + 262), radius=sc(14),
                        fill=APRON_D)  # pocket
    d.polygon(pts(heart_points(ox, oy + 125, 34, 0, 1.0, 1.0)), fill=(255, 224, 130))
    # left wing resting, right wing raised holding pitcher
    d.ellipse(box(ox - 265, oy + 60, ox - 150, oy + 300), fill=OWL_D)
    for i in range(3):  # feather grooves on resting wing
        d.line(pts([(ox - 232 + i * 30, oy + 120), (ox - 218 + i * 30, oy + 262)]),
               fill=OWL, width=sc(6))
    d.polygon(pts([(ox + 150, oy + 40), (ox + 330, oy - 120),
                   (ox + 375, oy - 60), (ox + 210, oy + 130)]), fill=OWL_D)

    # eyes: left wide & sparkly, right half-shut sleepy
    for ex in (ox - 82, ox + 82):
        d.ellipse(box(ex - 58, oy - 205, ex + 58, oy - 85), fill=(255, 255, 255))
    d.ellipse(box(ox - 112, oy - 182, ox - 52, oy - 112), fill=INK)      # pupil L
    d.ellipse(box(ox - 100, oy - 176, ox - 78, oy - 154), fill=(255, 255, 255))
    d.ellipse(box(ox + 52, oy - 168, ox + 112, oy - 98), fill=INK)       # pupil R (low)
    # heavy eyelid over right eye (half-shut) + lash line
    d.pieslice(box(ox + 24, oy - 205, ox + 140, oy - 85), 180, 360, fill=OWL)
    d.arc(box(ox + 24, oy - 205, ox + 140, oy - 85), 180, 360, fill=INK, width=sc(9))
    d.line(pts([(ox + 30, oy - 145), (ox + 134, oy - 145)]), fill=INK, width=sc(8))
    # droopy brow over sleepy eye, raised brow over awake eye
    d.arc(box(ox - 140, oy - 262, ox - 26, oy - 196), 200, 330, fill=OWL_D, width=sc(13))
    d.line(pts([(ox + 34, oy - 222), (ox + 132, oy - 204)]), fill=OWL_D, width=sc(13))
    # beak: tiny, slightly open yawn
    d.polygon(pts([(ox - 30, oy - 92), (ox + 30, oy - 92), (ox, oy - 44)]),
              fill=(240, 160, 60))
    d.ellipse(box(ox - 13, oy - 66, ox + 13, oy - 40), fill=(146, 74, 48))
    # blush
    d.ellipse(box(ox - 168, oy - 105, ox - 104, oy - 62), fill=PINK)
    d.ellipse(box(ox + 104, oy - 105, ox + 168, oy - 62), fill=PINK)
    # sleepy Zzz drifting up-right
    for i, (zx, zy, zs) in enumerate([(598, 332, 40), (638, 272, 54), (668, 198, 70)]):
        d.text((sc(zx), sc(zy)), "Z", font=font(zs), fill=(120, 110, 170), anchor="mm")

    # ---- milk pitcher in raised wing ----
    px, py = 745, 415
    d.polygon(pts([(px - 78, py - 62), (px + 78, py - 62),
                   (px + 58, py + 95), (px - 58, py + 95)]), fill=(196, 205, 214),
              outline=(120, 132, 144))
    d.ellipse(box(px - 78, py - 82, px + 78, py - 42), fill=(226, 233, 240),
              outline=(120, 132, 144), width=sc(5))
    d.ellipse(box(px - 62, py - 74, px + 62, py - 50), fill=MILK)
    # spout pointing down-right toward mug + handle
    d.polygon(pts([(px + 66, py - 58), (px + 128, py - 18), (px + 70, py - 6)]),
              fill=(196, 205, 214), outline=(120, 132, 144))
    d.arc(box(px - 128, py - 48, px - 58, py + 62), 90, 270,
          fill=(120, 132, 144), width=sc(14))
    d.rectangle(box(px - 52, py - 40, px - 30, py + 88), fill=(222, 230, 238))
    # wing feathers gripping pitcher
    d.ellipse(box(px - 100, py + 14, px - 34, py + 96), fill=OWL_D)
    # concentration sweat drop
    d.polygon(pts([(612, 352), (592, 392), (632, 392)]), fill=(130, 200, 235))
    d.ellipse(box(592, 378, 632, 414), fill=(130, 200, 235))

    # ---- big mug foreground right, crooked heart ----
    mx, my = 715, 760
    d.ellipse(box(mx - 235, my + 150, mx + 235, my + 205), fill=(0, 0, 0, 45))  # shadow
    # handle (fully inside frame)
    d.arc(box(mx + 140, my - 25, mx + 275, my + 125), -75, 75,
          fill=(214, 96, 77), width=sc(40))
    # mug body
    d.rounded_rectangle(box(mx - 215, my - 95, mx + 215, my + 175), radius=sc(46),
                        fill=(232, 116, 92))
    d.rectangle(box(mx - 215, my - 95, mx + 215, my - 30), fill=(232, 116, 92))
    # coffee surface (tall ellipse so the latte art reads clearly)
    d.ellipse(box(mx - 215, my - 168, mx + 215, my - 32), fill=COFFEE)
    d.ellipse(box(mx - 215, my - 168, mx + 215, my - 32), outline=(196, 84, 62),
              width=sc(10))
    # THE crooked heart: clearly a heart, but one lobe is much bigger,
    # the whole thing tilts, and the point droops off to one side.
    heart = heart_points(mx - 22, my - 108, 102, tilt_deg=13,
                         left_scale=1.18, right_scale=0.55, wobble=1.4)
    # gentle squash to sit on the coffee ellipse (keep the notch readable)
    heart = [(x, my - 108 + (y - (my - 108)) * 0.72) for x, y in heart]
    d.polygon(pts(heart), fill=MILK)
    d.line(pts(heart + [heart[0]]), fill=(214, 170, 128), width=sc(4), joint="curve")
    # latte-art drag line pulled crookedly through the heart
    d.line(pts([(mx - 6, my - 140), (mx - 34, my - 104), (mx - 58, my - 66)]),
           fill=(214, 170, 128), width=sc(6), joint="curve")
    # stray milk blob + drip escaping the heart (comedy)
    d.ellipse(box(mx + 118, my - 140, mx + 156, my - 118), fill=MILK)
    d.ellipse(box(mx + 140, my - 112, mx + 162, my - 94), fill=MILK)
    # milk pour stream from spout to coffee (drawn over mug rim)
    sx, sy = px + 122, py - 14
    tx, ty = mx + 40, my - 105
    stream = []
    for i in range(41):
        f = i / 40
        x = sx + (tx - sx) * f + 12 * math.sin(f * math.pi)
        y = sy + (ty - sy) * f * f
        stream.append((x, y))
    d.line(pts(stream), fill=MILK, width=sc(11), joint="curve")
    d.ellipse(box(tx - 20, ty - 8, tx + 20, ty + 8), fill=MILK)  # splash
    # printed PERFECT heart logo on the mug -- the crooked latte above
    # is funnier next to what it was supposed to look like
    d.polygon(pts(heart_points(mx, my + 62, 52, 0, 1.0, 1.0)), fill=CREAM)
    d.text((sc(mx), sc(my + 140)), "perfect latte co.", font=font(27),
           fill=CREAM, anchor="mm")

    img = img.resize((W, H), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    img.save("/output/entry.png", optimize=True)
    print("wrote /output/entry.png", img.size)


if __name__ == "__main__":
    main()
