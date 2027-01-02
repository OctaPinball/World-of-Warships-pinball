# Writes design/m4_load.tscn and design/m4_ready.tscn: mode_4 (SMOKE GENERATOR) shot made,
# idea 4A (storyboard 2026-12-27). Hand-made design scenes: root MPFSlide, black background,
# Sprite2D layers at 0,0 (art/m4_*.aseprite), one autoplay AnimationPlayer with ONE discrete key
# per change at 25 FPS, whole pixels. Built on the Scene writer of build_m6.py.
#   python build_m4.py <repo>                       -> writes the two design scenes
#   python build_m4.py <repo> --preview <img> <out> -> GIF previews from exported images instead
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m4_common import *

REPO = sys.argv[1]
DT = 0.04


class Col(tuple): pass          # RGB 0..255 + alpha 0..1 -> Color
class V(tuple): pass            # Vector2


def gd(v):
    if isinstance(v, Col): return f"Color({v[0] / 255:.4g}, {v[1] / 255:.4g}, {v[2] / 255:.4g}, {v[3]:g})"
    if isinstance(v, V): return f"Vector2({v[0]}, {v[1]})"
    if isinstance(v, bool): return "true" if v else "false"
    if isinstance(v, int): return str(v)
    return f"{v:.1f}"


def rgb(c): return c[:3]


