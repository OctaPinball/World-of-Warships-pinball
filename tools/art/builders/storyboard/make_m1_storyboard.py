# Storyboard placeholder frames for the reworked mode_1 (REPAIR PARTY) shot made, idea 1A
# "Karelharito csapat": shots 1-3 = impact on our hull, the damage control team fixes it
# (1 leak + welding, 2 fire + hoses, 3 damaged turret), then the cross-section with 4
# compartments (one more turns red -> green) and REPAIRED + value. Shot 4 = finale: the last
# compartment turns green, a white sweep, the HP bar fills, the ship bursts out of the smoke,
# SHIP RESTORED.
# Every frame is one 25 FPS frame (40 ms), so the animatic GIF is the real timing.
# Usage: python make_m1.py <repo> <outdir>
import sys, os, math, random
from PIL import Image, ImageDraw, ImageFont

REPO, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
W, H, S, FPS = 128, 32, 4, 25
IMG = lambda n: os.path.join(REPO, 'images', n)
big = ImageFont.truetype(os.path.join(REPO, 'fonts', 'Quadrit.ttf'), 10)          # font_10_b
small = ImageFont.truetype(os.path.join(REPO, 'fonts', 'smallest_pixel-7.ttf'), 10)  # font_5px

def c(r, g, b): return (r, g, b, 255)
# panel palette (tools/art/panel_palette.py)
K = c(0, 0, 0); WHITE = c(255, 255, 255)
G_NB, G_D, G_MD, G_M, G_L = c(40, 40, 40), c(110, 110, 110), c(135, 135, 135), c(160, 160, 160), c(200, 200, 200)
SEA_DEEP, SEA_D, SEA, SEA_L, FOAM = c(0, 110, 120), c(0, 135, 145), c(0, 165, 175), c(0, 210, 220), c(170, 240, 245)
ST_D, ST, ST_L, ST_H = c(60, 110, 135), c(100, 140, 170), c(140, 180, 210), c(190, 220, 240)
EMBER, RED_D, RED, RED_B, RORANGE, ORANGE, AMBER, YELLOW, FLAME = (
    c(135, 40, 0), c(160, 0, 0), c(210, 0, 0), c(255, 0, 0), c(255, 130, 0), c(255, 170, 0), c(255, 210, 0),
    c(255, 255, 0), c(255, 235, 170))
BRASS_D, BRASS = c(160, 110, 0), c(200, 160, 30)
GREEN_D, GREEN, GREEN_B = c(0, 160, 60), c(0, 210, 70), c(0, 255, 0)
VALUE = '1,550,000'   # placeholder: m1value = DMGValue x (ReceivedDMG+1) / 200 x entry_modification

def new(): return Image.new('RGBA', (W, H), K)
def load(n): return Image.open(IMG(n)).convert('RGBA')
def put(im, src, x, y): im.alpha_composite(src, (0, 0), (0, 0)) if (x, y) == (0, 0) and src.size == (W, H) else _put(im, src, x, y)
def _put(im, src, x, y):
    tmp = Image.new('RGBA', (W, H), (0, 0, 0, 0)); tmp.paste(src, (x, y), src); im.alpha_composite(tmp)
def setpx(im, x, y, col):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < W and 0 <= y < H: im.putpixel((x, y), col)
def rect(im, x0, y0, x1, y1, col):
    ImageDraw.Draw(im).rectangle((x0, y0, x1, y1), fill=col)
def line(im, x0, y0, x1, y1, col):
    ImageDraw.Draw(im).line((x0, y0, x1, y1), fill=col)
def shake(im, dx, dy):
    out = new(); out.paste(im, (dx, dy)); return out
def blink(f, f0, on=3, off=3): return ((f - f0) % (on + off)) < on
def text(im, s, y, col, cx=64, x=None, outline=False, font=None):
    font = font or big
    d = ImageDraw.Draw(im); d.fontmode = '1'
    w = d.textlength(s, font=font)
    if x is None: x = cx - int(w) // 2
    if outline:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                d.text((x + dx, y + dy), s, fill=K, font=font)
    d.text((x, y), s, fill=col, font=font)
