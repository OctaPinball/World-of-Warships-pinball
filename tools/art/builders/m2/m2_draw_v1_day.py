# Draft layers for mode_2 (DEF. AA) shot made, variant A (storyboard 2026-12-27/28).
# Writes PNG layers to layers/<file>/<layer>.png or <layer>_f<N>.png; build_ase.sh turns them
# into art/<file>.aseprite. These are placeholders for the user to redraw in Aseprite.
#   python m2_draw.py <repo>
import math, os, sys
from PIL import Image, ImageDraw

REPO = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 128, 32
SEA_TOP = 24

K = (0, 0, 0, 255); WHITE = (255, 255, 255, 255); T = (0, 0, 0, 0)
G1, G2, G3, G4, G5, G6, G7, G8, G9, G10 = [(v, v, v, 255) for v in (36, 53, 71, 89, 107, 127, 147, 168, 187, 214)]
SEA_D, SEA, SEA_L, SEA_LL, SKY = (20, 100, 104, 255), (37, 160, 160, 255), (26, 183, 183, 255), (37, 202, 202, 255), (169, 209, 218, 255)
ST0, ST1, ST2, ST3, ST4 = (59, 85, 94, 255), (72, 102, 113, 255), (93, 131, 147, 255), (137, 177, 179, 255), (212, 232, 236, 255)
BROWN, DRED, RED2, RED, ORANGE_D, ORANGE, AMBER, YELLOW, YELLOW_L, CREAM = (
    (112, 41, 20, 255), (152, 0, 0, 255), (194, 0, 0, 255), (255, 37, 0, 255), (255, 90, 0, 255),
    (255, 132, 0, 255), (251, 169, 7, 255), (255, 204, 0, 255), (255, 255, 0, 255), (254, 221, 169, 255))
BRASS_D, BRASS = (155, 97, 21, 255), (200, 160, 64, 255)

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
def dith(v, x, y):
    return v * 16 > BAYER[y & 3][x & 3] + 0.5

def save(img, file, layer, frame=None):
    d = os.path.join(HERE, "layers", file); os.makedirs(d, exist_ok=True)
    img.save(os.path.join(d, f"{layer}.png" if frame is None else f"{layer}_f{frame}.png"))

def setpx(im, x, y, c):
    if 0 <= x < im.width and 0 <= y < im.height: im.putpixel((int(x), int(y)), c)

# ------------------------------------------------------------------ planes (tight canvases)
def xf(pts, cx, cy, sc, ang):
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return [(round(cx + (x * c - y * s) * sc), round(cy + (x * s + y * c) * sc)) for x, y in pts]

# mode_3's shared enemy bomber (make_m3.py BOMBER), side view, nose right
BOMBER = [
    ('fin', [(-12, -1), (-11.2, -5), (-9.2, -5), (-8, -1.5)]),
    ('body', [(-12, -1), (-6, -2), (8, -2.2), (11, -1.2), (12.2, 0), (11, 1.6), (-6, 1.6), (-12, 0.2)]),
    ('belly', [(-12, 0.2), (-6, 1.6), (11, 1.6), (12.2, 0.4), (-6, 0.6)]),
    ('glass', [(9, -1.8), (12.2, 0), (9.5, 0.6)]),
    ('glass', [(3.5, -2.1), (4.6, -3.2), (6.8, -3.2), (7.8, -2.1)]),
    ('engine', [(0, -0.6), (6, -0.6), (7.2, 0.3), (6, 1.8), (0, 1.4)]),
]
TORPEDO = [('torp', [(-3, 2.2), (6, 2.2), (6, 3.4), (-3, 3.4)])]
GEAR = [('gear', [(3, 1.6), (3, 4)]), ('gear', [(6, 1.6), (6, 4)])]
ENGINE2 = [('engine', [(-6, -0.4), (-1, -0.4), (0, 0.3), (-1, 1.7), (-6, 1.5)])]
COLS = {
    'dark':  {'fin': G3, 'body': G2, 'belly': K, 'glass': ST2, 'engine': G4, 'torp': G4, 'gear': G3},
    'night': {'fin': G5, 'body': G4, 'belly': G3, 'glass': ST2, 'engine': G3, 'torp': G5, 'gear': G4},
    'lit':   {'fin': G10, 'body': WHITE, 'belly': G10, 'glass': SKY, 'engine': G8, 'torp': G9, 'gear': G9},
}
ANGLES = [0, 30, 60, 85]          # the falling poses: level, nose down 30 / 60 / 85 degrees

