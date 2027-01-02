# Storyboard key frames (2027-01-01) for the planned mode_7 finale v2 and the mode_9 citadel
# finale: rough sketches composed from the current images plus quickly drawn effects, in the
# panel palette. Only composition and timing; the final art gets drawn properly later.
# usage: sketches.py <out dir>
import math, os, random, sys
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
ROOT = "E:/MPF/wows/wows-dev/World-of-Warships-pinball"
FONT = ImageFont.truetype(f"{ROOT}/fonts/Quadrit.ttf", 10)
BLACK, NB, G3, G4, G5, G6, WHITE = (0, 0, 0), (40, 40, 40), (110, 110, 110), (135, 135, 135), (160, 160, 160), (200, 200, 200), (255, 255, 255)
SEA_D, SEA, SEA_L, FOAM = (0, 135, 145), (0, 165, 175), (0, 210, 220), (170, 240, 245)
EMBER, RED_D, RED, RED_B, ORANGE_R, ORANGE, AMBER, YELLOW, PALE = (135, 40, 0), (160, 0, 0), (210, 0, 0), (255, 0, 0), (255, 130, 0), (255, 170, 0), (255, 210, 0), (255, 255, 0), (255, 235, 170)
CYAN, GREEN = (0, 255, 255), (0, 255, 0)
BRASS, BRASS_L = (200, 160, 30), (240, 210, 90)


def img(n):
    return Image.open(f"{ROOT}/images/{n}.png").convert("RGBA")


def canvas():
    return Image.new("RGBA", (128, 32), BLACK + (255,))


def put(c, im, x=0, y=0):
    t = Image.new("RGBA", (128, 32), (0, 0, 0, 0)); t.paste(im, (x, y)); c.alpha_composite(t)


def px(c, x, y, col):
    if 0 <= x < 128 and 0 <= y < 32:
        c.putpixel((int(x), int(y)), col + (255,))


def text(c, x, y, s, col, box=False, bottom=False):
    m = Image.new("L", (128, 64), 0); d = ImageDraw.Draw(m); d.fontmode = "1"
    d.text((x, 16 if bottom else y), s, font=FONT, fill=255)
    if bottom:                                           # move it so its glyphs end on row 30
        bb = m.getbbox(); m = m.crop((0, bb[3] - 31, 128, bb[3] + 1))
    else:
        m = m.crop((0, 0, 128, 32))
    if box:
        bb = m.getbbox()
        ImageDraw.Draw(c).rectangle((bb[0] - 2, bb[1] - 2, bb[2] + 1, bb[3] + 1), fill=BLACK)
    c.paste(Image.new("RGBA", (128, 32), col + (255,)), (0, 0), m)


def twidth(s):
    m = Image.new("L", (300, 32), 0); d = ImageDraw.Draw(m); d.fontmode = "1"; d.text((0, 0), s, font=FONT, fill=255)
    return m.getbbox()[2]


def blob(c, cx, cy, rx, ry, col, rnd=None, rough=0.0):
    r = rnd or random.Random(1)
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            d = ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2
            if d <= 1 + rough * (r.random() - .5):
                px(c, x, y, col)


def column(c, cx, base, w, h, seed=1, crown=True):
    """A wide water column: dithered foam body, white core, crown of spray on top."""
    r = random.Random(seed)
    top = base - h
    for y in range(max(0, top), base + 1):
        k = (base - y) / max(1, h)
        half = w / 2 * (1.0 - 0.35 * k) + (w * 0.25 * k * k if crown and k > 0.75 else 0)
        for x in range(int(cx - half), int(cx + half) + 1):
            e = abs(x + .5 - cx) / max(half, 1)
            if e > 1 - 0.18 * r.random():
                if (x + y) % 2 == 0:
                    px(c, x, y, SEA_L)
                continue
            px(c, x, y, WHITE if e < 0.45 else (FOAM if (x + y) % 3 else SEA_L))
    for _ in range(int(w * 1.5)):                       # spray droplets flying off the crown
        a = r.uniform(-2.6, -0.5); d = r.uniform(w * .4, w * 1.1)
        px(c, cx + math.cos(a) * d, top + 3 - math.sin(-a) * d * .5, WHITE if r.random() < .6 else FOAM)


