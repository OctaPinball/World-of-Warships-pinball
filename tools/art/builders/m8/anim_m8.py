# Preview animatics of the mode_8 shot made scenes (idea 8A), built only from the exported layers
# by showing / hiding / moving / clipping them (what the Godot scenes will do). 25 FPS.
# usage: anim_m8.py <layer dir> <enemy_ship.png> <font dir> <out dir>
import math, os, sys
from PIL import Image, ImageDraw, ImageFont

D, SHIP, FONTS, OUT = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True)
W, H = 128, 32
FPS = 25
DT = 1 / FPS


def L(n):
    return Image.open(os.path.join(D, n + ".png")).convert("RGBA")


def sheet(n, k):
    s = Image.open(os.path.join(D, n + "_spritesheet.png")).convert("RGBA")
    nf = s.width // W
    return s.crop(((k % nf) * W, 0, (k % nf + 1) * W, H))


mast, bezel, horizon = L("m8_radar_mast"), L("m8_scope_bezel"), L("m8_horizon")
waves = [L(f"m8_radar_wave_{i}") for i in (1, 2, 3)]
blips = [L(f"m8_scope_blip_{i}") for i in (1, 2, 3, 4)]
ghost, outline, eye = L("m8_ship_ghost"), L("m8_ship_outline"), L("m8_spotted_eye")
smoke, shadow = L("m8_smoke"), L("m8_ship_shadow")
ship = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ship.alpha_composite(Image.open(SHIP).convert("RGBA"), (12, 5))

BIG = ImageFont.truetype(os.path.join(FONTS, "Quadrit.ttf"), 10)
SMALL = ImageFont.truetype(os.path.join(FONTS, "smallest_pixel-7.ttf"), 10)
GREEN, GREEN_D, WHITE, RED = (0, 255, 0, 255), (0, 166, 81, 255), (255, 255, 255, 255), (255, 37, 0, 255)

SC = (17, 16)
BLIPS = [(-7, -6), (8, -3), (-4, 7), (6, 6)]
# the sweep position k (22.5 deg steps clockwise from 'up') at which each blip is passed
PASS = [math.ceil(((math.degrees(math.atan2(by, bx)) + 90) % 360) / 22.5) % 16 for bx, by in BLIPS]
BRG = [round(math.degrees(math.atan2(bx, -by))) % 360 for bx, by in BLIPS]
RNG = [round(math.hypot(bx, by) / 13 * 20, 1) for bx, by in BLIPS]


def text(img, s, font, col, x, y, center_w=None):
    d = ImageDraw.Draw(img); d.fontmode = "1"
    if center_w is not None:
        w = d.textlength(s, font=font)
        x = x + (center_w - w) / 2
    d.text((round(x), y), s, font=font, fill=col)


def blank():
    return Image.new("RGBA", (W, H), (0, 0, 0, 255))


def lamps_layer(*a, **k):
    pass                                                   # no status lamps (user, 2026-12-27)


def page(title, col, dx, value_on, lit):
    f = blank()
    text(f, title, BIG, col, dx, 1, center_w=128)
    if value_on:
        text(f, "1,250,000", BIG, WHITE, dx, 20, center_w=128)
    lamps_layer(f, lit)
    return f


def antenna_shot(t):
    f = blank()
    f.alpha_composite(mast)
    f.alpha_composite(sheet("m8_radar_antenna", int(t / 0.05)))
    p = (t - 0.05) % 0.3                                   # a radio pulse every 0.3 s
    if t >= 0.05:
        for i, (a, b) in enumerate(((0, .12), (.08, .2), (.16, .28))):
            if a <= p < b:
                f.alpha_composite(waves[i])
    return f


