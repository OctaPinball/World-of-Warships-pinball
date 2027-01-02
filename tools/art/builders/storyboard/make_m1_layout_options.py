# Layout alternatives for the mode_1 status picture (cross-section + caption + value) and a
# sketch of the finale's engine-room repair. Reuses the helpers of make_m1.py (without its runs).
import sys, os, math
REPO, OUT = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'make_m1.py'), encoding='utf-8').read()
src = src.split('# ------------------------------------------------------------------------------------------\ndef run(')[0]
sys.argv = [sys.argv[0], REPO, OUT]
exec(src)
from PIL import Image, ImageDraw, ImageFont

CAP, SHOT = 'FIRE OUT', 2          # the examples show shot 2

def state_at(f, shot=SHOT, dim=False):
    st = [(GREEN_D if dim else GREEN) if i < shot - 1 else (RED_D if dim else RED) for i in range(4)]
    i = shot - 1
    if f < 6: st[i] = RED_B if blink(f, 0, 2, 2) else RED_D
    elif f < 8: st[i] = WHITE
    else: st[i] = GREEN_D if dim else GREEN
    return st

# --- A / B: the original cons_1 silhouette at full size ------------------------------------
BB = None
def full_mask():
    global BB
    a = CONS1.convert('RGB'); m = Image.new('L', (W, H), 0)
    for y in range(H):
        for x in range(W):
            if a.getpixel((x, y)) != (0, 0, 0): m.putpixel((x, y), 255)
    o = Image.new('L', (W + 2, H + 2), 0); o.paste(m, (1, 1)); ImageDraw.floodfill(o, (0, 0), 128)
    for y in range(H):
        for x in range(W):
            if o.getpixel((x + 1, y + 1)) == 0: m.putpixel((x, y), 255)
    BB = m.getbbox(); return m
