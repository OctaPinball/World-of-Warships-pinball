# Storyboard placeholder frames for mode_3 (FIGHTER): 4 shot made parts that tell one short film.
#   m3_takeoff (shot 1, 3.0 s): catapult close-up, alarm lamp, launch with a puff; wide: the fighter
#              dips toward the sea and climbs away, tiny bomber dots on the horizon. FIGHTER UP.
#   m3_chase   (shot 2, 3.0 s): pilot close-up, the bomber formation slides into his goggle lenses,
#              he shoves the stick forward, the horizon tilts; hard cut: the dive onto the formation
#              low over a parallax sea. ATTACK DIVE.
#   m3_sight   (shot 3, 3.0 s): POV through the ring reflector sight, the bomber jinks, the ring
#              tightens, the bomber fills it; cut: a thumb flips up the trigger's safety cover. IN MY SIGHTS.
#   m3_kill    (shot 4, 4.0 s): tracers, engine fire, a wing breaks off, it drops; wide: spiral down,
#              splash, our fighter pulls up past the camera, SKY CLEAR; closing: a kill mark is stencilled
#              on the fuselage.
# Every frame is one 25 FPS frame (40 ms), so the animatic GIF is the real timing.
# Usage: python make_m3.py <repo> <outdir>
import sys, os, math, random
from PIL import Image, ImageDraw, ImageFont

REPO, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
W, H, S, FPS = 128, 32, 4, 25
IMG = lambda n: os.path.join(REPO, 'images', n)
big = ImageFont.truetype(os.path.join(REPO, 'fonts', 'Quadrit.ttf'), 10)       # font_10_b

# palette (art/palette/wows_dmd.gpl)
K = (0, 0, 0, 255); WHITE = (255, 255, 255, 255)
G1, G2, G3, G4, G5, G6, G7, G8, G9, G10 = [(v, v, v, 255) for v in (36, 53, 71, 89, 107, 127, 147, 168, 187, 214)]
SEA_D, SEA, SEA_L, SEA_LL, SKY = (20, 100, 104, 255), (37, 160, 160, 255), (26, 183, 183, 255), (37, 202, 202, 255), (169, 209, 218, 255)
ST0, ST1, ST2, ST3, ST4 = (59, 85, 94, 255), (72, 102, 113, 255), (93, 131, 147, 255), (137, 177, 179, 255), (212, 232, 236, 255)
BROWN, DRED, RED2, RED, ORANGE_D, ORANGE, AMBER, YELLOW, YELLOW_L, CREAM = (
    (112, 41, 20, 255), (152, 0, 0, 255), (194, 0, 0, 255), (255, 37, 0, 255), (255, 90, 0, 255),
    (255, 132, 0, 255), (251, 169, 7, 255), (255, 204, 0, 255), (255, 255, 0, 255), (254, 221, 169, 255))
BRASS_D, BRASS = (155, 97, 21, 255), (200, 160, 64, 255)
DGREEN, GREEN, MINT, AQUA, CYAN = (0, 166, 81, 255), (0, 255, 0, 255), (0, 245, 146, 255), (0, 255, 204, 255), (0, 255, 255, 255)
TXT = MINT                                   # mode_3 colour: the green ring of the fighter icon
VALUE = '30,000,000'

def new():
    return Image.new('RGBA', (W, H), K)

