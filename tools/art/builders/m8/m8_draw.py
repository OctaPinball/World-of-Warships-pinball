# Drafts for mode_8 (SURV. RADAR) shot made, idea 8A. Writes one PNG per layer (and per frame
# for animated layers, <layer>_f<N>.png) into OUT; m8_build.lua turns them into .aseprite files.
#   m8_radar_mast.aseprite   : m8_radar_mast (static), m8_radar_antenna (8 frames, 20 FPS),
#                              m8_radar_wave_1..3 (static arcs, Godot switches them)
#   m8_radar_scope.aseprite  : m8_scope_bezel, m8_scope_sweep (16 frames, 25 FPS),
#                              m8_scope_blip_1..4
#   m8_horizon.aseprite      : m8_horizon, m8_smoke, m8_ship_shadow, m8_ship_ghost, m8_ship_outline, m8_spotted_eye,
#                              m8_radar_noise (4 frames, 20 FPS)
# usage: python m8_draw.py <enemy_ship.png (104x22, exported from art/enemy_ship.aseprite)> <out dir>
import math, os, random, sys
sys.path.insert(0, sys.argv[3] if len(sys.argv) > 3 else os.path.dirname(__file__))
from PIL import Image
from px import Canvas, PAL

SHIP_PNG, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
W, H = 128, 32

# palette indices used here
BLACK, WHITE = 1, 12
G = {k: k for k in range(2, 13)}                       # grey ramp 2 (dark) .. 12 (white)
TEAL_D, TEAL = 13, 14
ST1, ST2, ST3, ST4 = 18, 19, 20, 21                    # steel blue ramp
RED_D, RED, RED_B = 24, 25, 26                         # dark red, red, bright red
GRN_D, GRN, MINT = 35, 36, 37                          # dim green, bright green, mint highlight


def save(c, name):
    c.image().save(os.path.join(OUT, name + ".png"))


# ------------------------------------------------------------------ antenna close-up
MAST_CX = 64            # the mast's axis (between px 63 and 64 -> 63.5 .. use 64 as the pivot)
ANT_CY = 6.0            # antenna panel centre row
ANT_HALF_W = 18.0       # half width of the panel face-on
ANT_HALF_H = 5.5        # half height (rows 0..11)


def mast():
    c = Canvas(W, H)
    # tripod mast: centre pole + two splayed legs, cross braces
    c.rect(62, 17, 65, 31, G[7]); c.vline(62, 17, 31, G[9]); c.vline(65, 17, 31, G[5])
    for y in range(18, 32):                              # legs, 2 px, slope 1:2 outwards
        dx = (y - 18) // 2
        c.rect(60 - dx, y, 61 - dx, y, G[8]); c.set(60 - dx, y, G[9])
        c.rect(66 + dx, y, 67 + dx, y, G[6]); c.set(67 + dx, y, G[5])
    for y in (24, 29):                                   # braces between the legs
        dx = (y - 18) // 2
        c.hline(62 - dx, 65 + dx, y, G[6]); c.hline(62 - dx, 65 + dx, y + 1, G[4])
    # rivets on the pole
    for y in (19, 22, 26, 30):
        c.set(63, y, G[10])
    # yard arm with signal halyards and the yardarm lamps
    c.hline(34, 93, 19, G[9]); c.hline(35, 92, 20, G[5])
    for x in (34, 93):
        c.set(x, 21, G[6]); c.set(x, 22, RED_B)                       # hanging lamps
    c.set(34, 23, RED_D); c.set(93, 23, RED_D)
    for i, x in enumerate(range(38, 60, 3)):                         # halyards, dotted
        c.set(x, 21 + i, G[4])
    for i, x in enumerate(range(89, 67, -3)):
        c.set(x, 21 + i, G[4])
    # platform with railing
    c.hline(52, 75, 15, G[9]); c.hline(52, 75, 16, G[6]); c.set(52, 16, G[4]); c.set(75, 16, G[4])
    c.hline(52, 75, 12, G[6])                                         # rail
    for x in range(52, 76, 4):
        c.vline(x, 12, 14, G[5])                                      # stanchions
    c.vline(75, 12, 14, G[5])
    # rotating drum (pedestal) on the platform, shaft up to the antenna
    c.rect(60, 12, 67, 14, G[7]); c.hline(60, 67, 12, G[10]); c.vline(60, 12, 14, G[9])
    c.vline(67, 12, 14, G[4]); c.hline(61, 66, 14, G[5])
    c.set(62, 13, G[11]); c.set(65, 13, G[5])                         # glint / bolt
    c.rect(63, 11, 64, 11, G[8]); c.set(63, 11, G[10])                # shaft
    return c


