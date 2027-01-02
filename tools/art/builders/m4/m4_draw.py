# Drafts for mode_4 (SMOKE GENERATOR) shot made, idea 4A (storyboard 2026-12-27).
# Writes one PNG per layer (per frame for animated layers: <layer>_f<N>.png) into <out>/<file>/,
# and ase_build.lua turns each folder into art/<file>.aseprite (palette art/palette/wows_dmd.gpl).
#
#   m4_smoke_gen.aseprite   128x32, 4 frames, 40 ms
#     m4_gen             static: stern deck, rail, the smoke generator tank, gauge face, pipe,
#                        valve body, nozzle
#     m4_gen_wheel       4 frames: the red valve handwheel, 22.5 degrees per frame (4 spokes, so
#                        4 frames are a quarter turn and loop)
#     m4_gen_needle_1..4 static: the gauge needle at rest / mid / in the red / overshoot (2-4 hidden)
#     m4_gen_hiss_1..2   static: white hiss streaks out of the nozzle (hidden)
#   m4_puff.aseprite        128x32, 12 frames, 40 ms
#     m4_puff            12 frames: three lumps of smoke pushed out of the nozzle
#   m4_canisters.aseprite   128x32, 20 frames, 40 ms
#     m4_rack            static: the rack with 4 empty canisters, unlit lamps (left, x 2..46)
#     m4_can_full_1..3   static: canister N full of smoke, its lamp green (hidden)
#     m4_can_fill_1..3   20 frames: canister N filling up from the bottom (hidden)
#   m4_smoke_screen.aseprite 128x32, 41 frames, 40 ms
#     ref_sea            the sea (images/m7f_sea.png, used as it is), for reference
#     m4_smoke_screen    41 frames: the smoke laid by the destroyer, rolling over everything
#     m4_smoke_dark      static: the settled smoke, darker, darkest behind the two text lines (hidden)
#   m4_destroyer.aseprite   58x16: our destroyer, facing right (tight canvas: Godot moves it)
#   m4_reticle.aseprite     23x19: the enemy's red reticle, centre (11, 9): closed (locked) and
#                           m4_reticle_open (hidden)
# Text, the white flashes, the shake and all motion are Godot.
# usage: python m4_draw.py <repo> <out dir>
import math, os, random, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m4_common import *

REPO, OUT = sys.argv[1], sys.argv[2]
tiny = ImageFont.truetype(os.path.join(REPO, 'fonts', 'smallest_pixel-7.ttf'), 10)
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def new(w=W, h=H):
    return Image.new('RGBA', (w, h), (0, 0, 0, 0))


def save(im, folder, name):
    d = os.path.join(OUT, folder); os.makedirs(d, exist_ok=True)
    im.save(os.path.join(d, name + '.png'))


def dither_level(v, x, y, nlev):
    f = max(0.0, min(0.999, v)) * (nlev - 1)
    base = int(f)
    return base + (1 if (f - base) * 16 > BAYER[y & 3][x & 3] + 0.5 else 0)


def vnoise(x, y, seed=0):
    def h(i, j):
        n = (i * 374761393 + j * 668265263 + seed * 1442695041) & 0xffffffff
        n = (n ^ (n >> 13)) * 1274126177 & 0xffffffff
        return (n & 0xffff) / 65535.0
    i, j = math.floor(x), math.floor(y); fx, fy = x - i, y - j
    sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = h(i, j) + (h(i + 1, j) - h(i, j)) * sx
    b = h(i, j + 1) + (h(i + 1, j + 1) - h(i, j + 1)) * sx
    return a + (b - a) * sy


def smoke_field(im, dens, lev):
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            v = dens(x, y)
            if v <= 0.02: continue
            l = dither_level(v, x, y, len(lev))
            if lev[l]: px[x, y] = lev[l]