def plane(shape, sc, size, cols, ang):
    im = Image.new('RGBA', (size, size), T)
    d = ImageDraw.Draw(im)
    c = size / 2 - 0.5
    for part, pts in shape:
        p = xf(pts, c, c, sc, ang)
        if len(p) == 2: d.line(p, fill=COLS[cols][part])
        else: d.polygon(p, fill=COLS[cols][part])
    return im

for name, shape, sc, size, variants in (
        ('m2_torpedo_bomber', BOMBER + TORPEDO, 0.55, 16, [('m2_torpedo_bomber', 'dark')]),
        ('m2_dive_bomber', BOMBER + GEAR, 0.5, 16, [('m2_dive_bomber', 'dark')]),
        ('m2_heavy_bomber', BOMBER + ENGINE2, 0.75, 20, [('m2_heavy_bomber', 'night'), ('m2_heavy_bomber_lit', 'lit')])):
    for layer, cols in variants:
        for i, a in enumerate(ANGLES):
            save(plane(shape, sc, size, cols, a), name, layer, i + 1)

# ------------------------------------------------------------------ skies (rows 0..23)
SKIES = {
    'dawn':  [(0, 3, ST0, ST1, 0.0), (4, 8, ST0, ST1, 0.5), (9, 14, ST1, ST2, 0.4), (15, 18, ST2, CREAM, 0.25),
              (19, 21, ST2, AMBER, 0.5), (22, 23, AMBER, CREAM, 0.5)],
    'day':   [(0, 5, ST1, ST2, 0.5), (6, 12, ST2, ST3, 0.25), (13, 18, ST2, ST3, 0.6), (19, 23, ST3, SKY, 0.5)],
    'dusk':  [(0, 5, K, ST0, 0.5), (6, 10, ST0, BROWN, 0.4), (11, 15, BROWN, DRED, 0.5), (16, 19, DRED, RED2, 0.5),
              (20, 21, RED2, ORANGE, 0.5), (22, 23, ORANGE, AMBER, 0.5)],
    'night': [(0, 20, K, K, 0.0), (21, 23, K, ST0, 0.25)],
}
STARS = [(5, 2), (19, 6), (33, 1), (47, 9), (61, 3), (78, 7), (92, 2), (104, 11), (117, 5), (124, 1), (12, 13), (70, 12), (86, 15)]
for kind, bands in SKIES.items():
    im = Image.new('RGBA', (W, H), T)
    for a, b, ca, cb, v in bands:
        for y in range(a, b + 1):
            for x in range(W):
                im.putpixel((x, y), cb if dith(v, x, y) else ca)
    if kind == 'night':
        for i, (x, y) in enumerate(STARS): im.putpixel((x, y), G6 if i % 3 else G9)
    save(im, 'm2_skies', f'm2_sky_{kind}')

# ------------------------------------------------------------------ seas (rows 24..31, tiles horizontally)
SEA_IMG = Image.open(os.path.join(REPO, 'images', 'm7f_sea.png')).convert('RGBA')
SEA_MAP = {
    'dawn':  {SEA: SEA_D, SEA_L: SEA, SEA_LL: AMBER},
    'day':   {},
    'dusk':  {SEA: SEA_D, SEA_L: SEA_D, SEA_LL: ORANGE},
    'night': {SEA: SEA_D, SEA_L: SEA_D, SEA_LL: SEA, SEA_D: K},
}
for kind, mp in SEA_MAP.items():
    im = Image.new('RGBA', (W, H), T)
    band = SEA_IMG.crop((0, 21, 128, 32))
    for r in range(H - SEA_TOP):
        for x in range(W):
            p = band.getpixel((x, r))
            im.putpixel((x, SEA_TOP + r), mp.get(p, p) if p[3] else (SEA_D if kind != 'night' else K))
    save(im, 'm2_sea', f'm2_sea_{kind}')

