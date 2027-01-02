# Shared geometry, palette, shapes and per-frame timing of the mode_3 (FIGHTER) shot made film.
# Used by m3_draw.py (the Aseprite layers, incl. the baked effect sheets) and build_m3.py (the
# design scenes + previews). 25 FPS, every frame is 0.04 s.
#   m3_takeoff (shot 1, 75 fr), m3_chase (shot 2, 75 fr), m3_sight (shot 3, 75 fr), m3_kill (shot 4, 88 fr)
import math, random
from PIL import Image, ImageDraw

W, H, FPS = 128, 32, 25

# palette (art/palette/wows_dmd.gpl), RGBA
T = (0, 0, 0, 0)
K = (0, 0, 0, 255); WHITE = (255, 255, 255, 255)
G1, G2, G3, G4, G5, G6, G7, G8, G9, G10 = [(v, v, v, 255) for v in (36, 53, 71, 89, 107, 127, 147, 168, 187, 214)]
SEA_D, SEA, SEA_L, SEA_LL, SKY = (20, 100, 104, 255), (37, 160, 160, 255), (26, 183, 183, 255), (37, 202, 202, 255), (169, 209, 218, 255)
ST0, ST1, ST2, ST3, ST4 = (59, 85, 94, 255), (72, 102, 113, 255), (93, 131, 147, 255), (137, 177, 179, 255), (212, 232, 236, 255)
BROWN, DRED, RED2, RED, ORANGE_D, ORANGE, AMBER, YELLOW, YELLOW_L, CREAM = (
    (112, 41, 20, 255), (152, 0, 0, 255), (194, 0, 0, 255), (255, 37, 0, 255), (255, 90, 0, 255),
    (255, 132, 0, 255), (251, 169, 7, 255), (255, 204, 0, 255), (255, 255, 0, 255), (254, 221, 169, 255))
BRASS_D, BRASS = (155, 97, 21, 255), (200, 160, 64, 255)
MINT, AQUA = (0, 245, 146, 255), (0, 255, 204, 255)
TXT = MINT                                     # mode_3 colour: the fighter icon's green ring

