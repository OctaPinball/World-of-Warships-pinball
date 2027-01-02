# Preview of the two mode_6 scenes built only from the exported layers, the way the Godot scenes
# will do it: sprites at 0,0, spritesheet frames stepped per 25 FPS frame, visibility toggles,
# a region reveal (sub, torpedoes), whole-pixel moves, white ColorRect flashes, Labels.
# usage: python anim_m6.py <exported images dir> <repo> <out dir>
import math, os, sys
from PIL import Image, ImageDraw, ImageFont

D, REPO, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
W, H = 128, 32
def L(n): return Image.open(os.path.join(D, n + ".png")).convert("RGBA")
def sheet(n):
    s = L(n + "_spritesheet"); return [s.crop((i * W, 0, i * W + W, H)) for i in range(s.width // W)]
scope, ping = L("m6_scope"), sheet("m6_ping")
echo = [sheet(f"m6_echo_{i}") for i in range(1, 5)]
contact = [L(f"m6_scope_contact_{i}") for i in range(1, 5)]
pip = [L(f"m6_scope_pip_{i}") for i in range(1, 5)]
water, keel, wave = L("m6_underwater"), L("m6_own_keel"), sheet("m6_sonar_wave")
sub, sub_red, torp, torp_red = L("m6_sub"), L("m6_sub_red"), L("m6_torpedoes"), L("m6_torpedoes_red")
tiny = ImageFont.truetype(os.path.join(REPO, "fonts", "smallest_pixel-7.ttf"), 10)
big = ImageFont.truetype(os.path.join(REPO, "fonts", "Quadrit.ttf"), 10)
WHITE, T1, T2, RED = (255, 255, 255, 255), (37, 160, 160, 255), (37, 202, 202, 255), (255, 37, 0, 255)
CX, CY = 16, 16
CONTACTS = [(-8, -5), (7, -7), (-5, 8), (9, 5)]
READ = [("315", "2.4"), ("044", "2.6"), ("212", "2.5"), ("121", "2.8")]
PIPS_X = [80 + 6 * i for i in range(4)]
VALUE = "6,250,000"
BLINK = lambda k: k % 10 < 6


def base(): return Image.new("RGBA", (W, H), (0, 0, 0, 255))


def scope_frame(n_lit, new=None, contact_on=False, pip_on=False, ping_k=None, echo_k=None,
                centre_flash=False, contact_flash=False, pip_flash=False, read=None, value=False):
    """n_lit = contacts / pips already on; new = index of the new contact."""
    f = base(); f.alpha_composite(scope)
    if ping_k is not None: f.alpha_composite(ping[ping_k])
    if echo_k is not None: f.alpha_composite(echo[new][echo_k])
    for i in range(n_lit): f.alpha_composite(contact[i]); f.alpha_composite(pip[i])
    if contact_on: f.alpha_composite(contact[new])
    if pip_on: f.alpha_composite(pip[new])
    d = ImageDraw.Draw(f); d.fontmode = "1"
    if contact_flash:
        x, y = CX + CONTACTS[new][0], CY + CONTACTS[new][1]; d.rectangle((x - 1, y - 1, x + 2, y + 2), fill=WHITE)
    if centre_flash: d.rectangle((CX - 1, CY - 1, CX + 1, CY + 1), fill=WHITE)
    if pip_flash: x = PIPS_X[new]; d.rectangle((x, 11, x + 3, 13), fill=WHITE)
    b, r = read or ("---", "-.-")
    d.text((37, 0), f"BRG {b}  RNG {r}", fill=T2, font=tiny)
    d.text((37, 7), "CONTACTS", fill=T1, font=tiny)
    if value:
        w = d.textlength(VALUE, font=big); d.text((34 + (94 - w) // 2, 17), VALUE, fill=WHITE, font=big)
    return f


def load(s):
    """Shot s+1 (s = 0..2): 75 frames."""
    dist = round(math.hypot(*CONTACTS[s])); hit = 1 + dist; back = hit + dist
    out = []
    for f in range(75):
        done = f >= back
        on = not (back <= f < back + 40) or BLINK(f - back)     # 4 blinks after the echo is home
        out.append(scope_frame(
            s, s, contact_on=f >= hit + 2 and (not done or on), pip_on=done and on,
            ping_k=f - 2 if 2 <= f <= 17 else None, echo_k=f - hit if hit <= f <= back else None,
            centre_flash=f < 2 or back <= f < back + 2, contact_flash=hit <= f < hit + 2,
            pip_flash=back <= f < back + 2, read=READ[s] if done else (READ[s - 1] if s else None),
            value=done and on))
    return out


RAMP = [1, 2, 3, 4, 5, 6, 7, 7, 8, 8, 9, 9, 9, 10, 10, 10]   # the slowed 4th ping (radius per frame)
DOME = (16, 5)


def reveal_x(R, ymid):
    """Columns 0..x are revealed when the wave front (radius R from the dome) passed ymid."""
    dy = ymid - DOME[1]
    return -1 if R <= abs(dy) else int(DOME[0] + math.sqrt(R * R - dy * dy))


def region(im, x_max, shift=0):
    """The sprite moved left by shift, showing only its columns < x_max (screen)."""
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if x_max <= 0: return out
    src = im.crop((shift, 0, min(W, x_max + shift), H))
    out.alpha_composite(src, (0, 0)); return out


def ready():
    out = []
    for f in range(2): out.append(scope_frame(3, 3, centre_flash=True, read=READ[2]))
    for r in RAMP: out.append(scope_frame(3, 3, ping_k=r - 1, read=READ[2]))
    for f in range(2): out.append(scope_frame(3, 3, ping_k=9, contact_flash=True, read=READ[2]))  # hit -> cut
    for k in range(67):                       # underwater: 30 frames reveal, then 37 alert
        fr = base(); fr.alpha_composite(water); shift = k // 3
        R = 4 * k - 4
        if k < 30:
            fr.alpha_composite(region(torp, reveal_x(R, 20), shift))
            fr.alpha_composite(region(sub, reveal_x(R, 23)))
            fr.alpha_composite(wave[k])
        else:
            on = k - 30 >= 30 or BLINK(k - 30)
            fr.alpha_composite(region(torp_red if on else torp, W, shift))
            fr.alpha_composite(sub_red if on else sub)
            if on:
                d = ImageDraw.Draw(fr); d.fontmode = "1"; d.text((36, 1), VALUE, fill=RED, font=big)
        fr.alpha_composite(keel)
        out.append(fr)
    return out


def save(frames, name, sc=4):
    fr = [f.convert("RGB").resize((W * sc, H * sc), Image.NEAREST) for f in frames]
    fr[0].save(os.path.join(OUT, name), save_all=True, append_images=fr[1:], duration=40, loop=0, optimize=False)


allload = load(0) + load(1) + load(2)
save(load(1), "m6_load_shot2_x4.gif"); save(allload, "m6_load_shots123_x4.gif"); save(ready(), "m6_ready_x4.gif")
for name, frames in (("m6_load_frames.png", load(1)), ("m6_ready_frames.png", ready())):
    cols = 5; rows = math.ceil(len(frames) / cols)
    st = Image.new("RGB", (cols * 260, rows * 68), (28, 28, 34))
    for i, f in enumerate(frames):
        st.paste(f.convert("RGB").resize((256, 64), Image.NEAREST), ((i % cols) * 260, (i // cols) * 68))
    st.save(os.path.join(OUT, name))
print("load", len(load(1)), "ready", len(ready()))
