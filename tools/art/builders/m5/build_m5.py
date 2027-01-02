# Writes design/m5_load.tscn and design/m5_ready.tscn: mode_5 (ENGINE BOOST) shot made, idea 5A
# (engine order telegraph, storyboard 2026-12-27). Hand-made design scenes: root MPFSlide, black
# background, Sprite2D layers at 0,0 (art/m5_*.aseprite), one autoplay AnimationPlayer with ONE
# discrete key per change at 25 FPS, whole pixels. Scene writer copied from build_m4.py.
#   python build_m5.py <repo>                       -> writes the two design scenes
#   python build_m5.py <repo> --preview <img> <out> -> GIF previews from exported images instead
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m5_common import *

REPO = sys.argv[1]
DT = 0.04


class Col(tuple): pass          # RGB 0..255 + alpha 0..1 -> Color
class V(tuple): pass            # Vector2


def gd(v):
    if isinstance(v, Col): return f"Color({v[0] / 255:.6g}, {v[1] / 255:.6g}, {v[2] / 255:.6g}, {v[3]:g})"
    if isinstance(v, V): return f"Vector2({v[0]}, {v[1]})"
    if isinstance(v, bool): return "true" if v else "false"
    if isinstance(v, int): return str(v)
    return f"{v:.1f}"


def rgb(c): return c[:3]


