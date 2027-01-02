# Effects for the mode_7 finale v2 (2027-01-01), drawn in the panel palette (2026-12-28), as
# horizontal strips (one frame after the other) + static debris pieces. 25 FPS everywhere.
#   m7_column_wide   26x32, 15 frames: rises (6), peaks with a crown (3), collapses (6)
#   m7_spray_fan     32x8,   6 frames: low fan of splashes at a column's foot
#   m7_foam_ring     32x3,   6 frames: foam spreading on the water where a column fell
#   m7_big_explosion 48x32, 14 frames: white core -> fireball -> smoke, rising
#   m7_shockwave     96x3,   7 frames: the blast running out on the water
#   m7_smoke_column  20x26,  8 frames: loop, puffs rising from the break
#   m7_oil_fire       8x5,   4 frames: loop, burning oil on the water
#   m7_debris_1..4   small static pieces (Godot throws them on arcs)
# Panel rules: only palette colours, neighbours 2x apart in brightness, no thin dark detail.
import math, os, random, sys
from PIL import Image

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
NB, G3, G4, G5, G6, W = (40, 40, 40), (110, 110, 110), (135, 135, 135), (160, 160, 160), (200, 200, 200), (255, 255, 255)
SEA_D, SEA_K, SEA, SEA_L, FOAM = (0, 110, 120), (0, 135, 145), (0, 165, 175), (0, 210, 220), (170, 240, 245)
EMBER, RED_D, RED, RED_B, RO, OR, AMB, YEL, PALE = (135, 40, 0), (160, 0, 0), (210, 0, 0), (255, 0, 0), (255, 130, 0), (255, 170, 0), (255, 210, 0), (255, 255, 0), (255, 235, 170)


