# Draws the layers of the mode_5 Aseprite drafts as PNGs: layers/<file>/<layer>.png, or
# <layer>_f1.png .. _fN.png for an animated layer. build_ase.sh turns them into art/m5_*.aseprite.
#   python m5_draw.py <repo>
import math, os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m5_common import *

REPO = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
tiny = ImageFont.truetype(os.path.join(REPO, 'fonts', 'smallest_pixel-7.ttf'), 10)


def canvas(w=W, h=H):
    return Image.new('RGBA', (w, h), (0, 0, 0, 0))


def save(file, layer, im, frame=None):
    d = os.path.join(HERE, 'layers', file); os.makedirs(d, exist_ok=True)
    im.save(os.path.join(d, f'{layer}.png' if frame is None else f'{layer}_f{frame}.png'))


# ======================================================================== m5_telegraph
def polar(x, y):
    nx, ny = (x + 0.5 - PIV[0]) / RX, (PIV[1] - (y + 0.5)) / RY
    return math.hypot(nx, ny), ny, math.degrees(math.atan2(ny, nx))


def divider_pixels():
    im = canvas(); d = ImageDraw.Draw(im)
    for a in EDGES:
        x0, y0 = ell(a, 0.60); x1, y1 = ell(a, 0.98)
        d.line((round(x0), round(y0), round(x1), round(y1)), fill=DBRASS)
    return im


def label_pos(i, o, d):
    mid = (EDGES[i] + EDGES[i + 1]) / 2
    cx, cy = ell(mid, 0.79)
    w = d.textlength(o.upper(), font=tiny)
    return round(cx - w / 2), round(cy - 5.5)


def window_pixels(i):
    out = []
    for y in range(H):
        for x in range(W):
            r, ny, a = polar(x, y)
            if 0.62 <= r <= 0.96 and ny >= 0 and EDGES[i + 1] <= a <= EDGES[i]:
                out.append((x, y))
    return out


def telegraph():
    F = 'm5_telegraph'
    div = divider_pixels(); dpx = div.load()
    # the face: brass rim, black face, unlit windows with grey labels, dividers, base plate
    face = canvas(); px = face.load(); d = ImageDraw.Draw(face); d.fontmode = '1'
    for y in range(H):
        for x in range(W):
            r, ny, a = polar(x, y)
            if ny < -0.04: continue
            if r <= 1.0: px[x, y] = K
            elif r <= 1.09: px[x, y] = BRASS if ny > 0.55 else DBRASS
    for i in range(4):
        for (x, y) in window_pixels(i): px[x, y] = G1
    face.alpha_composite(div)
    for i, o in enumerate(ORDERS):
        d.text(label_pos(i, o, d), o.upper(), fill=G6, font=tiny)
    d.line((PIV[0] - RX - 4, 31, PIV[0] + RX + 4, 31), fill=DBRASS)
    save(F, 'm5_tg_face', face)
    # the lit windows: WHITE with a black label; Godot tints them (self_modulate): yellow = the
    # ordered speed, red = FLANK, dark brass = the previous order, untinted = the 2-frame flash
    for i, o in enumerate(ORDERS):
        win = canvas(); wp = win.load(); wd = ImageDraw.Draw(win); wd.fontmode = '1'
        for (x, y) in window_pixels(i):
            if dpx[x, y][3] == 0: wp[x, y] = WHITE
        wd.text(label_pos(i, o, wd), o.upper(), fill=K, font=tiny)
        save(F, f'm5_tg_win_{o}', win)
    # the pointer: one frame per 5 degrees, 180 (rest, lying left) .. 25 (past FLANK)
    for k in range(PTR_FRAMES):
        im = canvas(); d = ImageDraw.Draw(im)
        tx, ty = ell(ptr_angle(k), 0.56)
        d.line((PIV[0], PIV[1], round(tx), round(ty)), fill=WHITE, width=2)
        save(F, 'm5_tg_pointer', im, k + 1)
    hub = canvas(); d = ImageDraw.Draw(hub)
    d.ellipse((PIV[0] - 4, PIV[1] - 4, PIV[0] + 4, PIV[1] + 4), fill=BRASS, outline=DBRASS)
    d.point(PIV, fill=WHITE)
    save(F, 'm5_tg_hub', hub)
    bell = canvas(); d = ImageDraw.Draw(bell); bx, by = BELL
    d.polygon([(bx + 2, by + 1), (bx + 6, by + 1), (bx + 8, by + 7), (bx, by + 7)], fill=BRASS)
    d.line((bx + 3, by + 2, bx + 3, by + 5), fill=YELLOW)                       # a highlight
    d.line((bx, by + 7, bx + 8, by + 7), fill=DBRASS); d.point((bx + 4, by + 8), fill=DBRASS)
    d.point((bx + 4, by), fill=DBRASS)
    save(F, 'm5_tg_bell', bell)
    ring = canvas(); d = ImageDraw.Draw(ring)
    for k, c in ((0, YELLOW), (3, ORANGE)):
        box = (bx - 3 - k, by - 2 - k, bx + 11 + k, by + 11 + k)
        d.arc(box, 290, 70, fill=c); d.arc(box, 110, 250, fill=c)
    save(F, 'm5_tg_ring', ring)


# ======================================================================== m5_engine
PISTON_Y = [0, 3, 6, 3]          # top, half way, bottom, half way
PHASE = [0, 2, 1]                # the three cylinders' phase offsets