def antenna(theta_deg):
    """Bedspring mesh antenna turning about the vertical axis. theta 0 = face-on (front).
    Column by column: u = position along the panel, the nearer edge is drawn taller."""
    c = Canvas(W, H)
    th = math.radians(theta_deg)
    co, si = math.cos(th), math.sin(th)
    front = co >= 0
    hw = ANT_HALF_W * abs(co)
    frame_c, bar_c, wire_c, hi_c = (G[11], G[9], G[6], WHITE) if front else (G[8], G[6], G[4], G[9])
    if hw < 1.5:                                                      # edge-on: a thin blade
        for y in range(0, 12):
            c.set(MAST_CX - 1, y, G[10]); c.set(MAST_CX, y, G[6])
        c.set(MAST_CX - 1, 0, WHITE); c.set(MAST_CX - 1, 11, G[7])
        c.rect(MAST_CX + 1, 4, MAST_CX + 2, 7, G[4]); c.set(MAST_CX + 1, 4, G[6])   # truss
        return c
    x0, x1 = round(MAST_CX - hw), round(MAST_CX + hw) - 1
    for x in range(x0, x1 + 1):
        ul, ur = (x - MAST_CX) / co, (x + 1 - MAST_CX) / co
        u = (ul + ur) / 2
        hh = ANT_HALF_H + 2.0 * (u * si) / ANT_HALF_W                 # nearer edge taller
        top, bot = round(ANT_CY - hh), round(ANT_CY + hh) - 1
        bar = math.floor((min(ul, ur) + ANT_HALF_W) / 4.5) != math.floor((max(ul, ur) + ANT_HALF_W) / 4.5)
        wires = {round(top + (bot - top) * k / 4) for k in (1, 2, 3)}
        for y in range(top, bot + 1):
            if x in (x0, x1):
                col = frame_c
            elif y == top:
                col = hi_c
            elif y == bot:
                col = frame_c
            elif bar:
                col = bar_c
            elif y in wires:
                col = wire_c
            elif not front and (x + y) % 2 == 0:
                col = G[3]                                            # reflector mesh behind
            else:
                col = None
            if col:
                c.set(x, y, col)
    if front:                                                         # feed box at the centre
        c.rect(MAST_CX - 1, 5, MAST_CX, 6, G[10]); c.set(MAST_CX - 1, 5, WHITE); c.set(MAST_CX, 6, G[6])
    else:                                                             # truss on the back
        hb = max(1, int(hw * .6))
        c.hline(MAST_CX - hb, MAST_CX + hb - 1, 6, G[5])
        c.rect(MAST_CX - 1, 3, MAST_CX, 9, G[5]); c.set(MAST_CX - 1, 3, G[7])
    return c


def wave(r):
    """Radio wave arcs leaving both faces of the antenna (green), radius r."""
    c = Canvas(W, H)
    cx, cy = MAST_CX - 0.0, ANT_CY
    for y in range(H):
        for x in range(W):
            dx, dy = x + .5 - cx, y + .5 - cy
            d = math.hypot(dx, dy)
            if abs(d - r) > 0.55:
                continue
            a = math.degrees(math.atan2(dy, dx))                     # 0 = right, 90 = down
            for mid in (0.0, 180.0):
                da = abs((a - mid + 180) % 360 - 180)
                if da <= 26:
                    c.set(x, y, GRN if da <= 18 else GRN_D)
    return c


