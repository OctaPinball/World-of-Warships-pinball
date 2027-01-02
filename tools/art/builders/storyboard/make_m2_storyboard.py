# Storyboard placeholder frames for the reworked mode_2 (DEF. AA) shot made scene, variant A:
# side view, full sky, a persistent formation of 5 bombers, 4 waves = 20 hits, every jet bumper
# hit shoots down the next living plane from one of 4 AA mounts (round robin).
#   m2_kill  : the first hit of a wave: the slide appears, one kill (1.6 s)
#   m2_burst : 4 hits within 0.6 s, 4 planes fall together (2.0 s)
#   m2_wave  : the last plane of wave 2: WAVE 2/4 DOWN, the sky cuts to dusk, wave 3 flies in (2.0 s)
#   m2_night : wave 4 at night, searchlights, glowing tracers, 2 kills (2.4 s)
#   m2_final : the 20th kill, gunner close-up, wide shot RAID REPELLED (4.0 s)
# Every frame is one 25 FPS frame (40 ms), so the animatic GIF is the real timing.
# Usage: python make_m2.py <repo> <outdir>
import sys, os, math, random
from PIL import Image, ImageDraw, ImageFont

REPO, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
W, H, S, FPS = 128, 32, 4, 25
IMG = lambda n: os.path.join(REPO, 'images', n)
big = ImageFont.truetype(os.path.join(REPO, 'fonts', 'Quadrit.ttf'), 10)          # font_10_b
small = ImageFont.truetype(os.path.join(REPO, 'fonts', 'smallest_pixel-7.ttf'), 10)  # font_5px

# palette (art/palette/wows_dmd.gpl)
K = (0, 0, 0, 255); WHITE = (255, 255, 255, 255)
G1, G2, G3, G4, G5, G6, G7, G8, G9, G10 = [(v, v, v, 255) for v in (36, 53, 71, 89, 107, 127, 147, 168, 187, 214)]
SEA_D, SEA, SEA_L, SEA_LL, SKY = (20, 100, 104, 255), (37, 160, 160, 255), (26, 183, 183, 255), (37, 202, 202, 255), (169, 209, 218, 255)
ST0, ST1, ST2, ST3, ST4 = (59, 85, 94, 255), (72, 102, 113, 255), (93, 131, 147, 255), (137, 177, 179, 255), (212, 232, 236, 255)
BROWN, DRED, RED2, RED, ORANGE_D, ORANGE, AMBER, YELLOW, YELLOW_L, CREAM = (
    (112, 41, 20, 255), (152, 0, 0, 255), (194, 0, 0, 255), (255, 37, 0, 255), (255, 90, 0, 255),
    (255, 132, 0, 255), (251, 169, 7, 255), (255, 204, 0, 255), (255, 255, 0, 255), (254, 221, 169, 255))
BRASS_D, BRASS = (155, 97, 21, 255), (200, 160, 64, 255)
BLUE_L = (0, 174, 239, 255)
VALUE = '20,000,000'                          # placeholder: m2value = JetValue x 4 x entry_modification (2M..20M)
SEA_TOP = 24                                  # sea surface row

def new():
    return Image.new('RGBA', (W, H), K)