class Strip:
    def __init__(self, w, h, n):
        self.w, self.h, self.n = w, h, n
        self.im = Image.new("RGBA", (w * n, h), (0, 0, 0, 0))

    def px(self, f, x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < self.w and 0 <= y < self.h:
            self.im.putpixel((f * self.w + x, y), c + (255,))

    def get(self, f, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.im.getpixel((f * self.w + x, y))[3] > 0
        return False

    def save(self, name):
        self.im.save(os.path.join(OUT, name + "_strip.png"))


def noise(seed):
    r = random.Random(seed)
    return [r.random() for _ in range(64)]


# ------------------------------------------------------------------ wide water column
# frame row 31 = the sea's top row in the scene (placed at y = 21 - 31 = -10); rows 32..35 are the
# churned foam on the water around the foot (2027-01-01: it swallows the torpedo wake)
S = Strip(26, 36, 15)
CX = 12.5
RISE = [6, 12, 18, 24, 29, 32]
for f in range(15):
    r = random.Random(100 + f)
    nz = noise(7)                                       # a fixed ragged crown profile
    if f < 6:
        h, top_fall, body_white, spread = RISE[f], 0, 1.0, 0.0
    elif f < 9:
        h, top_fall, body_white, spread = 32, 0, 1.0, (f - 5) * 0.08
    else:
        k = (f - 8) / 6                                 # 0..1 while it collapses
        h, top_fall, body_white, spread = 32, k, 1.0 - k, 0.3 + k * 0.5
    solid_top = 31 - h + 1 + round(top_fall * (h - 3))  # the curtain falls from the top
    for y in range(31, 31 - h, -1):
        u = (31 - y) / 31                               # 0 at the foot, 1 at the top of the screen
        half = 6.5 - 2.5 * u + (6.0 * (u - 0.7) / 0.3 if u > 0.7 else 0) * (1 + spread)
        half += spread * 4 * (1 - u) ** 3               # falling water spreads the foot
        edge = half * (0.85 + 0.3 * nz[(y * 3) % 64])
        for x in range(26):
            d = abs(x + 0.5 - CX)
            if d > edge:
                continue
            e = d / max(edge, 1)
            if y < solid_top:                           # above the falling curtain: spray only
                if r.random() < 0.18 * (1 - top_fall):
                    S.px(f, x, y, W if r.random() < 0.5 else FOAM)
                continue
            if e > 0.8:
                c = SEA_L if (x + y) % 2 else FOAM
            elif e < 0.4 * body_white + 0.1:
                c = W
            else:
                c = FOAM if (x + y + f) % 3 else W
            if f >= 9 and r.random() < 0.25 * top_fall and e > 0.3:
                c = SEA_L if (x + y) % 2 else None      # it thins out while falling
            if c:
                S.px(f, x, y, c)
    # the crown: a ragged lip and droplets flung outward and up
    if 3 <= f <= 10:
        ytop = 31 - h + 1 + round(top_fall * (h - 3))
        for i in range(10 + 3 * min(f, 8)):
            a = r.uniform(-0.9, 0.9) * math.pi / 2
            dist = r.uniform(3, 13 + f * 0.5)
            x = CX + math.sin(a) * dist
            y = ytop + 2 - math.cos(a) * dist * 0.35 + (f - 6) * 1.2 * (dist / 13) if f > 6 else ytop + 2 - math.cos(a) * dist * 0.4
            S.px(f, x, y, W if r.random() < 0.6 else FOAM)
    # a foam mound at the foot (grows as the water comes down)
    mound = 6 + (0 if f < 9 else round((f - 8) * 1.2))
    for x in range(int(CX - mound), int(CX + mound) + 1):
        S.px(f, x, 31, FOAM if (x + f) % 3 else W)
        if abs(x + 0.5 - CX) < mound - 2:
            S.px(f, x, 30, W if f < 12 else FOAM)
    # the churned water around the foot, on the sea (rows 32..35 = scene rows 22..25)
    half = [6, 9, 11, 12, 12, 12, 12, 12, 12, 12, 12, 11, 10, 9, 8][f]
    thin = 0 if f < 9 else (f - 8) / 7                  # it breaks up while the column falls
    for yy, (ra, c_in, c_out) in enumerate(((1.0, W, FOAM), (0.85, FOAM, SEA_L), (0.65, SEA_L, FOAM), (0.4, SEA_L, None))):
        for x in range(26):
            d = abs(x + 0.5 - CX) / (half * ra)
            if d > 1 or r.random() < thin * 0.8:
                continue
            c = c_in if d < 0.6 or (x + yy + f) % 2 else c_out
            if c:
                S.px(f, x, 32 + yy, c)
S.save("m7_column_wide")

# ------------------------------------------------------------------ spray fan at the foot
F = Strip(32, 8, 6)
for f in range(6):
    r = random.Random(200)
    for i in range(34):
        side = -1 if i % 2 else 1
        v = r.uniform(0.6, 1.0); ang = r.uniform(0.35, 1.2)
        t = (f + 1) / 6
        x = 16 + side * (3 + 13 * v * t * math.cos(ang))
        y = 7 - (22 * v * math.sin(ang) * t - 12 * t * t)      # thrown up to ~8 px, falling back
        if y <= 7:
            F.px(f, x, y, W if (i + f) % 3 else FOAM)
    for x in range(16 - 4 - 2 * f, 16 + 4 + 2 * f + 1):     # the skirt on the water
        if (x + f) % 2 == 0 or f < 3:
            F.px(f, x, 7, FOAM if f < 4 else SEA_L)
F.save("m7_spray_fan")

# ------------------------------------------------------------------ foam ring on the water
R = Strip(32, 3, 6)
for f in range(6):
    half = 5 + 2.2 * f
    for x in range(32):
        d = abs(x + 0.5 - 16)
        if half - 3 <= d <= half:
            R.px(f, x, 1, FOAM if f < 3 else (SEA_L if (x % 2) else FOAM))
            if f < 4 and (x + f) % 3 == 0:
                R.px(f, x, 0, W)
        if d < half - 3 and f < 4 and (x + f) % 4 == 0:
            R.px(f, x, 2, SEA_L)
R.save("m7_foam_ring")

# ------------------------------------------------------------------ big explosion
E = Strip(48, 32, 14)
ang_noise = noise(31)
RAD = [4, 7, 10, 12, 14, 15, 15, 15, 14, 14, 13, 13, 12, 12]
for f in range(14):
    r = random.Random(300 + f)
    cy = 19 - f * 0.6                                   # the ball rises
    R0 = RAD[f]
    fire = max(0.0, 1.0 - max(0, f - 4) / 7)            # how much of the ball still burns
    for y in range(32):
        for x in range(48):
            dx, dy = x + 0.5 - 24, (y + 0.5 - cy) * 1.15
            d = math.hypot(dx, dy)
            a = (math.atan2(dy, dx) + math.pi) / (2 * math.pi)
            rough = 1 + 0.22 * (ang_noise[int(a * 63)] - 0.5) + 0.12 * (r.random() - 0.5)
            q = d / (R0 * rough)
            if q > 1:
                continue
            if f <= 1:
                c = W if q < 0.6 else (PALE if q < 0.85 else YEL)
            elif f <= 4:
                c = W if q < 0.25 else PALE if q < 0.4 else YEL if q < 0.6 else AMB if q < 0.75 else OR if q < 0.88 else RO
            else:
                # smoke eats the ball from the top and the outside
                smoke_line = 1 - fire * 0.75                # q beyond this is smoke
                top = dy < -R0 * (0.2 + 0.5 * fire)
                if q > smoke_line or (top and q > 0.35 * fire):
                    c = G4 if (x + y) % 2 else G3
                    if q < smoke_line + 0.1 and fire > 0.2:
                        c = EMBER if (x + y) % 2 else RED_D
                else:
                    qq = q / max(smoke_line, 0.01)
                    c = (YEL if qq < 0.3 else AMB if qq < 0.5 else OR if qq < 0.7 else RO if qq < 0.85 else RED) if fire > 0.35 else (OR if qq < 0.4 else RED if qq < 0.7 else EMBER)
            E.px(f, x, y, c)
    if f >= 2:                                          # sparks and embers thrown out
        for i in range(10 if f < 8 else 5):
            a = r.uniform(0, 2 * math.pi); dist = R0 + r.uniform(1, 6)
            E.px(f, 24 + math.cos(a) * dist, cy + math.sin(a) * dist * 0.8, YEL if f < 6 else (OR if r.random() < .5 else RED))
E.save("m7_big_explosion")

# ------------------------------------------------------------------ shockwave on the water
K = Strip(96, 3, 7)
for f in range(7):
    half = 10 + 6.5 * f
    for x in range(96):
        d = abs(x + 0.5 - 48)
        if half - 5 <= d <= half and (f < 4 or (x + f) % 2 == 0):
            K.px(f, x, 1, W if f < 2 else FOAM)
            if d > half - 2:
                K.px(f, x, 0, FOAM if f < 4 else SEA_L)
        if half - 9 <= d < half - 5 and (x % 2 == 0):
            K.px(f, x, 2, SEA_L)
K.save("m7_shockwave")

# ------------------------------------------------------------------ smoke column (loop)
M = Strip(20, 26, 8)
tall = [[None] * 20 for _ in range(26 + 24)]
r = random.Random(400)
puffs = []
for i in range(9):                                      # puffs spaced so the loop is seamless (period 24)
    puffs.append((10 + r.uniform(-4, 4), (i * 24 / 9 + r.uniform(-2, 2)) % 24, r.uniform(4.5, 7.0)))
for y in range(50):
    for x in range(20):
        for (px_, py_, pr) in puffs:
            for wrap in (-24, 0, 24, 48):
                yy = py_ + wrap
                widen = 1 + (50 - yy) / 50 * 0.6 if 0 <= yy <= 50 else 1
                if (x + 0.5 - px_) ** 2 / (pr * widen) ** 2 + (y + 0.5 - yy) ** 2 / (pr * 0.8) ** 2 <= 1:
                    lit = (x + 0.5 - px_) + (y + 0.5 - yy) < -pr * 0.5
                    tall[y][x] = G5 if lit else (G4 if (x + y) % 2 else G3)
for f in range(8):
    off = 3 * f                                         # rises 3 px a frame, 24 px a loop
    for y in range(26):
        for x in range(20):
            c = tall[(off % 24) + y][x]                     # tall is periodic (24 rows) in rows 0..49
            # the column narrows toward its foot
            u = y / 25
            if abs(x + 0.5 - 10) > 3 + 7 * (1 - u) ** 0.7:
                c = None
            if c and y >= 22:
                c = EMBER if (x + y + f) % 2 else RED_D          # glow from the fire under it
            if c:
                M.px(f, x, y, c)
M.save("m7_smoke_column")

# ------------------------------------------------------------------ burning oil (loop)
O = Strip(8, 5, 4)
for f in range(4):
    r = random.Random(500 + f)
    for x in range(8):
        O.px(f, x, 4, RED if (x + f) % 2 else RO)
        hgt = [1, 3, 2, 4, 2, 3, 1, 2][(x + f * 3) % 8]
        for k in range(1, hgt + 1):
            c = YEL if k == hgt and hgt > 2 else (AMB if k == hgt else (OR if k > 1 else RO))
            O.px(f, x, 4 - k, c)
O.save("m7_oil_fire")

# ------------------------------------------------------------------ debris pieces (static)
def piece(name, w, h, pts):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for (x, y, c) in pts:
        im.putpixel((x, y), c + (255,))
    im.save(os.path.join(OUT, name + ".png"))


piece("m7_debris_1", 6, 4, [(x, 0, W) for x in range(1, 5)] + [(x, 1, G6) for x in range(0, 6)] +
      [(x, 2, G4) for x in range(0, 6)] + [(1, 3, G3), (4, 3, G3)])                      # turret roof plate
piece("m7_debris_2", 2, 5, [(0, y, G6) for y in range(5)] + [(1, y, G4) for y in range(5)])  # mast piece
piece("m7_debris_3", 3, 3, [(0, 0, W), (1, 0, G6), (2, 0, G5), (0, 1, G6), (1, 1, G4), (2, 1, G3), (1, 2, G3)])
piece("m7_debris_4", 3, 3, [(1, 0, YEL), (0, 1, OR), (1, 1, W), (2, 1, OR), (1, 2, RED)])  # burning piece
print("ok")
