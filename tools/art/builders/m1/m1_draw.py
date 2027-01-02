# Draws the layers of the mode_1 (REPAIR PARTY) shot made art as PNGs:
#   layers/<file>/<layer>.png, or <layer>_f1.png .. _fN.png for an animated layer.
# build_ase.sh turns them into art/m1_*.aseprite (the user may redraw them there).
# Storyboard (2027-01-01, idea 1A "Karelharito csapat", layout B, 6 s finale): see the storyboard
# artifact, sections m1-leak / m1-fire / m1-turret / m1-final / m1-design.
#   python m1_draw.py <repo>
import math, os, random, sys
from PIL import Image, ImageDraw

REPO = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
IMG = lambda n: os.path.join(REPO, 'images', n)
W, H = 128, 32

def c(r, g, b): return (r, g, b, 255)
# the panel palette (tools/art/panel_palette.py)
K = c(0, 0, 0); WHITE = c(255, 255, 255)
G_NB, G_D, G_MD, G_M, G_L = c(40, 40, 40), c(110, 110, 110), c(135, 135, 135), c(160, 160, 160), c(200, 200, 200)
SEA_D, SEA, SEA_L, FOAM = c(0, 135, 145), c(0, 165, 175), c(0, 210, 220), c(170, 240, 245)
ST_D, ST, ST_L, ST_H = c(60, 110, 135), c(100, 140, 170), c(140, 180, 210), c(190, 220, 240)
SEA_DEEP = c(0, 110, 120)
EMBER, RED_D, RED, RED_B, RORANGE, ORANGE, AMBER, YELLOW, FLAME = (
    c(135, 40, 0), c(160, 0, 0), c(210, 0, 0), c(255, 0, 0), c(255, 130, 0), c(255, 170, 0), c(255, 210, 0),
    c(255, 255, 0), c(255, 235, 170))
BRASS_D, BRASS = c(160, 110, 0), c(200, 160, 30)
GREEN_D, GREEN, GREEN_B = c(0, 160, 60), c(0, 210, 70), c(0, 255, 0)
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
def dith(v, x, y): return v * 16 > BAYER[y & 3][x & 3] + 0.5

# v2 (2027-01-01, the user on the panel: "nem elég nagyok a kontrasztok ... a hajótest nagyon
# ugyanolyan"): tones that touch must differ about 4x in panel level, not 2x. Ladders used:
# greys 0 / 40 / 110 / 160 / 255 (panel 0 / 1 / 4 / 14 / 63), steel ST_D / ST_L / white (8 / 34 / 63).
def remap(im, table):
    """A copy of im with its colours swapped by table {(r,g,b): colour}."""
    out = im.copy(); px = out.load()
    for y in range(out.size[1]):
        for x in range(out.size[0]):
            p = px[x, y]
            if p[3] and p[:3] in table: px[x, y] = table[p[:3]][:3] + (p[3],)
    return out

def canvas(w=W, h=H): return Image.new('RGBA', (w, h), (0, 0, 0, 0))
def load(n): return Image.open(IMG(n)).convert('RGBA')
def setpx(im, x, y, col):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < im.size[0] and 0 <= y < im.size[1]: im.putpixel((x, y), col)
def rect(im, x0, y0, x1, y1, col): ImageDraw.Draw(im).rectangle((x0, y0, x1, y1), fill=col)
def line(im, x0, y0, x1, y1, col): ImageDraw.Draw(im).line((x0, y0, x1, y1), fill=col)

def save(file, layer, im, frame=None):
    d = os.path.join(HERE, 'layers', file); os.makedirs(d, exist_ok=True)
    im.save(os.path.join(d, f'{layer}.png' if frame is None else f'{layer}_f{frame}.png'))
def save_frames(file, layer, frames):
    for i, im in enumerate(frames): save(file, layer, im, i + 1)

# ------------------------------------------------------------------ shared positions (build_m1.py)
# shell impact per shot, on m1_hull_side (v2: the whole cruiser at CR_POS, the silhouette's 4 compartments
# stern (left) -> bow: 1 leak at the waterline, 2 fire amidships, 3 the fore turret, 4 the last one, fore)
CR_POS = (14, 9)
HIT = {1: (27, 24), 2: (48, 18), 3: (83, 19), 4: (100, 23)}
LAMP = (120, 4)                                              # emergency lamp in the compartment
FIRES = [70, 82, 94, 106]                                    # x of the 4 fires (12x12, top row 17)