def engine():
    F = 'm5_engine'
    for f in range(4):
        im = canvas(); d = ImageDraw.Draw(im)
        d.rectangle((0, 0, ENGINE_W - 1, 31), fill=K)
        for x in range(0, ENGINE_W, 8): d.line((x, 0, x, 31), fill=G1)          # bulkhead ribs
        d.line((ENGINE_W - 1, 0, ENGINE_W - 1, 31), fill=ST1)                   # the frame edge
        d.rectangle((0, 29, ENGINE_W - 2, 31), fill=ST0); d.line((0, 29, ENGINE_W - 2, 29), fill=ST2)
        d.line((0, 25, ENGINE_W - 2, 25), fill=G7)                              # crankshaft
        for i in range(3):
            x0 = 3 + i * 16; ph = (f + PHASE[i]) % 4; p = PISTON_Y[ph]
            d.rectangle((x0, 4, x0 + 12, 19), fill=ST1, outline=ST2)            # cylinder
            d.rectangle((x0 + 2, 5, x0 + 10, 18), fill=K)                        # bore (cut-away)
            d.rectangle((x0 + 1, 2, x0 + 11, 4), fill=ST2)                       # head
            d.line((x0 + 2, 2, x0 + 10, 2), fill=ST3)
            pin = (x0 + 6 + [0, 2, 0, -2][ph], 25 + [-2, 0, 2, 0][ph])          # crank pin
            d.ellipse((x0 + 3, 22, x0 + 9, 28), outline=G6)                     # crank web
            d.line((x0 + 6, 9 + p, pin[0], pin[1]), fill=BRASS, width=2)        # connecting rod
            d.rectangle((x0 + 2, 6 + p, x0 + 10, 9 + p), fill=G10, outline=G8)  # piston
            d.line((x0 + 2, 8 + p, x0 + 10, 8 + p), fill=G7)                    # ring groove
            d.point(pin, fill=WHITE)
        save(F, 'm5_engine', im, f + 1)
        # steam from the head of the cylinder at the top of its stroke (shot 3 only)
        st = canvas(); d = ImageDraw.Draw(st)
        for i in range(3):
            if (f + PHASE[i]) % 4 == 0:
                x0 = 3 + i * 16
                d.line((x0 + 4, 1, x0 + 8, 1), fill=G10); d.line((x0 + 5, 0, x0 + 7, 0), fill=G8)
        save(F, 'm5_engine_steam', st, f + 1)


# ======================================================================== m5_ship_fx
def ship_fx():
    """128 x 16 canvas, our destroyer (ref) at x 50; its waterline row 13 is the sea surface."""
    F = 'm5_ship_fx'
    ref = canvas(W, 16); ref.alpha_composite(Image.open(os.path.join(REPO, 'images', 'm4_destroyer.png')).convert('RGBA'), (FX_OX, 0))
    save(F, 'ref_ship', ref)
    w = 13
    for k in range(3):
        bow = canvas(W, 16); d = ImageDraw.Draw(bow); bx = FX_OX + 55
        for dy, (a, b) in enumerate([(-6, 3), (-3, 3), (-1, 2 + (k == 1)), (1, 2 + (k == 2))]):
            d.line((bx + a, w - dy, bx + b, w - dy), fill=WHITE if dy else FOAM)
        for (dx, dy) in [[(5, 4), (7, 2), (4, 6)], [(6, 5), (8, 3), (3, 7)], [(4, 5), (9, 2), (6, 7)]][k]:
            d.point((bx + dx, w - dy), fill=WHITE)
        d.line((bx - 14, w + 1, bx + 4, w + 1), fill=FOAM)
        save(F, 'm5_bow_wave', bow, k + 1)
        wake = canvas(W, 16); d = ImageDraw.Draw(wake); sx = FX_OX
        for x in range(0, sx + 4):
            dist = sx + 4 - x
            if dist > 44: continue
            for dy in (-1, 0, 1):
                v = (x * 7 + dy * 13 + k * 3) % 9
                if dist < 10 and v < 7: d.point((x, w + dy), fill=WHITE)         # churn at the stern
                elif dist < 26 and v < 4 - abs(dy) * 2: d.point((x, w + dy), fill=WHITE if v < 2 else FOAM)
                elif v < 2 - abs(dy) * 2: d.point((x, w + dy), fill=FOAM)
        save(F, 'm5_wake', wake, k + 1)


# ======================================================================== m5_sea
def sea():
    """mode_5's darker sea, at its final place: m7f_sea's rows 21..26, recoloured, at rows 26..31.
    It repeats every 128 px (as m7f_sea), so two copies scroll side by side in Godot."""
    src = Image.open(os.path.join(REPO, 'images', 'm7f_sea.png')).convert('RGBA'); sp = src.load()
    im = canvas(); px = im.load()
    for y in range(WATER, H):
        for x in range(W):
            c = sp[x, y - SEA_DY]
            if c[3]: px[x, y] = SEA_REMAP.get(c[:3], c)
    save('m5_sea', 'm5_sea', im)


if len(sys.argv) > 2:                      # only these: python m5_draw.py <repo> sea
    for n in sys.argv[2:]: globals()[n]()
else:
    telegraph(); engine(); ship_fx(); sea()
print('layers written to', os.path.join(HERE, 'layers'))
