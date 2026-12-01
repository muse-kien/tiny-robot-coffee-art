#!/usr/bin/env python3
"""Render Moka, the tiny robot coffee buddy, as a 1024x1024 PNG.

Draws the artwork at 2x (2048x2048) with Pillow vector shapes, then
downsamples cleanly to 1024x1024 so the espresso outlines stay crisp.
No pixels are copied from anywhere: every shape below is drawn here.

Palette (from the design spec):
  cream   #F6EBD8  chassis / steam
  terra   #D96B43  mug / ear caps
  espresso #2E2220 outlines / visor / coffee shadows
  gold    #F4B942  brass / sunbeam (eye glow #FFE08A)
  sage    #7A9A7E  scarf / foliage
  oat     #FAF1DF / #E8D8C3 / #C99663  wall / counter
"""

import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

S = 2048  # render scale (2x the 1024 final)
OUT = Path(__file__).resolve().parent.parent / "image.png"

CREAM = (246, 235, 216)
CREAM_SOFT = (255, 249, 238)
BISCOTTI = (223, 199, 169)
TERRA = (217, 107, 67)
RUST = (166, 71, 43)
ESPRESSO = (46, 34, 32)
GOLD = (244, 185, 66)
EYE = (255, 224, 138)
SAGE = (122, 154, 126)
SAGE_DARK = (96, 128, 100)
OAT = (250, 241, 223)
OAT_SHADE = (232, 216, 195)
OAK = (201, 150, 99)
OAK_DARK = (178, 128, 78)
COFFEE = (74, 44, 29)
BLUSH = (255, 158, 138)
RIMLIGHT = (255, 243, 196)


def rr(d, box, radius, **kw):
    d.rounded_rectangle(box, radius=radius, **kw)


def ell(d, cx, cy, rx, ry, **kw):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], **kw)


def layer(base):
    return Image.new("RGBA", base.size, (0, 0, 0, 0))


def paste(base, lay):
    base.alpha_composite(lay)


def soft_shadow(base, box, blur, color=(46, 34, 32, 90)):
    """Blurred ellipse shadow on its own layer."""
    lay = layer(base)
    d = ImageDraw.Draw(lay)
    d.ellipse(box, fill=color)
    paste(base, lay.filter(ImageFilter.GaussianBlur(blur)))