# ==================================================================== m1_hull: the impact close-up
def hull():
    # v2 (2027-01-01, the user chose B): the whole cruiser (m1_cruiser, as in the finale) on the black
    # night sea, instead of a close-up of the plating, which read as one flat area on the panel
    F = 'm1_hull'
    im = canvas(); im.alpha_composite(load('m5_sea.png'))
    cr = Image.open(os.path.join(HERE, 'layers', 'm1_cruiser', 'm1_cruiser.png')).convert('RGBA')
    im.alpha_composite(cr, CR_POS)
    save(F, 'm1_hull_side', im)

# ==================================================================== m1_fx: 16x16 effects, 7 frames
def fx():
    F = 'm1_fx'
    rnd = [random.Random(7 + i).random() for i in range(16)]
    blast = []
    for k in range(0):            # v3: the blast moved to big_blast() (m1_blast, 32x32)
        im = canvas(16, 16); x = y = 8
        R = [2, 4, 5, 6, 6, 6, 6][k]
        cols = [(WHITE, YELLOW), (YELLOW, ORANGE), (ORANGE, RED), (RED, EMBER), (EMBER, G_D), (G_D, G_NB), (G_NB, G_NB)][k]
        for dy in range(-R, R + 1):
            for dx in range(-R, R + 1):
                d = math.hypot(dx, dy * 1.3)
                if d <= R:
                    if k >= 4 and not dith(0.6 - 0.15 * (k - 4), x + dx, y + dy): continue
                    setpx(im, x + dx, y + dy - (k - 3 if k > 3 else 0), cols[0] if d < R * 0.55 else cols[1])
        if 1 <= k <= 6:                                      # debris with gravity
            for i in range(8):
                a = rnd[i] * 6.28; v = 0.8 + rnd[i + 8] * 0.9
                setpx(im, x + math.cos(a) * v * k, y - abs(math.sin(a)) * v * k + 0.25 * k * k, AMBER if k < 4 else EMBER)
        blast.append(im)
    sparks = []
    r2 = random.Random(3)
    for k in range(7):                                       # a spark burst (wrench strikes): 3 frames
        im = canvas(16, 16)
        if k < 3:
            for i in range(9):
                a = r2.random() * 6.28; v = 1 + r2.random() * 2.2 * (k + 1)
                setpx(im, 8 + math.cos(a) * v, 8 + math.sin(a) * v, [WHITE, YELLOW, AMBER][i % 3])
        sparks.append(im)
    save_frames(F, 'm1_sparks', sparks)
    shell = canvas(16, 16)                                   # the incoming shell, head at (8, 8)
    for i in range(6): setpx(shell, 8 + i, 8 - i * 0.3, [YELLOW, AMBER, ORANGE, RORANGE, EMBER, EMBER][i])
    save(F, 'm1_shell', shell)
    hole = canvas(16, 16)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) == 2 or abs(dy) == 2:
                if abs(dx) + abs(dy) < 4: setpx(hole, 8 + dx, 8 + dy, EMBER)
            else: setpx(hole, 8 + dx, 8 + dy, K)
    save(F, 'm1_hole', hole)

