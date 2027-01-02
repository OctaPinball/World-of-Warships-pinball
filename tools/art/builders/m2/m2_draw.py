# Draft layers for mode_2 (DEF. AA) shot made, variant A (storyboard 2026-12-27/28).
# 2026-12-28 evening: night only (the day skies did not work on the PIN2DMD). The 4 waves escalate
# by light source: dusk strip, moonlight, searchlights, flares + burning sea. Colours are the
# panel-safe palette (tools/art/panel_palette.py); save() also maps any old palette colour (the
# gunner / beams code below still names them) through panel_palette.recolour().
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

sys.path.insert(0, os.path.join(REPO, 'tools', 'art'))
import panel_palette

def save(img, file, layer, frame=None):
    img = img.convert('RGBA')
    img.putdata([p if p[3] == 0 else panel_palette.recolour(p) + (255,) for p in img.getdata()])
    d = os.path.join(HERE, "layers", file); os.makedirs(d, exist_ok=True)
    img.save(os.path.join(d, f"{layer}.png" if frame is None else f"{layer}_f{frame}.png"))

def setpx(im, x, y, c):
    if 0 <= x < im.width and 0 <= y < im.height: im.putpixel((int(x), int(y)), c)

# ------------------------------------------------------------------ the panel-safe palette
def c(r, g, b): return (r, g, b, 255)
N, GD, GMD, GM, GL = c(40, 40, 40), c(110, 110, 110), c(135, 135, 135), c(160, 160, 160), c(200, 200, 200)
P_SEA_DEEP, P_SEA_DARK, P_SEA, P_SEA_L = c(0, 110, 120), c(0, 135, 145), c(0, 165, 175), c(0, 210, 220)
P_ST_D, P_ST, P_ST_L, P_ST_H = c(60, 110, 135), c(100, 140, 170), c(140, 180, 210), c(190, 220, 240)
P_EMBER, P_RED_D, P_RED, P_RED_B = c(135, 40, 0), c(160, 0, 0), c(210, 0, 0), c(255, 0, 0)
P_RED_OR, P_ORANGE, P_AMBER, P_YELLOW = c(255, 130, 0), c(255, 170, 0), c(255, 210, 0), c(255, 255, 0)
P_SKYBLUE = c(0, 170, 255)

# ------------------------------------------------------------------ planes (tight canvases)
def xf(pts, cx, cy, sc, ang):
    co, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return [(round(cx + (x * co - y * s) * sc), round(cy + (x * s + y * co) * sc)) for x, y in pts]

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
# Light per wave, on black: the plane body is a grey (or steel) at least 2 palette steps above
# black, and the light source puts a rim on the edge that faces it (top = from above, the moon /
# flares / searchlights; bottom = from below, the sunset strip / the burning sea). The glass keeps
# its colour.
COLS = {
    'night': ({'fin': GMD, 'body': GM, 'belly': GD, 'glass': P_ST_L, 'engine': GMD, 'torp': GL, 'gear': GMD},
              GL, None),                                  # wave 3, outside the beams
    'lit':   ({'fin': GL, 'body': WHITE, 'belly': GL, 'glass': P_SKYBLUE, 'engine': GM, 'torp': GL, 'gear': GL},
              None, None),                                # wave 3, caught by a searchlight
    'dusk':  ({'fin': GD, 'body': GMD, 'belly': GD, 'glass': P_AMBER, 'engine': GD, 'torp': GM, 'gear': GD},
              None, P_ORANGE),                            # wave 1, the sunset strip below
    'moon':  ({'fin': P_ST_D, 'body': P_ST, 'belly': P_ST_D, 'glass': P_ST_H, 'engine': P_ST_D, 'torp': P_ST_L, 'gear': P_ST_D},
              WHITE, None),                               # wave 2, the moon above
    # wave 4 (user's pick 2027-01-01, "4B"): a grey plane whose belly the burning sea lights; the
    # script flickers between the two (red-orange / orange), so it reads as firelight, not an outline
    'fire':  ({'fin': GMD, 'body': GM, 'belly': GD, 'glass': P_ST_L, 'engine': GMD, 'torp': GL, 'gear': GMD},
              None, P_RED_OR),
    'fire2': ({'fin': GMD, 'body': GM, 'belly': GD, 'glass': P_ST_L, 'engine': GMD, 'torp': GL, 'gear': GMD},
              None, P_ORANGE),
}
ANGLES = [0, 30, 60, 85]          # the falling poses: level, nose down 30 / 60 / 85 degrees