def slide_in(f, f0): return [96, 48, 16, -1, 0][min(max(f - f0, 0), 4)]   # from the right, 1 px overshoot
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
def dith(v, x, y): return v * 16 > BAYER[y & 3][x & 3] + 0.5

SEA_IMG = load('m7f_sea.png')
FIRE = load('m7_break_fire_spritesheet.png')          # 6 frames of 12x12
def fire_frame(k): return FIRE.crop(((k % 6) * 12, 0, (k % 6) * 12 + 12, 12))
DESTROYER = load('m4_destroyer.png')
SMOKE = load('m8_smoke.png')
TURRET = load('m9_turret_side.png'); BARRELS = load('m9_barrels_low.png')
CONS1 = load('cons_1_1_background.png')

# ------------------------------------------------------------------------------------------
# 1) the impact: a close-up of our own hull side at night, an enemy shell hits it
# ------------------------------------------------------------------------------------------
HIT = {1: (38, 21), 2: (62, 9), 3: (92, 6), 4: (20, 19)}   # where the shell lands, per shot

def hull_side(im, shot):
    put(im, SEA_IMG, 0, 1)                                   # sea surface at row ~23
    rect(im, 0, 8, 127, 22, ST)                              # hull plating
    rect(im, 0, 8, 127, 8, ST_L)                             # deck edge
    rect(im, 0, 21, 127, 22, RED)                            # waterline
    for x in range(6, 128, 18):                              # plate seams + rivets
        line(im, x, 9, x, 20, ST_D)
        for y in (10, 14, 18): setpx(im, x + 2, y, ST_D)
    line(im, 0, 15, 127, 15, ST_D)
    for x in range(12, 128, 24):                             # portholes, lit amber
        setpx(im, x, 12, AMBER); setpx(im, x + 1, 12, AMBER)
    for x in range(0, 128, 3): setpx(im, x, 6, G_M)          # rail
    line(im, 0, 7, 127, 7, G_D)
    rect(im, 48, 2, 76, 7, ST_D); rect(im, 52, 0, 56, 2, ST_D)   # superstructure
    rect(im, 84, 3, 100, 7, G_M); line(im, 100, 4, 116, 3, G_L)  # a turret
    rect(im, 84, 3, 100, 3, G_L)

def explosion(im, x, y, k, rnd):
    # generated: white core -> yellow -> orange -> red/ember -> smoke, debris with gravity
    R = [2, 4, 5, 6, 6, 6, 6][min(k, 6)]
    cols = [(WHITE, YELLOW), (YELLOW, ORANGE), (ORANGE, RED), (RED, EMBER), (EMBER, G_D), (G_D, G_NB), (G_NB, G_NB)][min(k, 6)]
    for dy in range(-R, R + 1):
        for dx in range(-R, R + 1):
            d = math.hypot(dx, dy * 1.3)
            if d <= R:
                inner = d < R * 0.55
                if k >= 4 and not dith(0.6 - 0.1 * (k - 4), x + dx, y + dy): continue
                setpx(im, x + dx, y + dy - (k - 3 if k > 3 else 0), cols[0] if inner else cols[1])
    if 1 <= k <= 6:
        for i in range(8):
            a = rnd[i] * 6.28; v = 2.0 + rnd[i + 8] * 2.5
            px = x + math.cos(a) * v * k; py = y - abs(math.sin(a)) * v * k + 0.35 * k * k
            setpx(im, px, py, AMBER if k < 4 else EMBER)

def impact_frames(shot, n=10):
    hx, hy = HIT[shot]
    rnd = [random.Random(shot * 31 + i).random() for i in range(16)]
    def fn(f):
        im = new(); hull_side(im, shot)
        if f < 3:                                          # the shell streaks in from the upper right
            t = (f + 1) / 3; sx = hx + (127 - hx) * (1 - t) + 6; sy = hy - 10 * (1 - t) - 1
            for i in range(6): setpx(im, sx + i, sy - i * 0.3, [YELLOW, AMBER, ORANGE, RORANGE, EMBER, EMBER][i])
            return im
        if f == 3:                                         # 1 full white frame
            return Image.new('RGBA', (W, H), WHITE)
        k = f - 4
        for dy in range(-1, 2):                            # the hole (it stays)
            for dx in range(-1, 2): setpx(im, hx + dx, hy + dy, K)
        explosion(im, hx, hy, k, rnd)
        d = [2, -2, 1, -1, 1, 0][min(k, 5)]
        return shake(im, d, -d if k < 2 else 0)
    return fn

