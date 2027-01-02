# Drafts for mode_6 (HYDROAC. SEARCH) shot made, idea 6A v3 (storyboard 2026-12-27).
# Writes one PNG per layer (and per frame for animated layers, <layer>_f<N>.png) into OUT;
# m8_build.lua turns them into .aseprite files (128x32, palette art/palette/wows_dmd.gpl).
#
#   m6_sonar_scope.aseprite  (16 frames, 40 ms = 25 FPS)
#     m6_scope             static: round scope at the left (centre 16,16; glass r 13, bezel to
#                          r 15.5), housing along the top to the right edge (y 0..17) with the
#                          readout window (x 34..121, y 1..16) and 4 unlit contact pips
#     m6_ping              16 frames: the ping ring, radius = frame + 1, two fading trails
#     m6_echo_1..4         16 frames: the echo ring around contact N, radius = frame + 1
#     m6_scope_contact_1..4  static: contact N on the glass
#     m6_scope_pip_1..4    static: contact pip N lit
#   m6_underwater.aseprite   (30 frames, 40 ms)
#     m6_underwater        static: dark water, surface, particles
#     m6_torpedoes(_red)   static: 3 torpedoes + bubble trails, revealed (aqua) / alert (red)
#     m6_sub(_red)         static: submarine side view, revealed (aqua) / alert (red)
#     m6_sonar_wave        30 frames: the wave arc from the sonar dome, radius 4 * frame - 4
#     m6_own_keel          static: own ship's keel with the sonar dome, top left
# Text (BRG / RNG, value) and the white flashes are Godot.
# usage: python m6_draw.py <out dir>
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from px import Canvas

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
W, H = 128, 32
# palette indices (art/palette/wows_dmd.gpl)
BLACK = 1
T0, T1, T15, T2, TPALE = 13, 14, 15, 16, 17          # sea teal ramp
S0, S1, S2, S3, S4 = 18, 19, 20, 21, 22              # steel blue ramp
RED, DGREEN, MINT, AQUA = 26, 35, 37, 38


def save(c, name):
    c.image().save(os.path.join(OUT, name + ".png"))


# ------------------------------------------------------------------ sonar scope
CX, CY, R = 16, 16, 13            # glass: pixels with dist <= 13 from the centre pixel
CONTACTS = [(-8, -5), (7, -7), (-5, 8), (9, 5)]       # offsets from the centre (storyboard)
PIPS_X = [80 + 6 * i for i in range(4)]               # pip i: x .. x+3, y 11..13


def d0(x, y):
    return math.hypot(x - CX, y - CY)


def scope():
    c = Canvas(W, H)
    # housing: a steel-grey panel from behind the bezel to the right edge
    c.rect(24, 0, 127, 17, 5)
    c.hline(24, 127, 0, 8)                            # lit top edge
    c.hline(24, 127, 17, 3); c.vline(127, 0, 17, 3)   # shadow bottom / right
    c.hline(24, 126, 1, 6)
    for x in range(30, 127, 12):                      # faint panel texture: vertical seams
        if not 33 <= x <= 122: c.vline(x, 2, 16, 4)
    # readout window, recessed: dark top/left lip, light bottom/right lip
    c.rect(34, 1, 121, 16, 3)
    c.hline(34, 121, 16, 7); c.vline(121, 1, 16, 7)
    c.rect(35, 2, 120, 15, BLACK)
    for i, x in enumerate(PIPS_X):                    # unlit pips: dark teal frames
        c.rect(x, 11, x + 3, 13, T0); c.rect(x + 1, 12, x + 2, 12, BLACK)
    # screws in the right strip, lit top-left
    for y in (3, 13):
        c.rect(124, y, 125, y + 1, 7); c.set(124, y, 10); c.set(125, y + 1, 3)
    # scope: bezel ring with top-left light, ticks every 30 degrees, black glass, grid
    for y in range(H):
        for x in range(0, 33):
            d = d0(x, y)
            if 13 < d <= 15.6:
                a = math.degrees(math.atan2(y - CY, x - CX))   # -180..180, 0 = right, 90 = down
                light = math.cos(math.radians(a + 135))        # 1 at top-left, -1 at bottom-right
                col = 9 if light > .55 else (7 if light > 0 else (5 if light > -.55 else 4))
                if d > 15: col = max(3, col - 2)               # outer edge darker
                if d <= 13.6: col = 3                          # inner lip, shadow on the glass
                c.set(x, y, col)
            elif d <= 13:
                c.set(x, y, BLACK)
    for a in range(0, 360, 30):                        # bearing ticks on the bezel
        x = round(CX + 14.5 * math.cos(math.radians(a))); y = round(CY + 14.5 * math.sin(math.radians(a)))
        c.set(x, y, 11 if a in (270, 180) else 10 if a in (210, 240) else 8)
    for rr, step in ((6, 30), (12, 15)):               # dotted range rings
        for a in range(0, 360, step):
            c.set(round(CX + rr * math.cos(math.radians(a))), round(CY + rr * math.sin(math.radians(a))), T0)
    for k in range(-R + 1, R, 2):                      # dotted cross
        c.set(CX + k, CY, T0); c.set(CX, CY + k, T0)
    c.set(CX, CY, T2)                                  # own position
    for x, y in ((9, 7), (8, 8), (7, 9)):              # faint glass reflection, top left
        c.set(x, y, 2)
    return c


