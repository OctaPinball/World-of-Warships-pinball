# Art for the mode_9 citadel finale (2027-01-01, storyboard "mode_9 citadel-finálé, 2. terv"),
# in the panel palette (2026-12-28). 25 FPS everywhere. Writes into <out dir>:
#   static, full 128x32 canvas at their final place (layers of art/m9_final.aseprite):
#     m9f_own_ship        our bow + the triple turret from the side (no barrels), sea from row 21
#     m9f_barrels_low/mid/high   the three barrels at 5 / 14 / 24 degrees (pivot in the turret face)
#     m9f_citadel         cut-away of the target: upper deck, armour deck, shell racks, powder cans
#     m9f_sea_long        192x11 sea (the m7f_sea pattern, longer) for the camera pan of the flight
#     m9f_target_1..3     the target ship small, 3 sizes (horizon, growing), own small canvases
#   animated strips (one .aseprite each):
#     m9_muzzle_flash  26x24, 6: the three muzzle flashes of the high barrels
#     m9_gun_smoke     44x18, 12: the smoke of the salvo, drifting right
#     m9_flight        128x32, 22: the three shells with glowing trails (camera pan 2 px / frame)
#     m9_deck_hit      13x11, 9: the shell that hits the deck (spark, small smoke)
#     m9_pen           128x32, 22: the cut-away: the shell through both decks, tumbling, fuse, glow
#     m9_mag_column    40x26, 18: the magazine explosion, a fire column above the ship
#     m9_roof_spin     9x9, 4: turret B's roof, spinning (loop)
# Panel rules: palette colours only, neighbouring tones about 2x apart, no thin dark detail.
import math, os, random, sys
from PIL import Image

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
NB, G3, G4, G5, G6, W = (40, 40, 40), (110, 110, 110), (135, 135, 135), (160, 160, 160), (200, 200, 200), (255, 255, 255)
BLACK = (0, 0, 0)
SEA_D, SEA_K, SEA, SEA_L, FOAM = (0, 110, 120), (0, 135, 145), (0, 165, 175), (0, 210, 220), (170, 240, 245)
EMBER, RED_D, RED, RED_B, RO, OR, AMB, YEL, PALE = (135, 40, 0), (160, 0, 0), (210, 0, 0), (255, 0, 0), (255, 130, 0), (255, 170, 0), (255, 210, 0), (255, 255, 0), (255, 235, 170)
BR_D, BR, BR_L = (160, 110, 0), (200, 160, 30), (240, 210, 90)


class Canvas:
    """A w x h RGBA picture, or a strip of n frames of w x h."""
    def __init__(self, w, h, n=1):
        self.w, self.h, self.n = w, h, n
        self.im = Image.new("RGBA", (w * n, h), (0, 0, 0, 0))

    def px(self, x, y, c, f=0):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < self.w and 0 <= y < self.h:
            self.im.putpixel((f * self.w + x, y), c + (255,))

    def rect(self, x0, y0, x1, y1, c, f=0):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c, f)

    def get(self, x, y, f=0):
        if 0 <= x < self.w and 0 <= y < self.h:
            p = self.im.getpixel((f * self.w + x, y))
            return p[:3] if p[3] else None
        return None

    def paste(self, im, x, y, f=0):
        t = Image.new("RGBA", self.im.size, (0, 0, 0, 0)); t.paste(im, (f * self.w + x, y))
        crop = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
        crop.paste(t.crop((f * self.w, 0, f * self.w + self.w, self.h)), (f * self.w, 0))
        self.im.alpha_composite(crop)

    def save(self, name, strip=False):
        self.im.save(os.path.join(OUT, name + ("_strip.png" if strip else ".png")))


def noise(seed, n=64):
    r = random.Random(seed)
    return [r.random() for _ in range(n)]