m = Canvas(W, H); m.blit(mast(), 0, 1); save(m, "m8_radar_mast")
ANGLES = [0, 45, 90, 135, 180, 225, 270, 315]
for i, a in enumerate(ANGLES):
    save(antenna(a), f"m8_radar_antenna_f{i + 1}")
for i, r in enumerate((21, 29, 37)):
    save(wave(r), f"m8_radar_wave_{i + 1}")

# ------------------------------------------------------------------ PPI scope
SC_X, SC_Y = 17.0, 16.0          # scope centre (pixel corner coordinates)
R_FACE, R_BEZ = 13.0, 15.6
BLIPS = [(-7, -6), (8, -3), (-4, 7), (6, 6)]   # contact offsets from the centre (storyboard)


def scope_bezel():
    c = Canvas(W, H)
    for y in range(H):
        for x in range(W):
            dx, dy = x + .5 - SC_X, y + .5 - SC_Y
            d = math.hypot(dx, dy)
            a = math.degrees(math.atan2(dy, dx))
            if R_FACE < d <= R_BEZ:
                # lit from the top-left: light along -135 deg, dark at +45
                lit = math.cos(math.radians(a + 135))
                col = G[10] if lit > .55 else G[8] if lit > 0 else G[6] if lit > -.55 else G[4]
                if d > R_BEZ - .7:
                    col = G[3] if lit < .3 else col                   # outer shadow line
                c.set(x, y, col)
            elif d <= R_FACE:
                ring = any(abs(d - rr) < .5 for rr in (4.5, 9.0))
                if ring and int((a + 180) / 12) % 2 == 0:
                    c.set(x, y, GRN_D)                                # dotted range rings
                elif (abs(dx) < .5 or abs(dy) < .5) and d > 1.5 and int(d) % 2 == 0:
                    c.set(x, y, GRN_D)                                # dotted cross hair
                elif abs(d - (R_FACE - .5)) < .5:
                    c.set(x, y, GRN_D if int((a + 180) / 7.5) % 4 == 0 else BLACK)   # ticks
                else:
                    c.set(x, y, BLACK)                                # the face covers
    c.set(int(SC_X), int(SC_Y), GRN); c.set(int(SC_X) - 1, int(SC_Y) - 1, GRN_D)
    # bezel screws at the corners (top-left lit)
    for sx, sy in ((3, 2), (30, 2), (3, 29), (30, 29)):
        c.set(sx, sy, G[9]); c.set(sx + 1, sy, G[6]); c.set(sx, sy + 1, G[6]); c.set(sx + 1, sy + 1, G[4])
    # readout window to the right: steel frame, rivets, black glass
    x0, x1, y0, y1 = 36, 125, 1, 30   # no status lamps (user, 2026-12-27)
    c.rect(x0, y0, x1, y1, BLACK)
    c.hline(x0, x1, y0, ST3); c.vline(x0, y0, y1, ST3)
    c.hline(x0, x1, y1, ST1); c.vline(x1, y0, y1, ST1)
    c.hline(x0 + 1, x1 - 1, y0 + 1, ST1); c.vline(x0 + 1, y0 + 1, y1 - 1, ST1)
    for rx, ry in ((x0 + 2, y0 + 2), (x1 - 2, y0 + 2), (x0 + 2, y1 - 2), (x1 - 2, y1 - 2)):
        c.set(rx, ry, ST2)
    # mounting bracket between scope and window
    c.rect(33, 14, 35, 17, ST2); c.hline(33, 35, 14, ST3); c.hline(33, 35, 17, ST1)
    return c


def sweep(k):
    """Sweep line at position k (0..15, 22.5 deg steps clockwise from 'up') + afterglow."""
    c = Canvas(W, H)
    ang = -90 + 22.5 * k
    for y in range(H):
        for x in range(W):
            dx, dy = x + .5 - SC_X, y + .5 - SC_Y
            d = math.hypot(dx, dy)
            if d > R_FACE - 1.0 or d < 0.8:
                continue
            a = math.degrees(math.atan2(dy, dx))
            behind = (ang - a) % 360                                  # degrees behind the line
            # the line itself: distance from the ray
            ra = math.radians(ang)
            along = dx * math.cos(ra) + dy * math.sin(ra)
            perp = abs(-dx * math.sin(ra) + dy * math.cos(ra))
            if along > 0 and perp < .55:
                c.set(x, y, MINT if d > R_FACE - 3 else GRN)
            elif behind < 20:
                c.set(x, y, GRN_D)
            elif behind < 42 and (x + y) % 2 == 0:
                c.set(x, y, GRN_D)
            elif behind < 64 and x % 2 == 0 and y % 2 == 0:
                c.set(x, y, GRN_D)
    return c