def splash_fan(c, cx, base, w, seed=3):
    r = random.Random(seed)
    for i in range(w * 3):
        t = r.uniform(-1, 1); hgt = (1 - t * t) * r.uniform(2, 6)
        px(c, cx + t * w, base - hgt, WHITE if r.random() < .5 else FOAM)
    for x in range(int(cx - w), int(cx + w) + 1):
        px(c, x, base, FOAM)


def fireball(c, cx, cy, R, seed=5, smoke=True):
    r = random.Random(seed)
    if smoke:
        for k in range(14):
            a = r.uniform(0, 2 * math.pi); d = r.uniform(R * .6, R * 1.05)
            blob(c, cx + math.cos(a) * d, cy + math.sin(a) * d * .8, R * .35, R * .3, G3 if k % 3 else NB, r, .3)
    for col, f in ((RED_D, 1.0), (RED, .85), (ORANGE_R, .7), (ORANGE, .55), (AMBER, .42), (YELLOW, .3), (PALE, .2), (WHITE, .12)):
        for k in range(5):
            a = r.uniform(0, 2 * math.pi); d = r.uniform(0, R * f * .35)
            blob(c, cx + math.cos(a) * d, cy + math.sin(a) * d * .8, R * f * .7, R * f * .6, col, r, .35)


def shockwave(c, cx, y, half, col=FOAM):
    for x in range(int(cx - half), int(cx + half) + 1):
        if abs(x - cx) > half * .55:
            px(c, x, y, col)
    for x in range(int(cx - half * .8), int(cx + half * .8) + 1, 2):
        px(c, x, y + 1, SEA_L)


