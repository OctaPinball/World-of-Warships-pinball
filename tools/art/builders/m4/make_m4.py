# Storyboard placeholder frames for mode_4 (SMOKE GENERATOR), idea 4A.
#   m4_load  (shots 1-3, 3.0 s): close-up of the stern smoke generator (valve wheel turns, the
#            pressure needle jumps, a puff hisses out), cut to the rack of 4 smoke canisters: the
#            new one fills, SMOKE n/4 + the value.
#   m4_ready (shot 4, 3.5 s): our destroyer crosses the screen laying smoke, the enemy's red
#            reticle tracks it, loses it in the smoke and searches: TARGET LOST -> SMOKE READY.
# Every frame is one 25 FPS frame (40 ms), so the animatic GIF is the real timing.
# Usage: python make_m4.py <repo> <outdir>
import sys, os, math, random
from PIL import Image, ImageDraw, ImageFont

REPO, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
W, H, S, FPS = 128, 32, 4, 25
IMG = lambda n: os.path.join(REPO, 'images', n)

big = ImageFont.truetype(os.path.join(REPO, 'fonts', 'Quadrit.ttf'), 10)      # font_10_b
tiny = ImageFont.truetype(os.path.join(REPO, 'fonts', 'smallest_pixel-7.ttf'), 10)

# palette (art/palette/wows_dmd.gpl)
K = (0, 0, 0, 255); WHITE = (255, 255, 255, 255)
G1, G2, G3, G4, G5, G6, G7, G8, G9, G10 = [(v, v, v, 255) for v in (36, 53, 71, 89, 107, 127, 147, 168, 187, 214)]
ST0, ST1, ST2, ST3 = (59, 85, 94, 255), (72, 102, 113, 255), (93, 131, 147, 255), (137, 177, 179, 255)
RED = (255, 37, 0, 255); DRED = (194, 0, 0, 255); ORANGE = (255, 132, 0, 255); YELLOW = (255, 204, 0, 255)
CYAN = (0, 255, 255, 255); GREEN = (0, 255, 0, 255); DGREEN = (0, 166, 81, 255); BRASS = (200, 160, 64, 255)
VALUE = '30,000,000'
SHOT = 2                                    # the example: the 2nd shot

def new():
    return Image.new('RGBA', (W, H), K)

def text(im, s, y, col, font=big, cx=None, x=None, outline=False):
    d = ImageDraw.Draw(im); d.fontmode = '1'
    w = d.textlength(s, font=font)
    if x is None: x = (W if cx is None else 2 * cx) // 2 - int(w) // 2
    if outline:                             # 1 px black outline, readable over smoke
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                d.text((x + dx, y + dy), s, fill=K, font=font)
    d.text((x, y), s, fill=col, font=font)

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]

def dither_level(v, x, y, nlev):
    """v in 0..1 -> 0..nlev-1 with a 4x4 ordered dither (the DMD style for soft edges)."""
    f = max(0.0, min(0.999, v)) * (nlev - 1)
    base = int(f)
    return base + (1 if (f - base) * 16 > BAYER[y & 3][x & 3] + 0.5 else 0)

def vnoise(x, y, seed=0):
    """cheap smooth value noise"""
    def h(i, j):
        n = (i * 374761393 + j * 668265263 + seed * 1442695041) & 0xffffffff
        n = (n ^ (n >> 13)) * 1274126177 & 0xffffffff
        return (n & 0xffff) / 65535.0
    i, j = math.floor(x), math.floor(y); fx, fy = x - i, y - j
    sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = h(i, j) + (h(i + 1, j) - h(i, j)) * sx
    b = h(i, j + 1) + (h(i + 1, j + 1) - h(i, j + 1)) * sx
    return a + (b - a) * sy

# ======================================================================================
# m4_load: the smoke generator close-up
# ======================================================================================
TANK = (6, 9, 58, 27)                       # horizontal tank on the stern deck
GAUGE = (24, 18, 6)                         # gauge on the tank front: centre x, y, radius
WHEEL = (68, 8, 6)                          # valve handwheel above the pipe
NOZ = 86                                    # the nozzle mouth (x)