def blink(k):                                  # value: 0.12 s on / 0.12 s off from its first frame
    return k >= 0 and (k // 3) % 2 == 0

SLIDE_IN = [96, 48, 16, -1]                    # title x offset in its first 4 frames, then 0

def slide(k):
    return SLIDE_IN[k] if 0 <= k < 4 else 0

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
def dith(v, x, y):
    return v * 16 > BAYER[y & 3][x & 3] + 0.5

# ------------------------------------------------------------------ vector shapes (local units)
def xf(pts, cx, cy, sc, ang=0.0, roll=1.0, flip=False):
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    out = []
    for x, y in pts:
        if flip: x = -x
        y = y * roll
        out.append((round(cx + (x * c - y * s) * sc), round(cy + (x * s + y * c) * sc)))
    return out

def draw_shape(im, shape, cx, cy, sc, ang=0.0, roll=1.0):
    d = ImageDraw.Draw(im)
    for col, pts in shape:
        p = xf(pts, cx, cy, sc, ang, roll)
        if len(p) == 2: d.line(p, fill=col)
        else: d.polygon(p, fill=col)

def line_px(im, a, b, col, every=None, phase=0):
    """a 1 px line point by point (optionally dashed: skip when (i+phase) % every == 0)"""
    px = im.load(); n = max(abs(b[0] - a[0]), abs(b[1] - a[1])) + 1
    for i in range(n):
        x = round(a[0] + (b[0] - a[0]) * i / max(1, n - 1)); y = round(a[1] + (b[1] - a[1]) * i / max(1, n - 1))
        if every and (i + phase) % every == 0: continue
        if 0 <= x < im.width and 0 <= y < im.height: px[x, y] = col

# Our fighter, side view, nose right. Slim: length 16.6 units (tail -8 .. spinner 8.6), fuselage
# depth 2.3 (about 7:1 like a real WWII fighter), fin 2.9 above the centre line.
FIGHTER = [
    (G8, [(-8, -0.5), (-7.6, -2.9), (-6.4, -2.9), (-5.0, -0.9)]),                          # fin
    (G10, [(-8, -0.5), (-3, -1.1), (3, -1.2), (6.2, -1.0), (7.4, -0.8), (7.4, 0.8), (5, 1.1), (-3, 0.8), (-8, 0.1)]),
    (G7, [(-8, 0.1), (-3, 0.8), (5, 1.1), (7.4, 0.8), (7.4, 0.35), (-3, 0.3)]),            # belly shade
    (AQUA, [(-0.6, -1.1), (0.4, -2.0), (2.6, -2.0), (3.4, -1.15)]),                         # canopy
    (G9, [(-1.6, 0.4), (3.6, 0.3), (3.6, 1.0), (-1.6, 1.1)]),                               # wing root
    (G8, [(-8, -0.1), (-5.4, -0.2), (-5.4, 0.35), (-8, 0.35)]),                              # stabiliser
    (RED, [(7.4, -0.8), (8.6, 0), (7.4, 0.8)]),                                             # spinner
]
PROP_X, PROP_H = 8.3, 2.7

def fighter(im, cx, cy, sc=1.0, ang=0.0, prop_phase=None, pilot=False):
    draw_shape(im, FIGHTER, cx, cy, sc, ang)
    if pilot:                                   # the pilot's head in the canopy (big views)
        x, y = xf([(1.4, -1.55)], cx, cy, sc, ang)[0]
        r = max(1, round(sc * 0.55))
        ImageDraw.Draw(im).ellipse((x - r, y - r, x + r, y + r), fill=BRASS_D)
        im.load()[min(im.width - 1, x + r), y] = CREAM
    if prop_phase is not None:                  # prop disc: a dashed line, the phase alternates it
        a = xf([(PROP_X, -PROP_H)], cx, cy, sc, ang)[0]; b = xf([(PROP_X, PROP_H)], cx, cy, sc, ang)[0]
        px = im.load(); n = max(abs(b[0] - a[0]), abs(b[1] - a[1])) + 1
        for i in range(n):
            x = round(a[0] + (b[0] - a[0]) * i / max(1, n - 1)); y = round(a[1] + (b[1] - a[1]) * i / max(1, n - 1))
            if 0 <= x < im.width and 0 <= y < im.height and (i + prop_phase) % 3:
                px[x, y] = G7 if (i + prop_phase) % 2 else G5

# The enemy bomber, side view, nose right: a twin-engine medium bomber, length 30 units (about
# 1.8x the fighter, like 17 m against 9.5 m), fuselage depth 3.6 (8:1), glazed nose, tall fin.
# THE shared drawing (art/m3_bomber.aseprite): the mode_3 start can use the same image.
BOMBER = [
    (ST3, [(-15, -0.8), (-14.4, -5.2), (-12.4, -5.2), (-10.5, -1.4)]),                      # fin
    (ST2, [(-15, -0.8), (-9, -1.6), (4, -1.8), (10, -1.6), (13.5, -0.9), (15, 0), (13.5, 1.2), (8, 1.8), (-9, 1.4), (-15, 0.4)]),
    (ST1, [(-15, 0.4), (-9, 1.4), (8, 1.8), (13.5, 1.2), (14.5, 0.5), (-9, 0.5)]),           # belly shade
    (SKY, [(12, -1.2), (15, 0), (12.6, 1.0)]),                                             # glazed nose
    (SKY, [(5, -1.8), (6.2, -2.8), (9, -2.8), (10, -1.7)]),                                # cockpit
    (ST3, [(-2.2, -1.8), (-1.6, -2.5), (0, -2.5), (0.6, -1.8)]),                           # dorsal turret
    (ST3, [(-2, 0.5), (6, 0.3), (6, 1.1), (-2, 1.3)]),                                     # wing root
    (G5, [(1, -0.2), (7.5, -0.2), (9, 0.5), (7.5, 1.6), (1, 1.3)]),                        # near engine
    (ST3, [(-15, 0.0), (-11, -0.1), (-11, 0.5), (-15, 0.5)]),                              # stabiliser
]
BOMBER_NOWING = [s for s in BOMBER if s[1][0] != (-2, 0.5)]

def bomber(im, cx, cy, sc=1.0, ang=0.0, roll=1.0, wing=True, prop=True):
    draw_shape(im, BOMBER if wing else BOMBER_NOWING, cx, cy, sc, ang, roll)
    if prop and abs(roll) > 0.3:
        px = im.load()
        for i in range(-2, 3):
            x, y = xf([(9.6, i * 1.0)], cx, cy, sc, ang, roll)[0]
            if 0 <= x < im.width and 0 <= y < im.height and i % 2: px[x, y] = G6

def bomber_rear(im, cx, cy, span, bank=0.0, lwing=True):
    """seen from behind (through the sight). span = half wingspan in px. Slim fuselage (1/10 span)."""
    d = ImageDraw.Draw(im); s = span / 10.0
    def P(x, y): return xf([(x, y)], cx, cy, s, bank)[0]
    def poly(col, pts): d.polygon([P(*p) for p in pts], fill=col)
    if lwing: poly(ST2, [(-10, -0.9), (-1, -0.1), (-1, 0.7), (-10, -0.2)])                 # wings, dihedral
    poly(ST2, [(10, -0.9), (1, -0.1), (1, 0.7), (10, -0.2)])
    poly(ST3, [(-3.4, -1.9), (3.4, -1.9), (3.4, -1.3), (-3.4, -1.3)])                     # tailplane
    poly(ST3, [(-0.35, -1.9), (-0.3, -5.0), (0.3, -5.0), (0.35, -1.9)])                   # fin
    poly(ST1, [(-1.0, -1.2), (1.0, -1.2), (1.1, 1.2), (-1.1, 1.2)])                       # fuselage
    for ex, on in ((-4.2, lwing), (4.2, True)):
        if not on: continue
        x, y = P(ex, 0.4); r = max(1, round(1.1 * s))
        d.ellipse((x - r, y - r, x + r, y + r), fill=G4)
        d.point((x, y), fill=G7)
    d.point(P(0, 0.1), fill=SKY)                                                           # tail gunner glass

def rear_engine(cx, cy, span, bank):          # where the right engine is (for the fire)
    return xf([(4.2, 0.4)], cx, cy, span / 10.0, bank)[0]

def puff(im, cx, cy, r, dens, seed=0, cols=(WHITE, G10, G8)):
    """a dithered smoke cloud (the DMD way to draw soft smoke)"""
    px = im.load(); rr = random.Random(seed)
    lumps = [(cx + rr.uniform(-r * .6, r * .6), cy + rr.uniform(-r * .4, r * .4), r * rr.uniform(.5, .8)) for _ in range(4)]
    for y in range(int(cy - r - 2), int(cy + r + 3)):
        for x in range(int(cx - r - 2), int(cx + r + 3)):
            if not (0 <= x < im.width and 0 <= y < im.height): continue
            v = max(max(0.0, 1 - math.hypot(x - lx, y - ly) / lr) for lx, ly, lr in lumps)
            v = min(1.0, v * 1.6) * dens
            if dith(v, x, y): px[x, y] = cols[0] if v > .66 else cols[1] if v > .4 else cols[2]

# ------------------------------------------------------------------ sprite sheets (state frames)
FIGHTER_ANGLES = list(range(-40, 41, 10))      # m3_fighter / m3_fighter_far frame i = angle -40 + 10 i
def fighter_frame(a):
    return max(0, min(8, round((a + 40) / 10)))

REAR_SPANS = [6, 8, 11]                        # m3_bomber_rear: frame 3*size + bank (0, 7, 14 deg)
REAR_BANKS = [0, 7, 14]                        # left bank; right bank = flip_h
REAR_ROLLS = [0, 10, 20, 30, 40]               # frames 9..13: left wing gone, rolling right
REAR_CANVAS = (32, 24)

def rear_frame(span_i, bank):
    b = abs(bank); bi = 0 if b < 3.5 else 1 if b < 10.5 else 2
    return 3 * span_i + bi, bank > 3.5        # (frame, flip_h)

SIGHT_ANGLES = list(range(-9, 10))             # m3_sight_horizon frame i = angle -9 + i
RING_RADII = [15, 14, 13, 12]                  # m3_sight_ring frame i = radius 15 - i
RC = (64, 15)                                  # sight ring centre

# ================================================================== PART 1: m3_takeoff (75)
P1_FRAMES, P1_LAUNCH, P1_WIDE, P1_TITLE = 75, 12, 20, 47
P1_TITLE_CX = 90
BIG_CANVAS = (56, 32)                          # m3_fighter_big*: fighter centre at (28, 16)
BIG_SC = 2.7
CAT_PLANE = (30, 10)                           # the big fighter's centre on the catapult
CAT_RAIL_END = 112
TROLLEY = (21, 16, 34, 17)                     # the catapult trolley at rest (x0, y0, x1, y1)
FAR_CANVAS = (16, 12)                          # m3_fighter_far: centre (8, 6)
FAR_SC = 0.6                                   # 10 px long: far away, next to the cruiser

def p1_dx(k):                                  # launch: the plane accelerates along the rail
    return 2 * k * k

def p1_far(k):
    """the small fighter in the wide shot, k = frame from the cut: (x, y, angle) or None"""
    if k >= 30: return None
    x = 40 + k * 3
    if k < 10: y = 12 + round(6 * math.sin(k / 10 * math.pi / 2)); a = 20 if k < 5 else 10
    else: y = 18 - round((k - 10) ** 1.55 * 0.62); a = 0 if k < 13 else -10 if k < 16 else -20
    if y < -5 or x > W + 6: return None
    return x, y, a

def p1_dots_dx(f):
    return -(f // 12)

# ================================================================== PART 2: m3_chase (75)
P2_FRAMES, P2_GOGGLES, P2_STICK, P2_DIVE, P2_TITLE = 75, 10, 21, 30, 51
P2_LOOK_DOWN = 6
HORIZON_STATES = 7                             # m3_pilot_horizon frame e: y 20 - 9 e/6, angle -14 e/6

def p2_horizon(e):
    t = e / (HORIZON_STATES - 1)
    return 20 - round(9 * t), -round(14 * t)

STICK_STATES = [0, 8, 16, 23]                  # m3_stick frames (degrees forward)
P2_STICK_SEQ = [0, 1, 2, 3, 3, 3, 3, 3, 3]     # stick frame per frame of the stick shot
SEA2_TOP = 29                                  # parallax sea: rows 29, 30, 31 (m7f_sea rows 21-23)
SEA2_BANDS = [(21, 1, 1), (22, 1, 2), (23, 1, 3)]   # (m7f_sea row, rows, px per frame)
FORM = [(47, 26, 0), (80, 27, 5), (113, 25, 11)]    # rear, middle, leader: centre x, y, bob phase (in trail,
                                               # 3 px apart, so the three read as three below the value)
BOMBER_CANVAS = (32, 10)                       # m3_bomber: centre (16, 6)

def p2_fighter(k):                             # k = frame from the cut to the dive
    if k <= 14:
        x = -14 + k * 2.0; y = -6 + 28 * math.sin(min(1, k / 14) * math.pi / 2); a = 38 - k * 2.7
    else:
        x = 14 + (k - 14) // 4; y = 22; a = 0
    return round(x), round(y), a

def p2_bob(f, ph):
    return 1 if ((f + ph) // 8) % 2 else 0

# ================================================================== PART 3: m3_sight (75)
P3_FRAMES, P3_GRIP, P3_TITLE, P3_FLASH = 75, 46, 46, (42, 43)
P3_TITLE_CX = 86
JINK = [(0, 26, -3, 0), (8, 18, -2, -14), (16, -16, 1, 14), (24, 10, -1, -10), (32, -5, 0, 8), (40, 0, 0, 0)]

def p3_jink(f):
    f = min(f, 40)
    for (f0, x0, y0, b0), (f1, x1, y1, b1) in zip(JINK, JINK[1:]):
        if f0 <= f <= f1:
            t = (f - f0) / (f1 - f0); t = t * t * (3 - 2 * t)
            return round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t), b0 + (b1 - b0) * t
    return 0, 0, 0

def p3_span_i(f):                              # the bomber grows in two steps: 6 -> 8 -> 11 half-span
    return 0 if f < 15 else 1 if f < 28 else 2

def p3_ring(f):
    return round(15 - min(f, 40) * 0.075)

def p3_cover(f):                               # m3_grip_cover frame: closed, half, open
    return 0 if f < 56 else 1 if f == 56 else 2

def p3_thumb(f):                               # m3_thumb frame: 0..7 reaching, 8 flick, 9 hover
    return min(7, max(0, f - P3_GRIP)) if f < 56 else 8 if f == 56 else 9

THUMB_TIPS = [(44, 9), (42, 9), (39, 9), (36, 9), (33, 9), (31, 9), (30, 9), (30, 9), (28, 3), (29, 5)]

# ================================================================== PART 4: m3_kill (88)
P4_FRAMES, P4_WIDE, P4_WHITE, P4_PASS, P4_TITLE = 88, 24, 42, 48, 56
P4_WING = 14                                   # the left wing breaks off

def p4_drop(k):
    return 0 if k < 16 else (k - 16) ** 2

def p4_roll(k):
    return 0 if k < P4_WING else min(40, (k - P4_WING) * 6)

def p4_fall(j):                                # j = 0..17 frames of the spiral down (from the cut)
    t = j / 17
    return 26 + 52 * t, -4 + 25 * t * t, 25 + 30 * t, math.cos(j * 0.9)

FALL_CANVAS = (36, 32)                         # m3_bomber_fall: centre (18, 16); frame i = p4_fall(2 i)
SPLASH_X = 78

def p4_pass(jj):                               # our fighter pulls up past the camera, jj = 0..7
    return -40 + jj * 24, 40 - jj * 8

TRAIL_FADE = 0.03
FIRE_CANVAS = (8, 8)                           # m3_engine_fire: the lower 8 x 8 of each m7_break_fire frame                              # smoke trail density lost per frame of age