# ------------------------------------------------------------------------------------------
# 2) inside: the damage control team
# ------------------------------------------------------------------------------------------
def person(im, x, yf, facing=1, pose='stand', helmet=AMBER):
    """A crewman ~10 px tall, feet at row yf, facing +1 right / -1 left."""
    X = lambda dx: x + dx * facing
    crouch = pose in ('crouch', 'weld')
    top = yf - (7 if crouch else 9)
    setpx(im, X(0), top, helmet); setpx(im, X(1), top, helmet); setpx(im, X(-1), top, helmet)   # helmet brim
    setpx(im, X(0), top + 1, FLAME); setpx(im, X(1), top + 1, FLAME)                           # face
    if pose == 'weld': setpx(im, X(1), top + 1, G_D); setpx(im, X(2), top + 1, G_D)             # welding mask
    body = 3 if crouch else 4
    for y in range(top + 2, top + 2 + body):
        setpx(im, X(0), y, ST); setpx(im, X(-1), y, ST); setpx(im, X(1), y, ST_D)
    ly = top + 2 + body
    for y in range(ly, yf + 1):                                                                  # legs
        setpx(im, X(-1), y, ST_D); setpx(im, X(1) if not crouch else X(2), y, ST_D)
    if pose in ('stand', 'carry', 'hose', 'weld', 'crouch'):
        setpx(im, X(2), top + 3, FLAME)                                                          # hand forward
    if pose == 'wave_up':
        setpx(im, X(1), top - 1, FLAME); setpx(im, X(1), top + 2, ST)
    if pose == 'hit_up':
        setpx(im, X(1), top, FLAME); line(im, X(1), top - 1, X(3), top - 3, G_L)                 # wrench raised
    if pose == 'hit_down':
        setpx(im, X(2), top + 3, FLAME); line(im, X(3), top + 3, X(5), top + 4, G_L)             # wrench struck

def room(im, f, fixed_at):
    rect(im, 0, 29, 127, 31, G_NB)                            # floor grating
    for x in range(0, 128, 2): setpx(im, x, 29, G_D)
    line(im, 0, 1, 127, 1, G_D)                               # ceiling pipe
    for x in range(10, 128, 24): rect(im, x, 0, x + 1, 2, G_MD)
    for x in (44, 84): line(im, x, 3, x, 28, G_NB)            # frames
    # the emergency lamp: red, blinking 0.24 s on/off, steady green once fixed
    lx, ly = 120, 4
    if f >= fixed_at:
        rect(im, lx, ly, lx + 2, ly + 1, GREEN_B)
        for dx in (-1, 3): setpx(im, lx + dx, ly + 1, GREEN_D)
    else:
        on = blink(f, 0, 6, 6)
        rect(im, lx, ly, lx + 2, ly + 1, RED_B if on else RED_D)
        if on:
            for dx, dy in ((-1, 1), (3, 1), (1, 3), (-2, 3), (4, 3)): setpx(im, lx + dx, ly + dy, RED_D)