def blip(i):
    c = Canvas(W, H)
    bx, by = int(SC_X) + BLIPS[i][0], int(SC_Y) + BLIPS[i][1]
    c.rect(bx, by, bx + 1, by + 1, GRN); c.set(bx, by, MINT)
    for px_, py_ in ((bx - 1, by), (bx + 2, by + 1), (bx, by - 1), (bx + 1, by + 2)):
        c.set(px_, py_, GRN_D)
    return c


save(scope_bezel(), "m8_scope_bezel")
for k in range(16):
    save(sweep(k), f"m8_scope_sweep_f{k + 1}")
for i in range(4):
    save(blip(i), f"m8_scope_blip_{i + 1}")

# ------------------------------------------------------------------ night horizon + enemy ship
SHIP_X, SHIP_Y = 12, 5          # where Godot places enemy_ship.png (104x22)
HORIZON_Y = 22
ship = Image.open(SHIP_PNG).convert("RGBA")
sp = ship.load()
mask = [[False] * W for _ in range(H)]
for y in range(ship.height):
    for x in range(ship.width):
        if sp[x, y][3] and 0 <= x + SHIP_X < W and 0 <= y + SHIP_Y < H:
            mask[y + SHIP_Y][x + SHIP_X] = True


def m(x, y):
    return 0 <= x < W and 0 <= y < H and mask[y][x]


def horizon():
    c = Canvas(W, H)
    rnd = random.Random(8)
    for _ in range(9):                                                # a few dim stars
        x, y = rnd.randrange(2, 126), rnd.randrange(1, 16)
        c.set(x, y, G[6] if rnd.random() < .7 else G[9])
    c.hline(0, W - 1, HORIZON_Y, TEAL)                                 # horizon line
    c.dith(0, HORIZON_Y + 1, W - 1, HORIZON_Y + 1, TEAL_D, BLACK)
    for y in range(HORIZON_Y + 2, H):                                 # wave dashes, wider nearer
        ln = 2 + (y - HORIZON_Y) // 3
        step = 7 + (y - HORIZON_Y)
        off = (y * 5) % step
        for x0 in range(-off, W, step):
            c.hline(max(0, x0), min(W - 1, x0 + ln - 1), y, TEAL_D)
    for y in range(HORIZON_Y + 2, H, 2):                              # moon path glints
        x = 100 + (y * 3) % 5
        c.hline(x, x + 1, y, TEAL)
    return c


def ship_ghost():
    """The ship as the radar paints it: green, edge solid, inside dithered."""
    c = Canvas(W, H)
    for y in range(H):
        for x in range(W):
            if not m(x, y):
                continue
            edge = not (m(x - 1, y) and m(x + 1, y) and m(x, y - 1) and m(x, y + 1))
            if edge:
                c.set(x, y, GRN if (x + y) % 3 else GRN_D)
            elif (x + y) % 2 == 0:
                c.set(x, y, GRN_D)
            else:
                c.set(x, y, BLACK)
    return c


def ship_outline():
    c = Canvas(W, H)
    for y in range(H):
        for x in range(W):
            if not m(x, y) and (m(x - 1, y) or m(x + 1, y) or m(x, y - 1) or m(x, y + 1)):
                c.set(x, y, RED_B)
    return c