def plane(shape, sc, size, cols, ang):
    fill, top, bottom = COLS[cols]
    im = Image.new('RGBA', (size, size), T); d = ImageDraw.Draw(im)
    glass = Image.new('L', (size, size), 0); g = ImageDraw.Draw(glass)
    cc = size / 2 - 0.5
    for part, pts in shape:
        p = xf(pts, cc, cc, sc, ang)
        if len(p) == 2: d.line(p, fill=fill[part])
        else: d.polygon(p, fill=fill[part])
        if part == 'glass': (g.line if len(p) == 2 else g.polygon)(p, fill=255)
    out = im.copy()
    for y in range(size):
        for x in range(size):
            if im.getpixel((x, y))[3] == 0 or glass.getpixel((x, y)): continue
            up = y == 0 or im.getpixel((x, y - 1))[3] == 0
            down = y == size - 1 or im.getpixel((x, y + 1))[3] == 0
            if bottom and down: out.putpixel((x, y), bottom)
            elif top and up: out.putpixel((x, y), top)
    return out

for name, shape, sc, size, variants in (
        ('m2_torpedo_bomber', BOMBER + TORPEDO, 0.55, 16,
         [('m2_torpedo_bomber', 'night'), ('m2_torpedo_bomber_dusk', 'dusk'), ('m2_torpedo_bomber_lit', 'lit')]),
        ('m2_dive_bomber', BOMBER + GEAR, 0.5, 16,
         [('m2_dive_bomber', 'night'), ('m2_dive_bomber_moon', 'moon'), ('m2_dive_bomber_lit', 'lit')]),
        ('m2_heavy_bomber', BOMBER + ENGINE2, 0.75, 20, [('m2_heavy_bomber', 'fire'), ('m2_heavy_bomber_glow', 'fire2'), ('m2_heavy_bomber_lit', 'lit')])):
    for layer, cols in variants:
        for i, a in enumerate(ANGLES):
            save(plane(shape, sc, size, cols, a), name, layer, i + 1)

# ------------------------------------------------------------------ skies (rows 0..23), all night
# The ship (rows 12..27, x 1..78) and the HUD panel (x 80.., rows 19..) hide most of the horizon,
# so the horizon glows reach up to row 19-20.
def band(im, a, b, ca, cb, v):
    for y in range(a, b + 1):
        for x in range(W):
            im.putpixel((x, y), cb if dith(v, x, y) else ca)

STARS = [(5, 2), (19, 6), (33, 1), (47, 9), (61, 3), (78, 7), (92, 2), (104, 11), (117, 5), (124, 1), (12, 13), (70, 12), (86, 15)]
MOON = (16, 6)                    # also in scripts/m2_air_defense.gd (the moon path on the sea)
def sky(kind):
    im = Image.new('RGBA', (W, H), T)
    band(im, 0, 23, K, K, 0)
    if kind == 'dusk':            # wave 1: the last of the sunset on the horizon (rows 19-21 show above the deck)
        band(im, 19, 19, P_RED_D, P_RED, 0.5)
        band(im, 20, 20, P_RED, P_RED_OR, 0.5)
        band(im, 21, 21, P_RED_OR, P_ORANGE, 0.5)
        band(im, 22, 23, P_ORANGE, P_AMBER, 0.5)
        stars = STARS[::4]
    elif kind == 'moon':          # wave 2: the moon, upper left
        stars = [s for s in STARS if abs(s[0] - MOON[0]) > 7]
    elif kind == 'night':         # wave 3 (searchlights) and the finale: stars, a faint horizon
        band(im, 21, 23, K, P_ST_D, 0.25)
        stars = STARS
    else:                         # wave 4: the burning sea lights the smoke on the horizon
        band(im, 19, 19, K, P_EMBER, 0.2)
        band(im, 20, 20, K, P_EMBER, 0.45)
        band(im, 21, 21, P_EMBER, P_RED_D, 0.5)
        band(im, 22, 22, P_RED_D, P_RED, 0.25)
        band(im, 23, 23, P_RED_D, P_RED, 0.6)
        stars = STARS[1::3]
    if kind in ('dusk', 'fire'):
        # The glow is on the left (the sun set / the fires burn behind the stern) and dies out
        # before the HUD texts at x 80.. (no panel behind them since 2027-01-01).
        for x in range(70, W):
            for y in range(0, 24):
                if x >= 80 or y < 19 + (x - 70) * 5 // 9:
                    im.putpixel((x, y), K)
    for i, (x, y) in enumerate(stars):
        im.putpixel((x, y), GD if i % 3 else GL)
    if kind == 'moon':
        mx, my = MOON
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                if dx * dx + dy * dy <= 16.5: im.putpixel((mx + dx, my + dy), WHITE)
        for dx, dy in ((-1, -1), (1, 1), (2, -1), (-2, 2)):      # craters
            im.putpixel((mx + dx, my + dy), GL)
    return im
for kind in ('dusk', 'moon', 'night', 'fire'):
    save(sky(kind), 'm2_skies', f'm2_sky_{kind}')