# ==================================================================== m1_blast: 32x32, 8 frames
def big_blast():
    # v3 (the user: 'kéne egy kicsit nagyobb robbanás'): white core -> fireball up to r 10 with
    # flame tongues -> red / ember -> a grey smoke column rising; debris with gravity. Centre (16, 16).
    F = 'm1_blast'; cx, cy = 16, 16
    rnd = random.Random(11); deb = [(rnd.random() * 6.28, 1.0 + rnd.random() * 1.4) for _ in range(14)]
    tongues = [rnd.random() * 6.28 for _ in range(7)]
    frames = []
    for k in range(8):
        im = canvas(32, 32)
        R = [4, 7, 9, 10, 9, 6, 0, 0][k]
        rings = [(WHITE, YELLOW, YELLOW), (WHITE, YELLOW, ORANGE), (YELLOW, ORANGE, RED_B),
                 (ORANGE, RED_B, RED), (RORANGE, RED, EMBER), (RED, EMBER, EMBER)][min(k, 5)]
        if k >= 3:                                            # the smoke plume: puffs rising, the top one biggest
            n = min(k - 2, 3); rise = min(k - 3, 3)
            for j in range(n):
                py = cy - 4 - j * 2.5 - rise * 0.7; pr = 2.2 + j * 0.6 + (k - 3) * 0.3; px0 = cx + (1 if j % 2 else -1)
                for y in range(int(py - pr) - 1, int(py + pr) + 2):
                    for x in range(int(px0 - pr) - 1, int(px0 + pr) + 2):
                        d = math.hypot(x - px0, (y - py) * 1.2)
                        if d <= pr and dith(0.95 - 0.12 * max(0, k - 5), x, y):
                            setpx(im, x, y, G_M if d > pr - 1.2 and y < py else G_D)
        for dy in range(-R - 3, R + 4):                        # the fireball with flame tongues
            for dx in range(-R - 3, R + 4):
                a = math.atan2(dy, dx); d = math.hypot(dx, dy * 1.15)
                bump = max(0.0, max(math.cos(a - t) for t in tongues)) ** 8 * 3
                rr = R + bump
                if R and d <= rr:
                    c = rings[0] if d < rr * 0.4 else rings[1] if d < rr * 0.75 else rings[2]
                    if k >= 4 and not dith(0.85, cx + dx, cy + dy): continue
                    setpx(im, cx + dx, cy + dy, c)
        if k >= 5:                                            # embers left under the smoke
            for i in range(6 - (k - 5) * 2): setpx(im, cx - 4 + i * 2, cy + (i % 2), [RED, EMBER][i % 2])
        if 1 <= k:                                            # debris
            for i, (a, v) in enumerate(deb):
                t = k * 1.6
                x = cx + math.cos(a) * v * t; y = cy - abs(math.sin(a)) * v * t * 1.1 + 0.18 * t * t
                c_ = [WHITE, YELLOW, AMBER, AMBER, ORANGE, RED, EMBER, EMBER][k] if i % 3 else AMBER if k < 5 else EMBER
                setpx(im, x, y, c_)
                if i % 4 == 0 and k < 5: setpx(im, x + 1, y, c_)          # some bigger pieces
        frames.append(im)
    save_frames(F, 'm1_blast', frames)

# ==================================================================== crew
def person(im, x, yf, facing=1, pose='stand', helmet=AMBER):
    """A crewman ~10 px tall, feet at row yf, facing +1 right / -1 left."""
    X = lambda dx: x + dx * facing
    crouch = pose in ('crouch', 'weld')
    top = yf - (7 if crouch else 9)
    for dx in (-1, 0, 1): setpx(im, X(dx), top, helmet)
    setpx(im, X(0), top + 1, FLAME); setpx(im, X(1), top + 1, FLAME)
    if pose == 'weld': setpx(im, X(1), top + 1, G_D); setpx(im, X(2), top + 1, G_D)   # welding mask
    body = 3 if crouch else 4
    for y in range(top + 2, top + 2 + body):
        setpx(im, X(0), y, ST_H); setpx(im, X(-1), y, ST_H); setpx(im, X(1), y, ST_L)
    for y in range(top + 2 + body, yf + 1):
        setpx(im, X(-1), y, ST_L); setpx(im, X(2) if crouch else X(1), y, ST_L)
    if pose in ('stand', 'carry', 'hose', 'weld', 'crouch'): setpx(im, X(2), top + 3, FLAME)
    if pose == 'wave_up': setpx(im, X(1), top - 1, FLAME); setpx(im, X(1), top + 2, ST_H)
    if pose == 'hit_up': setpx(im, X(1), top, FLAME); line(im, X(1), top - 1, X(3), top - 3, WHITE)
    if pose == 'hit_down': setpx(im, X(2), top + 3, FLAME); line(im, X(3), top + 3, X(5), top + 4, WHITE)
    if pose == 'weld': setpx(im, X(3), top + 3, WHITE)                                        # the torch