EYE = [                       # 13x7 'spotted' eye: o = red outline, w = white, r = red iris, k = pupil
    "....ooooo....",
    "..oo.....oo..",
    ".o...rrr...o.",
    "o...rkkwr...o",
    ".o...rrr...o.",
    "..oo.....oo..",
    "....ooooo....",
]
EYE_Y = 0
# the eye goes above the ship, over the 13 columns nearest the ship's middle whose highest ship
# pixel is at y >= 9 (the red outline then stays 1 px below the eye)
_tops = [min([y for y in range(H) if mask[y][x]] or [99]) for x in range(W)]
_mid = SHIP_X + ship.width // 2
EYE_X = min((x for x in range(0, W - 13) if all(_tops[i] >= 9 for i in range(x, x + 13))),
            key=lambda x: abs(x + 6 - _mid))


def eye():
    c = Canvas(W, H)
    # black fill inside the outline so the eye covers what is behind it
    for j, row in enumerate(EYE):
        xs = [i for i, ch in enumerate(row) if ch != "."]
        for i in range(min(xs), max(xs) + 1):
            c.set(EYE_X + i, EYE_Y + j, BLACK)
    cmap = {"o": RED_B, "r": RED, "k": BLACK, "w": WHITE}
    for j, row in enumerate(EYE):
        for i, ch in enumerate(row):
            if ch in cmap:
                c.set(EYE_X + i, EYE_Y + j, cmap[ch])
    c.set(EYE_X + 6, EYE_Y + 2, RED_B)                                # iris highlight
    return c


BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def smoke_density():
    rnd = random.Random(31)
    puffs = []
    for _ in range(46):                                               # along the ship's band
        puffs.append((rnd.uniform(2, 126), rnd.uniform(8, 21), rnd.uniform(4, 8)))
    for _ in range(10):                                               # higher, thinner wisps
        puffs.append((rnd.uniform(14, 116), rnd.uniform(1, 8), rnd.uniform(3, 5)))
    dens = [[0.0] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            d = 0.0
            for px_, py_, r in puffs:
                q = 1 - ((x + .5 - px_) ** 2 + (y + .5 - py_) ** 2) / (r * r)
                if q > 0:
                    d += q * q
            if y > HORIZON_Y + 2:
                d *= max(0, 1 - (y - HORIZON_Y - 2) / 4)              # it lies on the water
            dens[y][x] = min(d, 1.2) / 1.2
    return dens


def smoke():
    """A smoke screen bank over the ship: soft puffs, ordered dither in greys, the tops of the
    billows lit from above (moonlight)."""
    c = Canvas(W, H)
    dens = smoke_density()
    for y in range(H):
        for x in range(W):
            d = dens[y][x]
            t = (BAYER[y % 4][x % 4] + .5) / 16
            if d * 1.3 <= t:
                continue
            col = G[5] if d > .6 else G[4] if d > .3 else G[3]
            above = dens[y - 2][x] if y >= 2 else 0
            if d > .25 and above < d - .18:
                col = G[7] if d > .5 else G[6]                        # lit top of a billow
            c.set(x, y, col)
    return c


def ship_shadow():
    """The ship's dark silhouette inside the smoke (hatched, so the smoke shows through)."""
    c = Canvas(W, H)
    for y in range(H):
        for x in range(W):
            if not m(x, y):
                continue
            edge = not (m(x - 1, y) and m(x + 1, y) and m(x, y - 1) and m(x, y + 1))
            if edge or (x + y) % 2 == 0:
                c.set(x, y, G[2] if edge else BLACK)
    return c


def noise(f):
    c = Canvas(W, H)
    rnd = random.Random(100 + f)
    for y in range(H):
        for x in range(W):
            p = .16 if m(x, y) else .04                               # a faint echo where the ship is
            if rnd.random() < p:
                c.set(x, y, GRN if rnd.random() < .12 else GRN_D)
    return c


save(horizon(), "m8_horizon")
save(smoke(), "m8_smoke")
save(ship_shadow(), "m8_ship_shadow")
save(ship_ghost(), "m8_ship_ghost")
save(ship_outline(), "m8_ship_outline")
save(eye(), "m8_spotted_eye")
for f in range(4):
    save(noise(f), f"m8_radar_noise_f{f + 1}")
print("ok", len(os.listdir(OUT)), "files in", OUT)
