# Draws the layers of the mode_3 Aseprite drafts as PNGs: layers/<file>/<layer>.png, or
# <layer>_f1.png .. _fN.png for a layer with several frames (an animation, or a sheet of states
# that the design scene picks by frame). build_ase.sh turns them into art/m3_*.aseprite.
#   python m3_draw.py <repo>
import math, os, random, shutil, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m3_common import *

REPO = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
IMG = lambda n: Image.open(os.path.join(REPO, 'images', n)).convert('RGBA')


def canvas(w=W, h=H):
    return Image.new('RGBA', (w, h), T)


def save(file, layer, im, frame=None):
    d = os.path.join(HERE, 'layers', file); os.makedirs(d, exist_ok=True)
    im.save(os.path.join(d, f'{layer}.png' if frame is None else f'{layer}_f{frame}.png'))


def frames(file, layer, ims):
    for i, im in enumerate(ims): save(file, layer, im, i + 1)


# ======================================================================== the aircraft
def draw_aircraft():
    im = canvas(*BOMBER_CANVAS); bomber(im, 16, 6); save('m3_bomber', 'm3_bomber', im)

    out = []
    for i in range(9):
        x, y, pitch, roll = p4_fall(2 * i)
        im = canvas(*FALL_CANVAS)
        r = roll if abs(roll) > 0.25 else math.copysign(0.25, roll)
        bomber(im, 18, 16, 1.0, ang=pitch, roll=r, wing=False, prop=False)
        out.append(im)
    frames('m3_bomber_fall', 'm3_bomber_fall', out)

    out = []
    for span in REAR_SPANS:
        for b in REAR_BANKS:
            im = canvas(*REAR_CANVAS); bomber_rear(im, 16, 12, span, -b); out.append(im)
    for r in REAR_ROLLS:
        im = canvas(*REAR_CANVAS); bomber_rear(im, 16, 12, REAR_SPANS[2], r, lwing=False); out.append(im)
    frames('m3_bomber_rear', 'm3_bomber_rear', out)

    frames('m3_fighter', 'm3_fighter', [_f(24, 16, 12, 8, 1.0, a) for a in FIGHTER_ANGLES])
    frames('m3_fighter_far', 'm3_fighter_far', [_f(*FAR_CANVAS, 8, 6, FAR_SC, a) for a in FIGHTER_ANGLES])

    im = canvas(*BIG_CANVAS); fighter(im, 28, 16, BIG_SC, pilot=True); save('m3_fighter_big', 'm3_fighter_big', im)
    for ph in (0, 1):
        im = canvas(*BIG_CANVAS); full = canvas(*BIG_CANVAS)
        fighter(full, 28, 16, BIG_SC, prop_phase=ph)
        base = canvas(*BIG_CANVAS); fighter(base, 28, 16, BIG_SC)
        a, b = full.load(), base.load(); p = im.load()                  # only the prop pixels
        for y in range(im.height):
            for x in range(im.width):
                if a[x, y] != b[x, y]: p[x, y] = a[x, y]
        save('m3_fighter_big', 'm3_fighter_big_prop', im, ph + 1)
    im = canvas(*BIG_CANVAS); fighter(im, 28, 17, BIG_SC, ang=-24, prop_phase=0, pilot=True)
    save('m3_fighter_big', 'm3_fighter_big_climb', im)


def _f(w, h, cx, cy, sc, a):
    im = canvas(w, h); fighter(im, cx, cy, sc, ang=a, prop_phase=0); return im