def ring(c, cx, cy, r, col):
    """1 px circle of radius r around pixel (cx, cy), clipped to the glass."""
    if r < 0.5: return
    for y in range(H):
        for x in range(0, 33):
            if abs(math.hypot(x - cx, y - cy) - r) < 0.5 and d0(x, y) <= R:
                c.set(x, y, col)


def ping(k):
    c = Canvas(W, H); r = k + 1
    for rr, col in ((r - 6, T0), (r - 3, T1), (r, AQUA)):
        ring(c, CX, CY, rr, col)
    return c


def echo(i, k):
    c = Canvas(W, H); r = k + 1
    cx, cy = CX + CONTACTS[i][0], CY + CONTACTS[i][1]
    ring(c, cx, cy, r - 3, T0)
    ring(c, cx, cy, r, MINT if k < 4 else T15)
    return c


def contact(i):
    """A contact: 2x2 mint, the top-left pixel brighter, a dim dot above-left (afterglow)."""
    c = Canvas(W, H); x, y = CX + CONTACTS[i][0], CY + CONTACTS[i][1]
    c.rect(x, y, x + 1, y + 1, MINT); c.set(x, y, AQUA)
    c.set(x + 2, y + 1, DGREEN); c.set(x + 1, y + 2, DGREEN)
    return c


def pip(i):
    c = Canvas(W, H); x = PIPS_X[i]
    c.rect(x, 11, x + 3, 13, MINT); c.hline(x, x + 3, 11, AQUA); c.set(x + 3, 13, DGREEN)
    return c


save(scope(), "m6_scope")
for k in range(16):
    save(ping(k), f"m6_ping_f{k + 1}")
    for i in range(4):
        save(echo(i, k), f"m6_echo_{i + 1}_f{k + 1}")
for i in range(4):
    save(contact(i), f"m6_scope_contact_{i + 1}")
    save(pip(i), f"m6_scope_pip_{i + 1}")

# ------------------------------------------------------------------ underwater cross-section
DOME = (16, 5)                    # the sonar dome under the own keel: the wave starts here