def debris(c, pts, seed=7):
    r = random.Random(seed)
    for (x, y, w, h) in pts:
        ImageDraw.Draw(c).rectangle((x, y, x + w - 1, y + h - 1), fill=G5)
        px(c, x, y, WHITE)
        for k in range(1, 4):                            # smoke trail behind it
            px(c, x + w // 2 - k * 2 * (1 if x > 64 else -1), y + h + k, G3 if k < 3 else NB)


def shake(c, dx):
    t = Image.new("RGBA", (128, 32), BLACK + (255,)); t.paste(c, (dx, 0)); return t


SEA_IMG, SHIP = img("m7f_sea"), img("enemy_ship")
frames = {}

# ===================================================== mode_7 finale v2 (plan): the new impact
# 0) the run as it is now: three wakes racing at the ship
c = canvas(); put(c, SHIP, 12, 1); put(c, SEA_IMG)
WAKE = img("m7f_wake")
for dx in (0, 14, 30):                             # WAKE_DX of build_m7_final.py
    put(c, WAKE, dx, 0)
frames["m7v2_run"] = c
# 1) first hit: a wide column at the bow, spray fans, the ship still whole
c = canvas(); put(c, SHIP, 12, 1); put(c, SEA_IMG)
# the hits stay where the torpedoes hit now: mid-ship, x 47 / 61 / 77 (COL_X + 4 of m7_final)
column(c, 47, 21, 18, 26, seed=2); splash_fan(c, 47, 21, 14, 4)
frames["m7v2_0"] = c
# 2) all three columns at their peak, wide enough to hide most of the ship; spray rain
c = canvas(); put(c, SHIP, 12, 1); put(c, SEA_IMG)
for cx, s in ((47, 2), (61, 5), (77, 8)):
    column(c, cx, 21, 20, 30, seed=s); splash_fan(c, cx, 21, 15, s + 1)
frames["m7v2_1"] = shake(c, 1)
# 3) the common big explosion from the magazine, under the collapsing columns: halves pushed apart
c = canvas()
put(c, img("m7f_ship_left_t1"), -3, 0); put(c, img("m7f_ship_right_t1"), 3, 0); put(c, SEA_IMG)
fireball(c, 63, 13, 17, seed=9)
debris(c, [(40, 3, 3, 2), (86, 2, 2, 2), (52, 0, 2, 3), (78, 5, 3, 2), (30, 8, 2, 2), (96, 9, 2, 2)])
shockwave(c, 63, 22, 50)
frames["m7v2_2"] = shake(c, -2)
# 4) sinking halves, smoke column over the break, fire on the water; the text over the scene
c = canvas()
put(c, img("m7f_ship_left_t2"), -5, 5); put(c, img("m7f_ship_right_t2"), 5, 5); put(c, SEA_IMG)
r = random.Random(11)
for k in range(10):
    blob(c, 63 + r.uniform(-5, 5) + k * .8, 18 - k * 2.2, 5 + k * .4, 3, G3 if k % 2 else G4, r, .4)
for x in (52, 58, 66, 71):
    blob(c, x, 21, 2, 2, ORANGE, r, .5); px(c, x, 19, YELLOW)
text(c, (128 - twidth("SHIP DESTROYED")) // 2, 0, "SHIP DESTROYED", RED_B, box=True)
text(c, (128 - twidth("120,000,000")) // 2, 22, "120,000,000", WHITE, box=True, bottom=True)
frames["m7v2_3"] = c

# ===================================================== mode_9 citadel finale (storyboard)
TS, BH, BM, BL = img("m9_turret_side"), img("m9_barrels_high"), img("m9_barrels_mid"), img("m9_barrels_low")
# 0) aim: own turret from the side, the barrels rise in 3 steps (low, mid, high); no text
for k, b in (("m9f_0a", BL), ("m9f_0", BM), ("m9f_0c", BH)):
    c = canvas(); put(c, SEA_IMG); put(c, TS); put(c, b)
    frames[k] = c
# 1) FIRE: three big muzzle flashes at once, smoke, the water flattened, shake
c = canvas(); put(c, SEA_IMG); put(c, TS); put(c, BH)
for (x, y) in ((56, 3), (57, 6), (58, 9)):
    fireball(c, x, y, 6, seed=x, smoke=False)
for k in range(8):
    blob(c, 75 + k * 5, 6 + (k % 3) * 3, 5, 3, G3 if k % 2 else G4, random.Random(k), .5)
shockwave(c, 60, 22, 40)
frames["m9f_1"] = shake(c, 2)
# 2) flight: three shells with glowing trails arc over the sea, the target small on the horizon
c = canvas(); put(c, SEA_IMG)
small = SHIP.resize((38, 8), Image.NEAREST); put(c, small, 86, 13)
for k, (x0, y0) in enumerate(((40, 7), (46, 5), (52, 8))):
    for i in range(14):
        x = x0 - i * 2; y = y0 + (i * i) * .05
        px(c, x, y, (PALE if i < 2 else (ORANGE if i < 6 else RED_D)))
    px(c, x0 + 1, y0, WHITE)
frames["m9f_2"] = c
# 3) straddle: two wide columns beside the ship (one short, one over), the third hits the deck
c = canvas(); put(c, SHIP, 12, 1); put(c, SEA_IMG)
column(c, 8, 21, 14, 24, seed=21); column(c, 118, 21, 14, 22, seed=22)
for (x, y, col) in ((58, 8, WHITE), (57, 7, YELLOW), (60, 7, YELLOW), (59, 9, ORANGE), (56, 9, WHITE)):
    px(c, x, y, col)
frames["m9f_3"] = c
# 4) the cut-away: the shell punches through the belt and the deck armour into the magazine
c = canvas()
d = ImageDraw.Draw(c)
d.rectangle((0, 3, 127, 5), fill=G4); d.rectangle((0, 3, 127, 3), fill=G6)          # armoured deck
d.rectangle((0, 28, 127, 31), fill=G3)                                                  # bottom
for x in range(6, 124, 10):                                                             # magazine racks
    d.rectangle((x, 20, x + 7, 26), fill=BRASS); d.rectangle((x, 20, x + 7, 20), fill=BRASS_L)
    px(c, x, 23, RED)
for x in range(10, 120, 14):
    d.rectangle((x, 13, x + 9, 17), fill=G5); d.rectangle((x + 9, 14, x + 10, 16), fill=G6)
sh = img("m9_shell").rotate(-35, expand=True, resample=Image.NEAREST)
put(c, sh, 52, 0)
for (x, y) in ((58, 5), (57, 4), (60, 4), (55, 6), (62, 6)):
    px(c, x, y, YELLOW)
text(c, 2, 7, "CITADEL", RED_B, box=True)
frames["m9f_4"] = c
# 5) white flash
frames["m9f_5"] = Image.new("RGBA", (128, 32), WHITE + (255,))
# 6) magazine explosion: a tall fire column out of the middle, turret B thrown up, halves apart
c = canvas()
put(c, img("m7f_ship_left_t1"), -4, 1); put(c, img("m7f_ship_right_t1"), 4, 1); put(c, SEA_IMG)
fireball(c, 64, 8, 14, seed=31); fireball(c, 64, 17, 11, seed=32, smoke=False)
d = ImageDraw.Draw(c)
d.rectangle((70, 0, 78, 3), fill=G5); d.rectangle((71, 4, 72, 5), fill=G6); d.rectangle((75, 4, 76, 5), fill=G6)   # turret roof flying
debris(c, [(34, 4, 2, 2), (96, 3, 3, 2), (46, 1, 2, 2), (88, 8, 2, 2)], seed=33)
shockwave(c, 64, 22, 56)
frames["m9f_6"] = shake(c, 2)
# 7) CITADEL HIT + value over the burning wreck (no separate page)
c = canvas()
put(c, img("m7f_ship_left_t2"), -6, 6); put(c, img("m7f_ship_right_t2"), 6, 6); put(c, SEA_IMG)
r = random.Random(41)
for k in range(9):
    blob(c, 64 + r.uniform(-4, 4), 17 - k * 2, 5 + k * .5, 3, G3 if k % 2 else G4, r, .4)
for x in (54, 61, 69):
    blob(c, x, 21, 2, 2, ORANGE, r, .5)
text(c, (128 - twidth("CITADEL HIT")) // 2, 0, "CITADEL HIT", ORANGE, box=True)
text(c, (128 - twidth("120,000,000")) // 2, 22, "120,000,000", WHITE, box=True, bottom=True)
frames["m9f_7"] = c

for k, im in frames.items():
    im.convert("RGB").resize((512, 128), Image.NEAREST).save(os.path.join(OUT, f"{k}.png"))


def gif(name, keys_durs):
    ims = [frames[k].convert("RGB").resize((512, 128), Image.NEAREST) for k, _ in keys_durs]
    ims[0].save(os.path.join(OUT, f"{name}.gif"), save_all=True, append_images=ims[1:],
                duration=[int(d * 1000) for _, d in keys_durs], loop=0)


gif("m7_final_v2", [("m7v2_run", 1.2), ("m7v2_0", .5), ("m7v2_1", .7), ("m7v2_2", .9), ("m7v2_3", 1.6)])
gif("m9_final_v2", [("m9f_0a", .2), ("m9f_0", .2), ("m9f_0c", .2), ("m9f_1", .5), ("m9f_2", .9), ("m9f_3", .5), ("m9f_4", .9), ("m9f_5", .08), ("m9f_6", 1.4), ("m9f_7", 1.2)])
print(sorted(frames))