# ================================================================== our bow and turret
# (2nd draft: closer camera, the turret 9 rows tall, 32 px barrels)
own = Canvas(128, 32)
# hull: deck at row 15, boot topping at row 20 (the sea covers it from row 21), raked bow at x ~70
for y in range(15, 24):
    xr = int(70 - (y - 15) * 0.8)
    for x in range(0, xr + 1):
        if y == 15:
            c = W
        elif y == 16:
            c = G5
        elif y == 18:
            c = G6 if x < xr - 1 else G4           # rubbing strake
        elif y < 19:
            c = G4
        elif y == 19:
            c = G3
        elif y == 20:
            c = RED
        else:
            c = RED_D
        if x == xr and 15 < y < 20:
            c = G6                                 # the lit stem
        own.px(x, y, c)
for x in range(50, 68):                            # railing on the foredeck
    own.px(x, 13, G5)
    if x % 3 == 2:
        own.px(x, 14, G5)
own.rect(62, 14, 63, 14, G3)                       # a bollard
# the forward superstructure at the left edge
own.rect(0, 1, 8, 14, G4)
own.rect(0, 1, 8, 1, G6)
own.rect(0, 4, 7, 5, NB)                           # bridge windows
own.rect(1, 0, 6, 0, G5)                           # rangefinder
own.rect(9, 11, 10, 14, G3)
# barbette (rows 13-14) and the turret: roof row 6, face sloping to x 46
own.rect(14, 13, 42, 14, G3)
own.rect(12, 6, 41, 6, W)                          # flat roof, square rear
own.rect(12, 7, 42, 7, G6)
for y, xr in ((8, 43), (9, 44), (10, 45), (11, 46), (12, 46)):
    own.rect(12, y, xr, y, G4 if y == 12 else G5)
for y, x in ((6, 41), (7, 42), (8, 43), (9, 44), (10, 45)):
    own.px(x, y, W)                                # the lit, sloped face
own.rect(12, 7, 12, 12, G4)                        # the rear edge in shade
own.px(46, 11, G6); own.px(46, 12, G6)
for x in (20, 28, 36):                             # plate seams
    own.rect(x, 8, x, 11, G4)
own.rect(17, 5, 21, 5, G5); own.rect(18, 4, 20, 4, G6)      # sighting hood
own.rect(8, 9, 11, 9, G6); own.rect(8, 10, 11, 10, G4)      # rangefinder ears
own.save("m9f_own_ship")

PIVOT = (46.5, 10.5)
BARREL_L = 32
ANGLES = {"low": 2, "mid": 8, "high": 14}
MUZZLE = {}


def barrels(name, deg):
    c = Canvas(128, 32)
    a = math.radians(deg)
    dx, dy = math.cos(a), -math.sin(a)
    cols = [(G5, G3), (G6, G4), (W, G5)]          # far -> near (the nearest barrel is the lowest)
    for k in range(3):
        top, bot = cols[k]
        t = 0.0
        while t <= BARREL_L:
            x = PIVOT[0] + t * dx
            y = PIVOT[1] + 2 * k + t * dy - 1
            if t < 4:                              # blast bag at the face
                c.px(x, y - 1, G3); c.px(x, y, G3); c.px(x, y + 1, G3)
            else:
                c.px(x, y, top); c.px(x, y + 1, bot)
            t += 0.25
        mx, my = PIVOT[0] + BARREL_L * dx, PIVOT[1] + 2 * k + BARREL_L * dy - 1
        c.px(mx, my - 1 if k == 0 else my, W); c.px(mx, my, W); c.px(mx, my + 1, G6)   # muzzle ring
        MUZZLE.setdefault(name, []).append((round(mx), round(my)))
    c.save(f"m9f_barrels_{name}")


for n, d in ANGLES.items():
    barrels(n, d)