def blink(f, f0):                            # value: 0.12 s on / 0.12 s off from its first frame
    return ((f - f0) // 3) % 2 == 0

def text(im, s, y, col, cx=64, x=None, outline=False):
    d = ImageDraw.Draw(im); d.fontmode = '1'
    w = d.textlength(s, font=big)
    if x is None: x = cx - int(w) // 2
    if outline:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                d.text((x + dx, y + dy), s, fill=K, font=big)
    d.text((x, y), s, fill=col, font=big)

def slide_x(f, f0, cx, w=None):
    """text slides in from the right in 4 frames and stops with a 1 px overshoot"""
    k = f - f0
    off = [96, 48, 16, -1, 0][min(k, 4)]
    return cx + off

def title_value(im, f, f0, title, cx=64, outline=False, col=TXT):
    """the shared text beat: title (rows 0..9) slides in, value (rows 11..20) blinks from f0"""
    if f < f0: return
    text(im, title, -2, col, cx=slide_x(f, f0, cx), outline=outline)
    if f >= f0 + 3 and blink(f, f0 + 3): text(im, VALUE, 9, WHITE, cx=cx, outline=outline)

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
def dith(v, x, y):                           # 0..1 coverage -> on/off with a 4x4 ordered dither
    return v * 16 > BAYER[y & 3][x & 3] + 0.5

def shake(im, dx, dy):
    out = new(); out.paste(im, (dx, dy)); return out

SEA_IMG = Image.open(IMG('m7f_sea.png')).convert('RGBA')        # sea surface on row 21
def sea(im, top, scroll=0, layers=None):
    """paste m7f_sea with its surface on row `top`. layers: [(row0,row1,speed)] for parallax"""
    band = SEA_IMG.crop((0, 21, 128, 32))
    for r in range(band.height):
        y = top + r
        if y >= H: break
        spd = 1
        if layers:
            for a, b, s in layers:
                if a <= r <= b: spd = s
        off = (scroll * spd) % 128
        row = band.crop((0, r, 128, r + 1))
        im.paste(row, (-off, y)); im.paste(row, (128 - off, y))

def put(im, src, x, y):
    im.alpha_composite(src, (0, 0)) if False else im.paste(src, (x, y), src)

# --------------------------------------------------------------------------------------
# vector shapes (placeholders for the drawings): polygons in local units, rotated + scaled
# --------------------------------------------------------------------------------------
def xf(pts, cx, cy, sc, ang=0.0, roll=1.0, flip=False):
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    out = []
    for x, y in pts:
        if flip: x = -x
        y = y * roll
        out.append((round(cx + (x * c - y * s) * sc), round(cy + (x * s + y * c) * sc)))
    return out

def draw_shape(im, shape, cx, cy, sc, ang=0.0, roll=1.0, flip=False):
    d = ImageDraw.Draw(im)
    for col, pts in shape:
        if callable(col): continue
        p = xf(pts, cx, cy, sc, ang, roll, flip)
        if len(p) == 2: d.line(p, fill=col)
        else: d.polygon(p, fill=col)

# our fighter, side view, nose to the right (light grey, cyan canopy, red spinner: like cons_3)
FIGHTER = [
    (G8, [(-7, -0.6), (-6.6, -4), (-5.2, -4), (-4, -1)]),                         # fin
    (G10, [(-7, -1), (-3, -1.8), (2, -1.8), (6, -1.2), (7, -0.8), (7, 0.8), (5, 1.5), (-3, 1.2), (-7, 0.2)]),
    (G7, [(-7, 0.2), (-3, 1.2), (5, 1.5), (7, 0.8), (7, 0.4), (-3, 0.4)]),         # belly shade
    (AQUA, [(-1.2, -1.8), (0, -3.1), (2.4, -3.1), (3.2, -1.8)]),                   # canopy
    (G9, [(-1, 0.5), (4, 0.3), (4, 1.3), (-1, 1.6)]),                              # wing root
    (G8, [(-7, -0.4), (-4.5, -0.2), (-4.5, 0.4), (-7, 0.4)]),                       # stabiliser
    (RED, [(7, -0.9), (8.2, 0), (7, 0.9)]),                                        # spinner
]
def fighter(im, cx, cy, sc=1.0, ang=0.0, f=0, prop=True):
    draw_shape(im, FIGHTER, cx, cy, sc, ang)
    if prop:                                  # spinning prop disc: a dashed line that alternates
        d = ImageDraw.Draw(im); px = im.load()
        a, b = xf([(8.0, -3.4)], cx, cy, sc, ang)[0], xf([(8.0, 3.4)], cx, cy, sc, ang)[0]
        n = max(abs(b[0] - a[0]), abs(b[1] - a[1])) + 1
        for i in range(n):
            x = round(a[0] + (b[0] - a[0]) * i / max(1, n - 1)); y = round(a[1] + (b[1] - a[1]) * i / max(1, n - 1))
            if 0 <= x < W and 0 <= y < H and (i + f) % 3: px[x, y] = G6 if (i + f) % 2 else G4

# enemy bomber, side view, nose to the right: dark steel blue, glass nose (THE shared drawing)
BOMBER = [
    (ST3, [(-12, -1), (-11.2, -5), (-9.2, -5), (-8, -1.5)]),                      # fin
    (ST2, [(-12, -1), (-6, -2), (8, -2.2), (11, -1.2), (12.2, 0), (11, 1.6), (-6, 1.6), (-12, 0.2)]),
    (ST1, [(-12, 0.2), (-6, 1.6), (11, 1.6), (12.2, 0.4), (-6, 0.6)]),             # belly shade
    (SKY, [(9, -1.8), (12.2, 0), (9.5, 0.6)]),                                     # glass nose
    (SKY, [(3.5, -2.1), (4.6, -3.2), (6.8, -3.2), (7.8, -2.1)]),                   # cockpit
    (ST3, [(-3, 0.3), (4, 0.1), (4, 1.1), (-3, 1.3)]),                             # wing root
    (G4, [(0, -0.6), (6, -0.6), (7.2, 0.3), (6, 1.8), (0, 1.4)]),                  # near engine
    (ST3, [(-12, -0.4), (-9, -0.2), (-9, 0.4), (-12, 0.4)]),                        # stabiliser
]
def bomber(im, cx, cy, sc=1.0, ang=0.0, roll=1.0, f=0, prop=True):
    draw_shape(im, BOMBER, cx, cy, sc, ang, roll)
    if prop and abs(roll) > 0.3:
        px = im.load()
        for i in range(-2, 3):
            x, y = xf([(7.6, i * 0.9)], cx, cy, sc, ang, roll)[0]
            if 0 <= x < W and 0 <= y < H and (i + f) % 2: px[x, y] = G5

def bomber_tiny(im, x, y, col=G5):           # a bomber dot on the horizon (5 x 2)
    d = ImageDraw.Draw(im)
    d.line((x, y, x + 4, y), fill=col); d.point((x + 1, y - 1), fill=col)

def bomber_top(im, x, y, col=K, sc=1):        # seen from above (in the goggle lens): a small cross
    d = ImageDraw.Draw(im)
    d.line((x - 2 * sc, y, x + 2 * sc, y), fill=col); d.line((x, y - 1 * sc, x, y + 2 * sc), fill=col)
    d.point((x - 1, y + 2 * sc), fill=col); d.point((x + 1, y + 2 * sc), fill=col)

def bomber_rear(im, cx, cy, span, bank=0.0, lwing=True, rwing=True, fire=False, f=0):
    """seen from behind (the pilot's view through the sight). span = half wingspan in px."""
    d = ImageDraw.Draw(im)
    s = span / 10.0
    def P(x, y): return xf([(x, y)], cx, cy, s, bank)[0]
    def poly(col, pts): d.polygon([P(*p) for p in pts], fill=col)
    # wings (dihedral) with the two engines
    if lwing: poly(ST2, [(-10, -0.8), (-1.5, 0), (-1.5, 1.2), (-10, 0.2)])
    if rwing: poly(ST2, [(10, -0.8), (1.5, 0), (1.5, 1.2), (10, 0.2)])
    poly(ST3, [(-4, -2.6), (4, -2.6), (4, -1.8), (-4, -1.8)])                       # tailplane
    poly(ST3, [(-0.5, -2.6), (-0.4, -7), (0.4, -7), (0.5, -2.6)])                   # fin
    poly(ST1, [(-1.8, -1.6), (1.8, -1.6), (2, 1.6), (-2, 1.6)])                     # fuselage
    for ex, on in ((-4.5, lwing), (4.5, rwing)):
        if not on: continue
        x, y = P(ex, 0.6); r = max(1, round(1.3 * s))
        d.ellipse((x - r, y - r, x + r, y + r), fill=G4)
        if (f + int(ex)) % 2: d.point((x, y), fill=G6)
    x, y = P(0, 0); d.point((x, y), fill=SKY)                                       # tail gunner glass
    if fire:
        x, y = P(4.5, 0.6)
        r = random.Random(f)
        for i in range(10):
            fx, fy = x + r.randint(-2, 2), y - r.randint(0, 4)
            d.point((fx, fy), fill=r.choice([YELLOW, ORANGE, RED, YELLOW_L]))

def puff(im, cx, cy, r, dens, seed=0, cols=(WHITE, G10, G8)):
    """a dithered smoke cloud"""
    px = im.load(); rr = random.Random(seed)
    lumps = [(cx + rr.uniform(-r * .6, r * .6), cy + rr.uniform(-r * .4, r * .4), r * rr.uniform(.5, .8)) for _ in range(4)]
    for y in range(int(cy - r - 2), int(cy + r + 3)):
        for x in range(int(cx - r - 2), int(cx + r + 3)):
            if not (0 <= x < W and 0 <= y < H): continue
            v = max(max(0.0, 1 - math.hypot(x - lx, y - ly) / lr) for lx, ly, lr in lumps)
            v = min(1.0, v * 1.6) * dens
            if dith(v, x, y):
                px[x, y] = cols[0] if v > .66 else cols[1] if v > .4 else cols[2]

# ======================================================================================
# PART 1: m3_takeoff (75 frames)
# ======================================================================================
def catapult_close(f, plane_dx, puff_k, lamp_on):
    im = new(); d = ImageDraw.Draw(im); px = im.load()
    sea(im, 27, scroll=f // 2)
    d.rectangle((0, 22, W - 1, 26), fill=ST0); d.line((0, 22, W - 1, 22), fill=ST2)   # deck edge
    for x in range(4, W, 10): d.line((x, 23, x, 26), fill=ST1)
    d.rectangle((0, 0, 22, 21), fill=G2); d.rectangle((2, 2, 8, 6), fill=G1)           # superstructure
    d.line((14, 0, 14, 21), fill=G3)
    # catapult truss on a turntable post
    d.line((0, 18, 112, 18), fill=G7); d.line((0, 21, 112, 21), fill=G4)
    for x in range(0, 112, 6): d.line((x, 18, x + 3, 21), fill=G5); d.line((x + 3, 21, x + 6, 18), fill=G5)
    d.rectangle((0, 15, 10, 21), fill=G4, outline=G3)                                  # breech
    # alarm lamp on a bracket
    d.line((120, 0, 120, 6), fill=G4)
    lc = RED if lamp_on else DRED
    d.ellipse((116, 5, 124, 12), fill=lc); d.rectangle((116, 11, 124, 13), fill=G3)
    if lamp_on:
        for a in (200, 240, 290, 330):
            x0 = 120 + 7 * math.cos(math.radians(a)); y0 = 9 + 7 * math.sin(math.radians(a))
            x1 = 120 + 10 * math.cos(math.radians(a)); y1 = 9 + 10 * math.sin(math.radians(a))
            d.line((x0, y0, x1, y1), fill=RED)
    # the fighter on its trolley (big side view)
    x = 30 + plane_dx
    if x < W + 30:
        d.rectangle((x - 8, 16, x + 4, 17), fill=G3)                                   # trolley
        fighter(im, x, 10, sc=2.4, f=f)
        d.ellipse((x + 1, 3, x + 5, 7), fill=BRASS_D); d.point((x + 5, 5), fill=CREAM)     # pilot's head
        if plane_dx > 8:                                                               # speed lines
            for i, y in enumerate((7, 11, 14)):
                l = min(plane_dx, 30)
                d.line((x - 24 - l, y, x - 20, y), fill=G10 if i % 2 else WHITE)
    if puff_k is not None:
        puff(im, 10 - puff_k, 16 - puff_k // 3, 3 + puff_k * 1.4, max(0.2, 1 - puff_k * 0.06), seed=3)
    return im

CRUISER = Image.open(IMG('m4_destroyer.png')).convert('RGBA')     # placeholder for our cruiser
def wide_ship(f, scroll):
    im = new(); d = ImageDraw.Draw(im)
    sea(im, 27, scroll=scroll)
    im.paste(CRUISER, (-6, 13), CRUISER)                         # waterline on row 27
    d.line((26, 13, 40, 11), fill=G6); d.line((26, 14, 40, 12), fill=G4)              # catapult on deck
    return im

def bombers_far(im, f, xs=(104, 111, 118)):
    k = f // 12                                                   # they creep in, 1 px per 12 frames
    for i, x in enumerate(xs):
        bomber_tiny(im, x - k, 24 + (i % 2))

def part1(f):
    if f < 12:                                                    # alarm, prop spinning
        return catapult_close(f, 0, None, blink(f, 0))
    if f < 20:                                                    # launch
        k = f - 12
        im = catapult_close(f, 2 * k * k, k, True)
        return shake(im, 0, 1 if k in (0, 2) else 0) if k < 4 else im
    im = wide_ship(f, f // 2)
    k = f - 20
    if k < 30:
        x = 41 + k * 3
        if k < 10: y, a = 12 + round(6 * math.sin(k / 10 * math.pi / 2)), 12   # dips toward the water
        else: y, a = 18 - round((k - 10) ** 1.55 * 0.62), -22                    # climbs away
        if k < 6: puff(im, 34 - k, 11 - k // 2, 2 + k, 1 - k * 0.12, seed=5)
        if y > -6: fighter(im, x, y, sc=1.0, ang=a, f=f)
    bombers_far(im, f)
    title_value(im, f, 47, 'FIGHTER UP', cx=90)
    return im

# ======================================================================================
# PART 2: m3_chase (75 frames)
# ======================================================================================
def sea_tilted(im, y0, ang, pivot=96, rows=None):
    """the horizon behind the pilot: sea below a line through (pivot, y0) at angle ang"""
    px = im.load(); t = math.tan(math.radians(ang))
    for x in range(W):
        yh = y0 + (x - pivot) * t
        for y in range(max(0, math.ceil(yh)), H):
            px[x, y] = SEA_L if y - yh < 1 else (SEA_D if (y + x // 6) % 3 == 0 else SEA)

def pilot(f, look_down, horizon_y, horizon_a, stick, lean=0):
    im = new(); d = ImageDraw.Draw(im); px = im.load()
    sea_tilted(im, horizon_y, horizon_a)
    d.rectangle((78, 0, 80, 31), fill=G3); d.line((78, 0, 78, 31), fill=G5)          # canopy frame
    d.rectangle((0, 0, 127, 1), fill=G2)
    dy = 1 if look_down else 0
    hx = 46 + lean
    # jacket + white scarf
    d.polygon([(18, 31), (26, 23), (66 + lean, 23), (76 + lean, 31)], fill=BROWN)
    d.polygon([(24, 27), (36, 22), (40, 26), (28, 29)], fill=G10)                     # scarf tail, flowing back
    d.rectangle((38 + lean, 21, 58 + lean, 25), fill=WHITE); d.line((40 + lean, 24, 56 + lean, 24), fill=G10)
    # leather cap + face (3/4, facing right)
    d.ellipse((hx - 13, 1 + dy, hx + 11, 25 + dy), fill=BRASS_D)
    d.arc((hx - 13, 1 + dy, hx + 11, 25 + dy), 200, 320, fill=BROWN)
    d.line((hx - 2, 2 + dy, hx - 6, 22 + dy), fill=BROWN)                              # seam
    d.polygon([(hx + 2, 10 + dy), (hx + 12, 9 + dy), (hx + 15, 14 + dy), (hx + 13, 16 + dy), (hx + 13, 20 + dy),
               (hx + 9, 23 + dy), (hx + 2, 22 + dy)], fill=CREAM)                       # face
    d.line((hx + 9, 19 + dy, hx + 11, 19 + dy), fill=BRASS)                             # mouth
    d.line((hx + 3, 13 + dy, hx + 3, 21 + dy), fill=BRASS)                              # cheek shade
    d.rectangle((hx - 9, 11 + dy, hx - 3, 21 + dy), fill=BROWN)                         # ear flap
    d.point((hx - 6, 19 + dy), fill=BRASS)                                              # buckle
    # goggles: strap across the cap, near lens in front of the eye
    d.line((hx - 12, 8 + dy, hx + 4, 9 + dy), fill=BROWN); d.line((hx - 12, 9 + dy, hx + 4, 10 + dy), fill=BROWN)
    lx, ly = hx + 9, 11 + dy
    d.ellipse((lx - 5, ly - 4, lx + 5, ly + 4), fill=BRASS); d.ellipse((lx - 4, ly - 3, lx + 4, ly + 3), fill=ST1)
    d.ellipse((lx + 5, ly - 3, lx + 8, ly + 3), fill=BRASS)                             # far lens edge
    if look_down:
        for bx, by in ((lx - 2, ly + 1), (lx + 1, ly), (lx + 3, ly + 2)): px[bx, by] = K
        d.line((lx - 3, ly + 2, lx + 3, ly + 2), fill=SEA)
    else:
        px[lx - 2, ly - 2] = WHITE; px[lx - 1, ly - 2] = G10
    # the stick, gloved hand (lower right)
    if stick is not None:
        a = math.radians(stick)
        bx, by = 104, 34
        tx, ty = bx + 13 * math.sin(a), by - 13 * math.cos(a)
        d.line((bx, by, tx, ty), fill=G4, width=2)
        d.ellipse((tx - 4, ty - 4, tx + 4, ty + 4), fill=BROWN)                          # glove
        d.line((tx - 3, ty - 1, tx + 2, ty - 1), fill=BRASS_D)
    return im

def goggles(f, k):
    """extreme close-up of the goggles: the formation slides into both lenses (k = frame in shot)"""
    im = new(); d = ImageDraw.Draw(im); px = im.load()
    d.rectangle((0, 0, W - 1, H - 1), fill=BRASS_D)                                    # leather cap/face frame
    d.polygon([(52, 31), (58, 14), (70, 14), (76, 31)], fill=CREAM)                     # nose bridge
    d.line((58, 14, 52, 31), fill=BRASS)
    for x in range(0, W, 7): d.point((x, 1), fill=BROWN)
    for cx in (32, 96):
        cy = 15; r = 13
        d.ellipse((cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2), fill=BRASS)
        d.ellipse((cx - r - 1, cy - r - 1, cx + r + 1, cy + r + 1), fill=BRASS_D)
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 > r * r: continue
                hz = cy + 4 + ((x - cx) ** 2) * 0.03                                   # curved reflected horizon
                if y > hz: c = SEA if (y + x // 4) % 3 else SEA_D
                else: c = ST0 if y < cy - 6 else ST1
                px[x, y] = c
        # the formation, seen from above, slides in from the left edge of the lens
        shift = max(0, 12 - 4 * k)
        for i, (ox, oy) in enumerate(((-7, 0), (-1, -2), (5, 1))):
            bomber_top(im, cx + ox - shift + k // 4, cy + oy + 1, K)
        # glint
        g = k - (4 if cx == 32 else 6)
        if 0 <= g < 5:
            for t in range(-r, r + 1):
                for w_ in (0, 1):
                    x = cx - r + g * 6 + t // 2 + w_; y = cy + t
                    if (x - cx) ** 2 + (y - cy) ** 2 <= (r - 1) ** 2: px[x, y] = WHITE
        px[cx - 7, cy - 8] = WHITE; px[cx - 6, cy - 8] = G10
    return im

FORM = [(76, 25, 0), (96, 26, 5), (116, 24, 11)]                 # rear, middle, leader: centre x, y, bob phase
def formation(im, f, dx=0):
    for x, y, ph in FORM:
        bob = 1 if ((f + ph) // 8) % 2 else 0
        bomber(im, x + dx, y + bob, sc=0.85, f=f)

def part2(f):
    if f < 10:                                                    # MCU, he looks down at f 6
        return pilot(f, f >= 6, 20, 0, None)
    if f < 21:                                                    # goggles ECU
        return goggles(f, f - 10)
    if f < 30:                                                    # stick forward, horizon rises and tilts
        k = f - 21
        st = [0, 8, 16, 22, 24, 22, 22, 22, 22][k]
        e = min(1.0, k / 6)
        im = pilot(f, True, 20 - round(9 * e), -round(14 * e), st, lean=1 if k >= 2 else 0)
        return shake(im, 1 if k in (2, 4) else 0, 0)
    im = new()
    sea(im, 28, scroll=f, layers=[(0, 0, 1), (1, 2, 2), (3, 5, 3)])                  # parallax
    formation(im, f)
    k = f - 30
    if k <= 14:                                                   # the dive from top left
        x = -14 + k * 2.0; y = -6 + 30 * math.sin(min(1, k / 14) * math.pi / 2)
        a = 38 - k * 2.7
    else:
        x = 14 + (k - 14) // 4; y = 24; a = 0
    fighter(im, round(x), round(y), sc=1.0, ang=a, f=f)
    if k <= 14:                                                   # speed lines behind the dive
        d = ImageDraw.Draw(im)
        for i in range(3):
            d.line((x - 12 - i * 3, y - 8 - i * 2, x - 6 - i * 3, y - 4 - i * 2), fill=G6)
    title_value(im, f, 51, 'ATTACK DIVE', cx=64)
    return im

# ======================================================================================
# PART 3: m3_sight (75 frames)
# ======================================================================================
RC = (64, 15)
def sight_view(f, bx, by, span, bank, horizon_a, ring_r, ring_flash=False, lwing=True, fire=False,
               tracers=None, flash_guns=False, drop=0):
    im = new(); d = ImageDraw.Draw(im); px = im.load()
    sea_tilted(im, 24 + drop // 3, horizon_a, pivot=64)
    bomber_rear(im, bx, by + drop, span, bank, lwing=lwing, fire=fire, f=f)
    if tracers:
        for (x0, y0) in ((8, 31), (120, 31)):
            for j in range(6):
                t = (tracers + j * 0.17) % 1.0
                x = x0 + (bx - x0) * t; y = y0 + (by - y0) * t
                d.line((x, y, x + (bx - x0) * 0.05, y + (by - y0) * 0.05), fill=YELLOW if j % 2 else ORANGE)
    # cockpit frame: slanted canopy bars + the sight body at the bottom
    d.polygon([(0, 0), (6, 0), (12, 31), (0, 31)], fill=G2); d.line((6, 0, 12, 31), fill=G4)
    d.polygon([(127, 0), (121, 0), (115, 31), (127, 31)], fill=G2); d.line((121, 0, 115, 31), fill=G4)
    d.rectangle((54, 29, 74, 31), fill=G3); d.line((56, 28, 72, 28), fill=G5)       # sight body + glass edge
    # the ring (the mode_3 icon's green ring crosshair): ring, 4 ticks, centre dot
    col = WHITE if ring_flash else MINT
    cx, cy = RC; r = ring_r
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col)
    for a, b in (((cx, cy - r - 2), (cx, cy - r + 2)), ((cx, cy + r - 2), (cx, cy + r + 2)),
                 ((cx - r - 2, cy), (cx - r + 2, cy)), ((cx + r - 2, cy), (cx + r + 2, cy))):
        d.line((a, b), fill=col)
    px[cx, cy] = col
    if flash_guns:                                                # wing gun muzzle flashes at the corners
        for x0 in (14, 113):
            d.polygon([(x0 - 2, 31), (x0, 26), (x0 + 2, 31)], fill=YELLOW)
            px[x0, 27] = WHITE
    return im

# bomber path in the sight: (frame, x offset, y offset, bank)
JINK = [(0, 26, -3, 0), (8, 18, -2, -14), (16, -16, 1, 14), (24, 10, -1, -10), (32, -5, 0, 8), (40, 0, 0, 0)]
def jink(f):
    for (f0, x0, y0, b0), (f1, x1, y1, b1) in zip(JINK, JINK[1:]):
        if f0 <= f <= f1:
            t = (f - f0) / (f1 - f0); t = t * t * (3 - 2 * t)
            return x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, b0 + (b1 - b0) * t
    return 0, 0, 0

def grip(f, k, cover):
    """close-up of the stick grip: thumb, hinged safety cover over the red fire button"""
    im = new(); d = ImageDraw.Draw(im); px = im.load()
    d.rectangle((10, 8, 36, 31), fill=G3); d.line((11, 8, 11, 31), fill=G5)           # grip
    for y in range(14, 31, 3): d.line((12, y, 35, y), fill=G2)
    d.rectangle((14, 4, 32, 8), fill=G4)                                              # button housing
    d.ellipse((19, 3, 27, 7), fill=RED if cover >= 2 else RED2)                       # fire button
    if cover == 0:                                                # closed: yellow cover with black stripes
        d.rectangle((15, 1, 31, 6), fill=YELLOW)
        for x in range(15, 31, 4): d.line((x, 6, x + 4, 1), fill=K)
    elif cover == 1:                                              # half open
        d.polygon([(15, 6), (21, -2), (25, 0), (19, 7)], fill=YELLOW)
        d.line((17, 5, 22, -1), fill=K)
    else:                                                         # open, standing up behind the button
        d.rectangle((12, -1, 15, 6), fill=YELLOW); d.line((12, 3, 15, 0), fill=K)
    if cover >= 2 and k in (0, 1): d.ellipse((19, 3, 27, 7), fill=WHITE)              # glint on reveal
    # gloved fingers wrapped round the front, the thumb reaching for the cover
    for y in (12, 17, 22, 27): d.ellipse((33, y, 43, y + 5), fill=BROWN); d.line((36, y + 1, 41, y + 1), fill=BRASS_D)
    tx = [44, 42, 39, 36, 33, 31, 30, 30][min(7, max(0, f - 46))] if cover == 0 else 28 if cover == 1 else 29
    ty = 9 if cover == 0 else 3 if cover == 1 else 5
    d.line((47, 16, tx + 3, ty + 1), fill=BROWN, width=5)                             # the thumb
    d.ellipse((tx, ty - 2, tx + 5, ty + 3), fill=BROWN)
    d.line((tx + 1, ty - 1, tx + 3, ty - 2), fill=BRASS_D)                              # thumb tip seam
    d.line((44, 13, tx + 6, ty - 1), fill=BRASS_D)
    return im

def part3(f):
    if f < 46:
        ox, oy, bank = jink(min(f, 40))
        span = 6 + min(f, 40) * 0.1 + (1 if f >= 24 else 0)        # grows: half-span 6 -> 11
        rr = round(15 - min(f, 40) * 0.075)                         # ring tightens 15 -> 12 px
        flash = f in (42, 43)
        return shake(sight_view(f, RC[0] + round(ox), RC[1] + round(oy), span, bank, -bank * 0.6, rr, flash), 0, 0)
    k = f - 46
    cover = 0 if f < 56 else 1 if f == 56 else 2
    im = grip(f, f - 57, cover)
    title_value(im, f, 46, 'IN MY SIGHTS', cx=86)
    return im

# ======================================================================================
# PART 4: m3_kill (100 frames)
# ======================================================================================
FIRE = Image.open(IMG('m7_break_fire.gif'))
def fire_frame(i):
    FIRE.seek(i % FIRE.n_frames); return FIRE.convert('RGBA').copy()

COLUMN = Image.open(IMG('m7_water_column.gif'))
SPLASH = Image.open(IMG('m7_splash.gif'))
def frame_of(gif, i):
    gif.seek(max(0, min(gif.n_frames - 1, i))); return gif.convert('RGBA').copy()

def sky_wide(f, scroll):
    im = new(); sea(im, 21, scroll=scroll); return im

def fall_pos(k):                                                  # k = 0..17 frames of the spiral down
    t = k / 17
    return 26 + 52 * t, -4 + 25 * t * t, 25 + 30 * t, math.cos(k * 0.9)   # x, y, pitch, roll

def fuselage(f, k):
    """closing image: our fighter's fuselage, a kill mark is stencilled on (k = frame in shot)"""
    im = new(); d = ImageDraw.Draw(im); px = im.load()
    d.rectangle((0, 7, W - 1, 31), fill=G9)
    d.line((0, 7, W - 1, 7), fill=G10); d.line((0, 8, W - 1, 8), fill=G10)
    for x in (30, 70, 108): d.line((x, 9, x, 31), fill=G7)
    d.line((0, 22, W - 1, 22), fill=G7)
    for x in range(4, W, 6): px[x, 11] = G6; px[x, 25] = G6
    d.rectangle((0, 0, 36, 7), fill=G3); d.polygon([(2, 6), (8, 0), (30, 0), (34, 6)], fill=AQUA)   # cockpit
    d.line((18, 0, 18, 6), fill=G3)
    for i, x in enumerate((112, 117, 122)): d.rectangle((x, 14, x + 3, 16), fill=G3)  # exhaust stubs
    d.rectangle((0, 27, W - 1, 31), fill=G7)                                         # wing root fairing
    def mark(x, y, col):                                          # kill mark: the bomber silhouette, 13 x 6
        d.line((x, y + 3, x + 12, y + 3), fill=col); d.line((x + 1, y + 2, x + 11, y + 2), fill=col)
        d.line((x + 4, y + 4, x + 8, y + 4), fill=col); d.line((x + 5, y, x + 5, y + 5), fill=col)
        d.line((x + 6, y + 1, x + 6, y + 5), fill=col); d.line((x, y, x, y + 2), fill=col); d.point((x + 1, y + 1), fill=col)
    mark(44, 11, K); mark(60, 11, K)
    nx = 76
    if k < 3:                                                     # the stencil card comes in
        d.rectangle((nx - 4, 9, nx + 14, 19), fill=BRASS_D)
    elif k < 9:                                                   # spray: dither 1/4 .. 4/4
        d.rectangle((nx - 4, 9, nx + 14, 19), fill=BRASS_D)
        tmp = new(); mark_im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(mark_im)
        d2 = d; d = dd; mark(nx, 11, K); d = d2
        cov = min(1.0, (k - 2) / 4)
        mp = mark_im.load()
        for y in range(11, 17):
            for x in range(nx, nx + 13):
                if mp[x, y][3] and dith(cov, x, y): px[x, y] = K
        d.rectangle((nx - 4, 9, nx + 14, 10), fill=BRASS_D)
    else:
        mark(nx, 11, WHITE if k in (9, 10) else K)
    return im

def part4(f):
    if f < 24:                                                    # the sight: fire, engine fire, wing off
        span = 11; rr = 12
        k = f
        lw = k < 14
        bank = 0 if k < 14 else min(40, (k - 14) * 6)
        drop = 0 if k < 16 else (k - 16) ** 2
        im = sight_view(f, RC[0], RC[1], span, bank, 0, rr, lwing=lw, fire=k >= 6,
                        tracers=(k * 0.2) if k < 14 else None, flash_guns=k < 14 and k % 2 == 0, drop=drop)
        d = ImageDraw.Draw(im)
        if 4 <= k < 10:                                           # hits: sparks on the right engine
            r = random.Random(k)
            for i in range(5): d.point((RC[0] + 5 + r.randint(-2, 2), RC[1] + r.randint(-2, 2)), fill=WHITE)
        if k >= 8:                                                # smoke puffs stream back toward us
            for j in range(min(6, k - 7)):
                puff(im, RC[0] + 6 + j * 2, RC[1] + 2 + drop + j * 3, 1.5 + j * 0.8, 0.8 - j * 0.1, seed=j, cols=(G5, G4, G3))
        if k >= 14:                                               # the broken wing tumbles away left
            j = k - 14
            wx, wy = RC[0] - 8 - j * 3, RC[1] + j * j // 2
            ang = j * 40
            d.polygon(xf([(-4, -0.6), (4, -0.6), (4, 0.6), (-4, 0.6)], wx, wy, 1.0, ang), fill=ST1)
        if k < 14 and k % 2 == 0: im = shake(im, 1 if k % 4 == 0 else -1, 0)
        return im
    im = sky_wide(f, f // 3)
    d = ImageDraw.Draw(im)
    k = f - 24
    # smoke trail of the fall (stays and thins out)
    for j in range(0, min(k, 18), 1):
        x, y, _, _ = fall_pos(j)
        age = k - j
        dens = max(0.0, 0.9 - age * 0.025)
        if dens > 0.05 and y > -3: puff(im, x - 3, y - 1, 2.2 + min(2.5, age * 0.12), dens, seed=j, cols=(G7, G5, G4))
    if k < 18:                                                    # spiral down, one wing gone
        x, y, pitch, roll = fall_pos(k)
        bomber(im, round(x), round(y), sc=1.0, ang=pitch, roll=roll if abs(roll) > 0.25 else 0.25, f=f, prop=False)
        fr = fire_frame(f).crop((2, 4, 10, 12)); im.paste(fr, (round(x) - 2, round(y) - 6), fr)
    if k == 18:                                                   # impact: white frame
        return Image.new('RGBA', (W, H), WHITE)
    if k > 18:
        j = k - 19
        col = frame_of(COLUMN, j // 1); im.paste(col, (74, 21 - col.height + 2), col)
        sp = frame_of(SPLASH, j // 2); im.paste(sp, (73, 19), sp)
        for rr in range(1, min(j, 18), 4):                        # ripple rings on the surface
            d.line((78 - rr * 2, 22, 78 - rr * 2 + 2, 22), fill=SEA_LL); d.line((78 + rr * 2, 22, 78 + rr * 2 + 2, 22), fill=SEA_LL)
    if 24 <= k < 32:                                              # our fighter pulls up past the camera
        j = k - 24
        x = -40 + j * 24; y = 40 - j * 8
        fighter(im, x, y, sc=3.0, ang=-24, f=f)
        for i in range(3): d.line((x - 60, y + 8 + i * 4, x - 30, y + 2 + i * 4), fill=G8)
    if f < 82:
        title_value(im, f, 56, 'SKY CLEAR', cx=64, outline=True)
        if 18 < k < 26: im = shake(im, (k % 2) * 2 - 1, 0)
        return im
    return fuselage(f, f - 82)

# ======================================================================================
PARTS = {
    'm3_takeoff': (part1, 75, [6, 15, 36, 62]),
    'm3_chase':   (part2, 75, [3, 16, 27, 42, 62]),
    'm3_sight':   (part3, 75, [6, 30, 42, 55, 68]),
    'm3_kill':    (part4, 100, [8, 18, 36, 45, 51, 66, 95]),
}
for key, (fn, n, keys) in PARTS.items():
    frames = [fn(f).convert('RGB') for f in range(n)]
    big_frames = [fr.resize((W * S, H * S), Image.NEAREST) for fr in frames]
    big_frames[0].save(os.path.join(OUT, key + '.gif'), save_all=True, append_images=big_frames[1:],
                       duration=1000 // FPS, loop=0, optimize=False, disposal=1)
    for i, kf in enumerate(keys):
        big_frames[kf].save(os.path.join(OUT, f'{key}_{i}.png'))
    sheet = Image.new('RGB', (W * 2 * 5 + 8, ((n + 4) // 5) * (H * 2 + 2)), (60, 0, 60))
    for i, fr in enumerate(frames):
        sheet.paste(fr.resize((W * 2, H * 2), Image.NEAREST), ((i % 5) * (W * 2 + 2), (i // 5) * (H * 2 + 2)))
    sheet.save(os.path.join(OUT, f'_{key}_sheet.png'))
    print(key, n, 'frames')