def underwater():
    c = Canvas(W, H)
    c.rect(0, 2, 127, 31, BLACK)                       # real black: the water covers
    for x in range(W):                                 # surface: dark teal over a lit line
        c.set(x, 0, T0 if x % 7 else T1)
        c.set(x, 1, T1 if (x // 5) % 3 else T15)
    rnd = random.Random(6)                             # suspended particles, sparse, dim
    for _ in range(46):
        x, y = rnd.randrange(W), rnd.randrange(4, H)
        c.set(x, y, T0 if rnd.random() < .7 else S0)
    for x in range(W):                                 # a faint seabed ridge at the bottom
        h = 1 + int(.8 + .5 * math.sin(x / 9.0) + .3 * math.sin(x / 3.7))   # 1..2 px
        for y in range(H - h, H):
            c.set(x, y, S0 if y == H - h else (T0 if (x + y) % 2 else BLACK))
    return c


def keel():
    c = Canvas(W, H)
    bottom = lambda x: 4 if x <= 20 else (3 if x <= 26 else (2 if x <= 30 else (1 if x <= 33 else -1)))
    for x in range(0, 35):
        b = bottom(x)
        for y in range(0, b + 1):
            c.set(x, y, 6 if y == 0 else (5 if y < b else 3))
    for x in range(6, 34, 8):                          # plate seams
        for y in range(1, bottom(x)): c.set(x, y, 4)
    c.hline(3, 12, 3, 4)                               # bilge keel
    for x in range(2, 30, 4): c.set(x, 1, 7)           # rivet row
    for y in range(4, 8):                              # the sonar dome, a lit bulb under the keel
        for x in range(12, 21):
            if ((x + .5 - 16.5) / 4.2) ** 2 + ((y + .5 - 4.5) / 3.2) ** 2 <= 1:
                c.set(x, y, 8)
    c.set(13, 5, 10); c.set(14, 5, 10); c.set(14, 4, 11)  # highlight
    c.hline(14, 19, 7, 5); c.set(19, 6, 5); c.set(20, 5, 5)  # shadow
    return c


def sub_mask():
    """Submarine side view, bow to the left (towards the own ship). Returns (mask, shade) where
    shade gives the steel ramp step of each hull pixel (top lit)."""
    m = {}
    top, bot = 19, 26
    for x in range(64, 121):
        if x < 70:                                     # rounded bow
            t = (70 - x) / 6.0; hh = 3.5 * math.sqrt(max(0, 1 - t * t))
            y0, y1 = round(22.5 - hh), round(22.5 + hh) - 1
        elif x > 106:                                  # stern tapers to the screw
            t = (x - 106) / 14.0
            y0 = top + round(3 * t); y1 = bot - round(3 * t)
        else:
            y0, y1 = top, bot
        for y in range(y0, y1 + 1): m[(x, y)] = 1
    for y in range(18, 27): m[(122, y)] = 1            # rudder
    m[(121, 22)] = m[(121, 23)] = 1                    # screw shaft
    for x in range(115, 121): m[(x, 20)] = 1           # stern plane
    # sail (conning tower): sloped front, flat top, a step at the back
    for x in range(87, 101):
        y0 = 14 if x >= 90 else 14 + (90 - x)
        for y in range(y0, top): m[(x, y)] = 1
    for y in range(9, 14): m[(94, y)] = 1              # periscope shears
    for y in range(10, 14): m[(97, y)] = 1
    m[(95, 9)] = 1
    for x in range(73, 78): m[(x, 18)] = 1             # deck gun, barrel to the left
    m[(77, 17)] = m[(78, 18)] = 1
    for x in range(66, 70): m[(x, 21)] = 1             # bow plane
    # everything 2 px lower: the top middle (x 36..90, y 3..14) stays free for the value text
    return {(x, y + SUB_DY): 1 for (x, y) in m}


def outlined(mask, line, fill_fn):
    c = Canvas(W, H)
    for (x, y) in mask: c.set(x, y, fill_fn(x, y))
    for (x, y) in list(mask):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p = (x + dx, y + dy)
            if p not in mask: c.set(*p, line)
    return c


SUB_DY = 2
def sub(line):
    m = sub_mask()
    def fill(x, y0):
        y = y0 - SUB_DY; m0 = lambda xx, yy: (xx, yy + SUB_DY) in m
        if not m0(x, y - 1): return S3                 # lit top edge
        if y <= 15 and 87 <= x <= 100: return S2        # sail
        if y == 24 and 72 <= x <= 106 and x % 3 == 0: return BLACK   # limber holes
        if y == 22 and 70 <= x <= 108: return S2       # casing line
        if not m0(x, y + 1): return S0                 # dark keel
        return S1 if y >= 23 else S2
    c = outlined(m, line, fill)
    if line == AQUA:
        c.set(95, 15 + SUB_DY, T2)                     # a lit port on the sail
    return c


TORPS = [(44, 15), (52, 20), (39, 25)]                 # top-left of each torpedo body (start)


def torpedoes(line):
    m = {}
    for x0, y0 in TORPS:                               # 9 x 3: nose, body, tail, fins
        m[(x0, y0 + 1)] = 1
        for x in range(x0 + 1, x0 + 7):
            for y in range(y0, y0 + 3): m[(x, y)] = 1
        m[(x0 + 7, y0 + 1)] = 1
        m[(x0 + 8, y0)] = m[(x0 + 8, y0 + 2)] = 1
    def fill(x, y):
        for x0, y0 in TORPS:
            if x0 <= x <= x0 + 8 and y0 <= y <= y0 + 2:
                if x == x0: return S4
                if x >= x0 + 7: return S0
                return S3 if y == y0 else (S2 if y == y0 + 1 else S1)
        return S1
    c = outlined(m, line, fill)
    for x0, y0 in TORPS:                               # bubble trail behind each, thinning out
        for k, x in enumerate(range(x0 + 11, x0 + 26, 2)):
            if x < 62 and (k < 4 or k % 2 == 0):
                c.set(x, y0 + 1 + (k % 3 == 1) - (k % 3 == 2), T1 if k < 3 else T0)
    return c


def wave(f):
    c = Canvas(W, H); R0 = 4 * f - 4
    for k, col in ((6, T0), (3, T1), (0, AQUA)):
        r = R0 - k
        if r < 0.5: continue
        for y in range(2, H):
            for x in range(W):
                if abs(math.hypot(x - DOME[0], y - DOME[1]) - r) < 0.5: c.set(x, y, col)
    return c


save(underwater(), "m6_underwater")
save(keel(), "m6_own_keel")
save(sub(AQUA), "m6_sub"); save(sub(RED), "m6_sub_red")
save(torpedoes(AQUA), "m6_torpedoes"); save(torpedoes(RED), "m6_torpedoes_red")
for f in range(30):
    save(wave(f), f"m6_sonar_wave_f{f + 1}")
print("ok", len(os.listdir(OUT)), "png")