# ================================================================== m4_smoke_gen
def gen_base():
    im = new(); d = ImageDraw.Draw(im); px = im.load()
    d.rectangle((0, 28, W - 1, H - 1), fill=ST0)                         # deck plating
    for x in range(0, W, 16): d.line((x, 28, x, 31), fill=ST1)
    d.line((0, 28, W - 1, 28), fill=ST2)
    for x in range(0, W, 12): d.line((x, 2, x, 27), fill=G1)             # rail stanchions
    d.line((0, 2, W - 1, 2), fill=G3); d.line((0, 14, W - 1, 14), fill=G2)
    x0, y0, x1, y1 = TANK
    d.rounded_rectangle(TANK, 4, fill=G5, outline=G3)
    d.line((x0 + 3, y0 + 1, x1 - 3, y0 + 1), fill=G8)
    d.line((x0 + 3, y0 + 2, x1 - 3, y0 + 2), fill=G7)
    d.line((x0 + 3, y1 - 1, x1 - 3, y1 - 1), fill=G3)
    for bx in (x0 + 8, x1 - 8): d.line((bx, y0 + 1, bx, y1 - 1), fill=G4)
    for bx in (x0 + 8, x1 - 8):
        for by in (y0 + 3, y1 - 3): px[bx, by] = G8
    d.rectangle((x0 + 4, y1 + 1, x0 + 8, 28), fill=G3); d.rectangle((x1 - 8, y1 + 1, x1 - 4, 28), fill=G3)  # feet
    gx, gy, gr = GAUGE
    # Gauge (reworked 2026-12-27 for contrast on the DMD): a bright ring, a black face, white scale
    # ticks and a bright red zone, so the white needle stands out (a light grey face with a red
    # needle was too flat on the DMD).
    def at(a, r): return round(gx + r * math.cos(math.radians(a))), round(gy + r * math.sin(math.radians(a)))
    d.ellipse((gx - gr - 1, gy - gr - 1, gx + gr + 1, gy + gr + 1), fill=G10)
    d.ellipse((gx - gr, gy - gr, gx + gr, gy + gr), fill=K)
    for a in range(-45, 31, 5):
        px[at(a, gr - 1)] = RED
    for a in (135, 180, 225, 270, 315):
        px[at(a, gr - 1)] = WHITE
    d.rectangle((x1, 16, NOZ - 4, 20), fill=G6); d.line((x1, 16, NOZ - 4, 16), fill=G8); d.line((x1, 20, NOZ - 4, 20), fill=G3)
    d.rectangle((WHEEL[0] - 3, 13, WHEEL[0] + 3, 21), fill=G4, outline=G3)
    d.line((WHEEL[0], WHEEL[1], WHEEL[0], 13), fill=G7)
    d.polygon([(NOZ - 4, 15), (NOZ, 13), (NOZ, 23), (NOZ - 4, 21)], fill=G6, outline=G3)
    d.line((NOZ, 14, NOZ, 22), fill=K)
    return im


def wheel(k):
    im = new(); d = ImageDraw.Draw(im)
    wx, wy, wr = WHEEL; a0 = k * math.pi / 8
    d.ellipse((wx - wr, wy - wr, wx + wr, wy + wr), outline=RED)
    d.ellipse((wx - wr + 1, wy - wr + 1, wx + wr - 1, wy + wr - 1), outline=DRED)
    for s in range(4):
        aa = a0 + s * math.pi / 2
        d.line((wx, wy, round(wx + (wr - 1) * math.cos(aa)), round(wy + (wr - 1) * math.sin(aa))), fill=RED)
    d.rectangle((wx - 1, wy - 1, wx + 1, wy + 1), fill=G8)
    return im


def needle(v):
    im = new(); d = ImageDraw.Draw(im)
    gx, gy, gr = GAUGE; a = math.radians(135 + v * 225)
    d.line((gx, gy, round(gx + (gr - 1.5) * math.cos(a)), round(gy + (gr - 1.5) * math.sin(a))), fill=WHITE)
    im.load()[gx, gy] = YELLOW                                   # the hub
    return im