def scope_shot(i, lit, new, readout, brackets=None, flash_new=True, k0=0):
    """i = frame since the cut; blips 0..lit-1 are already lit, 'new' gets lit as the sweep passes."""
    f = blank()
    f.alpha_composite(bezel)
    k = (i + k0) % 16
    f.alpha_composite(sheet("m8_scope_sweep", k))
    for b in range(lit):
        f.alpha_composite(blips[b])
    t_hit = (PASS[new] - k0) % 16                          # first pass of the sweep
    if i >= t_hit:
        if flash_new and i < t_hit + 2:
            bx, by = SC[0] + BLIPS[new][0], SC[1] + BLIPS[new][1]
            ImageDraw.Draw(f).rectangle((bx - 1, by - 1, bx + 2, by + 2), fill=WHITE)
        else:
            f.alpha_composite(blips[new])
    # readout window
    if i < t_hit:
        if (i // 4) % 2 == 0:
            text(f, "SEARCHING", SMALL, GREEN_D, 40, 2)
    else:
        text(f, f"BRG {BRG[new]:03d}", SMALL, GREEN, 40, 2)
        text(f, f"RNG {RNG[new]:.1f}", SMALL, GREEN, 40, 11)
        text(f, readout[0], SMALL, readout[1] if ((i - t_hit) // 3) % 2 == 0 or readout[1] == GREEN else (0, 0, 0, 0), 40, 20)
    if brackets is not None and i >= t_hit:
        seq = [11, 9, 7, 5, 4, 3, 4]
        g = seq[min(i - t_hit, len(seq) - 1)]
        cx, cy = SC[0] + BLIPS[new][0], SC[1] + BLIPS[new][1]
        d = ImageDraw.Draw(f)
        for sx in (-1, 1):
            for sy in (-1, 1):
                x = cx + (g + 1 if sx > 0 else -g); y = cy + (g + 1 if sy > 0 else -g)
                d.line((x, y, x - sx * 2, y), fill=RED); d.line((x, y, x, y - sy * 2), fill=RED)
    lamps_layer(f, lit, new, t_hit * DT, i * DT)
    return f


def clip(img, x0, x1):
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x0, x1 = max(0, x0), min(W, x1)
    if x1 > x0:
        out.paste(img.crop((x0, 0, x1, H)), (x0, 0))
    return out


def drift(i):
    """The smoke drifts left 1 px every 5 frames (0.2 s), wrapping around."""
    dx = -(i // 5) % W
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    o.alpha_composite(smoke, (dx, 0)); o.alpha_composite(smoke, (dx - W, 0)) if dx else None
    return o


def horizon_shot(line_x, i):
    f = blank()
    f.alpha_composite(horizon)
    f.alpha_composite(drift(i))
    f.alpha_composite(shadow)
    f.alpha_composite(clip(ghost, 0, line_x))
    if 0 <= line_x < W:
        d = ImageDraw.Draw(f)
        d.line((line_x, 0, line_x, H - 1), fill=GREEN)
        if line_x >= 1:
            d.line((line_x - 1, 0, line_x - 1, H - 1), fill=GREEN_D)
    return f


def spotted_shot(i, i0):
    f = horizon_shot(W + 8, i0 + i)
    if i % 5 < 3:
        f.alpha_composite(outline)
    if i >= 2:
        dy = [4, 1, -1][i - 2] if i - 2 < 3 else 0
        e = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if dy >= 0:
            e.alpha_composite(eye, (0, dy))
        else:
            e.paste(eye.crop((0, -dy, W, H)), (0, 0))
        f.alpha_composite(e)
    return f


def text_frames(title, col, lit, n_hold):
    fr = [page(title, col, dx, True, lit) for dx in (44, 20, 6, -1)]
    for j in range(n_hold):
        on = j < 10 or (j // 3) % 2 == 0
        fr.append(page(title, col, 0, on, lit))
    return fr


def m8_load(n):
    """Shot n (1..3): blips 0..n-2 lit, blip n-1 is new."""
    fr = [antenna_shot(i * DT) for i in range(18)]                          # 0.00 - 0.72
    fr += [scope_shot(i, n - 1, n - 1, (f"CONTACT {n}/4", GREEN)) for i in range(24)]   # 0.72 - 1.68
    fr += text_frames(f"RADAR {n}/4", GREEN, n, 75 - len(fr) - 4)           # 1.68 - 3.00
    return fr


def m8_ready():
    fr = [scope_shot(i, 3, 3, ("CONTACT 4/4", RED), brackets=True, k0=3) for i in range(15)]   # 0.00 - 0.60
    for i in range(33):                                                     # 0.60 - 1.92
        fr.append(horizon_shot(-2 + 5 * i, i))
    fr += [spotted_shot(i, 33) for i in range(17)]                              # 1.92 - 2.60
    fr += text_frames("ENEMY SPOTTED", RED, 4, 87 - len(fr) - 4)            # 2.60 - 3.48
    return fr


def save(frames, name):
    for sc in (4,):
        big = [f.convert("RGB").resize((W * sc, H * sc), Image.NEAREST) for f in frames]
        big[0].save(os.path.join(OUT, f"{name}_x{sc}.gif"), save_all=True, append_images=big[1:],
                    duration=40, loop=0, optimize=False)
    cols = 6; rows = math.ceil(len(frames) / cols)
    strip = Image.new("RGB", (cols * 260, rows * 68), (28, 28, 34))
    for i, f in enumerate(frames):
        strip.paste(f.convert("RGB").resize((256, 64), Image.NEAREST), ((i % cols) * 260, (i // cols) * 68))
    strip.save(os.path.join(OUT, f"{name}_frames.png"))
    print(name, len(frames), "frames,", len(frames) * 40, "ms")


print("pass", PASS, "brg", BRG, "rng", RNG)
save(m8_load(2), "m8_load_shot2")
save(m8_load(1), "m8_load_shot1")
save(m8_ready(), "m8_ready")