# ================================================================== muzzle flash (high barrels)
FL = Canvas(34, 24, 6)
ORIG = [(3, 12), (3, 14), (3, 16)]                 # the muzzles in the strip (top barrel first)
a = math.radians(ANGLES["high"])
ux, uy = math.cos(a), -math.sin(a)
LEN = [9, 17, 24, 22, 16, 9]
nz = noise(61)
for f in range(6):
    r = random.Random(600 + f)
    L = LEN[f]
    for (ox, oy) in ORIG:
        for y in range(24):
            for x in range(34):
                vx, vy = x + 0.5 - ox, y + 0.5 - oy
                along = vx * ux + vy * uy
                side = -vx * uy + vy * ux
                if along < -1.5:
                    continue
                wid = (L * 0.2) * math.sin(math.pi * min(1, max(0, (along + 1.5) / (L + 1.5)))) ** 0.7 + 0.6
                wid *= 0.85 + 0.3 * nz[(x * 7 + y * 3) % 64]
                if abs(side) > wid or along > L:
                    continue
                q = max(abs(side) / wid, along / L)
                if f <= 2:
                    c = W if q < 0.45 else PALE if q < 0.65 else YEL if q < 0.8 else AMB
                elif f <= 3:
                    c = PALE if q < 0.35 else YEL if q < 0.55 else AMB if q < 0.72 else OR if q < 0.88 else RO
                else:
                    c = OR if q < 0.35 else RO if q < 0.6 else RED if q < 0.8 else EMBER
                if FL.get(x, y, f) in (W, PALE) and c not in (W, PALE):
                    continue                       # keep the brighter core of the neighbour
                FL.px(x, y, c, f)
    if 1 <= f <= 3:                                # side jets at the muzzles
        for (ox, oy) in ORIG:
            for s in (-1, 1):
                for k in range(1, 3 + f // 2):
                    FL.px(ox + k * 0.3, oy + s * k, YEL if k < 2 else OR, f)
    if f >= 2:
        for i in range(6):
            t = r.uniform(L * 0.6, L + 4)
            s = r.uniform(-4, 4)
            FL.px(ORIG[1][0] + t * ux - s * uy, ORIG[1][1] + t * uy + s * ux, YEL if f < 4 else OR, f)
FL.save("m9_muzzle_flash", strip=True)

# ================================================================== gun smoke
SM = Canvas(60, 22, 12)
r0 = random.Random(70)
puffs = []
for k in range(3):
    for j in range(6):
        puffs.append(dict(k=k, sp=r0.uniform(0.6, 1.4), ang=r0.uniform(-0.3, 0.2), r0=r0.uniform(1.5, 2.8), gr=r0.uniform(0.3, 0.5), d0=j * 4.0))
for f in range(12):
    r = random.Random(700 + f)
    for p in puffs:
        t = f + 1
        dist = p["d0"] + 18 * (1 - math.exp(-t * 0.18 * p["sp"])) + t * 0.6
        a = math.radians(ANGLES["high"]) * 0.6 + p["ang"]
        cx = 2 + dist * math.cos(a) + t * 0.5
        cy = 13 + 2 * p["k"] - dist * math.sin(a) - t * 0.15
        rad = p["r0"] + p["gr"] * t
        fade = max(0.0, (f - 6) / 6)
        for y in range(22):
            for x in range(60):
                dd = ((x + 0.5 - cx) ** 2 + ((y + 0.5 - cy) * 1.3) ** 2) ** 0.5
                if dd <= rad and r.random() > fade * 0.8:
                    lit = (x + 0.5 - cx) + (y + 0.5 - cy) < -rad * 0.4
                    c = G5 if lit else (G4 if (x + y) % 2 else G3)
                    if f < 2 and dd < rad * 0.5:
                        c = OR if f == 0 else RO
                    SM.px(x, y, c, f)
SM.save("m9_gun_smoke", strip=True)

# ================================================================== long sea for the flight pan
sea = Canvas(192, 11)
for x in range(192):
    for y in range(11):
        c = SEA
        if y == 0 and x % 9 in (0, 1):
            c = SEA_L
        elif y in (1, 7) and (x - 16) % 23 < 6:
            c = SEA_D
        elif y in (3, 9) and x % 23 < 6:
            c = SEA_D
        elif y == 5 and (x - 9) % 23 < 6:
            c = SEA_D
        sea.px(x, y, c)
sea.save("m9f_sea_long")

# ================================================================== the target, small (3 sizes)
ENEMY = Image.open("E:/MPF/wows/wows-dev/World-of-Warships-pinball/images/enemy_ship.png").convert("RGBA")
ENEMY = ENEMY.crop(ENEMY.getbbox())               # 98 x 20
GREYS = [G3, G4, G5, G6, W]


def small_ship(wd):
    ht = max(4, round(ENEMY.height * wd / ENEMY.width))
    out = Canvas(wd, ht)
    sx, sy = ENEMY.width / wd, ENEMY.height / ht
    for y in range(ht):
        for x in range(wd):
            box = [ENEMY.getpixel((min(ENEMY.width - 1, int(x * sx + i)), min(ENEMY.height - 1, int(y * sy + j))))
                   for i in range(max(1, int(sx))) for j in range(max(1, int(sy)))]
            lit = [p for p in box if p[3]]
            if len(lit) < len(box) * 0.35:
                continue
            reds = [p for p in lit if p[0] > 150 and p[1] < 60]
            if len(reds) > len(lit) * 0.4:
                out.px(x, y, RED); continue
            lum = sum(p[0] + p[1] + p[2] for p in lit) / (3 * len(lit))
            out.px(x, y, min(GREYS, key=lambda g: abs(g[0] - lum)))
    for x in range(wd):                            # the waterline stays red, the deck line white
        if out.get(x, ht - 1):
            out.px(x, ht - 1, RED)
    return out


SIZES = (36, 50, 68)
for i, wd in enumerate(SIZES):
    small_ship(wd).save(f"m9f_target_{i + 1}")

# ================================================================== the flight (shells + trails)
# The camera pans 2 px / frame after the shells, so on screen they climb from the left, top out
# in the middle and come down toward the ship; each trail stays in the world (scrolls back).
FLT = Canvas(128, 32, 22)
TRAIL = [W, PALE, YEL, YEL, AMB, OR, OR, RO, RO, RED, RED, RED_D, RED_D, EMBER, EMBER]


def shell_world(t, k):
    """world position of shell k at flight time t (frames); shells 0.16 s apart in the salvo"""
    t = t - k * 0.5
    return 6 + 5.3 * t - k * 5, 17 - 1.6 * t + 0.076 * t * t + k * 2.5


for i in range(22):
    cam = 2 * i
    for k in range(3):
        for j in range(len(TRAIL) - 1, -1, -1):
            t = i - j * 0.55
            if t - k * 0.5 < 0:
                continue
            if j > 9 and (j + i) % 2:
                continue                           # the cool end of the trail breaks up
            x, y = shell_world(t, k)
            FLT.px(x - cam, y, TRAIL[j], i)
        if i - k * 0.5 >= 0:
            x, y = shell_world(i, k)
            FLT.px(x - cam + 1, y, W, i)
FLT.save("m9_flight", strip=True)

# ================================================================== deck hit
DH = Canvas(13, 11, 9)
O = (6, 8)
for f in range(9):
    r = random.Random(800 + f)
    if f == 0:
        for (x, y) in ((0, 0), (1, 0), (-1, 0), (0, -1), (0, 1)):
            DH.px(O[0] + x, O[1] + y, W, f)
    elif f <= 2:
        R = 2 + f
        for y in range(11):
            for x in range(13):
                d = math.hypot(x - O[0], (y - O[1]) * 1.3)
                if d <= R:
                    DH.px(x, y, W if d < R * 0.4 else YEL if d < R * 0.7 else OR, f)
        for s in range(8):
            a = r.uniform(math.pi, 2 * math.pi); d = R + r.uniform(1, 3)
            DH.px(O[0] + math.cos(a) * d, O[1] + math.sin(a) * d, YEL, f)
    else:
        t = f - 3
        for j in range(3):
            cx, cy, rad = O[0] + j - 1 + t * 0.3, O[1] - 2 - t * 1.0 - j * 1.5, 1.2 + t * 0.3
            for y in range(11):
                for x in range(13):
                    if math.hypot(x + 0.5 - cx, y + 0.5 - cy) <= rad and r.random() > t * 0.1:
                        DH.px(x, y, G4 if (x + y) % 2 else G3, f)
        if f < 7:
            DH.px(O[0], O[1], RO if f % 2 else OR, f)
            DH.px(O[0] + 1, O[1], RED, f)
DH.save("m9_deck_hit", strip=True)

# ================================================================== the cut-away (citadel)
CIT = Canvas(128, 32)
CIT.rect(0, 0, 127, 0, G6); CIT.rect(0, 1, 127, 1, G4)              # upper deck
for x in range(8, 128, 16):
    CIT.rect(x, 2, x, 4, G3)                                          # deck beams
CIT.rect(0, 5, 127, 5, W); CIT.rect(0, 6, 127, 6, G5); CIT.rect(0, 7, 127, 7, G4)   # armour deck
for x in range(2, 128, 4):
    CIT.px(x, 6, G3)                                                  # rivets
CIT.rect(0, 2, 1, 27, G3); CIT.rect(126, 2, 127, 27, G3)            # bulkheads
CIT.rect(0, 28, 127, 28, G4); CIT.rect(0, 29, 127, 31, G3)          # double bottom
for x in range(4, 126, 8):
    CIT.rect(x, 30, x + 3, 30, G4)


def lying_shell(c, x, y):
    """an 11x3 shell lying on its side, nose to the right"""
    for i in range(11):
        top, mid, bot = W, G6, G4
        if i in (2, 3):
            top, mid, bot = BR_L, BR, BR_D                            # driving band
        if i == 6:
            top, mid, bot = RED_B, RED, RED_D                         # marking
        if i >= 9:
            c.px(x + i, y + 1, G6 if i == 9 else W)
            if i == 9:
                c.px(x + i, y, G6); c.px(x + i, y + 2, G4)
            continue
        c.px(x + i, y, top); c.px(x + i, y + 1, mid); c.px(x + i, y + 2, bot)


for row, y in enumerate((10, 14)):                                    # two racks on the right
    for x in range(86, 124, 13):
        lying_shell(CIT, x + (row * 4 if x + row * 4 + 11 < 126 else 0), y)
    CIT.rect(84, y + 3, 125, y + 3, G3)                               # rack rail
CIT.rect(84, 8, 84, 17, G3)
for x in range(3, 124, 7):                                            # powder cans (standing)
    CIT.rect(x, 20, x + 4, 26, BR)
    CIT.rect(x, 20, x + 4, 20, BR_L); CIT.rect(x, 20, x, 26, BR_L); CIT.rect(x + 4, 21, x + 4, 26, BR_D)
    CIT.px(x + 2, 23, RED)
CIT.rect(2, 27, 125, 27, G4)                                          # the floor the cans stand on
CIT.save("m9f_citadel")

# ================================================================== the penetration
PEN = Canvas(128, 32, 22)
SHELL_PIX = [(-3, 0, G4), (-2, 0, G6), (-1, 0, W), (0, 0, W), (1, 0, W), (2, 0, G6), (-2, 1, G4), (-1, 1, G5),
             (0, 1, G6), (1, 1, RED), (-2, -1, BR), (-1, -1, G6), (0, -1, W), (1, -1, G6)]


SHELL_IM = Canvas(11, 3)
lying_shell(SHELL_IM, 0, 0)


def draw_shell(f, cx, cy, deg, tint=None):
    """the 11x3 rack shell, rotated by deg (0 = nose right), centred on (cx, cy)"""
    im = SHELL_IM.im.rotate(-deg, expand=True, resample=Image.NEAREST)
    if tint:
        px_ = im.load()
        for yy in range(im.height):
            for xx in range(im.width):
                if px_[xx, yy][3]:
                    px_[xx, yy] = tint + (255,)
    PEN.paste(im, int(round(cx - im.width / 2)), int(round(cy - im.height / 2)), f)


def hole_upper(f):
    for x in range(61, 67):
        PEN.px(x, 0, BLACK, f); PEN.px(x, 1, BLACK, f)
    PEN.px(60, 2, G6, f); PEN.px(67, 2, G6, f)                        # torn plating bent in


def dent(f):
    for x in range(66, 75):
        PEN.px(x, 5, BLACK, f)
        if 67 <= x <= 73:
            PEN.px(x, 8, G5, f)
    for x in range(68, 73):
        PEN.px(x, 6, BLACK if x in (69, 70, 71) else G5, f)
        PEN.px(x, 9, G4, f)


def hole_armour(f):
    for y in (5, 6, 7):
        for x in range(66 - (y == 7), 75 + (y == 7)):
            PEN.px(x, y, BLACK, f)
    for (x, y) in ((65, 8), (66, 9), (75, 8), (74, 9), (67, 8), (73, 8)):
        PEN.px(x, y, G5, f)                                           # petals bent down


def sparks(f, x0, y0, n, r, spread=6):
    for i in range(n):
        a = r.uniform(-math.pi, 0.3)
        d = r.uniform(1, spread)
        PEN.px(x0 + math.cos(a) * d, y0 + math.sin(a) * d * 0.7, W if i % 3 == 0 else YEL, f)


PATH = {6: (72, 11, 95), 7: (73, 13, 140), 8: (74, 15, 190), 9: (75, 17, 235), 10: (76, 18, 180),
        11: (76, 17, 176), 12: (76, 18, 180), 13: (76, 18, 180)}
for f in range(22):
    r = random.Random(900 + f)
    if f >= 1:
        hole_upper(f)
    if f == 0:
        draw_shell(f, 62, -1, 62); sparks(f, 63, 1, 10, r, 7)
    elif f == 1:
        draw_shell(f, 66, 2, 62); sparks(f, 63, 2, 6, r, 5)
    elif f == 2:
        draw_shell(f, 68, 1, 62)
        for (x, y) in ((70, 4), (69, 4), (71, 4), (70, 3), (68, 5), (72, 5), (67, 4), (73, 4), (70, 2)):
            PEN.px(x, y, W, f)
        sparks(f, 70, 4, 10, r, 7)
    elif f in (3, 4):
        dent(f); draw_shell(f, 69, 2 if f == 3 else 3, 62); sparks(f, 70, 4, 12 if f == 3 else 6, r, 8)
    else:
        hole_armour(f)
        if f == 5:
            draw_shell(f, 71, 8, 72)
            for i in range(6):                                        # fragments thrown down
                PEN.px(68 + r.randint(0, 5), 9 + r.randint(0, 4), G6 if i % 2 else W, f)
            sparks(f, 70, 7, 6, r, 5)
        elif f < 14:
            x, y, d = PATH[f]
            draw_shell(f, x, y, d)
            if f in (10, 12):
                PEN.px(x - 6, 18, G6, f); PEN.px(x + 6, 18, G6, f)   # it knocks on the cans
        else:
            x, y, d = PATH[13]
            if f < 17:
                draw_shell(f, x, y, d)                                # the fuse delay
            else:
                k = f - 17                                            # 0..4: it glows, then blows
                tint = [RED, RO, OR, YEL, W][k]
                R = 1.5 + k * 1.4
                for yy in range(32):
                    for xx in range(128):
                        d2 = math.hypot(xx + 0.5 - x, (yy + 0.5 - y) * 1.2)
                        if d2 <= R:
                            c = W if d2 < R * 0.35 * (k / 4) else YEL if d2 < R * 0.6 else OR if d2 < R * 0.8 else RO
                            if k < 2:
                                c = RO if d2 < R * 0.6 else RED
                            PEN.px(xx, yy, c, f)
                draw_shell(f, x, y, d, tint if k < 3 else None) if k < 3 else None
PEN.save("m9_pen", strip=True)

# ================================================================== magazine fire column
MC = Canvas(40, 26, 18)
FOOT = (20, 25)
nzc = noise(77, 128)
for f in range(18):
    r = random.Random(1000 + f)
    top = [12, 0, -2, -3, -3, -3, -3, -2, -2, -1, 0, 1, 2, 3, 4, 5, 6, 7][f]
    halfw = [1.5, 2.5, 3.5, 4.2, 4.6, 4.8, 5.0, 5.0, 4.8, 4.6, 4.4, 4.2, 4.0, 3.8, 3.5, 3.2, 3.0, 2.8][f]
    head = [0, 3, 6, 8, 9, 10, 10, 10, 10, 9.5, 9, 8.5, 8, 7.5, 7, 6.5, 6, 5.5][f]
    fire = 1.0 if f < 7 else max(0.0, 1 - (f - 6) / 6)
    hy = top + head * 0.55
    for y in range(26):
        for x in range(40):
            dx = x + 0.5 - FOOT[0]
            inside = False
            q = 1.0
            # the pillar
            if y >= top + head * 0.6:
                wob = 1 + 0.25 * (nzc[(y * 5 + f * 3) % 128] - 0.5)
                foot_flare = 1 + max(0, (y - 19) / 6) * 1.2
                w_ = halfw * wob * foot_flare
                if abs(dx) <= w_:
                    inside, q = True, abs(dx) / w_
            # the head
            if head > 0:
                d = math.hypot(dx * 0.75, (y + 0.5 - hy) * 1.1)
                rough = head * (0.85 + 0.3 * nzc[int((math.atan2(y - hy, dx) + math.pi) / (2 * math.pi) * 127)])
                if d <= rough:
                    qq = d / rough
                    if not inside or qq < q:
                        inside, q = True, qq
            if not inside:
                continue
            smoke_top = y < top + head * (1.6 - 1.3 * fire) + 2.5 * (nzc[(x * 11 + f) % 128] - 0.5)   # smoke eats it from the top
            if f <= 1:
                c = W if q < 0.6 else PALE
            elif fire >= 1:
                c = W if q < 0.2 else PALE if q < 0.35 else YEL if q < 0.55 else AMB if q < 0.7 else OR if q < 0.85 else RO
                if y < hy and q > 0.8:
                    c = RED
            else:
                if smoke_top or q > 0.4 + 0.5 * fire:
                    c = G4 if (x + y) % 2 else G3
                    if fire > 0.3 and q < 0.9 and y > hy:
                        c = EMBER if (x + y) % 2 else RED_D
                else:
                    c = YEL if q < 0.2 * fire else OR if q < 0.35 else RO if q < 0.5 else RED
            if f >= 12 and r.random() < (f - 11) * 0.08:
                continue                                         # thinning out
            MC.px(x, y, c, f)
    if 2 <= f <= 9:                                              # sparks and burning bits
        for i in range(8):
            a = r.uniform(-math.pi, 0); d = r.uniform(head, head + 7)
            MC.px(FOOT[0] + math.cos(a) * d * 1.2, hy + math.sin(a) * d * 0.8, YEL if f < 6 else OR, f)
MC.save("m9_mag_column", strip=True)

# ================================================================== turret roof, spinning
ROOF = Image.new("RGBA", (7, 4), (0, 0, 0, 0))
for x in range(7):
    ROOF.putpixel((x, 1), G6 + (255,)); ROOF.putpixel((x, 2), G4 + (255,))
for x in range(1, 6):
    ROOF.putpixel((x, 0), W + (255,))
ROOF.putpixel((6, 3), G5 + (255,)); ROOF.putpixel((0, 3), G3 + (255,))
RS = Canvas(9, 9, 4)
for f in range(4):
    im = ROOF.rotate(-45 * f, expand=True, resample=Image.NEAREST)
    RS.paste(im, (9 - im.width) // 2, (9 - im.height) // 2, f)
RS.save("m9_roof_spin", strip=True)

print("muzzles", MUZZLE)