# ==================================================================== m1_room: compartment pieces
def room():
    F = 'm1_room'
    im = canvas()
    rect(im, 0, 29, 127, 31, G_NB)                           # floor grating
    for x in range(0, 128, 2): setpx(im, x, 29, G_D)
    line(im, 0, 1, 127, 1, G_D)                              # ceiling pipe + flanges
    for x in range(10, 128, 24): rect(im, x, 0, x + 1, 2, G_MD)
    for x in (44, 84): line(im, x, 3, x, 28, G_NB)           # frames
    save(F, 'm1_room', im)
    wall = canvas()                                          # the hull wall on the left (leak, fire)
    rect(wall, 0, 3, 5, 28, ST_D); line(wall, 5, 3, 5, 28, ST_L)
    for y in range(6, 28, 6): setpx(wall, 3, y, ST_L)
    save(F, 'm1_wall', wall)
    hole = canvas(); rect(hole, 4, 14, 5, 16, K); save(F, 'm1_wall_hole', hole)
    lx, ly = LAMP
    red = canvas(); rect(red, lx, ly, lx + 2, ly + 1, RED_B)
    for dx, dy in ((-1, 1), (3, 1), (1, 3), (-2, 3), (4, 3)): setpx(red, lx + dx, ly + dy, RED_D)
    save(F, 'm1_lamp_red', red)
    off = canvas(); rect(off, lx, ly, lx + 2, ly + 1, RED_D); save(F, 'm1_lamp_off', off)
    grn = canvas(); rect(grn, lx, ly, lx + 2, ly + 1, GREEN_B)
    for dx in (-1, 3): setpx(grn, lx + dx, ly + 1, GREEN_D)
    save(F, 'm1_lamp_green', grn)
    # leak crew: the carrier with the plate (drawn at the end of its walk, x 13), standing, waving;
    # the welder idle (x 22, Godot moves it to x 12) and welding (x 12)
    carry = canvas(); person(carry, 13, 28, -1, 'carry'); rect(carry, 8, 18, 10, 26, G_L); line(carry, 8, 18, 10, 18, WHITE)
    save(F, 'm1_carrier', carry)
    st = canvas(); person(st, 13, 28, -1, 'stand'); save(F, 'm1_crew_stand', st)
    wv = canvas(); person(wv, 13, 28, -1, 'wave_up'); save(F, 'm1_crew_wave', wv)
    wi = canvas(); person(wi, 12, 28, -1, 'crouch', helmet=WHITE); save(F, 'm1_welder_idle', wi)
    ww = canvas(); person(ww, 12, 28, -1, 'weld', helmet=WHITE); save(F, 'm1_welder', ww)
    plate = canvas(); rect(plate, 6, 11, 8, 19, G_L); line(plate, 6, 11, 8, 11, WHITE)
    save(F, 'm1_patch', plate)
    # fire crew: two men on the hose, the hose on the floor, the nozzle
    hc = canvas(); line(hc, 0, 28, 20, 28, BRASS)
    person(hc, 22, 28, 1, 'hose'); person(hc, 30, 28, 1, 'hose')
    line(hc, 22, 24, 33, 22, BRASS); setpx(hc, 34, 22, WHITE)
    save(F, 'm1_hose_crew', hc)
    # engine room: the steam main with the valve wheel's hub, the crewman at the wheel, the chief
    # with the start lever (up / pulled)
    sm = canvas(); line(sm, 60, 8, 127, 8, G_L); line(sm, 60, 9, 127, 9, G_D); setpx(sm, 96, 8, WHITE)
    save(F, 'm1_steam_main', sm)
    wc = canvas(); person(wc, 95, 28, -1, 'stand'); setpx(wc, 93, 12, FLAME); line(wc, 94, 12, 95, 10, FLAME)
    save(F, 'm1_wheel_crew', wc)
    ch = canvas(); person(ch, 112, 28, -1, 'stand', helmet=WHITE); save(F, 'm1_chief', ch)
    chw = canvas(); person(chw, 112, 28, -1, 'wave_up', helmet=WHITE); save(F, 'm1_chief_wave', chw)
    lu = canvas(); line(lu, 106, 20, 106, 14, WHITE); save(F, 'm1_lever_up', lu)
    ld = canvas(); line(ld, 106, 20, 103, 14, WHITE); save(F, 'm1_lever_down', ld)

# ==================================================================== m1_leak: 12 frames
SEAM = [(6, y) for y in range(11, 20)] + [(x, 19) for x in range(6, 9)] + \
       [(8, y) for y in range(19, 10, -1)] + [(x, 11) for x in range(8, 5, -1)]