# ------------------------------------------------------------------ our cruiser (full canvas, bow right)
# AA mount muzzles (also in scripts/m2_air_defense.gd): (10,18) (27,16) (57,12) (70,17)
MOUNTS = [(10, 18), (27, 16), (57, 12), (70, 17)]
LIGHTS = [(41, 11), (52, 10)]
def ship(night):
    im = Image.new('RGBA', (W, H), T); d = ImageDraw.Draw(im)
    hull, top, dark, belt = (G4, G5, G2, G3) if night else (G6, G8, G4, G5)
    d.polygon([(1, 22), (66, 22), (75, 20), (78, 20), (74, 27), (4, 27)], fill=hull)
    d.line([(4, 25), (73, 25)], fill=belt)                                     # armour belt
    d.line([(1, 22), (66, 22), (75, 20), (78, 20)], fill=top)                  # deck edge
    d.line([(4, 27), (74, 27)], fill=DRED if night else RED2)                  # waterline
    for x in range(8, 66, 6): setpx(im, x, 23, dark)                           # portholes
    d.rectangle([28, 17, 53, 21], fill=top); d.line([(28, 21), (53, 21)], fill=hull)
    d.rectangle([44, 13, 53, 17], fill=top)                                    # bridge
    d.line([(46, 14), (52, 14)], fill=dark)
    d.rectangle([34, 12, 40, 17], fill=hull); d.line([(34, 12), (40, 12)], fill=K)   # funnel
    d.line([(49, 13), (49, 6)], fill=dark); d.line([(46, 8), (52, 8)], fill=dark)    # mast
    d.line([(31, 17), (31, 10)], fill=dark); d.line([(29, 12), (33, 12)], fill=dark)
    for x0, flip in ((56, 1), (16, -1)):                                       # main turrets
        d.rectangle([x0, 19, x0 + 7, 21], fill=top); d.line([(x0, 21), (x0 + 7, 21)], fill=hull)
        bx = x0 + 7 if flip > 0 else x0
        d.line([(bx, 20), (bx + 5 * flip, 20)], fill=top)
    for mx, my in MOUNTS:                                                      # twin AA mounts
        d.rectangle([mx - 3, my + 2, mx - 1, my + 3], fill=dark)
        d.line([(mx - 2, my + 1), (mx, my - 1)], fill=top)
        d.line([(mx - 1, my + 2), (mx + 1, my)], fill=top)
    for lx, ly in LIGHTS:                                                      # searchlights
        d.rectangle([lx - 1, ly, lx + 1, ly + 1], fill=top); setpx(im, lx + 1, ly, ST4 if night else G9)
    return im
save(ship(False), 'm2_ship', 'm2_ship')
save(ship(True), 'm2_ship', 'm2_ship_night')