class Scene:
    """Collects ext resources, nodes and animation tracks, writes a .tscn (as build_m4.py)."""

    def __init__(self, name):
        self.name, self.ext, self.ids, self.nodes = name, [], {}, []

    def res(self, typ, path):
        if path not in self.ids:
            rid = f"{len(self.ext) + 1}_{os.path.splitext(os.path.basename(path))[0]}"
            self.ext.append(f'[ext_resource type="{typ}" path="res://{path}" id="{rid}"]')
            self.ids[path] = rid
        return f'ExtResource("{self.ids[path]}")'

    def node(self, name, typ, parent, *props):
        head = f'[node name="{name}" type="{typ}"' + (f' parent="{parent}"]' if parent is not None else "]")
        self.nodes += ["", head] + [p for p in props if p]

    def group(self, name, parent, desc=None, visible=True):
        self.node(name, "Node2D", parent, None if visible else "visible = false",
                  f'editor_description = "{desc}"' if desc else None)

    def sprite(self, name, parent, img, z=None, visible=True, hframes=0, pos=None, mod=None):
        tex = self.res("Texture2D", f"images/{img}.png")
        self.node(name, "Sprite2D", parent, None if visible else "visible = false",
                  f"z_index = {z}" if z is not None else None,
                  f"self_modulate = {gd(Col(rgb(mod) + (1,)))}" if mod else None,
                  f"position = Vector2({pos[0]}, {pos[1]})" if pos else None,
                  f"texture = {tex}", "centered = false",
                  f"hframes = {hframes}" if hframes else None, "metadata/no_anim = true" if hframes else None)

    def rect(self, name, parent, x, y, w, h, col, visible=False, z=None):
        self.node(name, "ColorRect", parent, None if visible else "visible = false",
                  f"z_index = {z}" if z is not None else None, "layout_mode = 0",
                  f"offset_left = {x}.0", f"offset_top = {y}.0", f"offset_right = {x + w}.0",
                  f"offset_bottom = {y + h}.0", "mouse_filter = 2",
                  f"color = Color({col[0] / 255:.6g}, {col[1] / 255:.6g}, {col[2] / 255:.6g}, 1)")

    def label(self, name, parent, x, y, w, h, text, font, col, align=0, z=None, variable=None, alpha=1):
        # Labels stay visible and blink / appear by their alpha: making a font_10_b label visible
        # mid-animation stalled the GMC window 150-300 ms in vpin (mode_6 finding).
        props = [f"z_index = {z}" if z is not None else None,
                 f"self_modulate = Color({col[0] / 255:.6g}, {col[1] / 255:.6g}, {col[2] / 255:.6g}, {alpha:g})",
                 "layout_mode = 0", f"offset_left = {x}.0", f"offset_top = {y}.0",
                 f"offset_right = {x + w}.0", f"offset_bottom = {y + h}.0", f'text = "{text}"',
                 f"label_settings = {self.res('LabelSettings', f'fonts/{font}.tres')}",
                 f"horizontal_alignment = {align}" if align else None]
        if variable:
            props += [f"script = {self.res('Script', 'addons/mpf-gmc/classes/mpf_variable.gd')}",
                      f'variable_name = "{variable}"', "comma_separate = true", "min_digits = 2"]
        self.node(name, "Label", parent, *props)

    def conditional(self, name, parent, variable, desc):
        self.node(name, "Control", parent, "layout_mode = 0", "offset_right = 128.0", "offset_bottom = 32.0",
                  "mouse_filter = 2", f"script = {self.res('Script', 'addons/mpf-gmc/classes/mpf_conditional_children.gd')}",
                  f'variable_name = "{variable}"', f'editor_description = "{desc}"')

    def write(self, out, desc, frames, tracks, player, anim, builder):
        length = len(frames) * DT
        a = [f'[sub_resource type="Animation" id="anim_{self.name}"]', f"length = {length:.2f}"]
        for i, (path, fn) in enumerate(tracks):
            times, vals, last = [], [], object()
            for k, fr in enumerate(frames):
                v = fn(fr)
                if v != last:
                    times.append(round(k * DT, 2)); vals.append(gd(v)); last = v
            a += [f'tracks/{i}/type = "value"', f"tracks/{i}/imported = false", f"tracks/{i}/enabled = true",
                  f'tracks/{i}/path = NodePath("{path}")', f"tracks/{i}/interp = 0", f"tracks/{i}/loop_wrap = true",
                  f"tracks/{i}/keys = {{",
                  f'"times": PackedFloat32Array({", ".join(f"{t:g}" for t in times)}),',
                  f'"transitions": PackedFloat32Array({", ".join("1" for _ in times)}),',
                  '"update": 1,', f'"values": [{", ".join(vals)}]', "}"]
        slide = self.res("Script", "addons/mpf-gmc/classes/mpf_slide.gd")
        root = ["", f'[node name="{self.name}" type="Control"]', "layout_mode = 3", "anchors_preset = 0",
                "offset_right = 128.0", "offset_bottom = 32.0", f"script = {slide}",
                f'editor_description = "{desc}"']
        root += ["", '[node name="background" type="ColorRect" parent="."]', "layout_mode = 0",
                 "offset_right = 128.0", "offset_bottom = 32.0", "mouse_filter = 2", "color = Color(0, 0, 0, 1)"]
        tail = ["", f'[node name="{player}" type="AnimationPlayer" parent="."]',
                f'editor_description = "Hand-made (2026-12-27, written by {builder}), not touched by the importer or the generator. One discrete key per change at 25 FPS (0.04 s steps), whole-pixel values."',
                "libraries = {", f'&"": SubResource("lib_{self.name}")', "}", f'autoplay = "{anim}"']
        text = ["[gd_scene format=3]", ""] + self.ext + [""] + a + [
            "", f'[sub_resource type="AnimationLibrary" id="lib_{self.name}"]', "_data = {",
            f'&"{anim}": SubResource("anim_{self.name}")', "}"] + root + self.nodes + tail + [""]
        open(out, "w", encoding="utf-8", newline="\n").write("\n".join(text))
        print(out, len(frames), "frames", f"{length:.2f} s", len(tracks), "tracks")


# the shots: (previous order, new order); shot 4 is the final
SHOTS = {1: ('rest', 'slow'), 2: ('slow', 'half'), 3: ('half', 'full'), 4: ('full', 'flank')}
ORDER_TEXT = {1: 'SLOW AHEAD', 2: 'HALF AHEAD', 3: 'FULL AHEAD'}


def tint(on, white, col, alpha=1):
    return Col(rgb(WHITE if white else col) + ((alpha if on else 0),))


def telegraph_nodes(sc, parent, prev, new, z0=0):
    """Window sprites + pointer of one branch (prev may be 'rest' = no window)."""
    if prev != 'rest':
        sc.sprite("win_prev", parent, f"m5_tg_win_{prev}", 20, mod=DBRASS)
    sc.sprite("win_new", parent, f"m5_tg_win_{new}", 20, visible=False)
    sc.sprite("pointer", parent, "m5_tg_pointer_spritesheet", 30, hframes=PTR_FRAMES)