class Scene:
    """Collects ext resources, nodes and animation tracks, writes a .tscn (as build_m6.py)."""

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

    def sprite(self, name, parent, img, z=None, visible=True, hframes=0, pos=None):
        tex = self.res("Texture2D", f"images/{img}.png")
        self.node(name, "Sprite2D", parent, None if visible else "visible = false",
                  f"z_index = {z}" if z is not None else None,
                  f"position = Vector2({pos[0]}, {pos[1]})" if pos else None,
                  f"texture = {tex}", "centered = false",
                  f"hframes = {hframes}" if hframes else None, "metadata/no_anim = true" if hframes else None)

    def rect(self, name, parent, x, y, w, h, col, visible=False, z=None):
        self.node(name, "ColorRect", parent, None if visible else "visible = false",
                  f"z_index = {z}" if z is not None else None, "layout_mode = 0",
                  f"offset_left = {x}.0", f"offset_top = {y}.0", f"offset_right = {x + w}.0",
                  f"offset_bottom = {y + h}.0", "mouse_filter = 2",
                  f"color = Color({col[0] / 255:.4g}, {col[1] / 255:.4g}, {col[2] / 255:.4g}, 1)")

    def label(self, name, parent, x, y, w, h, text, font, col, align=0, z=None, variable=None, alpha=1):
        # Labels stay visible and blink / appear by their alpha: making a font_10_b label visible
        # mid-animation stalled the GMC window 150-300 ms in vpin (mode_6 finding).
        props = [f"z_index = {z}" if z is not None else None,
                 f"self_modulate = Color({col[0] / 255:.4g}, {col[1] / 255:.4g}, {col[2] / 255:.4g}, {alpha:g})",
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


# ======================================================================== m4_load (shots 1-3)
TEXT_X, TEXT_W = 48, 80          # the text block, centred in x 48..127

def load_frames():
    """One dict per 25 FPS frame; s = 0..2 is the branch (shot s + 1)."""
    out = []
    for f in range(LOAD_FRAMES):
        fr = dict(f=f, gen=f < CUT, wheel=f % 4, needle=needle_layer(f),
                  shake=(1 if f == PUFF_START else -1 if f == PUFF_START + 1 else 0),
                  hiss=(1 + (f - PUFF_START) % 2) if PUFF_START <= f < PUFF_START + 6 else 0,
                  puff=f - PUFF_START if PUFF_START <= f < CUT else None,
                  text_x=TEXT_X + SLIDE.get(f, 0 if f > 34 else 80) if f >= CUT else TEXT_X + 80,
                  fill=f - FILL_START if FILL_START <= f < FULL else (0 if f == CUT else None),
                  full=f >= FULL, flash=FULL <= f < FULL + 2,
                  old=f < FULL, new=f >= FULL, new_white=FULL <= f < FULL + 2,
                  value=f >= FULL and blink(f - FULL))
        out.append(fr)
    return out


def write_load():
    sc = Scene("m4_load")
    sc.group("gen", ".", "Shot 1 (0-1.2 s): close-up of the stern smoke generator: the valve wheel turns, the gauge needle jumps into the red (1 px shake), a hiss and a puff of smoke.")
    sc.sprite("base", "gen", "m4_gen", 10)
    sc.sprite("wheel", "gen", "m4_gen_wheel_spritesheet", 20, hframes=4)
    for i in range(1, 5): sc.sprite(f"needle_{i}", "gen", f"m4_gen_needle_{i}", 20, visible=i == 1)
    for i in range(1, 3): sc.sprite(f"hiss_{i}", "gen", f"m4_gen_hiss_{i}", 30, visible=False)
    sc.sprite("puff", "gen", "m4_puff_spritesheet", 40, visible=False, hframes=12)
    sc.group("rack_shot", ".", "Shot 2 (1.2-3.0 s): the rack of 4 smoke canisters; the new one fills up, FILLING slides in from the right and turns into CAN FILLED, the value blinks.", visible=False)
    sc.sprite("rack", "rack_shot", "m4_rack", 10)
    sc.conditional("cans", "rack_shot", "m4shotmade",
                   "MPFConditionalChildren: shows only the child named after m4shotmade (1, 2 or 3): the canisters filled before, the new one filling, its white flash.")
    for s in range(3):
        p = f"rack_shot/cans/{s + 1}"
        sc.group(str(s + 1), "rack_shot/cans")
        for j in range(s): sc.sprite(f"full_{j + 1}", p, f"m4_can_full_{j + 1}", 20)
        sc.sprite("fill", p, f"m4_can_fill_{s + 1}_spritesheet", 20, visible=False, hframes=20)
        sc.sprite("full", p, f"m4_can_full_{s + 1}", 20, visible=False)
        sc.rect("flash", p, CANS[s], 7, 7, 20, WHITE, z=30)
    sc.group("text", "rack_shot", "The text block; slides in from the right (position keys).")
    sc.label("filling", "rack_shot/text", 0, 3, TEXT_W, 14, "FILLING", "font_10_b", CYAN, align=1, z=50)
    sc.label("filled", "rack_shot/text", 0, 3, TEXT_W, 14, "CAN FILLED", "font_10_b", CYAN, align=1, z=50, alpha=0)
    sc.label("value", "rack_shot/text", 0, 18, TEXT_W, 14, "(m4value)", "font_10_b", WHITE, align=1, z=60,
             variable="m4value", alpha=0)
    frames = load_frames()
    tracks = [("gen:visible", lambda fr: fr["gen"]),
              ("gen:position", lambda fr: V((fr["shake"], 0))),
              ("gen/wheel:frame", lambda fr: fr["wheel"] if fr["f"] < WHEEL_END else (WHEEL_END - 1) % 4)]
    for i in range(1, 5):
        tracks.append((f"gen/needle_{i}:visible", lambda fr, i=i: fr["needle"] == i))
    for i in range(1, 3):
        tracks.append((f"gen/hiss_{i}:visible", lambda fr, i=i: fr["hiss"] == i))
    tracks += [("gen/puff:visible", lambda fr: fr["puff"] is not None),
               ("gen/puff:frame", lambda fr: fr["puff"] if fr["puff"] is not None else 0),
               ("rack_shot:visible", lambda fr: not fr["gen"]),
               ("rack_shot/text:position", lambda fr: V((fr["text_x"], 0)))]
    for s in range(3):
        p = f"rack_shot/cans/{s + 1}"
        tracks += [(f"{p}/fill:visible", lambda fr: fr["fill"] is not None),
                   (f"{p}/fill:frame", lambda fr: fr["fill"] if fr["fill"] is not None else 0),
                   (f"{p}/full:visible", lambda fr: fr["full"]),
                   (f"{p}/flash:visible", lambda fr: fr["flash"])]
    tracks += [("rack_shot/text/filling:self_modulate", lambda fr: Col(rgb(CYAN) + (1 if fr["old"] else 0,))),
               ("rack_shot/text/filled:self_modulate", lambda fr: Col(rgb(WHITE if fr["new_white"] else CYAN) + (1 if fr["new"] else 0,)))]
    tracks.append(("rack_shot/text/value:self_modulate", lambda fr: Col(rgb(WHITE) + (1 if fr["value"] else 0,))))
    desc = ("mode_4 shot made, shots 1-3 (hand-made 2026-12-27, idea 4A): close-up of the stern smoke "
            "generator (valve wheel, gauge needle, hiss, puff; 1.2 s), cut to the rack of 4 smoke canisters: "
            "the new one fills, FILLING slides in from the right and flips to CAN FILLED when it is full, "
            "the shot value (m4value) blinks below. Which canister comes from m4shotmade (the cans and counts "
            "MPFConditionalChildren show child 1, 2 or 3). Art: art/m4_smoke_gen, m4_puff, m4_canisters "
            ".aseprite (export with tools/art/export_art.py). Timing: LoadAnim, written by build_m4.py, 3.0 s.")
    sc.write(os.path.join(REPO, "design", "m4_load.tscn"), desc, frames, tracks, "LoadAnim", "load", "build_m4.py")


# ======================================================================== m4_ready (shot 4)
def ready_frames():
    ret = reticle_track(); out = []
    for f in range(READY_FRAMES):
        t = f / FPS
        st, rx, ry = ret[f]
        qx, qy = search_pos(f) if SEARCH_START <= f < LOST else (0, 0)
        out.append(dict(f=f, ship=(ship_x(t), SHIP_Y + ship_bob(f)), smoke=min(f, SMOKE_FRAMES - 1),
                        dark=f >= LOST, ret=st, ret_pos=(rx - RET_C[0], ry - RET_C[1]),
                        q=SEARCH_START <= f < LOST and f % 10 < 5, q_pos=(qx + 12, qy - 8),
                        ready=f >= LOST, ready_white=LOST <= f < LOST + 2,
                        value=f >= LOST and blink(f - LOST)))
    return out


def write_ready():
    sc = Scene("m4_ready")
    sc.sprite("sea", ".", "m7f_sea", 10)
    sc.sprite("ship", ".", "m4_destroyer", 20, pos=(-58, SHIP_Y))
    sc.sprite("smoke", ".", "m4_smoke_screen_spritesheet", 30, hframes=SMOKE_FRAMES)
    sc.sprite("smoke_dark", ".", "m4_smoke_dark", 30, visible=False)
    sc.sprite("reticle", ".", "m4_reticle", 40, visible=False)
    sc.sprite("reticle_open", ".", "m4_reticle_open", 40, visible=False)
    sc.label("question", ".", 0, 0, 6, 8, "?", "font_5px", RED, z=45, alpha=0)
    sc.label("line1", ".", 0, 3, 128, 14, "SMOKE SCREEN SET", "font_10_b", CYAN, align=1, z=60, alpha=0)
    sc.label("value", ".", 0, 18, 128, 14, "(m4value)", "font_10_b", WHITE, align=1, z=60, variable="m4value", alpha=0)
    frames = ready_frames()
    tracks = [("ship:position", lambda fr: V(fr["ship"])),
              ("ship:visible", lambda fr: fr["f"] < SMOKE_FRAMES),
              ("smoke:visible", lambda fr: not fr["dark"]),
              ("smoke:frame", lambda fr: fr["smoke"]),
              ("smoke_dark:visible", lambda fr: fr["dark"]),
              ("reticle:visible", lambda fr: fr["ret"] == "closed"),
              ("reticle:position", lambda fr: V(fr["ret_pos"]) if fr["ret"] == "closed" else None),
              ("reticle_open:visible", lambda fr: fr["ret"] == "open"),
              ("reticle_open:position", lambda fr: V(fr["ret_pos"]) if fr["ret"] == "open" else None),
              ("question:self_modulate", lambda fr: Col(rgb(RED) + (1 if fr["q"] else 0,))),
              ("question:position", lambda fr: V(fr["q_pos"]) if fr["q"] else None),
              ("line1:self_modulate", lambda fr: Col(rgb(WHITE if fr["ready_white"] else CYAN) + (1 if fr["ready"] else 0,))),
              ("value:self_modulate", lambda fr: Col(rgb(WHITE) + (1 if fr["value"] else 0,)))]
    # a position key only where the sprite is shown: hold the last shown value elsewhere
    held = []
    for path, fn in tracks:
        def h(fr, fn=fn, st={}):
            v = fn(fr)
            if v is None: v = st.get("v", V((0, 0)))
            st["v"] = v
            return v
        held.append((path, h))
    desc = ("mode_4 shot made, shot 4 (hand-made 2026-12-27, idea 4A): our destroyer crosses the screen "
            "laying smoke from its stern; the enemy's red reticle is locked on its bridge; the smoke rolls "
            "over everything, the lock breaks and the reticle searches; the smoke darkens, SMOKE SCREEN SET "
            "(cyan, white for 2 frames) with the blinking shot value (m4value). Art: art/m4_smoke_screen, m4_destroyer, "
            "m4_reticle .aseprite, the sea is images/m7f_sea.png. Timing: ReadyAnim, written by build_m4.py, 3.48 s.")
    sc.write(os.path.join(REPO, "design", "m4_ready.tscn"), desc, frames, held, "ReadyAnim", "ready", "build_m4.py")


# ======================================================================== preview (PIL)
def preview(img_dir, out_dir):
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(out_dir, exist_ok=True)
    def L(n): return Image.open(os.path.join(img_dir, n + ".png")).convert("RGBA")
    def sheet(n, w=W):
        s = L(n + "_spritesheet"); return [s.crop((i * w, 0, i * w + w, H)) for i in range(s.width // w)]
    big = ImageFont.truetype(os.path.join(REPO, "fonts", "Quadrit.ttf"), 10)
    tiny = ImageFont.truetype(os.path.join(REPO, "fonts", "smallest_pixel-7.ttf"), 10)
    VALUE = "30,000,000"
    def txt(im, s, x, y, w, col, font=big):
        d = ImageDraw.Draw(im); d.fontmode = "1"
        tw = d.textlength(s, font=font); d.text((x + (w - int(tw)) // 2, y), s, fill=col, font=font)

    gen, wheel, puffs = L("m4_gen"), sheet("m4_gen_wheel"), sheet("m4_puff")
    needles = [L(f"m4_gen_needle_{i}") for i in range(1, 5)]; hiss = [L(f"m4_gen_hiss_{i}") for i in (1, 2)]
    rack = L("m4_rack"); full = [L(f"m4_can_full_{i}") for i in (1, 2, 3)]
    fill = [sheet(f"m4_can_fill_{i}") for i in (1, 2, 3)]
    for s in range(3):
        out = []
        for fr in load_frames():
            im = Image.new("RGBA", (W, H), K)
            if fr["gen"]:
                layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                layer.alpha_composite(gen); layer.alpha_composite(wheel[fr["wheel"] if fr["f"] < WHEEL_END else (WHEEL_END - 1) % 4])
                layer.alpha_composite(needles[fr["needle"] - 1])
                if fr["hiss"]: layer.alpha_composite(hiss[fr["hiss"] - 1])
                if fr["puff"] is not None: layer.alpha_composite(puffs[fr["puff"]])
                im.alpha_composite(layer, (fr["shake"], 0) if fr["shake"] >= 0 else (0, 0)) if fr["shake"] >= 0 else im.alpha_composite(layer.crop((1, 0, W, H)), (0, 0))
            else:
                im.alpha_composite(rack)
                for j in range(s): im.alpha_composite(full[j])
                if fr["fill"] is not None: im.alpha_composite(fill[s][fr["fill"]])
                if fr["full"]: im.alpha_composite(full[s])
                if fr["flash"]: ImageDraw.Draw(im).rectangle((CANS[s], 7, CANS[s] + 6, 26), fill=WHITE)
                tx = fr["text_x"]
                if fr["old"]: txt(im, "FILLING", tx, 3, TEXT_W, CYAN)
                if fr["new"]: txt(im, "CAN FILLED", tx, 3, TEXT_W, WHITE if fr["new_white"] else CYAN)
                if fr["value"]: txt(im, VALUE, tx, 18, TEXT_W, WHITE)
            out.append(im)
        save_gif(out, os.path.join(out_dir, f"m4_load_shot{s + 1}.gif"))

    sea, ship, smoke, dark = L("m7f_sea"), L("m4_destroyer"), sheet("m4_smoke_screen"), L("m4_smoke_dark")
    ret, reto = L("m4_reticle"), L("m4_reticle_open")
    out = []
    for fr in ready_frames():
        im = Image.new("RGBA", (W, H), K); im.alpha_composite(sea)
        sx, sy = fr["ship"]
        if -58 < sx < W and fr["f"] < SMOKE_FRAMES:
            crop = ship.crop((max(0, -sx), 0, ship.width, ship.height)); im.alpha_composite(crop, (max(0, sx), sy)) if sx < W else None
        im.alpha_composite(dark if fr["dark"] else smoke[fr["smoke"]])
        if fr["ret"]:
            r = ret if fr["ret"] == "closed" else reto; x, y = fr["ret_pos"]
            im.alpha_composite(r.crop((max(0, -x), max(0, -y), r.width, r.height)), (max(0, x), max(0, y)))
        if fr["q"]:
            d = ImageDraw.Draw(im); d.fontmode = "1"; d.text(fr["q_pos"], "?", fill=RED, font=tiny)
        if fr["ready"]: txt(im, "SMOKE SCREEN SET", 0, 3, 128, WHITE if fr["ready_white"] else CYAN)
        if fr["value"]: txt(im, VALUE, 0, 18, 128, WHITE)
        out.append(im)
    save_gif(out, os.path.join(out_dir, "m4_ready.gif"))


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