def leak():
    F = 'm1_leak'
    rnd = random.Random(1)
    jet, spurt, puddle, seam, sparks = [], [], [], [], []
    for k in range(12):
        im = canvas()                                         # the jet into the room
        for i in range(26):
            x = 6 + i; y = 15 + (i * i) / 70.0 + (rnd.random() - 0.5) * 1.5
            setpx(im, x, y, FOAM if (i + k) % 3 else SEA_L)
            if i % 4 == 0: setpx(im, x, y - 1, SEA_L)
        jet.append(im)
        sp = canvas()                                         # thin spurts from the plate's edges
        for i in range(6 - k // 2):
            setpx(sp, 9 + i, 12 + i * i / 8.0 + (k % 2), FOAM); setpx(sp, 9 + i, 18 + i * i / 8.0, SEA_L)
        spurt.append(sp)
        pu = canvas()                                         # the puddle, spreading to the right
        wl = 20 + k * 5
        for x in range(6, 6 + wl):
            setpx(pu, x, 28, SEA_L if dith(0.7, x, 28) else SEA)
            if x < 6 + wl - 10: setpx(pu, x, 27, SEA if dith(0.4, x + k, 27) else K)
        puddle.append(pu)
        se = canvas()                                         # the weld seam: 0-8 progress, 9-11 cooling
        prog = len(SEAM) if k >= 9 else int((k + 1) * len(SEAM) / 9)
        for j, (sx, sy) in enumerate(SEAM[:prog]):
            if k >= 9: col = [RORANGE, EMBER, G_L][k - 9]
            else:
                age = prog - j
                col = YELLOW if age <= 2 else ORANGE if age <= 8 else RORANGE
            setpx(se, sx, sy, col)
        seam.append(se)
        spk = canvas()                                        # the torch's sparks at the seam's head
        if k < 9:
            tx, ty = SEAM[min(prog, len(SEAM) - 1)]
            setpx(spk, tx + 1, ty, WHITE)
            for i in range(7):
                a = rnd.random() * 1.6 - 0.2; v = 1 + rnd.random() * 5
                setpx(spk, tx + 1 + math.cos(a) * v, ty + math.sin(a) * v, [WHITE, YELLOW, AMBER][i % 3])
        sparks.append(spk)
    save_frames(F, 'm1_leak_jet', jet); save_frames(F, 'm1_leak_spurt', spurt)
    save_frames(F, 'm1_puddle', puddle); save_frames(F, 'm1_weld_seam', seam)
    save_frames(F, 'm1_weld_sparks', sparks)

# ==================================================================== m1_fire: 16 frames
def fire():
    F = 'm1_fire'
    spray, smoke = [], []
    for k in range(16):
        t_idx, a = k // 4, k % 4                              # spray: 4 targets x 4 frames
        im = canvas(); tx, ty = FIRES[t_idx] + 6, 24
        for i in range(18):
            t = ((i / 18.0) + a * 0.25) % 1.0
            x = 35 + (tx - 35) * t; y = 22 - 7 * math.sin(math.pi * t) + (ty - 22) * t
            setpx(im, x, y, FOAM if i % 2 else WHITE)
            if i % 3 == 0: setpx(im, x + 1, y + 1, SEA_L)
        spray.append(im)
        sm = canvas()                                         # smoke under the ceiling: 0-11 dense, 12-15 thinning
        dens = 0.7 if k < 12 else 0.7 - (k - 11) * 0.17
        for y in range(3, 9):
            for x in range(40, 128):
                if dith(dens * (1 - (y - 3) / 7), x + k, y): setpx(sm, x, y, G_D if y < 6 else G_NB)
        smoke.append(sm)
    save_frames(F, 'm1_spray', spray); save_frames(F, 'm1_ceiling_smoke', smoke)

def firefx():
    F = 'm1_firefx'                                           # 12x12, 8 frames
    src = load('m7_break_fire_spritesheet.png')
    die, steam = [], []
    for k in range(8):
        fr = src.crop(((k % 6) * 12, 0, (k % 6) * 12 + 12, 12))
        im = canvas(12, 12); cut = int((k + 1) * 12 / 9)
        im.paste(fr.crop((0, cut, 12, 12)), (0, cut))
        if k >= 5:
            for x in (3, 6, 8): setpx(im, x, 11, EMBER)
        die.append(im)
        st = canvas(12, 12)
        if k < 7:
            for j in range(12):
                x = 1 + j % 9; y = 11 - k - (j * 3) % 5
                if dith(0.65 - k * 0.08, x, y): setpx(st, x, y, G_L if k < 3 else G_D)
        steam.append(st)
    save_frames(F, 'm1_fire_die', die); save_frames(F, 'm1_steam_puff', steam)

# ==================================================================== m1_turret: 5 frames
# mode_9's grey tones 110 / 135 / 160 / 200 sit 2x apart and merge on the panel: spread them
GREY_SPREAD = {(110, 110, 110): G_NB, (135, 135, 135): G_D, (160, 160, 160): G_M, (200, 200, 200): WHITE}
def turret():
    F = 'm1_turret'
    save(F, 'm1_turret_side', remap(load('m9_turret_side.png'), GREY_SPREAD))
    # v5 (the user: part of the barrel was plain white; shade it and give it some detail): the cradle /
    # recoil parts under the barrel come from mode_9's art with a shaded grey ramp, the barrel itself is
    # redrawn: a round tube lit from above (light edge, a thin white highlight, mid, dark underside),
    # two darker hoops, and a swollen muzzle with a light face.
    src = load('m9_barrels_low.png')
    bar = canvas()
    shade = {(255, 255, 255): G_L, (200, 200, 200): G_L, (160, 160, 160): G_M, (135, 135, 135): G_M,
             (110, 110, 110): G_D, (40, 40, 40): G_NB, (0, 0, 0): K}
    for y in range(15, H):
        for x in range(W):
            p = src.getpixel((x, y))
            if p[3] and p[:3] in shade: bar.putpixel((x, y), shade[p[:3]])
    def tube(out, d):
        """The barrel lowered d px at the muzzle: pivots at x 21, drawn column by column at this slope
        (shifting the columns of one drawing made a sawtooth)."""
        slope = -0.25 + d / 34.0
        for x in range(21, 55):
            top = int(round(12.5 + (x - 21) * slope))
            rows = [G_L, WHITE, G_L, G_M, G_D]                # top -> bottom across the tube
            if x >= 40: rows = [G_L, WHITE, G_M, G_D]        # the chase is thinner
            if x >= 51: rows = [G_L, G_L, WHITE, G_M, G_D, G_D]; top -= 1     # the muzzle swell
            for k, c_ in enumerate(rows):
                if x in (31, 39) and 0 < k < len(rows) - 1: c_ = G_D if k < len(rows) - 2 else G_NB   # hoops
                setpx(out, x, top + k, c_)
        mt = int(round(12.5 + 34 * slope)) - 1
        for k, c_ in enumerate([G_L, WHITE, WHITE, G_L, G_M, G_D]): setpx(out, 55, mt + k, c_)       # muzzle face
    droop = []
    for d in (9, 6, 3, 0, -1):                                # lowered 9, 6, 3, 0 px at the tip, then 1 px overshoot
        out = bar.copy(); tube(out, d); droop.append(out)
    save_frames(F, 'm1_barrels_droop', droop)
    smoke = []
    for k in range(5):
        im = canvas()
        for j in range(12):
            x = 20 + (j * 5) % 11 + (k // 2) % 2; y = 10 - ((k * 2 + j * 3) % 12)
            if y >= 0 and dith(0.5, x, y): setpx(im, x, y, G_D if j % 2 else G_NB)
        smoke.append(im)
    save_frames(F, 'm1_turret_smoke', smoke)
    deck = canvas(); line(deck, 41, 24, 127, 24, G_M)
    for x in range(41, 128, 3): setpx(deck, x, 22, G_D)
    save(F, 'm1_deck', deck)
    for name, pose in (('m1_wrench_up', 'hit_up'), ('m1_wrench_down', 'hit_down')):
        im = canvas(); person(im, 18, 14, 1, pose); save(F, name, im)
    for name, pose in (('m1_deck_crew', 'stand'), ('m1_deck_crew_wave', 'wave_up')):
        im = canvas(); person(im, 62, 23, -1, pose, helmet=WHITE); save(F, name, im)
    for name, col in (('m1_mount_lamp_red', RED_B), ('m1_mount_lamp_off', RED_D), ('m1_mount_lamp_green', GREEN_B)):
        im = canvas(); rect(im, 6, 15, 7, 16, col); save(F, name, im)

# ==================================================================== m1_engine: 5 frames
def engine():
    F = 'm1_engine'
    wheel, jet = [], []
    for k in range(5):
        im = canvas(); cx, cy = 96, 8                          # the valve wheel, 0-3 turned in 3 steps
        for a in range(8):
            ang = a * math.pi / 4 + min(k, 3) * 0.5
            setpx(im, cx + round(3 * math.cos(ang)), cy + round(3 * math.sin(ang)), RED_B)
        wheel.append(im)
        st = canvas()                                          # the steam jet: 0-1 full (flicker), 2-4 shorter
        length = [16, 16, 11, 6, 2][k]
        for i in range(length + 1):
            for j in range(3):
                x = 74 + i; y = 9 + j + i // 3
                if dith(0.85 - i * 0.04, x + k, y): setpx(st, x, y, WHITE if i < 5 else G_L)
        jet.append(st)
    save_frames(F, 'm1_valve_wheel', wheel); save_frames(F, 'm1_steam_jet', jet)
    src = remap(load('m5_engine_spritesheet.png'), {ST[:3]: ST_L, ST_L[:3]: WHITE, (200, 200, 200): G_M, (160, 160, 160): G_D})
    save_frames('m1_engine_bg', 'm1_engine_bg', [src.crop((k * W, 0, k * W + W, H)) for k in range(4)])

# ==================================================================== m1_silhouette: 12 frames
def cons1_full_mask():
    a = load('cons_1_1_background.png').convert('RGB'); m = Image.new('L', (W, H), 0)
    for y in range(H):
        for x in range(W):
            if a.getpixel((x, y)) != (0, 0, 0): m.putpixel((x, y), 255)
    o = Image.new('L', (W + 2, H + 2), 0); o.paste(m, (1, 1)); ImageDraw.floodfill(o, (0, 0), 128)
    for y in range(H):
        for x in range(W):
            if o.getpixel((x + 1, y + 1)) == 0: m.putpixel((x, y), 255)   # the bow outline, filled
    return m
def silhouette():
    F = 'm1_silhouette'
    m = cons1_full_mask(); bb = m.getbbox()
    bulk = [bb[0] + (bb[2] - bb[0]) * i // 4 for i in range(1, 4)]
    def edge(x, y):
        return any(not (0 <= x + dx < W and 0 <= y + dy < H and m.getpixel((x + dx, y + dy)))
                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    comps = [canvas() for _ in range(4)]; outline = canvas()
    for y in range(H):
        for x in range(W):
            if not m.getpixel((x, y)): continue
            if edge(x, y): outline.putpixel((x, y), WHITE)
            elif x not in bulk: comps[sum(1 for b in bulk if x >= b)].putpixel((x, y), WHITE)
    # WHITE art, tinted in Godot by self_modulate (exact palette colours: red / dark red / green /
    # dark green / white; the outline light grey / dark grey / white)
    for i, im in enumerate(comps): save(F, f'm1_sil_comp_{i + 1}', im)
    save(F, 'm1_sil_outline', outline)
    sweep = []
    for k in range(12):                                       # the finale's white sweep, stern -> bow
        im = canvas(); sx = bb[0] + int(k * (bb[2] - bb[0] + 4) / 11)
        for y in range(H):
            for x in range(W):
                if not m.getpixel((x, y)): continue
                if sx - 4 <= x <= sx and (x >= sx - 1 or dith(0.5, x, y)): im.putpixel((x, y), WHITE)
                elif edge(x, y) and x <= sx: im.putpixel((x, y), WHITE)
        sweep.append(im)
    save_frames(F, 'm1_sil_sweep', sweep)
    return bb

# ==================================================================== m1_cruiser: 100x18, 3 frames
def cruiser():
    F = 'm1_cruiser'
    full = cons1_full_mask(); m0 = full.crop(full.getbbox())
    cw = 94; m = m0.resize((cw, round(m0.size[1] * cw / m0.size[0])), Image.NEAREST); ch = m.size[1]
    ship = canvas(100, 18); oy = 18 - ch
    for y in range(ch - 6):                                   # v4: close the 1-px gaps of the scaled mask in
        for x in range(1, cw - 1):                            # the superstructure (they made a checkerboard)
            if not m.getpixel((x, y)) and m.getpixel((x - 1, y)) and m.getpixel((x + 1, y)): m.putpixel((x, y), 255)
    for y in range(ch):
        for x in range(cw):
            if not m.getpixel((x, y)): continue
            top = y == 0 or not m.getpixel((x, y - 1))
            if y >= ch - 2: col = RED_B
            elif y >= ch - 6: col = WHITE if top else G_D if y == ch - 6 else G_L   # shadow under the superstructure
            else:
                # v4 (the user: 'nagyon világos ... az árnyalással kéne kezelni ... ne egyszínű legyen'):
                # mid-grey body, lit from the upper left: light top and left edges, dark right edges
                inside = lambda xx, yy: 0 <= xx < cw and 0 <= yy < ch and m.getpixel((xx, yy))
                if top: col = G_L
                elif not inside(x + 1, y): col = G_D
                elif not inside(x - 1, y): col = G_L
                else: col = G_M
            ship.putpixel((x, y + oy), col)
    # superstructure details (canvas coordinates of this 100x18 sprite, see the layout in m1_draw v4 notes)
    px = ship.load()
    def det(x, y, c):
        if 0 <= x < 100 and 0 <= y < 18 and px[x, y][3]: px[x, y] = c
    for x in range(31, 56, 4): det(x, 9, K)                  # deckhouse windows
    for x in range(43, 47): det(x, 4, K if x % 2 else G_D)   # the bridge windows
    for y in range(6, 11): det(59, y, G_L); det(60, y, G_D); det(61, y, G_D)   # the funnel, shaded
    for x in (59, 60, 61): det(x, 5, K)                      # its black cap
    for x in range(20, 25): det(x, 10, G_D)                  # aft deckhouse underside
    for x in range(4, cw - 14, 7): setpx(ship, x, oy + ch - 4, K); setpx(ship, x + 1, oy + ch - 4, K)  # portholes
    tx, ty = cw - 28, oy + ch - 10                                          # the big fore turret
    d = ImageDraw.Draw(ship)
    d.rectangle((tx - 1, ty - 1, tx + 10, ty + 4), fill=K)              # a dark gap around the turret
    d.rectangle((tx, ty, tx + 9, ty + 3), fill=G_M); d.line((tx, ty, tx + 9, ty), fill=G_L)      # grey, light roof,
    d.line((tx + 9, ty + 1, tx + 9, ty + 3), fill=G_D); d.line((tx, ty + 3, tx + 9, ty + 3), fill=G_D)  # dark side + base
    d.line((tx + 10, ty + 1, tx + 25, ty - 1), fill=G_L); d.line((tx + 10, ty + 2, tx + 25, ty), fill=G_D)
    save(F, 'm1_cruiser', ship)
    waves = []
    for k in range(3):                                        # bow wave, right of the bow
        im = canvas(100, 18)
        for i in range(5): setpx(im, 94 + i, 17 - i // 2 - (1 if (i + k) % 3 == 0 else 0), FOAM if (i + k) % 2 else WHITE)
        waves.append(im)
    save_frames(F, 'm1_bow_wave', waves)
    return ch

# ==================================================================== m1_smoke_bank: 10 frames
def smoke_bank():
    F = 'm1_smoke_bank'
    src = load('m8_smoke.png'); frames = []
    for k in range(10):                                       # the smoke bank thins and recedes left
        im = canvas(); edge = 66 - k * 7; dens = max(0.0, 0.85 - k * 0.09)
        for y in range(0, 27):
            for x in range(0, max(0, edge)):
                p = src.getpixel(((x + k * 2) % W, min(y, 24)))
                if p[3] and dith(dens, x, y): im.putpixel((x, y), G_D if p[:3] == (160, 160, 160) else G_NB)
                elif y > 6 and dith(dens * 0.55, x + k, y): im.putpixel((x, y), G_NB)
        frames.append(im)
    save_frames(F, 'm1_smoke_bank', frames)

if __name__ == '__main__':
    fx(); big_blast(); room(); leak(); fire(); firefx(); turret(); engine()
    bb = silhouette(); ch = cruiser(); smoke_bank(); hull()     # hull() uses the cruiser layer
    print('silhouette bbox', bb, 'cruiser hull rows', ch)