def leak_frames(n=34):
    rnd = random.Random(1)
    SEAM = [(6, y) for y in range(11, 20)] + [(x, 19) for x in range(6, 9)] + [(8, y) for y in range(19, 10, -1)] + [(x, 11) for x in range(8, 5, -1)]
    def fn(f):
        im = new(); room(im, f, 28)
        rect(im, 0, 3, 5, 28, ST_D)                           # the hull wall, left
        for y in range(6, 28, 6): setpx(im, 4, y, ST)
        plate = f >= 9
        # water on the floor, rising / spreading
        wl = min(70, 20 + f * 3)
        for x in range(6, 6 + wl):
            setpx(im, x, 28, SEA if dith(0.7, x, 28) else SEA_D)
            if x < 6 + wl - 10: setpx(im, x, 27, SEA_D if dith(0.4, x + f, 27) else K)
        if not plate:                                         # the jet: strong, into the room
            rect(im, 4, 14, 5, 16, K)
            for i in range(26):
                x = 6 + i; y = 15 + (i * i) / 70.0 + (rnd.random() - 0.5) * 1.5
                setpx(im, x, y, FOAM if (i + f) % 3 else SEA_L)
                if i % 4 == 0: setpx(im, x, y - 1, SEA_L)
        else:
            # the patch plate over the hole
            rect(im, 6, 11, 8, 19, G_M); line(im, 6, 11, 8, 11, G_L)
            if f < 20:                                        # thin spurts from the edges
                for i in range(6 - (f - 9) // 2):
                    setpx(im, 9 + i, 12 + i * i / 8.0, FOAM); setpx(im, 9 + i, 18 + i * i / 8.0, SEA_L)
            # the weld seam: lit up to progress, glowing, then cooling
            prog = max(0, min(len(SEAM), (f - 11) * 2))
            for j, (sx, sy) in enumerate(SEAM[:prog]):
                age = f - (11 + j // 2)
                col = YELLOW if age < 2 else ORANGE if age < 8 else RORANGE if f < 28 else EMBER if f < 31 else G_L
                setpx(im, sx, sy, col)
            if 11 <= f < 11 + len(SEAM) // 2:                 # the torch + sparks
                tx, ty = SEAM[min(prog, len(SEAM) - 1)]
                setpx(im, tx + 1, ty, WHITE)
                for i in range(7):
                    a = rnd.random() * 1.6 - 0.2; v = 1 + rnd.random() * 5
                    setpx(im, tx + 1 + math.cos(a) * v, ty + math.sin(a) * v, [WHITE, YELLOW, AMBER][i % 3])
        # crew: the plate carrier walks in from the right, the welder crouches
        if f < 9:
            cx = 40 - f * 3.5
            person(im, cx, 28, -1, 'carry')
            rect(im, int(cx) - 5, 18, int(cx) - 3, 26, G_M)   # carrying the plate
        else:
            person(im, 13, 28, -1, 'stand' if f < 28 else 'wave_up')
        person(im, 22 if f < 11 else 12, 28, -1, 'weld' if 11 <= f < 28 else 'crouch', helmet=G_L)
        if f == 9: im = shake(im, 1, 0)                       # CLANK: the plate slams on
        return im
    return fn

def fire_frames(n=34):
    rnd = random.Random(2)
    FIRES = [(70, 6), (82, 10), (94, 16), (106, 22)]          # (x, frame the water reaches it)
    def fn(f):
        im = new(); room(im, f, 30)
        # smoke under the ceiling, clearing at the end
        dens = 0.7 if f < 24 else max(0.0, 0.7 - (f - 24) * 0.08)
        for y in range(3, 9):
            for x in range(40, 128):
                if dith(dens * (1 - (y - 3) / 7), x + f // 3, y): setpx(im, x, y, G_D if y < 6 else G_NB)
        target = None
        for i, (fx, t0) in enumerate(FIRES):
            t_out = t0 + 8                                     # the water puts it out in 8 frames
            if f < t_out:
                spr = fire_frame(f + i * 2)
                cut = 0 if f < t0 else int((f - t0) * 12 / 8)
                if cut < 12:
                    part = spr.crop((0, cut, 12, 12))
                    _put(im, part, fx, 17 + cut)
                if f >= t0 - 4 and target is None: target = fx + 6
            elif f < t_out + 7:                                # steam
                k = f - t_out
                for j in range(10):
                    x = fx + 2 + j % 8; y = 26 - k * 2 - (j * 3) % 5
                    if dith(0.6 - k * 0.07, x, y): setpx(im, x, y, G_L if k < 3 else G_D)
        if target is None: target = FIRES[-1][0] + 6
        # hose on the floor, two crewmen
        line(im, 0, 28, 20, 28, BRASS_D)
        person(im, 22, 28, 1, 'hose', helmet=AMBER)
        person(im, 30, 28, 1, 'hose', helmet=AMBER)
        line(im, 22, 24, 33, 22, BRASS_D)
        setpx(im, 34, 22, G_L)                                 # nozzle
        if f < 30:                                             # the spray arc to the current fire
            tx, ty = target, 24
            for i in range(18):
                t = ((i / 18.0) + f * 0.07) % 1.0
                x = 35 + (tx - 35) * t; y = 22 - 7 * math.sin(math.pi * t) + (ty - 22) * t
                setpx(im, x, y, FOAM if i % 2 else WHITE)
                if i % 3 == 0: setpx(im, x + 1, y + 1, SEA_L)
        return im
    return fn

def droop_barrels(d):
    """m9_barrels_low sheared down by d px at the tip (a storyboard stand-in for the drooped barrel)."""
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for x in range(21, 56):
        dy = int(round((x - 21) / 35.0 * d))
        col = BARRELS.crop((x, 0, x + 1, H)); out.paste(col, (x, dy), col)
    return out

def turret_frames(n=34):
    rnd = random.Random(3)
    HITS = [9, 17, 25]                                          # wrench strikes, each lifts the barrel
    def fn(f):
        im = new()
        k = sum(1 for h in HITS if f >= h)
        d = [9, 6, 3, 0][k]
        if f == HITS[-1] + 1: d = -1                            # 1 px overshoot
        _put(im, droop_barrels(d), 0, 0)
        _put(im, TURRET, 0, 0)
        line(im, 41, 24, 127, 24, G_D)                          # deck edge
        for x in range(41, 128, 3): setpx(im, x, 22, G_M)
        # smoke from the damaged mount until it is fixed
        if f < 25:
            for j in range(12):
                x = 20 + (j * 5) % 11 + (f // 4) % 2; y = 10 - ((f + j * 3) % 12)
                if y >= 0 and dith(0.5, x, y): setpx(im, x, y, G_D if j % 2 else G_NB)
        # the crewman on the turret roof with a wrench, and one on deck
        hit_now = any(0 <= f - h < 2 for h in HITS)
        person(im, 18, 14, 1, 'hit_down' if hit_now else 'hit_up', helmet=AMBER)
        person(im, 62, 23, -1, 'wave_up' if f >= 27 else 'stand', helmet=G_L)
        for h in HITS:                                          # sparks at every strike
            if 0 <= f - h < 3:
                for i in range(8):
                    a = rnd.random() * 6.28; v = 1 + rnd.random() * 3 * (f - h + 1)
                    setpx(im, 23 + math.cos(a) * v, 12 + math.sin(a) * v, [WHITE, YELLOW, AMBER][i % 3])
        # the mount lamp: red blinking, green after the last strike
        if f >= 27: rect(im, 6, 15, 7, 16, GREEN_B)
        else: rect(im, 6, 15, 7, 16, RED_B if blink(f, 0, 6, 6) else RED_D)
        if f in [h for h in HITS]: im = shake(im, 1, 0)
        return im
    return fn

# ------------------------------------------------------------------------------------------
# 3) the cross-section: 4 compartments, in the red-grey cons_1 silhouette style, made smaller
# ------------------------------------------------------------------------------------------
def cons1_mask():
    a = CONS1.convert('RGB')
    m = Image.new('L', (W, H), 0)
    for y in range(H):
        for x in range(W):
            if a.getpixel((x, y)) != (0, 0, 0): m.putpixel((x, y), 255)
    # the bow of cons_1 is drawn as an outline only: fill every hole (what the outside cannot reach)
    outside = Image.new('L', (W + 2, H + 2), 0); outside.paste(m, (1, 1))
    ImageDraw.floodfill(outside, (0, 0), 128)
    for y in range(H):
        for x in range(W):
            if outside.getpixel((x + 1, y + 1)) == 0: m.putpixel((x, y), 255)
    bb = m.getbbox(); return m.crop(bb)
CONS1_MASK = cons1_mask()
def build_section(w=62, stretch=1.5):
    m = CONS1_MASK
    h = max(1, round(m.size[1] * w / m.size[0] * stretch))
    return m.resize((w, h), Image.NEAREST)
# v2 layout (2027-01-01, user: caption and value must both fit): caption across the top
# (rows 1-10), the cross-section bottom left (x 1-62, bottom row 30), the value bottom right
SECTION = build_section()
SX, SY = 1, 31 - SECTION.size[1]
BULK = [SX + SECTION.size[0] * i // 4 for i in range(1, 4)]

def section(im, state, sweep=None, white_all=False):
    """state: list of 4 colours (or None = red) per compartment, stern (left) to bow."""
    sw, sh = SECTION.size
    for y in range(sh):
        for x in range(sw):
            if not SECTION.getpixel((x, y)): continue
            X, Y = SX + x, SY + y
            edge = any(not (0 <= x + dx < sw and 0 <= y + dy < sh and SECTION.getpixel((x + dx, y + dy)))
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            comp = sum(1 for b in BULK if X >= b)
            col = state[comp] or RED
            if white_all: col = WHITE
            elif edge: col = WHITE if sweep is not None and X <= sweep else G_L
            elif X in BULK: col = K
            if sweep is not None and sweep - 3 <= X <= sweep: col = WHITE if X >= sweep - 1 or dith(0.5, X, Y) else col
            setpx(im, X, Y, col)

CAPTION = {1: 'LEAK SEALED', 2: 'FIRE OUT', 3: 'TURRET FIXED'}   # user 2027-01-01: caption per damage
def value_right(im, y, outline=False):
    d = ImageDraw.Draw(im); w = int(d.textlength(VALUE, font=big))
    text(im, VALUE, y, WHITE, x=127 - w, outline=outline)       # right-aligned: 9 digits (65 px) still fit

def full_mask():
    a = CONS1.convert('RGB'); m = Image.new('L', (W, H), 0)
    for y in range(H):
        for x in range(W):
            if a.getpixel((x, y)) != (0, 0, 0): m.putpixel((x, y), 255)
    o = Image.new('L', (W + 2, H + 2), 0); o.paste(m, (1, 1)); ImageDraw.floodfill(o, (0, 0), 128)
    for y in range(H):
        for x in range(W):
            if o.getpixel((x + 1, y + 1)) == 0: m.putpixel((x, y), 255)
    return m
FULL = full_mask(); FBB = FULL.getbbox()
FB = [FBB[0] + (FBB[2] - FBB[0]) * i // 4 for i in range(1, 4)]      # 3 bulkheads -> 4 compartments

def big_section(im, st, outline=G_L, sweep=None, white_all=False):
    for y in range(H):
        for x in range(W):
            if not FULL.getpixel((x, y)): continue
            edge = any(not (0 <= x + dx < W and 0 <= y + dy < H and FULL.getpixel((x + dx, y + dy)))
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            comp = sum(1 for b in FB if x >= b)
            col = (WHITE if sweep is not None and x <= sweep else outline) if edge else (K if x in FB else st[comp])
            if sweep is not None and sweep - 4 <= x <= sweep: col = WHITE if x >= sweep - 1 or dith(0.5, x, y) else col
            if white_all: col = WHITE
            setpx(im, x, y, col)

def status_frames(shot, n=31):
    # shot N: compartments 1..N-1 green, N red blinking 6 frames, white 2 frames, green 2 frames;
    # then the silhouette dims (dark red / dark green) and the caption + value go on it, outlined
    def fn(f):
        im = new()
        dim = f >= 10
        st = [(GREEN_D if dim else GREEN) if i < shot - 1 else (RED_D if dim else RED) for i in range(4)]
        i = shot - 1
        if f < 6: st[i] = RED_B if blink(f, 0, 2, 2) else RED_D
        elif f < 8: st[i] = WHITE
        else: st[i] = GREEN_D if dim else GREEN
        big_section(im, st, outline=G_D if dim else G_L)
        if f >= 10:
            text(im, CAPTION[shot], -1, WHITE if f - 10 < 2 else GREEN, cx=64 + slide_in(f, 10), outline=True)
        if f >= 15 and blink(f, 15):
            text(im, VALUE, 19, WHITE, cx=64, outline=True)
        return im
    return fn

# --- the finale's engine-room repair (m5's engine room reused) ------------------------------
ENGINE = load('m5_engine_spritesheet.png')
def engine_frame(k): return ENGINE.crop(((k % 4) * 128, 0, (k % 4) * 128 + 128, 32))
WHEEL_STEPS, LEVER, ENGINE_GREEN = (8, 12, 16), 20, 30
def engine_room(e):
    # 0-0.32 s steam roars from the broken main, pistons stopped, red lamp; 0.32-0.80 the crewman
    # turns the valve wheel in 3 steps, the steam dies; 0.80 the chief pulls the start lever (1 px
    # jolt), the pistons start slow and speed up; 1.20 the lamp turns green
    im = new(); room(im, e, ENGINE_GREEN)
    line(im, 60, 8, 127, 8, G_M); line(im, 60, 9, 127, 9, G_D)
    step = sum(1 for w in WHEEL_STEPS if e >= w)
    cx, cy = 96, 8
    for a in range(8):
        ang = a * math.pi / 4 + step * 0.5
        setpx(im, cx + round(3 * math.cos(ang)), cy + round(3 * math.sin(ang)), RED)
    setpx(im, cx, cy, G_L)
    if e < LEVER:
        strength = 1.0 if e < WHEEL_STEPS[0] else 1.0 - (e - WHEEL_STEPS[0]) / (LEVER - WHEEL_STEPS[0])
        for i in range(int(16 * strength) + 1):
            for j in range(3):
                x = 74 + i; y = 9 + j + i // 3
                if dith(0.85 - i * 0.04, x + e, y): setpx(im, x, y, WHITE if i < 5 else G_L)
    person(im, 95, 28, -1, 'stand', helmet=AMBER)
    setpx(im, 93, 12, FLAME); line(im, 94, 12, 95, 10, FLAME)
    person(im, 112, 28, -1, 'wave_up' if e >= ENGINE_GREEN else 'stand', helmet=G_L)
    line(im, 106, 20, 106 - (3 if e >= LEVER else 0), 14, G_L)
    if e < LEVER: k = 0
    else:                                                  # 1 step every 4, 3, 2, then 1 frame
        t = e - LEVER; k = t // 4 if t < 8 else 2 + (t - 8) // 3 if t < 14 else 4 + (t - 14) // 2 if t < 20 else 7 + (t - 20)
    _put(im, engine_frame(k), 0, 0)
    if e == LEVER: im = shake(im, 1, 0)
    return im

def charge(shot, interior):
    imp, inn, sta = impact_frames(shot), interior(), status_frames(shot)
    def fn(f):
        if f < 10: return imp(f)
        if f < 44: return inn(f - 10)
        return sta(f - 44)
    return fn

# ------------------------------------------------------------------------------------------
# 4) the finale
# ------------------------------------------------------------------------------------------
def hp_bar(im, frac, flash=False):
    text(im, 'HP', -2, G_L, x=1, font=small)
    rect(im, 13, 1, 126, 6, G_D); rect(im, 14, 2, 125, 5, K)
    col = RED if frac < 0.34 else AMBER if frac < 0.67 else GREEN
    if flash: col = WHITE
    wpx = int(round(112 * frac))
    if wpx > 0: rect(im, 14, 2, 13 + wpx, 5, col)
    for x in range(14 + 28, 126, 28): setpx(im, x, 2, K)      # segment ticks

def build_cruiser(w=94):
    # storyboard stand-in for a new hand-drawn side view of our cruiser (the cons_1 silhouette,
    # user 2027-01-01: a cruiser, because of the big gun): hull, superstructure, a big fore turret
    m = CONS1_MASK.resize((w, round(CONS1_MASK.size[1] * w / CONS1_MASK.size[0])), Image.NEAREST)
    cw, ch = m.size
    out = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    for y in range(ch):
        for x in range(cw):
            if not m.getpixel((x, y)): continue
            top = y == 0 or not m.getpixel((x, y - 1))
            if y >= ch - 2: col = RED
            elif y >= ch - 6: col = G_L if y == ch - 6 else G_M
            else: col = WHITE if top else G_L if x % 7 else G_M
            out.putpixel((x, y), col)
    for x in range(4, cw - 14, 7): out.putpixel((x, ch - 4), AMBER)          # portholes
    tx, ty = cw - 28, ch - 10                                                # the big fore turret
    d = ImageDraw.Draw(out)
    d.rectangle((tx, ty, tx + 9, ty + 3), fill=G_M); d.line((tx + 1, ty, tx + 8, ty), fill=WHITE)
    d.line((tx + 9, ty + 1, tx + 25, ty - 1), fill=WHITE)                    # the long twin barrels
    d.line((tx + 9, ty + 2, tx + 25, ty), fill=G_L)
    return out
CRUISER = build_cruiser()
CR_W, CR_H = CRUISER.size
CR_STOP = 62 - CR_W            # stops with the stern off the left edge: bow + big gun visible, value fits right

def sea_scene(im, f, ship_x, smoke_edge, smoke_dens):
    put(im, SEA_IMG, 0, 1)
    _put(im, CRUISER, int(ship_x), 27 - CR_H + (1 if (f // 6) % 2 else 0))
    # bow wave
    bx = int(ship_x) + CR_W - 1
    for i in range(4): setpx(im, bx + i, 23 - i // 2, FOAM if (f + i) % 2 else WHITE)
    # the smoke bank, in front, left of smoke_edge
    for y in range(0, 26):
        for x in range(0, min(W, smoke_edge)):
            p = SMOKE.getpixel(((x + f) % W, y))
            if p[3] and dith(smoke_dens, x, y): setpx(im, x, y, p)
            elif dith(smoke_dens * 0.55, x + f // 2, y) and y > 6: setpx(im, x, y, G_NB)

def final_frames():
    # 0-0.40 impact (aft), 0.40-2.00 engine room, 2.00-3.00 the last compartment + the white sweep,
    # 3.00-4.40 bursts out of the smoke + HP bar, 4.40-6.00 SHIP RESTORED (150 frames)
    imp = impact_frames(4, 10)
    def fn(f):
        if f < 10: return imp(f)
        if f < 50: return engine_room(f - 10)
        im = new()
        if f < 75:                                              # the last compartment, then the sweep
            g = f - 50
            st = [GREEN, GREEN, GREEN, GREEN]
            if g < 6: st[3] = RED_B if blink(g, 0, 2, 2) else RED_D
            elif g < 8: st[3] = WHITE
            if 10 <= g < 22: big_section(im, st, sweep=FBB[0] + int((g - 10) * (FBB[2] - FBB[0] + 4) / 11))
            elif 22 <= g < 24: big_section(im, st, white_all=True)
            else: big_section(im, st)
            return im
        if f < 110:                                             # bursts out of the smoke, HP bar fills
            g = f - 75
            t = min(1.0, g / 18.0); ease = 1 - (1 - t) ** 3
            ship_x = -CR_W + ease * (CR_STOP + CR_W) + (1 if 18 <= g < 20 else 0)
            sea_scene(im, f, ship_x, 60 - g, max(0.15, 0.85 - g * 0.025))
            frac = 0.22 + 0.78 * min(1.0, max(0.0, (g - 4) / 21.0))
            hp_bar(im, frac, flash=25 <= g < 27)
            return im
        g = f - 110                                             # SHIP RESTORED
        sea_scene(im, f, CR_STOP, 30 - g, max(0.0, 0.3 - g * 0.02))
        text(im, 'SHIP RESTORED', -1, WHITE if g < 2 else GREEN, cx=64 + slide_in(g, 0), outline=True)
        if g >= 5 and blink(g, 5):
            value_right(im, 13, outline=True)
        return im
    return fn

# ------------------------------------------------------------------------------------------
def run(key, n, frames_fn, keys):
    frames = [frames_fn(f) for f in range(n)]
    big_frames = [fr.convert('RGB').resize((W * S, H * S), Image.NEAREST) for fr in frames]
    big_frames[0].save(os.path.join(OUT, key + '.gif'), save_all=True, append_images=big_frames[1:],
                       duration=1000 // FPS, loop=0, disposal=1)
    for i, f in enumerate(keys):
        big_frames[f].save(os.path.join(OUT, '%s_%d.png' % (key, i)))
    print(key, n, 'frames', keys)

# charges: 0-0.40 impact, 0.40-1.76 inside, 1.76-3.00 cross-section (75 frames)
run('m1_leak', 75, charge(1, leak_frames), [5, 14, 30, 41, 50, 60])
run('m1_fire', 75, charge(2, fire_frames), [5, 16, 30, 41, 50, 60])
run('m1_turret', 75, charge(3, turret_frames), [5, 14, 27, 41, 50, 60])
# finale: 0-0.36 impact, 0.36-1.20 last compartment, 1.20-1.60 sweep, 1.60-2.80 smoke + HP, 2.80-4.00 SHIP RESTORED
run('m1_final', 150, final_frames(), [5, 14, 24, 42, 56, 66, 88, 104, 123])