# ------------------------------------------------------------------ seas (rows 24..31, tiles horizontally)
# Black water. m7f_sea's band gives the pattern: its dark troughs become dim wave dashes (sea deep),
# its crest line (row 24) and the start of the dashes near the horizon take the colour of the light.
SEA_IMG = Image.open(os.path.join(REPO, 'images', 'm7f_sea.png')).convert('RGBA')
SEA_LIGHT = {'dusk': P_RED_OR, 'moon': P_ST_L, 'night': P_SEA, 'fire': P_RED_D}
for kind, light in SEA_LIGHT.items():
    im = Image.new('RGBA', (W, H), T)
    strip = SEA_IMG.crop((0, 21, 128, 32))
    for r in range(H - SEA_TOP):
        for x in range(W):
            p = strip.getpixel((x, r))[:3]
            if r == 0:
                col = light if p == P_SEA_L[:3] else P_SEA_DEEP
            elif p == P_SEA_DEEP[:3]:
                start = strip.getpixel(((x - 2) % W, r))[:3] != P_SEA_DEEP[:3]
                col = light if (start and r <= 3) else P_SEA_DEEP
            else:
                col = K
            im.putpixel((x, SEA_TOP + r), col)
    save(im, 'm2_sea', f'm2_sea_{kind}')

# ------------------------------------------------------------------ our cruiser (full canvas, bow right)
# Night only: a grey hull 2+ palette steps above black, light deck edges, lit portholes.
# AA mount muzzles (also in scripts/m2_air_defense.gd): (10,18) (27,16) (57,12) (70,17)
MOUNTS = [(10, 18), (27, 16), (57, 12), (70, 17)]
LIGHTS = [(41, 11), (52, 10)]
def ship():
    im = Image.new('RGBA', (W, H), T); d = ImageDraw.Draw(im)
    hull, top, upper, dark, belt = GMD, GL, GM, N, GD
    d.polygon([(1, 22), (66, 22), (75, 20), (78, 20), (74, 27), (4, 27)], fill=hull)
    d.line([(4, 25), (73, 25)], fill=belt)                                     # armour belt
    d.line([(1, 22), (66, 22), (75, 20), (78, 20)], fill=top)                  # deck edge
    d.line([(4, 27), (74, 27)], fill=P_RED)                                    # waterline
    for x in range(8, 66, 6): setpx(im, x, 23, P_AMBER)                        # lit portholes
    d.rectangle([28, 17, 53, 21], fill=upper); d.line([(28, 17), (53, 17)], fill=top)
    d.line([(28, 21), (53, 21)], fill=hull)
    d.rectangle([44, 13, 53, 17], fill=upper); d.line([(44, 13), (53, 13)], fill=top)   # bridge
    d.line([(46, 15), (52, 15)], fill=P_AMBER)                                 # bridge windows
    d.rectangle([34, 12, 40, 17], fill=hull); d.line([(34, 12), (40, 12)], fill=K)   # funnel
    d.line([(35, 13), (39, 13)], fill=belt)
    d.line([(49, 12), (49, 6)], fill=GM); d.line([(46, 8), (52, 8)], fill=GM)  # masts
    d.line([(31, 16), (31, 10)], fill=GM); d.line([(29, 12), (33, 12)], fill=GM)
    setpx(im, 49, 5, P_RED_B)                                                  # masthead light
    for x0, flip in ((56, 1), (16, -1)):                                       # main turrets
        d.rectangle([x0, 19, x0 + 7, 21], fill=upper); d.line([(x0, 19), (x0 + 7, 19)], fill=top)
        bx = x0 + 7 if flip > 0 else x0
        d.line([(bx, 20), (bx + 5 * flip, 20)], fill=top)
    for mx, my in MOUNTS:                                                      # twin AA mounts
        d.rectangle([mx - 3, my + 2, mx - 1, my + 3], fill=belt)
        d.line([(mx - 2, my + 1), (mx, my - 1)], fill=top)
        d.line([(mx - 1, my + 2), (mx + 1, my)], fill=top)
    for lx, ly in LIGHTS:                                                      # searchlights
        d.rectangle([lx - 1, ly, lx + 1, ly + 1], fill=upper); setpx(im, lx + 1, ly, WHITE)
    del dark
    return im
save(ship(), 'm2_ship', 'm2_ship')

# ------------------------------------------------------------------ flak burst (13x9, 16 frames at 25 FPS)
# frame 0: white burst; 1-2 orange core + growing puff; then the grey puff drifts right and fades.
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
        setpx(im, x, y, P_ORANGE if k == 1 else P_RED_OR); setpx(im, x + 1, y, P_YELLOW if k == 1 else P_ORANGE)
    return im
for k in range(16):
    save(flak(k, GMD), 'm2_flak', 'm2_flak', k + 1)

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