def telegraph_tracks(path, prev, new_col, key):
    t = []
    if prev != 'rest':
        t.append((f"{path}/win_prev:visible", lambda fr: fr[key]["prev"]))
    t += [(f"{path}/win_new:visible", lambda fr: fr[key]["new"]),
          (f"{path}/win_new:self_modulate", lambda fr: tint(True, fr[key]["new_white"], new_col)),
          (f"{path}/pointer:frame", lambda fr: fr[key]["ptr"])]
    return t


# ======================================================================== m5_load (shots 1-3)
SLIDE_IN = [40, 18, 5, -1]                     # text offset in the first 4 engine-room frames

def load_frames():
    tg = {s: telegraph_track(*SHOTS[s], 6, LOAD_CUT, 3, 1) for s in (1, 2, 3)}
    out = []
    for f in range(LOAD_FRAMES):
        fr = dict(f=f, tg=f < LOAD_CUT)
        for s in (1, 2, 3):
            fr[s] = tg[s][min(f, LOAD_CUT - 1)]
            fr[f"eng{s}"] = int((f - LOAD_CUT) / FPS * ENGINE_FPS[s]) % 4 if f >= LOAD_CUT else 0
        g = f - LOAD_CUT
        fr["text_x"] = TEXT_X + (SLIDE_IN[g] if 0 <= g < 4 else (0 if g >= 4 else 80))
        fr["value"] = g >= 4 and blink(g - 4)
        fr["ring"], fr["bell_dx"], fr["shake"] = fr[1]["ring"], fr[1]["bell_dx"], fr[1]["shake"]
        out.append(fr)
    return out


def write_load():
    sc = Scene("m5_load")
    sc.group("telegraph", ".", "Shot 1 (0-1.2 s): close-up of the engine order telegraph: the pointer swings to the next order, overshoots and slams (2 white frames, 1 px shake), the window lights yellow, the bell rings.")
    sc.sprite("face", "telegraph", "m5_tg_face", 10)
    sc.conditional("shots", "telegraph", "m5shotmade",
                   "MPFConditionalChildren: shows only the child named after m5shotmade (1, 2 or 3): the previous order's window (dark brass), the new one, the pointer moving between them.")
    for s in (1, 2, 3):
        sc.group(str(s), "telegraph/shots")
        telegraph_nodes(sc, f"telegraph/shots/{s}", *SHOTS[s])
    sc.sprite("hub", "telegraph", "m5_tg_hub", 40)
    sc.sprite("bell", "telegraph", "m5_tg_bell", 50)
    sc.sprite("ring", "telegraph", "m5_tg_ring", 50, visible=False)
    sc.group("engine_room", ".", "Shot 2 (1.2-3.0 s): the engine room, the pistons run faster each shot (8 / 14 / 24 FPS); the order slides in from the right, the value blinks below.", visible=False)
    sc.conditional("engines", "engine_room", "m5shotmade",
                   "MPFConditionalChildren: the engine of shot 1, 2 or 3 (m5shotmade): the same 4 frames, stepped at 8, 14 or 24 FPS; shot 3 also lets off steam.")
    for s in (1, 2, 3):
        p = f"engine_room/engines/{s}"
        sc.group(str(s), "engine_room/engines")
        sc.sprite("engine", p, "m5_engine_spritesheet", 10, hframes=4)
        if s == 3: sc.sprite("steam", p, "m5_engine_steam_spritesheet", 20, hframes=4)
    sc.group("text", "engine_room", "The text block; slides in from the right (position keys).")
    sc.conditional("orders", "engine_room/text", "m5shotmade", "MPFConditionalChildren: the order of shot 1, 2 or 3 (m5shotmade).")
    for s in (1, 2, 3):
        sc.label(str(s), "engine_room/text/orders", 0, 3, TEXT_W, 14, ORDER_TEXT[s], "font_10_b", CYAN, align=1, z=60)
    sc.label("value", "engine_room/text", 0, 18, TEXT_W, 14, "(m5value)", "font_10_b", WHITE, align=1, z=60,
             variable="m5value", alpha=0)
    frames = load_frames()
    tracks = [("telegraph:visible", lambda fr: fr["tg"]),
              ("telegraph:position", lambda fr: V(fr["shake"]))]
    for s in (1, 2, 3):
        tracks += telegraph_tracks(f"telegraph/shots/{s}", SHOTS[s][0], YELLOW, s)
    tracks += [("telegraph/bell:position", lambda fr: V((fr["bell_dx"], 0))),
               ("telegraph/ring:visible", lambda fr: fr["ring"]),
               ("engine_room:visible", lambda fr: not fr["tg"])]
    for s in (1, 2, 3):
        tracks.append((f"engine_room/engines/{s}/engine:frame", lambda fr, s=s: fr[f"eng{s}"]))
    tracks += [("engine_room/engines/3/steam:frame", lambda fr: fr["eng3"]),
               ("engine_room/text:position", lambda fr: V((fr["text_x"], 0))),
               ("engine_room/text/value:self_modulate", lambda fr: Col(rgb(WHITE) + (1 if fr["value"] else 0,)))]
    desc = ("mode_5 shot made, shots 1-3 (hand-made 2026-12-27, idea 5A): close-up of the engine order "
            "telegraph, the pointer slams one order on (shot 1 rest->SLOW, 2 SLOW->HALF, 3 HALF->FULL), the "
            "window lights, the bell rings (1.2 s); cut to the engine room, the pistons run faster each shot, "
            "SLOW / HALF / FULL AHEAD slides in, the shot value (m5value) blinks below. The shot comes from "
            "m5shotmade (MPFConditionalChildren shots / engines / orders show child 1, 2 or 3). Art: "
            "art/m5_telegraph, m5_engine .aseprite (export with tools/art/export_art.py). Timing: LoadAnim, "
            "written by build_m5.py, 3.0 s.")
    sc.write(os.path.join(REPO, "design", "m5_load.tscn"), desc, frames, tracks, "LoadAnim", "load", "build_m5.py")