def generator(t, wheel_a, needle, puff, hiss):
    im = new(); d = ImageDraw.Draw(im); px = im.load()
    # deck plating + rail behind (night, steel blue)
    d.rectangle((0, 28, W - 1, H - 1), fill=ST0)
    for x in range(0, W, 16): d.line((x, 28, x, 31), fill=ST1)
    d.line((0, 28, W - 1, 28), fill=ST2)
    for x in range(0, W, 12): d.line((x, 2, x, 27), fill=G1)                  # rail stanchions
    d.line((0, 2, W - 1, 2), fill=G3); d.line((0, 14, W - 1, 14), fill=G2)    # rails
    # tank
    x0, y0, x1, y1 = TANK
    d.rounded_rectangle(TANK, 4, fill=G5, outline=G3)
    d.line((x0 + 3, y0 + 1, x1 - 3, y0 + 1), fill=G8)                         # top highlight
    d.line((x0 + 3, y0 + 2, x1 - 3, y0 + 2), fill=G7)
    d.line((x0 + 3, y1 - 1, x1 - 3, y1 - 1), fill=G3)
    for bx in (x0 + 8, x1 - 8): d.line((bx, y0 + 1, bx, y1 - 1), fill=G4)     # bands
    for bx in (x0 + 8, x1 - 8):
        for by in (y0 + 3, y1 - 3): px[bx, by] = G8                          # rivets
    d.rectangle((40, 12, 52, 15), fill=K); text(im, 'SMK', 11, YELLOW, tiny, x=41)  # stencil
    d.rectangle((x0 + 4, y1 + 1, x0 + 8, 28), fill=G3); d.rectangle((x1 - 8, y1 + 1, x1 - 4, 28), fill=G3)  # feet
    # gauge
    gx, gy, gr = GAUGE
    d.ellipse((gx - gr - 1, gy - gr - 1, gx + gr + 1, gy + gr + 1), fill=BRASS)
    d.ellipse((gx - gr, gy - gr, gx + gr, gy + gr), fill=G10)
    for a in range(-40, 31, 6):                                               # red zone arc
        px[round(gx + (gr - 1) * math.cos(math.radians(a))), round(gy + (gr - 1) * math.sin(math.radians(a)))] = DRED
    for a in (135, 180, 225, 270, 315):                                       # ticks
        px[round(gx + (gr - 1) * math.cos(math.radians(a))), round(gy + (gr - 1) * math.sin(math.radians(a)))] = G4
    a = math.radians(135 + needle * 225)                                      # 0 = left-down, 1 = red
    d.line((gx, gy, round(gx + (gr - 1.5) * math.cos(a)), round(gy + (gr - 1.5) * math.sin(a))), fill=RED)
    px[gx, gy] = K
    # pipe from the tank to the nozzle, valve body under the wheel
    d.rectangle((x1, 16, NOZ - 4, 20), fill=G6); d.line((x1, 16, NOZ - 4, 16), fill=G8); d.line((x1, 20, NOZ - 4, 20), fill=G3)
    d.rectangle((WHEEL[0] - 3, 13, WHEEL[0] + 3, 21), fill=G4, outline=G3)    # valve body
    d.line((WHEEL[0], WHEEL[1], WHEEL[0], 13), fill=G7)                       # stem
    d.polygon([(NOZ - 4, 15), (NOZ, 13), (NOZ, 23), (NOZ - 4, 21)], fill=G6, outline=G3)  # flared nozzle
    d.line((NOZ, 14, NOZ, 22), fill=K)
    # handwheel, face on: rim + 4 spokes at wheel_a
    wx, wy, wr = WHEEL
    d.ellipse((wx - wr, wy - wr, wx + wr, wy + wr), outline=RED)
    d.ellipse((wx - wr + 1, wy - wr + 1, wx + wr - 1, wy + wr - 1), outline=DRED)
    for k in range(4):
        aa = wheel_a + k * math.pi / 2
        d.line((wx, wy, round(wx + (wr - 1) * math.cos(aa)), round(wy + (wr - 1) * math.sin(aa))), fill=RED)
    d.rectangle((wx - 1, wy - 1, wx + 1, wy + 1), fill=G8)
    # hiss: short white streaks out of the nozzle
    if hiss:
        r = random.Random(int(t * 100))
        for i in range(5):
            y = r.randint(14, 22); l = r.randint(3, 8); xs = NOZ + 1 + r.randint(0, 6)
            d.line((xs, y, xs + l, y), fill=WHITE if i % 2 else G10)
    # puff: a smoke cloud billowing out of the nozzle to the right
    if puff > 0:
        smoke_field(im, lambda x, y: puff_density(x, y, puff, t), lev=(None, G4, G6, G8, G10))
    return im