FULL = full_mask()
FB = [BB[0] + (BB[2] - BB[0]) * i // 4 for i in range(1, 4)]

def big_section(im, st, outline=G_L):
    for y in range(H):
        for x in range(W):
            if not FULL.getpixel((x, y)): continue
            edge = any(not (0 <= x + dx < W and 0 <= y + dy < H and FULL.getpixel((x + dx, y + dy)))
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            comp = sum(1 for b in FB if x >= b)
            col = outline if edge else (K if x in FB else st[comp])
            setpx(im, x, y, col)

def pips(im, shot, y=29):
    x0 = 64 - (4 * 7 - 1) // 2
    for i in range(4):
        rect(im, x0 + i * 7, y, x0 + i * 7 + 5, y + 1, GREEN if i < shot else RED_D)

def alt_a(f):
    # 0-0.56 s: the silhouette, full size; then a hard cut to the caption page
    im = new()
    if f < 14:
        big_section(im, state_at(f))
        return im
    g = f - 14
    text(im, CAP, 1, WHITE if g < 2 else GREEN, cx=64 + slide_in(g, 0))
    if g >= 5 and blink(g, 5): text(im, VALUE, 15, WHITE, cx=64)
    pips(im, SHOT)
    return im

def alt_b(f):
    im = new()
    dim = f >= 10
    big_section(im, state_at(f, dim=dim), outline=G_D if dim else G_L)
    if f >= 10: text(im, CAP, -1, WHITE if f - 10 < 2 else GREEN, cx=64 + slide_in(f, 10), outline=True)
    if f >= 15 and blink(f, 15): text(im, VALUE, 19, WHITE, cx=64, outline=True)
    return im

# --- C: a top-view damage-control board -----------------------------------------------------
def top_hull_mask(x0=8, x1=119, yc=16, half=4):
    m = Image.new('L', (W, H), 0)
    L = x1 - x0
    for x in range(x0, x1 + 1):
        t = (x - x0) / L
        if t > 0.78: hw = half * max(0.0, (1 - t) / 0.22) ** 0.8      # pointed bow
        elif t < 0.06: hw = half * (0.55 + 0.45 * t / 0.06)          # rounded stern
        else: hw = half
        hw = int(round(hw))
        for y in range(yc - hw, yc + hw + 1): m.putpixel((x, y), 255)
    return m
TOP = top_hull_mask()
TB = [8 + 111 * i // 4 for i in range(1, 4)]

def top_board(im, st):
    for y in range(H):
        for x in range(W):
            if not TOP.getpixel((x, y)): continue
            edge = any(not TOP.getpixel((min(W - 1, max(0, x + dx)), min(H - 1, max(0, y + dy))))
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            comp = sum(1 for b in TB if x >= b)
            setpx(im, x, y, G_L if edge else (K if x in TB else st[comp]))
    # deck details on top: turrets (2 fore, 1 aft) with barrels, superstructure, funnel
    for cx, d in ((92, 1), (82, 1), (26, -1)):
        rect(im, cx - 2, 15, cx + 2, 17, G_L); line(im, cx + 3 * d, 16, cx + 9 * d, 16, WHITE)
    rect(im, 48, 14, 70, 18, G_M); rect(im, 56, 15, 59, 17, G_D)

def alt_c(f):
    im = new()
    top_board(im, state_at(f))
    if f >= 8: text(im, CAP, -2, WHITE if f - 8 < 2 else GREEN, cx=64 + slide_in(f, 8))
    if f >= 13 and blink(f, 13): text(im, VALUE, 19, WHITE, cx=64)
    return im

# --- the finale's engine-room repair (sketch) ------------------------------------------------
ENGINE = load('m5_engine_spritesheet.png')
def engine_frame(k): return ENGINE.crop(((k % 4) * 128, 0, (k % 4) * 128 + 128, 32))
def engine_room(f):
    # 0-0.48 s: steam jet from the broken pipe, pistons stopped, red lamp; a crewman turns the
    # valve wheel (3 steps); 0.48-0.96: the chief pulls the lever, pistons start slow -> fast; green
    im = new(); room(im, f, 24)
    line(im, 60, 8, 127, 8, G_M); line(im, 60, 9, 127, 9, G_D)          # the steam main
    wheel_step = min(3, f // 5)
    cx, cy = 96, 8                                                     # valve wheel on the pipe
    for a in range(8):
        ang = a * math.pi / 4 + wheel_step * 0.5
        setpx(im, cx + round(3 * math.cos(ang)), cy + round(3 * math.sin(ang)), RED)
    setpx(im, cx, cy, G_L)
    if f < 16:                                                          # steam jet
        for i in range(14 - f // 2):
            for j in range(3):
                x = 74 + i; y = 9 + j + i // 3
                if dith(0.8 - i * 0.04, x + f, y): setpx(im, x, y, WHITE if i < 5 else G_L)
    person(im, 95, 28, -1, 'stand', helmet=AMBER)                      # at the wheel
    setpx(im, 93, 12, FLAME); line(im, 94, 12, 95, 10, FLAME)         # arms up to the wheel
    person(im, 112, 28, -1, 'stand' if f < 16 else 'wave_up', helmet=G_L)
    line(im, 106, 20, 106 - (3 if f >= 16 else 0), 14, G_L)           # the start lever
    k = 0 if f < 16 else (f - 16) // max(1, 4 - (f - 16) // 4)
    _put(im, engine_frame(k), 0, 0)
    if f == 16: im = shake(im, 1, 0)
    return im

def sheet(rows, path):
    lab = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 18)
    S4 = 4; cw = W * S4; pad = 10
    hgt = sum(32 * S4 + 34 for _ in rows) + pad
    out = Image.new('RGB', (cw * 2 + pad * 3, hgt), (24, 28, 34)); d = ImageDraw.Draw(out); y = pad
    for title, a, b in rows:
        d.text((pad, y), title, fill=(235, 235, 235), font=lab); y += 26
        for i, fr in enumerate((a, b)):
            out.paste(fr.convert('RGB').resize((cw, 32 * S4), Image.NEAREST), (pad + i * (cw + pad), y))
        y += 32 * S4 + 8
    out.save(path)

def gif(fn, n, path):
    fr = [fn(f).convert('RGB').resize((W * 4, H * 4), Image.NEAREST) for f in range(n)]
    fr[0].save(path, save_all=True, append_images=fr[1:], duration=40, loop=0, disposal=1)

rows = [
    ('A) A teljes méretű sziluett, aztán vágás a feliratlapra', alt_a(6), alt_a(14 + 7)),
    ('B) A teljes méretű sziluett, elhalványul, a felirat és az érték rajta', alt_b(6), alt_b(16)),
    ('C) Felülnézeti kárelhárító tábla: felirat fent, hajó középen, érték lent', alt_c(6), alt_c(14)),
    ('Finálé, új rész: a gépház javítása (szelepkerék, aztán újraindul a gép)', engine_room(6), engine_room(26)),
]
sheet(rows, os.path.join(OUT, 'm1_layout_options.png'))
gif(alt_a, 40, os.path.join(OUT, 'm1_alt_a.gif'))
gif(alt_b, 31, os.path.join(OUT, 'm1_alt_b.gif'))
gif(alt_c, 31, os.path.join(OUT, 'm1_alt_c.gif'))
gif(engine_room, 40, os.path.join(OUT, 'm1_engine.gif'))
print('ok')