def hiss(seed):
    im = new(); d = ImageDraw.Draw(im); r = random.Random(seed)
    for i in range(5):
        y = r.randint(14, 22); l = r.randint(3, 8); xs = NOZ + 1 + r.randint(0, 6)
        d.line((xs, y, xs + l, y), fill=WHITE if i % 2 else G10)
    return im


def puff(k):
    p = ((k + 1) / 12) ** 0.6; t = 0.72 + k * 0.04
    def dens(x, y):
        if x < NOZ + 1: return 0
        v = 0.0
        for j, (dx, dy, lag) in enumerate(((0, 0, 0.0), (6, -3, 0.25), (12, 2, 0.5))):
            q = max(0.0, (p - lag) / (1 - lag)) if p > lag else 0
            if q <= 0: continue
            cx = NOZ + 3 + q * (20 + dx * 1.5); cy = 18 + dy * q - q * 2; r = 2 + q * (12 + j * 3)
            dd = math.hypot((x - cx) * 0.9, (y - cy) * 1.2)
            v += max(0.0, 1 - dd / r) * 1.4
        v = 1 - math.exp(-v * 1.5)
        return v * (0.55 + 0.6 * vnoise(x / 4 - t * 4, y / 4, 3))
    im = new(); smoke_field(im, dens, (None, G4, G6, G8, G10))
    return im


F = 'm4_smoke_gen'
save(gen_base(), F, 'm4_gen')
for k in range(4): save(wheel(k), F, f'm4_gen_wheel_f{k + 1}')
for i, v in enumerate((0.0, 0.5, 1.0, 1.08)): save(needle(v), F, f'm4_gen_needle_{i + 1}')
for i in range(2): save(hiss(11 + i * 7), F, f'm4_gen_hiss_{i + 1}')
for k in range(12): save(puff(k), 'm4_puff', f'm4_puff_f{k + 1}')


# ================================================================== m4_canisters
def rack():
    im = new(); d = ImageDraw.Draw(im); px = im.load()
    d.rectangle((2, 3, 46, 4), fill=ST2); d.rectangle((2, 28, 46, 29), fill=ST2)
    d.line((2, 3, 46, 3), fill=ST3)
    d.rectangle((2, 3, 3, 29), fill=ST1); d.rectangle((45, 3, 46, 29), fill=ST1)
    for cx in CANS:
        d.rounded_rectangle((cx, 7, cx + 6, 26), 2, fill=G2, outline=G4)
        d.rectangle((cx + 2, 5, cx + 4, 6), fill=G6)
        d.line((cx + 1, 16, cx + 5, 16), fill=G3)
        px[cx + 3, 28] = G3                                              # unlit lamp
    return im


def interior(cx, lvl, lamp):
    im = new(); px = im.load(); d = ImageDraw.Draw(im)
    top = 25 - round(lvl * 17)
    for y in range(top, 26):
        for x in range(cx + 1, cx + 6):
            edge = (y - top) < 2 and lvl < 1
            px[x, y] = (G6 if (x + y) % 2 else G8) if edge else (G8 if x == cx + 2 else G7)
    d.line((cx + 1, 16, cx + 5, 16), fill=G3 if lvl < 0.5 else G5)
    if lamp: px[cx + 3, 28] = GREEN; px[cx + 2, 28] = GREEN
    return im


F = 'm4_canisters'
save(rack(), F, 'm4_rack')
for i in range(3):
    save(interior(CANS[i], 1.0, True), F, f'm4_can_full_{i + 1}')
    for k in range(20): save(interior(CANS[i], (k + 1) / 20, False), F, f'm4_can_fill_{i + 1}_f{k + 1}')


# ================================================================== m4_smoke_screen
PUFFS = puffs()

def screen_density(x, y, t):
    v = 0.0
    for ts, sx, sy, sz in PUFFS:
        if ts > t: break
        age = t - ts
        r = (3 + 13 * (1 - math.exp(-age / 0.35))) * sz
        cx = sx + age * 8; cy = sy - age * 7
        dd = math.hypot(x - cx, (y - cy) * 1.3)
        if dd < r: v += (1 - dd / r) * 1.2
    v = 1 - math.exp(-v * 1.4)
    n = vnoise(x / 7 - t * 3, y / 5 + t * 0.8, 7) * 0.65 + vnoise(x / 3 - t * 5, y / 3, 9) * 0.35
    return v * (0.35 + 0.75 * n)