def main():
    img = Image.new("RGBA", (S, S), OAT + (255,))
    d = ImageDraw.Draw(img)

    # ---- Background: warm vertical gradient, cream -> toasted oat ----
    for y in range(S):
        t = y / S
        r = int(250 + (232 - 250) * t)
        g = int(241 + (216 - 241) * t)
        b = int(223 + (195 - 223) * t)
        d.line([(0, y), (S, y)], fill=(r, g, b, 255))

    # ---- Sunbeam: broad translucent diagonal shaft from upper-left ----
    beam = layer(img)
    bd = ImageDraw.Draw(beam)
    bd.polygon([(0, 0), (760, 0), (1150, 620), (120, 620)],
               fill=(255, 243, 196, 70))
    bd.polygon([(0, 120), (560, 0), (980, 560), (0, 700)],
               fill=(255, 243, 196, 45))
    paste(img, beam.filter(ImageFilter.GaussianBlur(30)))

    # ---- Window frame, left edge: warm wood, low contrast ----
    frame = layer(img)
    fd = ImageDraw.Draw(frame)
    fd.rectangle([0, 0, 300, 1630], fill=(201, 150, 99, 255))
    fd.rectangle([300, 0, 330, 1630], fill=(178, 128, 78, 255))
    fd.rounded_rectangle([300, 0, 360, 1630], radius=30, fill=(232, 216, 195, 255))
    # crossbar of the window, pale and quiet
    fd.rectangle([0, 700, 330, 760], fill=(178, 128, 78, 255))
    fd.rectangle([0, 700, 330, 716], fill=(255, 243, 196, 90))
    paste(img, frame)

    # ---- Dust motes drifting in the sunbeam ----
    random.seed(7)
    motes = layer(img)
    md = ImageDraw.Draw(motes)
    for _ in range(8):
        x = random.randint(80, 700)
        y = random.randint(120, 560)
        r = random.randint(5, 11)
        md.ellipse([x - r, y - r, x + r, y + r], fill=(244, 185, 66, 150))
    paste(img, motes.filter(ImageFilter.GaussianBlur(2)))

    # ---- Pothos leaves, top-right corner: soft sage, no outlines ----
    leaves = layer(img)
    ld = ImageDraw.Draw(leaves)
    for (cx, cy, rx, ry, ang) in [(1760, 120, 150, 70, 25),
                                  (1900, 220, 130, 62, 55),
                                  (1640, 260, 120, 58, -15)]:
        leaf = layer(img)
        l2 = ImageDraw.Draw(leaf)
        l2.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=SAGE + (255,))
        leaf = leaf.rotate(ang, center=(cx, cy), resample=Image.BICUBIC)
        leaves = Image.alpha_composite(leaves, leaf)
    # trailing stem
    ld = ImageDraw.Draw(leaves)
    ld.line([(1700, 0), (1760, 190)], fill=SAGE_DARK + (255,), width=14)
    paste(img, leaves.filter(ImageFilter.GaussianBlur(2)))

    # ---- Wall shelf hint, mid-left: pale wood + canister silhouette ----
    shelf = layer(img)
    sd = ImageDraw.Draw(shelf)
    sd.rounded_rectangle([330, 1210, 660, 1246], radius=10,
                         fill=(201, 150, 99, 150))
    sd.rounded_rectangle([430, 1100, 560, 1210], radius=26,
                         fill=(232, 216, 195, 200))
    sd.ellipse([455, 1078, 535, 1112], fill=(232, 216, 195, 200))
    paste(img, shelf.filter(ImageFilter.GaussianBlur(3)))

    # ---- Café counter: honey oak across the bottom fifth ----
    d.rectangle([0, 1630, S, S], fill=OAK + (255,))
    d.rectangle([0, 1630, S, 1652], fill=OAK_DARK + (255,))
    d.line([(0, 1750), (S, 1750)], fill=(178, 128, 78, 120), width=4)
    # soft warm light pool on the counter
    glow = layer(img)
    gd = ImageDraw.Draw(glow)
    gd.ellipse([500, 1560, 1600, 1900], fill=(255, 243, 196, 60))
    paste(img, glow.filter(ImageFilter.GaussianBlur(60)))

    # ---- Contact shadow under Moka + mug ----
    soft_shadow(img, [620, 1700, 1500, 1800], 26, (46, 34, 32, 110))

    # ================= MOKA =================
    # ---- Wind-up key peeking from behind the left hip ----
    key = layer(img)
    kd = ImageDraw.Draw(key)
    kd.ellipse([560, 1420, 660, 1520], fill=GOLD + (255,),
               outline=ESPRESSO + (255,), width=10)
    kd.ellipse([592, 1452, 628, 1488], fill=CREAM + (255,))
    kd.rectangle([650, 1452, 760, 1488], fill=GOLD + (255,),
                 outline=ESPRESSO + (255,), width=8)
    kd.rounded_rectangle([700, 1400, 760, 1540], radius=26,
                         fill=GOLD + (255,), outline=ESPRESSO + (255,), width=8)
    paste(img, key)

    # ---- Feet: stubby rounded wedge shoes ----
    for (x0, x1) in [(700, 920), (990, 1210)]:
        rr(d, [x0, 1640, x1, 1760], 55, fill=RUST + (255,),
           outline=ESPRESSO + (255,), width=14)
        d.line([(x0 + 30, 1670), (x1 - 30, 1670)], fill=RIMLIGHT + (220,), width=10)

    # ---- Torso: compact barrel, tucked behind the mug ----
    rr(d, [640, 1080, 1190, 1620], 130, fill=CREAM + (255,),
       outline=ESPRESSO + (255,), width=20)
    # biscotti side shading on the torso
    shade = layer(img)
    shd = ImageDraw.Draw(shade)
    shd.rounded_rectangle([1040, 1080, 1190, 1620], radius=130,
                          fill=BISCOTTI + (120,))
    paste(img, shade)
    # chest seam + brass coffee-bean badge
    d.arc([700, 1180, 1130, 1420], start=15, end=165, fill=ESPRESSO + (255,), width=8)
    ell(d, 800, 1240, 52, 52, fill=GOLD + (255,), outline=ESPRESSO + (255,), width=10)
    d.arc([776, 1216, 824, 1264], start=60, end=300, fill=ESPRESSO + (255,), width=9)

    # ---- Arms: stubby pills reaching for the mug ----
    # left arm (viewer left) from torso to mug belly
    d.line([(660, 1330), (830, 1420)], fill=CREAM + (255,), width=110)
    d.line([(660, 1330), (830, 1420)], fill=ESPRESSO + (255,), width=110)
    d.line([(660, 1330), (830, 1420)], fill=CREAM + (255,), width=86)
    # right arm from torso to the handle
    d.line([(1170, 1330), (1360, 1380)], fill=ESPRESSO + (255,), width=110)
    d.line([(1170, 1330), (1360, 1380)], fill=CREAM + (255,), width=86)

    # ---- Scarf: sage knit loop + fringed tail over the left shoulder ----
    rr(d, [600, 1030, 1210, 1140], 55, fill=SAGE + (255,),
       outline=ESPRESSO + (255,), width=16)
    for x in range(660, 1180, 64):
        d.line([(x, 1042), (x, 1128)], fill=SAGE_DARK + (255,), width=8)
    # tail draping down the left shoulder
    rr(d, [620, 1100, 730, 1330], 50, fill=SAGE + (255,),
       outline=ESPRESSO + (255,), width=14)
    for y in range(1290, 1330, 14):
        d.line([(640, y), (710, y)], fill=SAGE_DARK + (255,), width=6)
    d.line([(630, 1330), (720, 1330)], fill=SAGE_DARK + (255,), width=6)

    # ---- Ears: chunky terracotta caps with brass rivets ----
    for cx in (492, 1318):
        ell(d, cx, 740, 96, 110, fill=TERRA + (255,),
            outline=ESPRESSO + (255,), width=18)
        ell(d, cx, 740, 26, 26, fill=GOLD + (255,),
            outline=ESPRESSO + (255,), width=8)

    # ---- Head: oversized rounded enamel housing ----
    rr(d, [490, 430, 1320, 1060], 150, fill=CREAM + (255,),
       outline=ESPRESSO + (255,), width=22)
    # biscotti shading, right side of the head
    shade = layer(img)
    shd = ImageDraw.Draw(shade)
    shd.rounded_rectangle([1150, 430, 1320, 1060], radius=150,
                          fill=BISCOTTI + (110,))
    paste(img, shade)
    # morning rim light along the top-left crown
    d.arc([510, 450, 1300, 1040], start=180, end=290,
          fill=RIMLIGHT + (255,), width=16)

    # ---- Antenna: coiled brass stem + glowing amber bead ----
    d.line([(905, 430), (905, 330)], fill=GOLD + (255,), width=22)
    for cy in (360, 395):
        d.arc([865, cy - 26, 945, cy + 26], start=0, end=360,
              fill=GOLD + (255,), width=16)
    # bead with warm glow
    glow = layer(img)
    gd = ImageDraw.Draw(glow)
    gd.ellipse([845, 235, 965, 355], fill=(244, 185, 66, 110))
    paste(img, glow.filter(ImageFilter.GaussianBlur(18)))
    ell(d, 905, 295, 42, 42, fill=(255, 190, 80, 255),
        outline=ESPRESSO + (255,), width=12)
    ell(d, 892, 282, 12, 12, fill=(255, 255, 255, 230))

    # ---- Visor: deep espresso screen ----
    rr(d, [560, 540, 1250, 930], 95, fill=ESPRESSO + (255,),
       outline=ESPRESSO + (255,), width=10)
    # glass specular crescent, upper-left
    spec = layer(img)
    spd = ImageDraw.Draw(spec)
    spd.arc([590, 560, 900, 820], start=180, end=300,
            fill=(255, 249, 238, 150), width=26)
    paste(img, spec.filter(ImageFilter.GaussianBlur(4)))

    # ---- Eyes: joyful upward crescents, warm honey glow ----
    glow = layer(img)
    gd = ImageDraw.Draw(glow)
    for cx in (740, 1070):
        gd.arc([cx - 78, 690, cx + 78, 846], start=195, end=345,
               fill=(255, 224, 138, 160), width=46)
    paste(img, glow.filter(ImageFilter.GaussianBlur(10)))
    for cx in (740, 1070):
        d.arc([cx - 78, 690, cx + 78, 846], start=195, end=345,
              fill=EYE + (255,), width=34)
    # smile: small sweet u-curve between and below the eyes
    d.arc([845, 800, 965, 900], start=15, end=165, fill=EYE + (255,), width=24)
    # blush: soft coral cheeks at the visor's lower corners
    blush = layer(img)
    bd = ImageDraw.Draw(blush)
    ell(bd, 650, 872, 52, 30, fill=BLUSH + (170,))
    ell(bd, 1160, 872, 52, 30, fill=BLUSH + (170,))
    paste(img, blush.filter(ImageFilter.GaussianBlur(12)))

    # ================= THE MUG =================
    # Drawn on its own layer, tilted ~6 deg toward the viewer, then pasted.
    mug = layer(img)
    md = ImageDraw.Draw(mug)
    # handle: chunky C on the right
    md.arc([1300, 1180, 1560, 1440], start=-80, end=80,
           fill=TERRA + (255,), width=64)
    md.arc([1300, 1180, 1560, 1440], start=-80, end=80,
           fill=ESPRESSO + (255,), width=64)
    md.arc([1322, 1202, 1538, 1418], start=-80, end=80,
           fill=TERRA + (255,), width=40)
    # body: plump stoneware mug
    rr(md, [860, 1055, 1400, 1525], 70, fill=TERRA + (255,),
       outline=ESPRESSO + (255,), width=22)
    # kiln-rust shading on the right of the body
    sh = layer(img)
    shd = ImageDraw.Draw(sh)
    shd.rounded_rectangle([1260, 1055, 1400, 1525], radius=70,
                          fill=RUST + (130,))
    mug = Image.alpha_composite(mug, sh)
    md = ImageDraw.Draw(mug)
    # unglazed cream foot-ring along the base
    rr(md, [900, 1455, 1360, 1525], 40, fill=(239, 226, 204, 255),
       outline=ESPRESSO + (255,), width=10)
    # sunlit highlight bead tracing the lip + left curve
    md.arc([880, 1075, 1180, 1330], start=150, end=250,
           fill=RIMLIGHT + (255,), width=14)
    md.line([(900, 1100), (900, 1420)], fill=RIMLIGHT + (200,), width=12)
    # coffee surface inside the rim
    ell(md, 1130, 1090, 235, 62, fill=COFFEE + (255,),
        outline=ESPRESSO + (255,), width=12)
    # latte-art heart in the foam
    hx, hy = 1130, 1090
    ell(md, hx - 42, hy - 22, 26, 22, fill=CREAM + (255,))
    ell(md, hx + 16, hy - 22, 26, 22, fill=CREAM + (255,))
    md.polygon([(hx - 62, hy - 6), (hx + 62, hy - 6), (hx, hy + 44)],
               fill=CREAM + (255,))
    mug = mug.rotate(6, center=(1130, 1290), resample=Image.BICUBIC)
    paste(img, mug)

    # ---- Mitten hands hugging the mug (drawn over the mug) ----
    ell(d, 830, 1430, 62, 58, fill=CREAM + (255,),
        outline=ESPRESSO + (255,), width=14)
    d.arc([790, 1400, 850, 1470], start=90, end=270, fill=ESPRESSO + (255,), width=8)
    ell(d, 1390, 1310, 62, 58, fill=CREAM + (255,),
        outline=ESPRESSO + (255,), width=14)

    # ================= STEAM =================
    # Two plump cream ribbons rising from the rim, curling into a soft
    # heart swirl near the top; no outlines, softly blurred.
    steam = layer(img)
    sd = ImageDraw.Draw(steam)

    def ribbon(points, widths, color=(255, 246, 224, 200)):
        for (x, y), w in zip(points, widths):
            sd.ellipse([x - w, y - w, x + w, y + w], fill=color)
        sd.line(points, fill=color, width=int(widths[len(widths) // 2]),
                joint="curve")

    def sine_path(x0, x1, y0, y1, phase, amp, n=40):
        pts = []
        for i in range(n + 1):
            t = i / n
            y = y0 + (y1 - y0) * t
            x = x0 + (x1 - x0) * t + math.sin(t * math.pi * 2 + phase) * amp * (1 - t * 0.4)
            pts.append((x, y))
        return pts

    # Ribbons start at the mug rim, then drift right as they rise so they
    # never cross Moka's face: by y=800 they sit clear of the head.
    pts1 = sine_path(1220, 1500, 1050, 540, 0.4, 40)
    ribbon(pts1, [30 - i * 0.45 for i in range(len(pts1))])
    pts2 = sine_path(1330, 1580, 1050, 640, 2.2, 36)
    ribbon(pts2, [25 - i * 0.4 for i in range(len(pts2))])
    # heart-swirl curl at the top of the main ribbon
    for ang in range(0, 300, 12):
        r = 62 - ang * 0.15
        a = math.radians(ang - 90)
        x = 1500 + math.cos(a) * r
        y = 540 + math.sin(a) * r * 0.9
        sd.ellipse([x - 22, y - 22, x + 22, y + 22],
                   fill=(255, 246, 224, 200))
    # one tiny floating steam dot
    ell(sd, 1640, 470, 14, 14, fill=(255, 246, 224, 190))
    paste(img, steam.filter(ImageFilter.GaussianBlur(9)))

    # ================= FOREGROUND DETAILS =================
    # Coffee beans + linen coaster, lower-left
    d.ellipse([180, 1800, 470, 1930], fill=(239, 226, 204, 255),
              outline=ESPRESSO + (255,), width=8)
    beans = layer(img)
    bnd = ImageDraw.Draw(beans)
    for (cx, cy, ang) in [(300, 1830, -30), (420, 1900, 20)]:
        bean = layer(img)
        b2 = ImageDraw.Draw(bean)
        b2.ellipse([cx - 52, cy - 36, cx + 52, cy + 36],
                   fill=(94, 58, 36, 255), outline=ESPRESSO + (255,), width=8)
        b2.arc([cx - 30, cy - 30, cx + 30, cy + 30], start=60, end=300,
               fill=(239, 226, 204, 255), width=8)
        bean = bean.rotate(ang, center=(cx, cy), resample=Image.BICUBIC)
        beans = Image.alpha_composite(beans, bean)
    paste(img, beans)
    # Brass teaspoon peeking in, lower-right: slim handle, small bowl
    spoon = layer(img)
    spd = ImageDraw.Draw(spoon)
    spd.line([(1660, 1980), (1890, 1790)], fill=GOLD + (255,), width=16)
    spd.ellipse([1840, 1730, 1940, 1830], fill=GOLD + (255,),
                outline=ESPRESSO + (255,), width=8)
    spd.ellipse([1862, 1752, 1918, 1808], fill=(255, 243, 196, 255))
    paste(img, spoon)

    # ---- Downsample 2x -> 1024 and save ----
    final = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    final.save(OUT, format="PNG", optimize=True)
    size = OUT.stat().st_size
    print(f"wrote {OUT} 1024x1024, {size} bytes")
    if size > 1024 * 1024:
        print("ERROR: over the 1 MiB limit", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