# ------------------------------------------------------------------ flak burst (13x9, 16 frames at 25 FPS)
# frame 0: white burst; 1-2 orange core + growing puff; then the black puff drifts right and fades.
def flak(k, puff):
    im = Image.new('RGBA', (13, 9), T)
    x, y = 4, 4
    if k == 0:
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                if abs(dx) + abs(dy) <= 2: setpx(im, x + dx, y + dy, WHITE)
        return im
    r = min(3, 1 + k // 2)
    v = 1.0 if k < 6 else max(0.0, 1.0 - (k - 6) / 10)
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r + 1 and dith(v, x + dx + k // 4, y + dy):
                setpx(im, x + dx + k // 4, y + dy, puff)
    if k < 3:
        setpx(im, x, y, ORANGE if k == 1 else ORANGE_D); setpx(im, x + 1, y, YELLOW if k == 1 else ORANGE)
    return im
for k in range(16):
    save(flak(k, G2), 'm2_flak', 'm2_flak', k + 1)
    save(flak(k, G4), 'm2_flak', 'm2_flak_night', k + 1)

# ------------------------------------------------------------------ final close-up: behind the twin AA gun
# 20 frames (0.8 s at 25 FPS): barrels high 0-7, mid 8-11, low 12-19 (Godot switches the layers);
# m2_gun_fx = muzzle smoke + falling casings, drawn for the barrel position of each frame.
def barrel_end(low, i):
    return 118, 2 + (0, 6)[i] + low * 4

def barrels(low):
    im = Image.new('RGBA', (W, H), T); d = ImageDraw.Draw(im)
    for i, oy in enumerate((0, 6)):
        x0, y0 = 30, 26 + oy
        x1, y1 = barrel_end(low, i)
        for w_ in range(3):
            d.line([(x0, y0 + w_), (x1, y1 + w_)], fill=(G6, G5, G3)[w_])
        d.rectangle([x1 - 2, y1 - 1, x1 + 1, y1 + 3], fill=G4)
    return im
for low, nm in ((0, 'high'), (1, 'mid'), (2, 'low')):
    save(barrels(low), 'm2_gunner', f'm2_gun_barrels_{nm}')
im = Image.new('RGBA', (W, H), T); d = ImageDraw.Draw(im)
d.polygon([(40, 31), (46, 16), (60, 14), (66, 31)], fill=G2); d.line([(46, 16), (60, 14)], fill=G4)    # shield
d.polygon([(0, 31), (0, 14), (6, 9), (16, 8), (24, 12), (30, 20), (34, 31)], fill=K)                 # helmet + shoulder
d.line([(6, 9), (16, 8), (24, 12)], fill=G3); d.line([(1, 14), (6, 10)], fill=G3)
save(im, 'm2_gunner', 'm2_gunner')
for f in range(20):
    im = Image.new('RGBA', (W, H), T)
    low = 0 if f < 8 else (1 if f < 12 else 2)
    for i in range(2):
        x1, y1 = barrel_end(low, i)
        for j in range(6):
            sx = x1 + 2 + j // 2 + ((f + j) % 3 == 0)
            sy = y1 - 1 - j - (f // 3) % 2
            if dith(0.7 - j * 0.1, sx, sy): setpx(im, sx, sy, G5)
    for j in range(3):
        t = f - j * 5
        if t >= 0:
            setpx(im, 52 + j * 3, 18 + t * 2, BRASS); setpx(im, 53 + j * 3, 18 + t * 2, BRASS_D)
    save(im, 'm2_gunner', 'm2_gun_fx', f + 1)

# ------------------------------------------------------------------ final wide: searchlights swing up into a V
# 12 frames (0.48 s); the last one is held. Beam origins on match_ship placed at (28,19).
def beams(k):
    im = Image.new('RGBA', (W, H), T)
    for (lx, ly), a0, a1 in (((53, 22), -150, -70), ((72, 22), -30, -110)):
        a = a0 + (a1 - a0) * min(1, k / 11)
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        for r in range(2, 50):
            wdt = 1 + r / 10
            for o in range(-int(wdt), int(wdt) + 1):
                x = round(lx + c * r - s * o); y = round(ly + s * r + c * o)
                if 0 <= x < W and 0 <= y < 28 and dith(0.45 if abs(o) < 1 else 0.2, x, y):
                    im.putpixel((x, y), ST4 if abs(o) < 1 else ST2)
    return im
for k in range(12):
    save(beams(k), 'm2_final_beams', 'm2_final_beams', k + 1)
print("layers written to", os.path.join(HERE, "layers"))