# ======================================================================== part 1: takeoff
def draw_takeoff():
    F = 'm3_takeoff'
    im = canvas(); d = ImageDraw.Draw(im)
    d.rectangle((0, 23, W - 1, 26), fill=ST0); d.line((0, 23, W - 1, 23), fill=ST2)          # deck edge
    for x in range(4, W, 10): d.line((x, 24, x, 26), fill=ST1)
    d.rectangle((0, 0, 22, 22), fill=G2); d.rectangle((2, 2, 8, 6), fill=G1)               # superstructure
    d.rectangle((12, 3, 18, 5), fill=G1); d.line((14, 8, 14, 22), fill=G3)
    d.rectangle((50, 21, 58, 22), fill=G3); d.rectangle((52, 19, 56, 21), fill=G4)           # turntable post
    d.line((0, 18, CAT_RAIL_END, 18), fill=G7); d.line((0, 21, CAT_RAIL_END, 21), fill=G4)   # catapult truss
    for x in range(0, CAT_RAIL_END, 6):
        d.line((x, 18, x + 3, 21), fill=G5); d.line((x + 3, 21, x + 6, 18), fill=G5)
    d.rectangle((CAT_RAIL_END - 2, 18, CAT_RAIL_END, 22), fill=G5)                           # rail end
    d.rectangle((0, 15, 10, 21), fill=G4, outline=G3); d.line((1, 16, 9, 16), fill=G6)      # breech
    d.line((120, 0, 120, 4), fill=G4); d.line((117, 4, 123, 4), fill=G4)                     # lamp bracket
    d.ellipse((116, 5, 124, 12), fill=DRED); d.rectangle((116, 11, 124, 13), fill=G3)
    d.point((118, 7), fill=RED2)
    save(F, 'm3_cat_bg', im)

    im = canvas(); d = ImageDraw.Draw(im)
    d.ellipse((116, 5, 124, 12), fill=RED); d.point((118, 7), fill=YELLOW); d.point((119, 7), fill=ORANGE)
    d.rectangle((116, 11, 124, 13), fill=G3)
    for a in (200, 240, 290, 330):
        x0 = 120 + 7 * math.cos(math.radians(a)); y0 = 9 + 7 * math.sin(math.radians(a))
        x1 = 120 + 10 * math.cos(math.radians(a)); y1 = 9 + 10 * math.sin(math.radians(a))
        d.line((x0, y0, x1, y1), fill=RED)
    save(F, 'm3_cat_lamp_on', im)

    im = canvas(); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = TROLLEY
    d.rectangle((x0, y0, x1, y1), fill=G3); d.line((x0, y0, x1, y0), fill=G6)
    d.line((x0 + 3, y0 - 2, x0 + 3, y0), fill=G4); d.line((x1 - 3, y0 - 2, x1 - 3, y0), fill=G4)   # cradle arms
    save(F, 'm3_cat_trolley', im)

    out = []
    for k in range(8):
        im = canvas(); puff(im, 10 - k, 16 - k // 3, 3 + k * 1.4, max(0.2, 1 - k * 0.06), seed=3); out.append(im)
    frames(F, 'm3_cat_puff', out)

    # our cruiser in the wide shot: the m4_destroyer drawing + a catapult and crane amidships
    im = canvas(); ship = IMG('m4_destroyer.png'); im.paste(ship, (-6, 13), ship)
    d = ImageDraw.Draw(im)
    d.line((25, 13, 40, 11), fill=G8); d.line((25, 14, 40, 12), fill=G5)                     # catapult
    d.line((27, 14, 27, 16), fill=G5); d.line((36, 12, 36, 15), fill=G5)
    d.line((20, 16, 20, 8), fill=G6); d.line((20, 8, 25, 11), fill=G6)                       # crane
    save(F, 'm3_cruiser', im)

    out = []
    for k in range(8):
        im = canvas()
        if k < 6: puff(im, 34 - k, 11 - k // 2, 2 + k, 1 - k * 0.12, seed=5)
        out.append(im)
    frames(F, 'm3_cruiser_puff', out)

    im = canvas(); d = ImageDraw.Draw(im)
    for i, x in enumerate((104, 111, 118)):
        y = 24 + (i % 2)
        d.line((x, y, x + 4, y), fill=G6); d.point((x + 1, y - 1), fill=G6); d.point((x + 4, y - 1), fill=G5)
    save(F, 'm3_bomber_dots', im)


# ======================================================================== part 2: chase
def sea_tilted(im, y0, ang, pivot=96):
    px = im.load(); t = math.tan(math.radians(ang))
    for x in range(W):
        yh = y0 + (x - pivot) * t
        for y in range(max(0, math.ceil(yh)), H):
            px[x, y] = SEA_L if y - yh < 1 else (SEA_D if (y + x // 6) % 3 == 0 else SEA)


def pilot_img(look_down):
    im = canvas(); d = ImageDraw.Draw(im); px = im.load()
    dy = 1 if look_down else 0; hx = 46
    d.polygon([(18, 31), (26, 23), (66, 23), (76, 31)], fill=BROWN)                          # leather jacket
    d.polygon([(24, 27), (36, 22), (40, 26), (28, 29)], fill=G10)                            # scarf tail
    d.rectangle((38, 21, 58, 25), fill=WHITE); d.line((40, 24, 56, 24), fill=G10)            # white scarf
    d.ellipse((hx - 13, 1 + dy, hx + 11, 25 + dy), fill=BRASS_D)                             # leather cap
    d.arc((hx - 13, 1 + dy, hx + 11, 25 + dy), 200, 320, fill=BROWN)
    d.line((hx - 2, 2 + dy, hx - 6, 22 + dy), fill=BROWN)                                    # seam
    d.polygon([(hx + 2, 10 + dy), (hx + 12, 9 + dy), (hx + 15, 14 + dy), (hx + 13, 16 + dy), (hx + 13, 20 + dy),
               (hx + 9, 23 + dy), (hx + 2, 22 + dy)], fill=CREAM)                            # face
    d.line((hx + 9, 19 + dy, hx + 11, 19 + dy), fill=BRASS)                                  # mouth
    d.line((hx + 3, 13 + dy, hx + 3, 21 + dy), fill=BRASS)                                   # cheek shade
    d.rectangle((hx - 9, 11 + dy, hx - 3, 21 + dy), fill=BROWN)                              # ear flap
    d.point((hx - 6, 19 + dy), fill=BRASS)
    d.line((hx - 12, 8 + dy, hx + 4, 9 + dy), fill=BROWN); d.line((hx - 12, 9 + dy, hx + 4, 10 + dy), fill=BROWN)
    lx, ly = hx + 9, 11 + dy
    d.ellipse((lx - 5, ly - 4, lx + 5, ly + 4), fill=BRASS); d.ellipse((lx - 4, ly - 3, lx + 4, ly + 3), fill=ST1)
    d.ellipse((lx + 5, ly - 3, lx + 8, ly + 3), fill=BRASS)                                  # far lens edge
    if look_down:                                # the formation, tiny, in the lens
        for bx, by in ((lx - 2, ly + 1), (lx + 1, ly), (lx + 3, ly + 2)): px[bx, by] = K
        d.line((lx - 3, ly + 2, lx + 3, ly + 2), fill=SEA)
    else:
        px[lx - 2, ly - 2] = WHITE; px[lx - 1, ly - 2] = G10
    return im


def draw_chase():
    F = 'm3_pilot'
    out = []
    for e in range(HORIZON_STATES):
        im = canvas(); sea_tilted(im, *p2_horizon(e)); out.append(im)
    frames(F, 'm3_pilot_horizon', out)
    im = canvas(); d = ImageDraw.Draw(im)
    d.rectangle((78, 0, 80, 31), fill=G3); d.line((78, 0, 78, 31), fill=G5); d.rectangle((0, 0, 127, 1), fill=G2)
    save(F, 'm3_pilot_canopy', im)
    save(F, 'm3_pilot', pilot_img(False))
    save(F, 'm3_pilot_down', pilot_img(True))

    out = []
    for st in STICK_STATES:
        im = canvas(); d = ImageDraw.Draw(im)
        a = math.radians(st); bx, by = 104, 34
        tx, ty = bx + 13 * math.sin(a), by - 13 * math.cos(a)
        d.line((bx, by, tx, ty), fill=G4, width=2)
        d.ellipse((tx - 4, ty - 4, tx + 4, ty + 4), fill=BROWN)                              # gloved hand
        d.line((tx - 3, ty - 1, tx + 2, ty - 1), fill=BRASS_D)
        out.append(im)
    frames('m3_stick', 'm3_stick', out)

    # goggles extreme close-up: static frame + lenses, then the reflection / glint sheet
    F = 'm3_goggles'
    im = canvas(); d = ImageDraw.Draw(im); px = im.load()
    d.rectangle((0, 0, W - 1, H - 1), fill=BRASS_D)
    d.polygon([(52, 31), (58, 14), (70, 14), (76, 31)], fill=CREAM); d.line((58, 14, 52, 31), fill=BRASS)
    for x in range(0, W, 7): d.point((x, 1), fill=BROWN)
    LENSES = (32, 96)
    for cx in LENSES:
        cy, r = 15, 13
        d.ellipse((cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2), fill=BRASS)
        d.ellipse((cx - r - 1, cy - r - 1, cx + r + 1, cy + r + 1), fill=BRASS_D)
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 > r * r: continue
                hz = cy + 4 + ((x - cx) ** 2) * 0.03                                         # curved horizon
                px[x, y] = (SEA if (y + x // 4) % 3 else SEA_D) if y > hz else (ST0 if y < cy - 6 else ST1)
        px[cx - 7, cy - 8] = WHITE; px[cx - 6, cy - 8] = G10
    save(F, 'm3_goggles', im)
    out = []
    for k in range(P2_STICK - P2_GOGGLES):
        im = canvas(); px = im.load()
        for cx in LENSES:
            cy, r = 15, 13
            inside = lambda x, y, rr=r - 1: (x - cx) ** 2 + (y - cy) ** 2 <= rr * rr
            shift = max(0, 12 - 4 * k)
            for ox, oy in ((-7, 0), (-1, -2), (5, 1)):                                       # bombers from above
                bx, by = cx + ox - shift + k // 4, cy + oy + 1
                for x, y in [(bx + i, by) for i in range(-2, 3)] + [(bx, by - 1), (bx, by + 1), (bx, by + 2), (bx - 1, by + 2), (bx + 1, by + 2)]:
                    if inside(x, y): px[x, y] = K
            g = k - (4 if cx == 32 else 6)                                                    # glint
            if 0 <= g < 5:
                for t in range(-r, r + 1):
                    for w_ in (0, 1):
                        x = cx - r + g * 6 + t // 2 + w_; y = cy + t
                        if inside(x, y): px[x, y] = WHITE
        out.append(im)
    frames(F, 'm3_goggles_reflect', out)


# ======================================================================== part 3: sight
def sight_frame():
    im = canvas(); d = ImageDraw.Draw(im)
    d.polygon([(0, 0), (6, 0), (12, 31), (0, 31)], fill=G2); d.line((6, 0, 12, 31), fill=G4)
    d.polygon([(127, 0), (121, 0), (115, 31), (127, 31)], fill=G2); d.line((121, 0, 115, 31), fill=G4)
    d.rectangle((54, 29, 74, 31), fill=G3); d.line((56, 28, 72, 28), fill=G5)
    return im


def draw_sight():
    F = 'm3_sight'
    out = []
    for a in SIGHT_ANGLES:
        im = canvas(); sea_tilted(im, 24, a, pivot=64); out.append(im)
    frames(F, 'm3_sight_horizon', out)
    save(F, 'm3_sight_frame', sight_frame())
    out = []
    for r in RING_RADII:                       # white: the scene tints it mint (and flashes it white)
        im = canvas(); d = ImageDraw.Draw(im); cx, cy = RC
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=WHITE)
        for a, b in (((cx, cy - r - 2), (cx, cy - r + 2)), ((cx, cy + r - 2), (cx, cy + r + 2)),
                     ((cx - r - 2, cy), (cx - r + 2, cy)), ((cx + r - 2, cy), (cx + r + 2, cy))):
            d.line((a, b), fill=WHITE)
        im.load()[cx, cy] = WHITE
        out.append(im)
    frames('m3_sight_ring', 'm3_sight_ring', out)

    F = 'm3_grip'
    im = canvas(); d = ImageDraw.Draw(im)
    d.rectangle((10, 8, 36, 31), fill=G3); d.line((11, 8, 11, 31), fill=G5)                 # grip
    for y in range(14, 31, 3): d.line((12, y, 35, y), fill=G2)
    d.rectangle((14, 4, 32, 8), fill=G4)                                                     # button housing
    d.ellipse((19, 3, 27, 7), fill=RED); d.point((21, 4), fill=YELLOW)                       # fire button
    for y in (12, 17, 22, 27):                                                               # gloved fingers
        d.ellipse((33, y, 43, y + 5), fill=BROWN); d.line((36, y + 1, 41, y + 1), fill=BRASS_D)
    save(F, 'm3_grip', im)
    out = []
    for st in range(3):
        im = canvas(); d = ImageDraw.Draw(im)
        if st == 0:
            d.rectangle((15, 1, 31, 6), fill=YELLOW)
            for x in range(15, 31, 4): d.line((x, 6, x + 4, 1), fill=K)
            d.line((14, 6, 14, 2), fill=G6)                                                  # hinge
        elif st == 1:
            d.polygon([(15, 6), (21, -2), (25, 0), (19, 7)], fill=YELLOW); d.line((17, 5, 22, -1), fill=K)
        else:
            d.rectangle((12, -1, 15, 6), fill=YELLOW); d.line((12, 3, 15, 0), fill=K)
        out.append(im)
    frames(F, 'm3_grip_cover', out)
    im = canvas(); ImageDraw.Draw(im).ellipse((19, 3, 27, 7), fill=WHITE); save(F, 'm3_grip_glint', im)

    out = []
    for tx, ty in THUMB_TIPS:
        im = canvas(); d = ImageDraw.Draw(im)
        d.line((47, 16, tx + 3, ty + 1), fill=BROWN, width=5)
        d.ellipse((tx, ty - 2, tx + 5, ty + 3), fill=BROWN)
        d.line((tx + 1, ty - 1, tx + 3, ty - 2), fill=BRASS_D); d.line((44, 13, tx + 6, ty - 1), fill=BRASS_D)
        out.append(im)
    frames('m3_thumb', 'm3_thumb', out)


# ======================================================================== part 4: kill (baked effects)
def draw_kill():
    out = []
    for k in range(P4_WIDE):
        im = canvas(); d = ImageDraw.Draw(im); px = im.load()
        bx, by = RC; drop = p4_drop(k)
        if k < P4_WING:                          # tracers from the two wing guns, converging
            for (x0, y0) in ((8, 31), (120, 31)):
                for j in range(6):
                    t = (k * 0.2 + j * 0.17) % 1.0
                    x = x0 + (bx - x0) * t; y = y0 + (by - y0) * t
                    d.line((x, y, x + (bx - x0) * 0.05, y + (by - y0) * 0.05), fill=YELLOW if j % 2 else ORANGE)
            if k % 2 == 0:                      # muzzle flashes
                for x0 in (14, 113):
                    d.polygon([(x0 - 2, 31), (x0, 26), (x0 + 2, 31)], fill=YELLOW); px[x0, 27] = WHITE
        if 4 <= k < 10:                          # hits: sparks on the right engine
            r = random.Random(k)
            for i in range(5): d.point((bx + 5 + r.randint(-2, 2), by + r.randint(-2, 2)), fill=WHITE)
        if k >= 8:                               # smoke streams back toward us
            for j in range(min(6, k - 7)):
                puff(im, bx + 6 + j * 2, by + 2 + drop + j * 3, 1.5 + j * 0.8, 0.8 - j * 0.1, seed=j, cols=(G5, G4, G3))
        if k >= P4_WING:                         # the broken wing tumbles away left
            j = k - P4_WING
            d.polygon(xf([(-4, -0.5), (4, -0.5), (4, 0.5), (-4, 0.5)], bx - 8 - j * 3, by + j * j // 2, 1.0, j * 40), fill=ST2)
        out.append(im)
    frames('m3_kill_fx', 'm3_kill_fx', out)

    out = []
    for i in range(24):                          # the smoke trail of the fall, one frame per 2
        im = canvas(); k = 2 * i
        for j in range(min(k, 18)):
            x, y, _, _ = p4_fall(j)
            age = k - j; dens = max(0.0, 0.9 - age * TRAIL_FADE)
            if dens > 0.05 and y > -3:
                puff(im, x - 3, y - 1, 2.2 + min(2.5, age * 0.12), dens, seed=j, cols=(G7, G5, G4))
        out.append(im)
    frames('m3_kill_trail', 'm3_kill_trail', out)

    # a small engine fire for the small bombers: the flame part of each m7_break_fire frame
    gif = Image.open(os.path.join(REPO, 'images', 'm7_break_fire.gif')); out = []
    for i in range(gif.n_frames):
        gif.seek(i); out.append(gif.convert('RGBA').crop((2, 4, 10, 12)))
    frames('m3_engine_fire', 'm3_engine_fire', out)


if __name__ == '__main__':
    shutil.rmtree(os.path.join(HERE, 'layers'), ignore_errors=True)
    draw_aircraft(); draw_takeoff(); draw_chase(); draw_sight(); draw_kill()
    for f in sorted(os.listdir(os.path.join(HERE, 'layers'))):
        print(f, len(os.listdir(os.path.join(HERE, 'layers', f))), 'files')