# ======================================================================== m5_ready (shot 4)
TITLE_IN = [60, 30, 10, -2]
TITLE_Y, VALUE_Y = -1, 13
PLATE = (31, 14, 66, 12)                       # black plate behind the value (x, y, w, h)

def ready_frames():
    tg = telegraph_track('full', 'flank', 5, READY_CUT, 2, 2)
    out = []
    for f in range(READY_FRAMES):
        g = f - READY_CUT
        fr = dict(f=f, tg=f < READY_CUT, t=tg[min(f, READY_CUT - 1)])
        gg = max(g, 0)
        sx = ship_x(gg)
        fr.update(sea=(SEA_SPEED * gg) % W, lines=[line_x(x0, gg) for (_, _, x0, _) in SPEED_LINES],
                  ship=(sx, SHIP_Y), ship_on=sx < W, bob=(gg // 4) % 2, fx=gg % 3,
                  title=g >= TITLE_G, title_white=TITLE_G + 4 <= g < TITLE_G + 6,
                  title_x=(TITLE_IN[g - TITLE_G] if TITLE_G <= g < TITLE_G + 4 else 0),
                  value=g >= VALUE_G and blink(g - VALUE_G))
        out.append(fr)
    return out


def write_ready():
    sc = Scene("m5_ready")
    sc.group("telegraph", ".", "Shot 1 (0-0.72 s): the telegraph pointer slams from FULL to FLANK (2 px shake), the FLANK window lights red, the bell rings fast.")
    sc.sprite("face", "telegraph", "m5_tg_face", 10)
    telegraph_nodes(sc, "telegraph", "full", "flank")
    sc.sprite("hub", "telegraph", "m5_tg_hub", 40)
    sc.sprite("bell", "telegraph", "m5_tg_bell", 50)
    sc.sprite("ring", "telegraph", "m5_tg_ring", 50, visible=False)
    sc.group("race", ".", "Shot 2 (0.72-3.52 s): our destroyer races in over the scrolling sea (bow wave, wake, speed lines), FLANK SPEED slams in, the ship pulls away out of the picture, the shot value blinks below FLANK SPEED.", visible=False)
    # mode_5's own darker sea (art/m5_sea.aseprite, drawn at its final place): two copies scroll
    sc.sprite("sea_a", "race", "m5_sea", 10)
    sc.sprite("sea_b", "race", "m5_sea", 10, pos=(W, 0))
    for i, (y, ln, x0, c) in enumerate(SPEED_LINES):
        sc.rect(f"line_{i}", "race", 0, y, ln, 1, c, visible=True, z=20)
    sc.group("ship", "race", "Moves with the ship (position keys); the wake and the bow wave are drawn on a 128 x 16 canvas with the ship at x 50 (art/m5_ship_fx.aseprite).")
    sc.sprite("wake", "race/ship", "m5_wake_spritesheet", 30, hframes=3, pos=(-FX_OX, 0))
    sc.sprite("hull", "race/ship", "m4_destroyer", 40)
    sc.sprite("bow", "race/ship", "m5_bow_wave_spritesheet", 45, hframes=3, pos=(-FX_OX, 0))
    sc.label("title", "race", 0, TITLE_Y, W, 14, "FLANK SPEED", "font_10_b", YELLOW, align=1, z=60, alpha=0)
    sc.rect("plate", "race", *PLATE, K, z=55)
    sc.label("value", "race", 0, VALUE_Y, W, 14, "(m5value)", "font_10_b", WHITE, align=1, z=60, variable="m5value", alpha=0)
    frames = ready_frames()
    tracks = [("telegraph:visible", lambda fr: fr["tg"]),
              ("telegraph:position", lambda fr: V(fr["t"]["shake"]))]
    tracks += telegraph_tracks("telegraph", "full", RED, "t")
    tracks += [("telegraph/bell:position", lambda fr: V((fr["t"]["bell_dx"], 0))),
               ("telegraph/ring:visible", lambda fr: fr["t"]["ring"]),
               ("race:visible", lambda fr: not fr["tg"]),
               ("race/sea_a:position", lambda fr: V((-fr["sea"], 0))),
               ("race/sea_b:position", lambda fr: V((W - fr["sea"], 0)))]
    for i, (y, _, _, _) in enumerate(SPEED_LINES):
        tracks.append((f"race/line_{i}:position", lambda fr, i=i, y=y: V((fr["lines"][i], y))))
    tracks += [("race/ship:position", lambda fr: V(fr["ship"] if fr["ship_on"] else (W, SHIP_Y))),
               ("race/ship:visible", lambda fr: fr["ship_on"]),
               ("race/ship/hull:position", lambda fr: V((0, fr["bob"]))),
               ("race/ship/wake:frame", lambda fr: fr["fx"]),
               ("race/ship/bow:frame", lambda fr: fr["fx"]),
               ("race/title:position", lambda fr: V((fr["title_x"], TITLE_Y))),
               ("race/title:self_modulate", lambda fr: tint(fr["title"], fr["title_white"], YELLOW)),
               ("race/plate:visible", lambda fr: fr["value"]),
               ("race/value:self_modulate", lambda fr: Col(rgb(WHITE) + (1 if fr["value"] else 0,)))]
    desc = ("mode_5 shot made, shot 4 (hand-made 2026-12-27, idea 5A): the engine order telegraph slams to "
            "FLANK (red); cut to our destroyer racing over the scrolling sea with bow wave, wake and speed "
            "lines, FLANK SPEED slams in, the ship pulls away out of the picture, the shot value (m5value) "
            "blinks below FLANK SPEED (on a black plate that cuts the speed lines). Art: art/m5_telegraph, "
            "m5_ship_fx, m5_sea .aseprite (m5_sea = m7f_sea one step darker, so the ship stands out on the panel); "
            "the ship is images/m4_destroyer.png. Timing: ReadyAnim, written by build_m5.py, 3.72 s; COMPLETED (sh_mode_5_ready restarts mode_finish) cuts it at 3.5 s.")
    sc.write(os.path.join(REPO, "design", "m5_ready.tscn"), desc, frames, tracks, "ReadyAnim", "ready", "build_m5.py")


# ======================================================================== preview (PIL)
def preview(img_dir, out_dir):
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(out_dir, exist_ok=True)
    def L(n): return Image.open(os.path.join(img_dir, n + ".png")).convert("RGBA")
    def sheet(n, w=W):
        s = L(n + "_spritesheet"); return [s.crop((i * w, 0, i * w + w, s.height)) for i in range(s.width // w)]
    def tinted(im, col):
        out = im.copy(); px = out.load()
        for y in range(out.height):
            for x in range(out.width):
                r, g, b, a = px[x, y]
                if a: px[x, y] = (r * col[0] // 255, g * col[1] // 255, b * col[2] // 255, a)
        return out
    def put(dst, src, x, y):
        layer = Image.new("RGBA", dst.size, (0, 0, 0, 0)); layer.paste(src, (x, y)); dst.alpha_composite(layer)
    big = ImageFont.truetype(os.path.join(REPO, "fonts", "Quadrit.ttf"), 10)
    VALUE = "30,000,000"
    def txt(im, s, x, y, w, col):
        d = ImageDraw.Draw(im); d.fontmode = "1"
        tw = d.textlength(s, font=big); d.text((x + (w - int(tw)) // 2, y), s, fill=col, font=big)
    face, hub, bell, ring = L("m5_tg_face"), L("m5_tg_hub"), L("m5_tg_bell"), L("m5_tg_ring")
    win = {o: L(f"m5_tg_win_{o}") for o in ORDERS}; ptr = sheet("m5_tg_pointer")
    eng, steam = sheet("m5_engine"), sheet("m5_engine_steam")

    def tele(st, prev, new, new_col):
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); im.alpha_composite(face)
        if st["prev"] and prev != "rest": im.alpha_composite(tinted(win[prev], DBRASS))
        if st["new"]: im.alpha_composite(win[new] if st["new_white"] else tinted(win[new], new_col))
        im.alpha_composite(ptr[st["ptr"]]); im.alpha_composite(hub)
        put(im, bell, st["bell_dx"], 0)
        if st["ring"]: im.alpha_composite(ring)
        out = Image.new("RGBA", (W, H), K); put(out, im, *st["shake"]); return out

    for s in (1, 2, 3):
        out = []
        for fr in load_frames():
            if fr["tg"]: im = tele(fr[s], *SHOTS[s], YELLOW)
            else:
                im = Image.new("RGBA", (W, H), K); im.alpha_composite(eng[fr[f"eng{s}"]])
                if s == 3: im.alpha_composite(steam[fr["eng3"]])
                txt(im, ORDER_TEXT[s], fr["text_x"], 3, TEXT_W, CYAN)
                if fr["value"]: txt(im, VALUE, fr["text_x"], 18, TEXT_W, WHITE)
            out.append(im)
        save_gif(out, os.path.join(out_dir, f"m5_load_shot{s}.gif"))

    sea, hull = L("m5_sea"), L("m4_destroyer"); wake, bow = sheet("m5_wake"), sheet("m5_bow_wave")
    out = []
    for fr in ready_frames():
        if fr["tg"]: im = tele(fr["t"], "full", "flank", RED)
        else:
            im = Image.new("RGBA", (W, H), K)
            put(im, sea, -fr["sea"], 0); put(im, sea, W - fr["sea"], 0)
            d = ImageDraw.Draw(im)
            for (y, ln, _, c), x in zip(SPEED_LINES, fr["lines"]): d.rectangle((x, y, x + ln - 1, y), fill=c)
            if fr["ship_on"]:
                sx, sy = fr["ship"]
                put(im, wake[fr["fx"]], sx - FX_OX, sy); put(im, hull, sx, sy + fr["bob"]); put(im, bow[fr["fx"]], sx - FX_OX, sy)
            if fr["title"]: txt(im, "FLANK SPEED", fr["title_x"], TITLE_Y, W, WHITE if fr["title_white"] else YELLOW)
            if fr["value"]:
                x, y, w, h = PLATE; ImageDraw.Draw(im).rectangle((x, y, x + w - 1, y + h - 1), fill=K)
                txt(im, VALUE, 0, VALUE_Y, W, WHITE)
        out.append(im)
    save_gif(out, os.path.join(out_dir, "m5_ready.gif"))


def save_gif(frames, path, S=4):
    from PIL import Image
    big = [f.convert("RGB").resize((W * S, H * S), Image.NEAREST) for f in frames]
    big[0].save(path, save_all=True, append_images=big[1:], duration=40, loop=0, disposal=1)
    cols = 6; sel = big[::2]; rows = (len(sel) + cols - 1) // cols
    sh = Image.new("RGB", (cols * (W * 2 + 4), rows * (H * 2 + 4)), (60, 0, 60))
    for i, fr in enumerate(sel):
        sh.paste(fr.resize((W * 2, H * 2)), ((i % cols) * (W * 2 + 4), (i // cols) * (H * 2 + 4)))
    sh.save(path[:-4] + "_sheet.png")
    print(path, len(frames), "frames")


if "--preview" in sys.argv:
    i = sys.argv.index("--preview"); preview(sys.argv[i + 1], sys.argv[i + 2])
else:
    write_load(); write_ready()