def puff_density(x, y, p, t):
    """three lumps pushed out of the nozzle one after the other, growing as they go"""
    if x < NOZ + 1: return 0
    v = 0.0
    for k, (dx, dy, lag) in enumerate(((0, 0, 0.0), (6, -3, 0.25), (12, 2, 0.5))):
        q = max(0.0, (p - lag) / (1 - lag)) if p > lag else 0
        if q <= 0: continue
        cx = NOZ + 3 + q * (20 + dx * 1.5); cy = 18 + dy * q - q * 2; r = 2 + q * (12 + k * 3)
        dd = math.hypot((x - cx) * 0.9, (y - cy) * 1.2)
        v += max(0.0, 1 - dd / r) * 1.4
    v = 1 - math.exp(-v * 1.5)
    return v * (0.55 + 0.6 * vnoise(x / 4 - t * 4, y / 4, 3))

def smoke_field(im, dens, lev=(None, G3, G5, G7, G9), box=(0, 0, W, H)):
    px = im.load()
    for y in range(box[1], box[3]):
        for x in range(box[0], box[2]):
            v = dens(x, y)
            if v <= 0.02: continue
            l = dither_level(v, x, y, len(lev))
            if lev[l]: px[x, y] = lev[l]

# --- the canister rack ---------------------------------------------------------------
CANS = [6, 16, 26, 36]                      # canister left x, 7 px wide, body y 7..26

def rack(level_new, full_flash, count, value_on, slide_x, count_flash):
    """level_new 0..1 = how full the new canister is; count = the n in SMOKE n/4."""
    im = new(); d = ImageDraw.Draw(im); px = im.load()
    d.rectangle((2, 3, 46, 4), fill=ST2); d.rectangle((2, 28, 46, 29), fill=ST2)        # rack bars
    d.line((2, 3, 46, 3), fill=ST3)
    d.rectangle((2, 3, 3, 29), fill=ST1); d.rectangle((45, 3, 46, 29), fill=ST1)        # posts
    for i, cx in enumerate(CANS):
        n = i + 1
        d.rounded_rectangle((cx, 7, cx + 6, 26), 2, fill=G2, outline=G4)               # empty body
        d.rectangle((cx + 2, 5, cx + 4, 6), fill=G6)                                    # valve cap
        if n < SHOT or (n == SHOT and level_new >= 1):
            lvl = 1.0
        elif n == SHOT:
            lvl = level_new
        else:
            lvl = 0
        if lvl > 0:                                                                     # smoke inside, rising
            top = 25 - round(lvl * 17)
            for y in range(top, 26):
                for x in range(cx + 1, cx + 6):
                    edge = (y - top) < 2 and lvl < 1
                    px[x, y] = (G6 if (x + y) % 2 else G8) if edge else (G8 if x == cx + 2 else G7)
        if n == SHOT and full_flash:
            d.rounded_rectangle((cx, 7, cx + 6, 26), 2, fill=WHITE)
        lamp = GREEN if lvl >= 1 else G3
        if n == SHOT and full_flash: lamp = WHITE
        px[cx + 3, 28] = lamp; px[cx + 2, 28] = lamp if lamp != G3 else ST2
        d.line((cx + 1, 16, cx + 5, 16), fill=G3 if lvl < 0.5 else G5)                  # strap
    # text on the right, centred in x 48..127; slides in from the right edge
    tx = 88 + slide_x
    text(im, f'SMOKE {count}/4', 3, WHITE if count_flash else CYAN, cx=tx)
    if value_on: text(im, VALUE, 18, WHITE, cx=tx)
    return im