def band(x, y):
    """1 inside the two text lines (centred, ~ x 8..119, y 2..13 and 17..28), soft 3 px edge."""
    def box(x0, y0, x1, y1):
        dx = max(x0 - x, 0, x - x1); dy = max(y0 - y, 0, y - y1)
        return max(0.0, 1 - math.hypot(dx, dy) / 3)
    return max(box(8, 2, 119, 13), box(8, 17, 119, 28))


F = 'm4_smoke_screen'
save(Image.open(os.path.join(REPO, 'images', 'm7f_sea.png')).convert('RGBA'), F, 'ref_sea')
LEV = (None, G3, G5, G7, G9)
for k in range(SMOKE_FRAMES):
    im = new(); smoke_field(im, lambda x, y: screen_density(x, y, k / FPS), LEV); save(im, F, f'm4_smoke_screen_f{k + 1}')
tl = (SMOKE_FRAMES - 1) / FPS
im = new(); smoke_field(im, lambda x, y: screen_density(x, y, tl) * (1 - 0.45 * band(x, y)), (None, G2, G3, G5, G6))
save(im, F, 'm4_smoke_dark')


# ================================================================== m4_destroyer, m4_reticle
def destroyer():
    """Our destroyer, facing right, 58 x 16; waterline at y 12 (+1: the mast top is row 0)."""
    im = new(58, 16); d = ImageDraw.Draw(im)
    o = 1
    d.polygon([(0, 7 + o), (50, 7 + o), (57, 6 + o), (53, 12 + o), (2, 12 + o)], fill=G7)
    d.line((0, 7 + o, 50, 7 + o), fill=G10); d.line((50, 7 + o, 57, 6 + o), fill=G10)
    d.line((2, 12 + o, 53, 12 + o), fill=DRED); d.line((1, 11 + o, 54, 11 + o), fill=G5)
    d.rectangle((14, 4 + o, 44, 6 + o), fill=G6)
    d.rectangle((36, 0 + o, 43, 6 + o), fill=G8); d.line((36, 0 + o, 43, 0 + o), fill=G10)
    d.rectangle((41, 1 + o, 42, 2 + o), fill=K)
    d.line((39, 0, 39, 0 + o), fill=G9)
    d.rectangle((22, 1 + o, 25, 4 + o), fill=G5); d.rectangle((28, 1 + o, 31, 4 + o), fill=G5)
    d.line((22, 1 + o, 25, 1 + o), fill=K); d.line((28, 1 + o, 31, 1 + o), fill=K)
    d.rectangle((47, 5 + o, 50, 6 + o), fill=G8); d.line((50, 5 + o, 53, 5 + o), fill=G8)
    d.rectangle((6, 5 + o, 9, 6 + o), fill=G8); d.line((3, 5 + o, 6, 5 + o), fill=G8)
    d.rectangle((0, 8 + o, 2, 10 + o), fill=G4)                          # the smoke generator
    return im


def reticle(spread, dot):
    im = new(23, 19); d = ImageDraw.Draw(im); cx, cy = RET_C
    w, h = 7 + spread, 5 + spread
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, y0 = cx + sx * w, cy + sy * h
            d.line((x0, y0, x0 - sx * 3, y0), fill=RED); d.line((x0, y0, x0, y0 - sy * 2), fill=RED)
    if dot:
        d.line((cx - 1, cy, cx + 1, cy), fill=RED); d.line((cx, cy - 1, cx, cy + 1), fill=RED)
    return im


save(destroyer(), 'm4_destroyer', 'm4_destroyer')
save(reticle(0, True), 'm4_reticle', 'm4_reticle')
save(reticle(3, False), 'm4_reticle', 'm4_reticle_open')
print('layers written to', OUT)