def blink(f, f0):                             # 0.12 s on / 0.12 s off from its first frame
    return ((f - f0) // 3) % 2 == 0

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

def slide_x(f, f0, cx):                       # slides in from the right, 1 px overshoot
    return cx + [96, 48, 16, -1, 0][min(f - f0, 4)]

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
def dith(v, x, y):
    return v * 16 > BAYER[y & 3][x & 3] + 0.5

def shake(im, dx, dy):
    out = new(); out.paste(im, (dx, dy)); return out

def put(im, src, x, y):
    im.paste(src, (x, y), src)

def setpx(im, x, y, c):
    if 0 <= x < W and 0 <= y < H: im.putpixel((int(x), int(y)), c)

# ------------------------------------------------------------------------------------------
# skies: one per wave (time of day), dithered bands of palette colours
# ------------------------------------------------------------------------------------------
# (row0, row1, colour_a, colour_b, coverage of b) bands, top to bottom
SKIES = {
    'dawn':  [(0, 3, ST0, ST1, 0.0), (4, 8, ST0, ST1, 0.5), (9, 14, ST1, ST2, 0.4), (15, 18, ST2, CREAM, 0.25),
              (19, 21, ST2, AMBER, 0.5), (22, 23, AMBER, CREAM, 0.5)],
    'day':   [(0, 5, ST1, ST2, 0.5), (6, 12, ST2, ST3, 0.25), (13, 18, ST2, ST3, 0.6), (19, 23, ST3, SKY, 0.5)],
    'dusk':  [(0, 5, K, ST0, 0.5), (6, 10, ST0, BROWN, 0.4), (11, 15, BROWN, DRED, 0.5), (16, 19, DRED, RED2, 0.5),
              (20, 21, RED2, ORANGE, 0.5), (22, 23, ORANGE, AMBER, 0.5)],
    'night': [(0, 20, K, K, 0.0), (21, 23, K, ST0, 0.25)],
}
STARS = [(5, 2), (19, 6), (33, 1), (47, 9), (61, 3), (78, 7), (92, 2), (104, 11), (117, 5), (124, 1), (12, 13), (70, 12), (86, 15)]
def sky(im, kind, f=0):
    for a, b, ca, cb, v in SKIES[kind]:
        for y in range(a, b + 1):
            for x in range(W):
                im.putpixel((x, y), cb if dith(v, x, y) else ca)
    if kind == 'night':
        for i, (x, y) in enumerate(STARS):
            if (f // 6 + i) % 7: setpx(im, x, y, G6 if i % 3 else G9)

SEA_IMG = Image.open(IMG('m7f_sea.png')).convert('RGBA')       # sea surface on row 21
SEA_MAP = {
    'dawn':  {SEA: SEA_D, SEA_L: SEA, SEA_LL: AMBER},
    'day':   {},
    'dusk':  {SEA: SEA_D, SEA_L: SEA_D, SEA_LL: ORANGE},
    'night': {SEA: SEA_D, SEA_L: SEA_D, SEA_LL: SEA, SEA_D: K},
}
def sea(im, kind, scroll=0):
    band = SEA_IMG.crop((0, 21, 128, 32))
    mp = SEA_MAP[kind]
    for r in range(H - SEA_TOP):
        off = (scroll // 3) % 128
        row = band.crop((0, r, 128, r + 1))
        if mp:
            px = row.load()
            for x in range(128):
                px[x, 0] = mp.get(px[x, 0], px[x, 0])
        im.paste(row, (-off, SEA_TOP + r)); im.paste(row, (128 - off, SEA_TOP + r))

# ------------------------------------------------------------------------------------------
# our ship (placeholder for the new drawing): a cruiser, bow right, 4 AA mounts
# ------------------------------------------------------------------------------------------
# muzzle points of the 4 AA mounts, and the round-robin firing order (alternating fore / aft)
MOUNTS = [(10, 18), (27, 16), (57, 12), (70, 17)]
ORDER = [2, 0, 3, 1]
LIGHTS = [(41, 11), (52, 10)]                 # searchlight platforms
def ship(im, kind):
    d = ImageDraw.Draw(im)
    hull = G6 if kind != 'night' else G4
    top = G8 if kind != 'night' else G5
    dark = G4 if kind != 'night' else G2
    d.polygon([(1, 22), (66, 22), (75, 20), (78, 20), (74, 27), (4, 27)], fill=hull)   # hull
    d.line([(1, 22), (66, 22), (75, 20), (78, 20)], fill=top)                           # deck edge
    d.line([(4, 27), (74, 27)], fill=RED2 if kind != 'night' else DRED)                # waterline
    d.rectangle([28, 17, 53, 21], fill=top)                                              # superstructure
    d.rectangle([44, 13, 53, 17], fill=top)                                              # bridge
    d.rectangle([46, 14, 52, 14], fill=dark)                                             # bridge windows
    d.rectangle([34, 12, 40, 17], fill=hull)                                             # funnel
    d.rectangle([34, 12, 40, 12], fill=K)
    d.line([(49, 13), (49, 6)], fill=dark); d.line([(46, 8), (52, 8)], fill=dark)       # mast
    d.line([(31, 17), (31, 10)], fill=dark)                                              # aft mast
    for x0, flip in ((56, 1), (16, -1)):                                                 # main turrets
        d.rectangle([x0, 19, x0 + 7, 21], fill=top)
        bx = x0 + 7 if flip > 0 else x0
        d.line([(bx, 20), (bx + 5 * flip, 20)], fill=top)
    for i, (mx, my) in enumerate(MOUNTS):                                                # AA mounts
        d.rectangle([mx - 3, my + 2, mx - 1, my + 3], fill=dark)
        d.line([(mx - 2, my + 1), (mx, my - 1)], fill=top)
        d.line([(mx - 1, my + 2), (mx + 1, my)], fill=top)
    for lx, ly in LIGHTS:
        d.rectangle([lx - 1, ly, lx + 1, ly + 1], fill=top)

def muzzle_flash(im, x, y, k):
    if k == 0:
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (2, -2)):
            setpx(im, x + dx, y + dy, WHITE if (dx, dy) == (0, 0) else YELLOW_L)
    elif k == 1:
        for dx, dy in ((0, 0), (1, -1), (-1, 0), (0, -1)):
            setpx(im, x + dx, y + dy, YELLOW if (dx, dy) == (0, 0) else ORANGE)

def tracer(im, x0, y0, x1, y1, k, glow=False):
    """3 short dashes travelling from the mount to the target in 4 frames (k = 0..3)"""
    L = math.hypot(x1 - x0, y1 - y0)
    for j in range(3):
        t = (k + 1) / 4 - j * 0.12
        if not 0 < t <= 1: continue
        for s, col in ((0, YELLOW_L if glow else YELLOW), (2.0 / max(L, 1), ORANGE), (4.0 / max(L, 1), ORANGE_D if glow else None)):
            tt = t - s
            if tt <= 0 or col is None: continue
            x = round(x0 + (x1 - x0) * tt); y = round(y0 + (y1 - y0) * tt)
            setpx(im, x, y, col)
            if glow and s == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    setpx(im, x + dx, y + dy, ORANGE_D)

def flak(im, x, y, k, kind):
    """the flak burst at the plane: 1 white frame, an orange core, then a black puff that hangs"""
    if k < 0: return
    if k == 0:
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                if abs(dx) + abs(dy) <= 2: setpx(im, x + dx, y + dy, WHITE)
        return
    puff = G2 if kind != 'night' else G4
    r = min(3, 1 + k // 2)
    v = 1.0 if k < 6 else max(0.0, 1.0 - (k - 6) / 10)
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r + 1 and dith(v, x + dx + k // 4, y + dy):
                setpx(im, x + dx + k // 4, y + dy, puff)
    if k < 3:
        setpx(im, x, y, ORANGE if k == 1 else ORANGE_D); setpx(im, x + 1, y, YELLOW if k == 1 else ORANGE)

# ------------------------------------------------------------------------------------------
# the planes: mode_3's shared bomber shape (nose right), scaled down for the formation
# ------------------------------------------------------------------------------------------
def xf(pts, cx, cy, sc, ang=0.0):
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return [(round(cx + (x * c - y * s) * sc), round(cy + (x * s + y * c) * sc)) for x, y in pts]

BOMBER = [        # from make_m3.py: the shared enemy bomber, side view, nose right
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
# type: (shape, scale, half width in px, half height)
TYPES = {
    'T': (BOMBER + TORPEDO, 0.55, 7, 3),     # torpedo bomber, low
    'D': (BOMBER + GEAR, 0.5, 6, 3),         # dive bomber, high, fixed gear
    'H': (BOMBER + ENGINE2, 0.75, 9, 4),     # heavy bomber, wave 4
}
PLANE_COLS = {
    'lit':   {'fin': G10, 'body': WHITE, 'belly': G10, 'glass': SKY, 'engine': G8, 'torp': G9, 'gear': G9},
    'dark':  {'fin': G3, 'body': G2, 'belly': K, 'glass': ST2, 'engine': G4, 'torp': G4, 'gear': G3},
    'steel': {'fin': ST3, 'body': ST2, 'belly': ST1, 'glass': SKY, 'engine': G4, 'torp': G7, 'gear': G6},
    'night': {'fin': G5, 'body': G4, 'belly': G3, 'glass': ST2, 'engine': G3, 'torp': G5, 'gear': G4},
}
SKY_PLANES = {'dawn': 'dark', 'day': 'dark', 'dusk': 'dark', 'night': 'night'}

def plane(im, typ, cx, cy, ang=0.0, cols='steel', fire=-1):
    shape, sc, _, _ = TYPES[typ]
    d = ImageDraw.Draw(im)
    pal = PLANE_COLS[cols]
    for part, pts in shape:
        p = xf(pts, cx, cy, sc, ang)
        if len(p) == 2: d.line(p, fill=pal[part])
        else: d.polygon(p, fill=pal[part])
    if fire >= 0:                             # burning engine: 2-3 px flicker
        ex, ey = xf([(3, 0)], cx, cy, sc, ang)[0]
        cols_f = (YELLOW_L, ORANGE, RED) if fire % 2 == 0 else (YELLOW, RED, ORANGE)
        setpx(im, ex, ey, cols_f[0]); setpx(im, ex - 1, ey, cols_f[1]); setpx(im, ex - 1, ey - 1, cols_f[2])

# formations: per wave (types, slot dx, slot dy); the formation flies right and wraps around
WAVES = [
    ('dawn',  'TTTTT', [0, 18, 36, 54, 72], [10, 11, 10, 11, 10]),     # 1: low torpedo bombers
    ('day',   'DDDDD', [0, 14, 28, 42, 56], [6, 3, 7, 2, 5]),          # 2: high dive bombers
    ('dusk',  'DTDTD', [0, 16, 30, 46, 60], [3, 14, 2, 15, 4]),        # 3: mixed
    ('night', 'HHHHH', [0, 19, 38, 57, 76], [4, 6, 3, 7, 5]),          # 4: heavy, dense
]
SPEED = 1 / 3                                 # formation drift, px per frame (8 px/s)
WRAP = 128 + 24

SPLASH = Image.open(IMG('m7_splash.gif'))
def frame_of(gif, i):
    gif.seek(max(0, min(gif.n_frames - 1, i))); return gif.convert('RGBA').copy()

# ------------------------------------------------------------------------------------------
# the simulation: what the scripted widget does at runtime, frame by frame
# ------------------------------------------------------------------------------------------
class Sim:
    def __init__(self, wave, killed, hits, base_x=4, rr=0):
        self.wave, self.base_x, self.rr = wave, base_x, rr
        self.alive = [i >= killed for i in range(5)]    # slots still flying in formation
        self.targeted = [not a for a in self.alive]
        self.hits = dict(hits)                           # frame -> number of planes
        self.kills = []                                   # active kill animations
        self.banner = -999; self.enter = -999; self.cut = None
        self.last_kill = -999

    def slot_pos(self, w, i, f):
        kind, types, dxs, dys = WAVES[w]
        x = self.base_x + dxs[i] + f * SPEED
        if w == self.wave and f - self.enter < 14:     # a new wave flies in from the left
            k = f - self.enter
            off = [-110, -82, -60, -42, -28, -18, -11, -6, -3, -1, 0, 1, 0, 0][max(0, k)]
            x += off
            return round(x), dys[i]
        x = (x + 24) % WRAP - 24
        return round(x), dys[i]

    def step(self, f):
        for _ in range(self.hits.get(f, 0)):
            if all(self.targeted):                       # all 5 already shot at: next wave now
                self.next_wave(f)
            i = self.targeted.index(False)
            self.targeted[i] = True
            m = ORDER[self.rr % 4]; self.rr += 1
            x, y = self.slot_pos(self.wave, i, f + 4)    # aim where the plane will be
            self.kills.append(dict(f0=f, slot=i, wave=self.wave, mount=m, tx=x, ty=y, typ=WAVES[self.wave][1][i]))
        for k in self.kills:
            if f - k['f0'] == 4:                         # the kill moment: flak hits the plane
                self.alive[k['slot']] = False if k['wave'] == self.wave else self.alive[k['slot']]
                self.last_kill = f
                if k['wave'] == self.wave and not any(self.alive) and self.wave < 3:
                    self.banner = f; self.cut = f
                    self.next_wave(f + 4)

    def next_wave(self, f):
        if self.enter >= f - 14 and self.alive != [False] * 5: return
        if self.wave >= 3: return
        self.wave += 1; self.enter = f
        self.alive = [True] * 5; self.targeted = [False] * 5

    def draw(self, im, f, show_hud=True, lights=None):
        kind = WAVES[self.wave][0]
        sky(im, kind, f)
        if lights is not None: searchlights(im, f)
        cols = SKY_PLANES[kind]
        # puffs behind the planes
        for k in self.kills:
            flak(im, k['tx'] + 1, k['ty'], f - k['f0'] - 4, kind)
        for i in range(5):
            if self.alive[i] and f >= self.enter:
                x, y = self.slot_pos(self.wave, i, f)
                c = cols
                if lights is not None and in_beam(f, x, y): c = 'lit'
                plane(im, WAVES[self.wave][1][i], x, y, cols=c)
        for k in self.kills:                              # falling planes and their smoke
            t = f - k['f0'] - 4
            if t < 0: continue
            path = fall_path(k, t)
            for j, (sx, sy) in enumerate(path[:-1]):
                age = t - j
                v = 1.0 if age < 4 else max(0, 1 - (age - 4) / 12)
                if age < 18 and dith(v, sx, sy):
                    setpx(im, sx, sy, G7 if age < 4 else (G5 if kind != 'night' else G4))
                    if age < 10: setpx(im, sx, sy - 1, G4 if kind != 'night' else G3)
            x, y, ang = path[-1]
            if y < SEA_TOP + 1:
                plane(im, k['typ'], x, y, ang=ang, cols=cols if t > 0 else 'lit', fire=t)
        ship(im, kind)
        sea(im, kind, f)
        # splashes
        for k in self.kills:
            t = f - k['f0'] - 4
            hit = splash_frame(k)
            if hit is not None and 0 <= t - hit < 6:
                x, _, _ = fall_path(k, hit)[-1]
                put(im, frame_of(SPLASH, t - hit), x - 6, SEA_TOP - 7)
        # muzzle flashes and tracers on top
        for k in self.kills:
            t = f - k['f0']
            mx, my = MOUNTS[k['mount']]
            if 0 <= t < 2: muzzle_flash(im, mx, my, t)
            if 0 <= t < 4: tracer(im, mx, my, k['tx'], k['ty'], t, glow=(kind == 'night'))
        if show_hud: hud(im, f, self)
        if f - self.banner < 20:
            col = WHITE if f - self.banner < 2 else YELLOW
            text(im, 'WAVE %d/4 DOWN' % self.wave, -1, col, cx=slide_x(f, self.banner, 64), outline=True)

def fall_path(k, t):
    """positions of a falling plane for frames 0..t after the kill: stalls, then spirals down"""
    pts = []
    x, y = float(k['tx']), float(k['ty'])
    vx, vy = SPEED + 0.3, -0.3
    for i in range(t + 1):
        ang = min(75, i * 6) + (8 * math.sin(i * 0.9) if i > 6 else 0)
        pts.append((round(x - 6), round(y)))           # smoke comes from behind the plane
        if i < t:
            vy += 0.11; x += vx; y += vy
    return pts[:-1] + [(round(x), round(y), ang)]

def splash_frame(k):
    for t in range(60):
        if fall_path(k, t)[-1][1] >= SEA_TOP + 1: return t
    return None

def hud(im, f, sim):
    """bottom right panel: WAVE n/4 and the value (blinks 0.12/0.12 for 0.96 s after a kill)"""
    d = ImageDraw.Draw(im)
    d.rectangle([80, 19, 127, 31], fill=K)
    w = sim.wave + (0 if 0 <= f - sim.banner < 20 else 1)     # flips to the new wave when the banner leaves
    text(im, 'WAVE %d/4' % w, 17, AMBER, x=128 - 41, font=small)
    if sim.last_kill > -999:
        k = f - sim.last_kill
        if k >= 24 or blink(f, sim.last_kill):
            text(im, VALUE, 23, WHITE, x=128 - 46, font=small)

# searchlights (night wave): two beams from the bridge, sweeping out of phase
def beam_angles(f):
    t = f / FPS
    return [-90 + 38 * math.sin(t * 2.1), -90 + 38 * math.sin(t * 2.1 + 2.4)]

def searchlights(im, f):
    for (lx, ly), a in zip(LIGHTS, beam_angles(f)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        for r in range(2, 60):
            wdt = 1 + r / 9
            for o in range(-int(wdt), int(wdt) + 1):
                x = round(lx + c * r - s * o); y = round(ly + s * r + c * o)
                if 0 <= x < W and 0 <= y < SEA_TOP:
                    core = abs(o) < 1
                    if dith(0.75 if core else 0.35, x, y): im.putpixel((x, y), ST4 if core else ST2)

def in_beam(f, x, y):
    for (lx, ly), a in zip(LIGHTS, beam_angles(f)):
        b = math.degrees(math.atan2(y - ly, x - lx))
        r = math.hypot(x - lx, y - ly)
        if abs((b - a + 180) % 360 - 180) < math.degrees(math.atan((1 + r / 9 + 4) / max(r, 1))): return True
    return False

# ------------------------------------------------------------------------------------------
# final shots
# ------------------------------------------------------------------------------------------
def gunner(im, f):
    """close-up behind the twin AA barrels: night sky, smoking muzzles, casings, barrels lower"""
    sky(im, 'night', f)
    for (px, py), k in (((96, 6), f), ((70, 3), f + 5), ((112, 14), f + 9)):       # hanging flak
        flak(im, px, py, 8 + k % 4, 'night')
    d = ImageDraw.Draw(im)
    low = 0 if f < 8 else (1 if f < 12 else 2)          # the barrels lower in 2 steps
    for i, oy in enumerate((0, 6)):
        x0, y0 = 30, 26 + oy
        x1, y1 = 118, 2 + oy + low * 4
        for w_ in range(3):
            d.line([(x0, y0 + w_), (x1, y1 + w_)], fill=(G6, G5, G3)[w_])
        d.rectangle([x1 - 2, y1 - 1, x1 + 1, y1 + 3], fill=G4)                  # flash hider
        for j in range(6):                                                       # muzzle smoke
            sx = x1 + 2 + j // 2 + ((f + j) % 3 == 0)
            sy = y1 - 1 - j - (f // 3) % 2
            if dith(0.7 - j * 0.1, sx, sy): setpx(im, sx, sy, G5)
    d.polygon([(0, 31), (0, 14), (6, 9), (16, 8), (24, 12), (30, 20), (34, 31)], fill=K)  # helmet + shoulder
    d.line([(6, 9), (16, 8), (24, 12)], fill=G3)
    d.polygon([(40, 31), (46, 16), (60, 14), (66, 31)], fill=G2)                      # mount shield
    d.line([(46, 16), (60, 14)], fill=G4)
    for j in range(3):                                                                # casings
        t = f - j * 5
        if t >= 0:
            setpx(im, 52 + j * 3, 18 + t * 2, BRASS); setpx(im, 53 + j * 3, 18 + t * 2, BRASS_D)

MATCH = Image.open(IMG('match_ship.png')).convert('RGBA')
def final_wide(im, f, f0):
    sky(im, 'night', f)
    k = f - f0
    # the searchlights swing up and cross into a V
    for (lx, ly), a0, a1 in (((53, 22), -150, -70), ((72, 22), -30, -110)):
        a = a0 + (a1 - a0) * min(1, k / 12)
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        for r in range(2, 50):
            wdt = 1 + r / 10
            for o in range(-int(wdt), int(wdt) + 1):
                x = round(lx + c * r - s * o); y = round(ly + s * r + c * o)
                if 0 <= x < W and 0 <= y < 28 and dith(0.45 if abs(o) < 1 else 0.2, x, y):
                    im.putpixel((x, y), ST4 if abs(o) < 1 else ST2)
    for i, (px, py) in enumerate(((20, 8), (104, 5), (88, 14), (38, 15))):      # drifting smoke
        flak(im, px + (k // 6), py, 9, 'night')
    sea_band = new(); sea(sea_band, 'night', f)
    im.paste(sea_band.crop((0, SEA_TOP, 128, 32)), (0, 28))
    put(im, MATCH, 28, 19)
    if k >= 10:
        # 2026-12-28 (user): no score in the finale, only the text, lower down above the ship
        text(im, 'RAID REPELLED', 4, AMBER if k - 10 >= 2 else WHITE, cx=slide_x(f, 10 + f0, 64), outline=True)

# ------------------------------------------------------------------------------------------
# the animatics
# ------------------------------------------------------------------------------------------
def run(key, n, frames_fn, keys):
    frames = [frames_fn(f) for f in range(n)]
    big_frames = [fr.convert('RGB').resize((W * S, H * S), Image.NEAREST) for fr in frames]
    big_frames[0].save(os.path.join(OUT, key + '.gif'), save_all=True, append_images=big_frames[1:],
                       duration=1000 // FPS, loop=0, disposal=1)
    for i, f in enumerate(keys):
        big_frames[f].save(os.path.join(OUT, '%s_%d.png' % (key, i)))
    print(key, n, 'frames', keys)

def sim_frames(sim, lights=False):
    def fn(f):
        sim.step(f)
        im = new(); sim.draw(im, f, lights=True if lights else None)
        return im
    return fn

# 1) a single kill: the slide appears on the first hit of wave 1 (dawn), all 5 planes flying
run('m2_kill', 40, sim_frames(Sim(0, 0, [(0, 1)], base_x=26)), [0, 2, 5, 14, 30])
# 2) a burst: wave 2 (day), 4 hits within 0.6 s
run('m2_burst', 50, sim_frames(Sim(1, 0, [(0, 1), (4, 1), (9, 1), (15, 1)], base_x=30, rr=1)), [1, 6, 18, 30, 46])
# 3) wave change: the last plane of wave 2, banner, the sky cuts to dusk, wave 3 flies in
run('m2_wave', 50, sim_frames(Sim(1, 4, [(0, 1)], base_x=20, rr=3)), [2, 5, 12, 22, 44])
# 4) night: wave 4, searchlights sweeping, glowing tracers, two kills
run('m2_night', 60, sim_frames(Sim(3, 1, [(12, 1), (34, 1)], base_x=10, rr=2), lights=True), [6, 15, 18, 38, 56])
# 5) final: the 20th kill (1.2 s), the gunner close-up (0.8 s), the wide shot (2.0 s)
fsim = Sim(3, 4, [(0, 1)], base_x=40, rr=0)
def final_fn(f):
    if f < 30:
        fsim.step(f); im = new(); fsim.draw(im, f, lights=True); return im
    im = new()
    if f < 50: gunner(im, f - 30)
    else: final_wide(im, f, 50)
    if f - 30 in (0, 1) or f - 50 == 0: pass
    return im
run('m2_final', 100, final_fn, [3, 20, 32, 44, 56, 82])