def m4_load():
    frames = []
    n = round(3.0 * FPS)
    for f in range(n):
        t = f / FPS
        if t < 1.20:                                                   # generator close-up
            wheel = min(t, 0.48) / 0.48 * math.pi * 1.5                # 3/4 turn, 12 steps
            wheel = round(wheel / (math.pi / 8)) * (math.pi / 8)
            if t < 0.48: needle = 0.0
            else:
                u = (t - 0.48) / 0.24                                 # jumps, overshoots, settles
                needle = min(1.08, u * 1.3) if u < 0.8 else 1.08 - (u - 0.8) / 0.2 * 0.08
                needle = max(0, min(needle, 1.08)) if u < 1 else 1.0
            shake = 1 if 0.72 <= t < 0.80 else 0
            puff = 0 if t < 0.72 else min(1.0, (t - 0.72) / 0.48) ** 0.6
            im = generator(t, wheel, needle, puff, 0.72 <= t < 0.96)
            if shake: im = im.transform(im.size, Image.AFFINE, (1, 0, -1 if f % 2 else 1, 0, 1, 0), fillcolor=K)
        else:                                                          # the canister rack
            u = t - 1.20
            slide = max(0, round(48 * (1 - u / 0.16))) if u < 0.16 else (-1 if u < 0.20 else 0)  # 1 px overshoot
            level = min(1.0, max(0.0, (u - 0.04) / 0.80))
            full_at = 0.84
            flash = full_at <= u < full_at + 0.08
            count = SHOT if u >= full_at else SHOT - 1
            value_on = u >= full_at and int((u - full_at) / 0.12) % 2 == 0   # blinks from its first frame
            im = rack(level, flash, count, value_on, slide, flash)
        frames.append(im)
    return frames

# ======================================================================================
# m4_ready: laying the smoke screen
# ======================================================================================
def own_ship():
    """Our destroyer, facing right, 58 x 14; waterline at y 12. Placeholder silhouette."""
    im = Image.new('RGBA', (58, 15), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(0, 7), (50, 7), (57, 6), (53, 12), (2, 12)], fill=G7)        # hull, raked bow at right
    d.line((0, 7, 50, 7), fill=G10); d.line((50, 7, 57, 6), fill=G10)
    d.line((2, 12, 53, 12), fill=DRED); d.line((1, 11, 54, 11), fill=G5)     # waterline
    d.rectangle((14, 4, 44, 6), fill=G6)                                      # deckhouse
    d.rectangle((36, 0, 43, 6), fill=G8); d.line((36, 0, 43, 0), fill=G10)   # bridge
    d.rectangle((41, 1, 42, 2), fill=K)
    d.line((39, -1, 39, 0), fill=G9)
    d.rectangle((22, 1, 25, 4), fill=G5); d.rectangle((28, 1, 31, 4), fill=G5)  # funnels
    d.line((22, 1, 25, 1), fill=K); d.line((28, 1, 31, 1), fill=K)
    d.rectangle((47, 5, 50, 6), fill=G8); d.line((50, 5, 53, 5), fill=G8)    # fore gun
    d.rectangle((6, 5, 9, 6), fill=G8); d.line((3, 5, 6, 5), fill=G8)        # aft gun
    d.rectangle((0, 8, 2, 10), fill=G4)                                       # smoke generator at the stern
    return im

SHIP = own_ship()
SEA = Image.open(IMG('m7f_sea.png')).convert('RGBA')

def ship_x(t):                     # left edge of the ship; enters left, decelerates a little
    return round(-58 + 128 * (1 - (1 - min(t, 1.5) / 1.5) ** 1.3))

PUFFS = []
for k in range(0, 34):            # puffs dropped at the stern every 2 frames, 0.0 .. 1.32 s
    ts = k * 2 / FPS
    PUFFS.append((ts, ship_x(ts) + 1, 19, 1.0))
_r = random.Random(4)
for k in range(18):               # after 0.9 s the cloud rolls on over everything, left to right
    ts = 0.9 + k * 0.04
    PUFFS.append((ts, -6 + k * 9 + _r.randint(-3, 3), _r.randint(12, 28), 1.4))
for ts, x, y in ((1.40, 104, 8), (1.48, 118, 11), (1.52, 126, 16)):   # the last of the ship
    PUFFS.append((ts, x, y, 1.2))
PUFFS.sort()

def screen_density(x, y, t):
    v = 0.0
    for ts, sx, sy, sz in PUFFS:
        if ts > t: break
        age = t - ts
        r = (3 + 13 * (1 - math.exp(-age / 0.35))) * sz
        cx = sx + age * 8; cy = sy - age * 7
        dd = math.hypot(x - cx, (y - cy) * 1.3)
        if dd < r: v += (1 - dd / r) * 1.2
    v = 1 - math.exp(-v * 1.4)                                   # soft saturation
    n = vnoise(x / 7 - t * 3, y / 5 + t * 0.8, 7) * 0.65 + vnoise(x / 3 - t * 5, y / 3, 9) * 0.35
    return v * (0.35 + 0.75 * n)

def reticle(im, cx, cy, spread, col, dot=True):
    d = ImageDraw.Draw(im)
    w, h = 7 + spread, 5 + spread
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, y0 = cx + sx * w, cy + sy * h
            d.line((x0, y0, x0 - sx * 3, y0), fill=col); d.line((x0, y0, x0, y0 - sy * 2), fill=col)
    if dot:
        d.line((cx - 1, cy, cx + 1, cy), fill=col); d.line((cx, cy - 1, cx, cy + 1), fill=col)

SEARCH = [(1.50, 64, 15), (1.62, 92, 12), (1.86, 34, 17), (2.08, 76, 19), (2.30, 76, 19)]

def search_pos(t):
    for (t0, x0, y0), (t1, x1, y1) in zip(SEARCH, SEARCH[1:]):
        if t0 <= t < t1:
            u = min(1.0, (t - t0) / 0.10)                       # fast hop, then hold
            return round(x0 + (x1 - x0) * u), round(y0 + (y1 - y0) * u)
    return SEARCH[-1][1:]

def m4_ready():
    frames = []
    n = round(3.5 * FPS)
    lock = None
    for f in range(n):
        t = f / FPS
        im = new()
        im.alpha_composite(SEA)
        sx = ship_x(t)
        bob = 1 if (f // 6) % 2 else 0
        im.alpha_composite(SHIP, (sx, 11 + bob)) if -58 < sx < W else None
        if t < 2.30:
            dim = (None, G3, G5, G7, G9)
        else:                                                    # the smoke settles, darker under the text
            dim = (None, G2, G3, G5, G6)
        smoke_field(im, lambda x, y: screen_density(x, y, min(t, 1.6)), lev=dim)
        # the enemy reticle: locked on our bridge, then lost
        target = (sx + 40, 13 + bob)
        if t < 1.20:
            if lock is None: lock = target
            lock = (lock[0] + (target[0] - lock[0]) * 0.5, lock[1] + (target[1] - lock[1]) * 0.5)
            if t >= 0.16: reticle(im, round(lock[0]), round(lock[1]), 0, RED)
        elif t < 1.50:                                           # lock broken: brackets open, drift
            u = (t - 1.20) / 0.30
            if f % 4 < 3: reticle(im, round(lock[0]) + round(u * 4), round(lock[1]), round(u * 3), RED, dot=False)
        elif t < 2.30:
            x, y = search_pos(t)
            reticle(im, x, y, 3, RED if f % 6 < 4 else DRED, dot=False)
            if f % 10 < 5: ImageDraw.Draw(im).text((x + 12, y - 8), '?', fill=RED, font=tiny)
        if t >= 2.30:
            line1 = ('TARGET LOST', RED if int((t - 2.30) / 0.12) % 2 == 0 else None) if t < 2.90 else ('SMOKE READY', CYAN)
            if line1[1]: text(im, line1[0], 3, line1[1], outline=True)
            if int((t - 2.30) / 0.12) % 2 == 0: text(im, VALUE, 18, WHITE, outline=True)
        frames.append(im)
    return frames

# ======================================================================================
def save(name, frames, keys):
    big_frames = [f.convert('RGB').resize((W * S, H * S), Image.NEAREST) for f in frames]
    big_frames[0].save(os.path.join(OUT, f'{name}.gif'), save_all=True, append_images=big_frames[1:],
                       duration=1000 // FPS, loop=0, optimize=False, disposal=1)
    for i, k in enumerate(keys):
        big_frames[round(k * FPS)].save(os.path.join(OUT, f'{name}_{i}.png'))
    # contact sheet of every 2nd frame, to check the motion
    cols = 6; sel = big_frames[::2]; rows = (len(sel) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * (W * 2 + 4), rows * (H * 2 + 4)), (60, 0, 60))
    for i, fr in enumerate(sel):
        sheet.paste(fr.resize((W * 2, H * 2)), ((i % cols) * (W * 2 + 4), (i // cols) * (H * 2 + 4)))
    sheet.save(os.path.join(OUT, f'{name}_sheet.png'))

save('m4_load', m4_load(), [0.24, 0.60, 1.12, 1.80, 2.56])
save('m4_ready', m4_ready(), [0.60, 1.36, 1.92, 2.40, 3.04])
print('ok')
