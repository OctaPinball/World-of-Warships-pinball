# Writes design/m8_load.tscn and design/m8_ready.tscn: the mode_8 shot made scenes (idea 8A,
# smoke version), hand-made design scenes. One autoplaying AnimationPlayer per scene, discrete
# keys (one per change) at 25 FPS, whole pixels: the same timeline as anim_m8.py (the reviewed
# animatic). usage: build_m8.py <design dir>
import math, os, sys

OUT = sys.argv[1]
DT = 0.04
W, H = 128, 32
SC = (17, 16)                                   # scope centre (art: m8_draw.py)
BLIPS = [(-7, -6), (8, -3), (-4, 7), (6, 6)]
PASS = [math.ceil(((math.degrees(math.atan2(by, bx)) + 90) % 360) / 22.5) % 16 for bx, by in BLIPS]
BRG = [round(math.degrees(math.atan2(bx, -by))) % 360 for bx, by in BLIPS]
RNG = [round(math.hypot(bx, by) / 13 * 20, 1) for bx, by in BLIPS]

GREEN = (0, 1, 0)
GREEN_D = (0, 0.627451, 0.235294)              # palette "green dark" (0, 160, 60)
RED = (1, 0, 0)
WHITE = (1, 1, 1)


def col(c):
    return f"Color({c[0]:.6g}, {c[1]:.6g}, {c[2]:.6g}, 1)"


def gd(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return f"{v:.1f}"
    return v                                    # already Godot text (Rect2(...))


class Scene:
    def __init__(self, name, desc):
        self.name, self.desc = name, desc
        self.ext, self.ext_ids, self.nodes, self.tracks, self.subs = [], {}, [], {}, []

    def res(self, kind, path):
        if path not in self.ext_ids:
            rid = f"{len(self.ext) + 1}_{os.path.splitext(os.path.basename(path))[0]}"
            self.ext_ids[path] = rid
            self.ext.append(f'[ext_resource type="{kind}" path="{path}" id="{rid}"]')
        return f'ExtResource("{self.ext_ids[path]}")'

    def node(self, name, typ, parent, *props):
        self.nodes += ["", f'[node name="{name}" type="{typ}" parent="{parent}"]'] + [p for p in props if p]

    def sprite(self, name, parent, img, z=0, visible=True, hframes=1, pos=None, region=None):
        tex = self.res("Texture2D", f"res://images/{img}.png")
        self.node(name, "Sprite2D", parent, None if visible else "visible = false", f"z_index = {z}" if z else None,
                  f"position = Vector2({pos[0]}, {pos[1]})" if pos else None, f"texture = {tex}", "centered = false",
                  f"hframes = {hframes}" if hframes > 1 else None,
                  "region_enabled = true" if region else None, f"region_rect = {region}" if region else None,
                  "metadata/no_anim = true" if hframes > 1 else None)

    def rect(self, name, parent, x, y, w, h, c, z=None, visible=True):
        self.node(name, "ColorRect", parent, None if visible else "visible = false",
                  f"z_index = {z}" if z is not None else None, "layout_mode = 0",
                  f"offset_left = {x}.0", f"offset_top = {y}.0", f"offset_right = {x + w}.0",
                  f"offset_bottom = {y + h}.0", "mouse_filter = 2", f"color = {col(c)}")

    def n2d(self, name, parent, z=None, visible=True, desc=None):
        self.node(name, "Node2D", parent, None if visible else "visible = false", f"z_index = {z}" if z else None,
                  f'editor_description = "{desc}"' if desc else None)

    def label(self, name, parent, text, font, c, x0, y0, x1, y1, var=None, template=None, align=0, valign=0,
              visible=True, comma=False):
        props = [None if visible else "visible = false", f"self_modulate = {col(c)}" if c != WHITE else None,
                 "layout_mode = 0", f"offset_left = {x0}.0", f"offset_top = {y0}.0", f"offset_right = {x1}.0",
                 f"offset_bottom = {y1}.0", f'text = "{text}"',
                 f"label_settings = {font if font.startswith('SubResource') else self.res('LabelSettings', font)}",
                 f"horizontal_alignment = {align}" if align else None, f"vertical_alignment = {valign}" if valign else None]
        if var:
            props += [f"script = {self.res('Script', 'res://addons/mpf-gmc/classes/mpf_variable.gd')}",
                      f'variable_name = "{var}"']
            if comma:
                props += ["comma_separate = true", "min_digits = 2"]
            if template:
                props.append(f'template_string = "{template}"')
        self.node(name, "Label", parent, *props)

    def key(self, path, t, v):
        self.tracks.setdefault(path, []).append((round(t, 3), v))

    def frames(self, path, values, t0=0.0, dt=DT):
        """One value per frame from t0; only changes become keys."""
        for i, v in enumerate(values):
            self.key(path, t0 + i * dt, v)

    def write(self, length, anim_name):
        out = ["[gd_scene format=3]", ""]
        slide = self.res("Script", "res://addons/mpf-gmc/classes/mpf_slide.gd")
        out += self.ext + [""] + self.subs
        out += [f'[sub_resource type="Animation" id="anim_{self.name}"]', f"length = {length:.2f}"]
        for i, (path, keys) in enumerate(self.tracks.items()):
            keys.sort(key=lambda k: k[0])
            times, vals, last = [], [], object()
            for t, v in keys:
                if times and abs(t - times[-1]) < 1e-6:          # a later key at the same time wins
                    vals[-1] = v; last = v; continue
                if v != last:
                    times.append(t); vals.append(v); last = v
            out += [f'tracks/{i}/type = "value"', f"tracks/{i}/imported = false", f"tracks/{i}/enabled = true",
                    f'tracks/{i}/path = NodePath("{path}")', f"tracks/{i}/interp = 0", f"tracks/{i}/loop_wrap = true",
                    f"tracks/{i}/keys = {{", f'"times": PackedFloat32Array({", ".join(f"{t:g}" for t in times)}),',
                    f'"transitions": PackedFloat32Array({", ".join("1" for _ in times)}),', '"update": 1,',
                    f'"values": [{", ".join(gd(v) for v in vals)}]', "}"]
        out += ["", f'[sub_resource type="AnimationLibrary" id="lib_{self.name}"]', "_data = {",
                f'&"{anim_name}": SubResource("anim_{self.name}")', "}", "",
                f'[node name="{self.name}" type="Control"]', "layout_mode = 3", "anchors_preset = 0",
                "offset_right = 128.0", "offset_bottom = 32.0", f"script = {slide}",
                f'editor_description = "{self.desc}"', "",
                '[node name="background" type="ColorRect" parent="."]', "layout_mode = 0", "offset_right = 128.0",
                "offset_bottom = 32.0", "mouse_filter = 2", "color = Color(0, 0, 0, 1)"]
        out += self.nodes
        out += ["", f'[node name="{anim_name.capitalize()}Anim" type="AnimationPlayer" parent="."]',
                'editor_description = "Hand-made (2026-12-27, written by build_m8.py), not touched by the importer or the generator. One discrete key per change at 25 FPS (0.04 s steps; the antenna at 20 FPS), whole-pixel positions."',
                "libraries = {", f'&"": SubResource("lib_{self.name}")', "}", f'autoplay = "{anim_name}"', ""]
        path = os.path.join(OUT, self.name + ".tscn")
        open(path, "w", encoding="utf-8", newline="\n").write("\n".join(out))
        print(path, f"{length:.2f} s,", len(self.tracks), "tracks")


FONT_BIG = "res://fonts/font_10_b.tres"
FONT_SMALL = "res://fonts/font_5px.tres"


def scope(s, parent, k0, n_frames):
    """Scope pieces shared by both scenes: bezel + sweep (frame keyed)."""
    s.sprite("bezel", parent, "m8_scope_bezel", z=10)
    s.sprite("sweep", parent, "m8_scope_sweep_spritesheet", z=20, hframes=16)
    s.frames(f"{parent}/sweep:frame", [(i + k0) % 16 for i in range(n_frames)], t0=s.t_scope)


def contact(s, parent, earlier, new, k0, n_frames, new_col, mid=None, brackets=False):
    """Blips already found + the new one (lit as the sweep passes, 2 white frames first) and the
    readout window (inner area x38..123, y3..29), all centred: BRG + RNG on one line (glyph rows
    3..7), the big middle line (rows 11..20: m8value, or mid = (text, colour)) blinking, the
    contact count as four boxes (rows 24..28; 8x5, 4 px apart, centred): the contacts found before
    are filled, the new one fills at the hit (2 white frames, then new_col). Times relative to the
    scope cut s.t_scope."""
    for b in earlier:
        s.sprite(f"blip_{b + 1}", parent, f"m8_scope_blip_{b + 1}")
    t_hit = (PASS[new] - k0) % 16
    s.sprite("new_blip", parent, f"m8_scope_blip_{new + 1}", visible=False)
    bx, by = SC[0] + BLIPS[new][0], SC[1] + BLIPS[new][1]
    s.rect("flash", parent, bx - 1, by - 1, 4, 4, WHITE, z=5, visible=False)
    s.label("searching", parent, "SEARCHING", FONT_SMALL, GREEN_D, 38, 9, 124, 21, align=1)
    s.label("fix", parent, f"BRG {BRG[new]:03d}  RNG {RNG[new]:.1f}", FONT_SMALL, GREEN_D, 38, 0, 124, 12,
            align=1, visible=False)
    if mid:
        s.label("mid", parent, mid[0], FONT_BIG, mid[1], 38, 9, 124, 25, align=1, visible=False)
    else:
        s.label("mid", parent, "(m8value)", FONT_BIG, WHITE, 38, 9, 124, 25, var="m8value", align=1,
                visible=False, comma=True)
    for k in range(4):
        x = 59 + 12 * k
        s.rect(f"box_{k + 1}", parent, x, 24, 8, 5, GREEN_D)
        s.rect(f"fill_{k + 1}", parent, x + 1, 25, 6, 3, GREEN if k < len(earlier) else (0, 0, 0))
    fr = range(n_frames)
    t0 = s.t_scope
    s.frames(f"{parent}/new_blip:visible", [i >= t_hit + 2 for i in fr], t0)
    s.frames(f"{parent}/flash:visible", [t_hit <= i < t_hit + 2 for i in fr], t0)
    s.frames(f"{parent}/searching:visible", [i < t_hit and (i // 4) % 2 == 0 for i in fr], t0)
    s.frames(f"{parent}/fix:visible", [i >= t_hit for i in fr], t0)
    s.frames(f"{parent}/fill_{new + 1}:color",
             [col((0, 0, 0) if i < t_hit + 1 else WHITE if i < t_hit + 3 else new_col) for i in fr], t0)
    # the middle line: from 3 frames after the hit it blinks at once, 3 on / 3 off
    s.frames(f"{parent}/mid:visible", [i >= t_hit + 3 and ((i - t_hit - 3) // 3) % 2 == 0 for i in fr], t0)
    if brackets:                                 # red target brackets close in, 1 px overshoot
        seq = [11, 9, 7, 5, 4, 3, 4]
        s.n2d("brackets", parent, z=8, visible=False, desc="Target brackets: four corners, 3 px arms.")
        for sx in (-1, 1):
            for sy in (-1, 1):
                nm = f"{'l' if sx < 0 else 'r'}{'t' if sy < 0 else 'b'}"
                s.n2d(nm, f"{parent}/brackets")
                hx = -2 if sx > 0 else 0
                vy = -2 if sy > 0 else 0
                s.rect("h", f"{parent}/brackets/{nm}", hx, 0, 3, 1, RED)
                s.rect("v", f"{parent}/brackets/{nm}", 0, vy, 1, 3, RED)
                pos = []
                for i in fr:
                    g = seq[min(max(i - t_hit, 0), len(seq) - 1)]
                    x = bx + (g + 1 if sx > 0 else -g); y = by + (g + 1 if sy > 0 else -g)
                    pos.append(f"Vector2({x}, {y})")
                s.frames(f"{parent}/brackets/{nm}:position", pos, t0)
        s.frames(f"{parent}/brackets:visible", [i >= t_hit for i in fr], t0)
    return t_hit


def page(s, t0, title, title_var, title_tmpl, c, n_frames):
    """Text page: title + value slide in from the right (44, 20, 6, -1, 0), the value blinks at once."""
    s.n2d("page", ".", z=80, visible=False, desc="The text page; it slides in from the right.")
    s.label("title", "page", title, FONT_BIG, c, -64, 0, 192, 64, var=title_var, template=title_tmpl, align=1)
    s.label("value", "page", "(m8value)", FONT_BIG, WHITE, -64, -30, 192, 34, var="m8value", align=1, valign=2,
            comma=True)
    s.key("page:visible", 0, False); s.key("page:visible", t0, True)
    xs = [44, 20, 6, -1] + [0] * (n_frames - 4)
    s.frames("page:position", [f"Vector2({x}, 0)" for x in xs], t0)
    s.frames("page/value:visible", [(j // 3) % 2 == 0 for j in range(n_frames)], t0)


# =================================================================== m8_load (shots 1-3)
s = Scene("m8_load", "mode_8 shot made, shots 1-3 (hand-made 2026-12-27, reworked the same day, idea 8A): the mast top with the turning radar antenna and radio waves (0.72 s), then the radar scope to the end (2.28 s): the sweep lights the new contact (which one comes from m8shotmade: the Contacts MPFConditionalChildren shows child '1', '2' or '3'), the readout shows BRG + RNG, m8value (blinking) and four contact boxes, N of them filled (the new one fills at the hit). Art: art/m8_radar_mast.aseprite, art/m8_radar_scope.aseprite (export with tools/art/export_art.py). Timing: LoadAnim, written by build_m8.py.")
LOAD_ANT, LOAD_LEN = 18, 75
LOAD_SCOPE = LOAD_LEN - LOAD_ANT                  # frames
s.t_scope = LOAD_ANT * DT
# antenna close-up
s.n2d("antenna_shot", ".", desc="Shot 1: the mast top, the antenna turns at 20 FPS, radio waves every 0.3 s.")
s.sprite("mast", "antenna_shot", "m8_radar_mast", z=10)
s.sprite("antenna", "antenna_shot", "m8_radar_antenna_spritesheet", z=20, hframes=8)
for k in range(15):                                          # 20 FPS
    s.key("antenna_shot/antenna:frame", k * 0.05, k % 8)
for w in range(3):
    s.sprite(f"wave_{w + 1}", "antenna_shot", f"m8_radar_wave_{w + 1}", z=30, visible=False)
    s.key(f"antenna_shot/wave_{w + 1}:visible", 0, False)
    a, b = ((0, .12), (.08, .2), (.16, .28))[w]
    for p in range(3):
        t = 0.05 + 0.3 * p
        if t + a < s.t_scope:
            s.key(f"antenna_shot/wave_{w + 1}:visible", round(t + a, 2), True)
            s.key(f"antenna_shot/wave_{w + 1}:visible", round(min(t + b, s.t_scope), 2), False)
s.key("antenna_shot:visible", 0, True); s.key("antenna_shot:visible", s.t_scope, False)
# scope
s.n2d("scope_shot", ".", visible=False, desc="Shot 2: the radar scope (from 0.72 s).")
scope(s, "scope_shot", 0, LOAD_SCOPE)
s.node("contacts", "Control", "scope_shot", "z_index = 30", "layout_mode = 0", "offset_right = 128.0",
       "offset_bottom = 32.0", "mouse_filter = 2",
       f"script = {s.res('Script', 'res://addons/mpf-gmc/classes/mpf_conditional_children.gd')}",
       'variable_name = "m8shotmade"',
       'editor_description = "MPFConditionalChildren: shows only the child named after m8shotmade (1, 2 or 3): the contacts found before, the new one and its readout."')
for n in (1, 2, 3):
    s.n2d(str(n), "scope_shot/contacts")
    contact(s, f"scope_shot/contacts/{n}", range(n - 1), n - 1, 0, LOAD_SCOPE, GREEN)
s.key("scope_shot:visible", 0, False); s.key("scope_shot:visible", s.t_scope, True)
s.write(LOAD_LEN * DT, "load")

# =================================================================== m8_ready (shot 4)
s = Scene("m8_ready", "mode_8 shot made, shot 4 (hand-made 2026-12-27, reworked the same day, idea 8A, smoke version): the scope searches, then locks on the 4th contact: TARGET LOCK (1.4 s), a smoke screen on the night horizon with the ship's dark silhouette in it, the radar line sweeps and paints the ship green (1.32 s), red outline + spotted eye (1.52 s: 6 blinks, then lit steady), then ENEMY SPOTTED and m8value (blinking) on the same picture, black-outlined like m3_kill (1.2 s), so no separate text slide (user, 2027-01-01). Art: art/m8_radar_scope.aseprite, art/m8_horizon.aseprite. Timing: ReadyAnim, written by build_m8.py.")
R_SCOPE, R_HOR, R_LEN = 35, 33, 128
R_SPOT = R_LEN - R_SCOPE - R_HOR                             # to the end (60 frames)
R_BLINK = 30                                                 # 6 outline blinks, then steady + the texts
R_K0 = 7                                                     # lock at frame 15 (0.6 s)
s.t_scope = 0.0
s.n2d("scope_shot", ".", desc="Shot 1: the scope, the 4th contact, the target brackets.")
scope(s, "scope_shot", R_K0, R_SCOPE)
s.n2d("contacts", "scope_shot", z=30)
contact(s, "scope_shot/contacts", range(3), 3, R_K0, R_SCOPE, RED, mid=("TARGET LOCK", RED),
        brackets=True)
t_hor = R_SCOPE * DT
s.key("scope_shot:visible", 0, True); s.key("scope_shot:visible", t_hor, False)
s.n2d("horizon_shot", ".", visible=False, desc="Shots 2-3 to the end: the smoke screen, the radar line, SPOTTED, then the texts on it.")
s.sprite("horizon", "horizon_shot", "m8_horizon", z=10)
s.n2d("smoke", "horizon_shot", z=20, desc="Drifts left 1 px every 0.2 s (two copies side by side).")
s.sprite("a", "horizon_shot/smoke", "m8_smoke")
s.sprite("b", "horizon_shot/smoke", "m8_smoke", pos=(W, 0))
s.sprite("shadow", "horizon_shot", "m8_ship_shadow", z=30)
s.sprite("ghost", "horizon_shot", "m8_ship_ghost", z=40, visible=False, region="Rect2(0, 0, 1, 32)")
s.n2d("scanline", "horizon_shot", z=50, visible=False, desc="The radar line: 1 px bright, 1 px dim behind it.")
s.rect("bright", "horizon_shot/scanline", 0, 0, 1, 32, GREEN)
s.rect("dim", "horizon_shot/scanline", -1, 0, 1, 32, GREEN_D)
s.sprite("outline", "horizon_shot", "m8_ship_outline", z=60, visible=False)
s.sprite("eye", "horizon_shot", "m8_spotted_eye", z=70, visible=False)
n_h = R_HOR + R_SPOT
s.frames("horizon_shot/smoke:position", [f"Vector2({-(i // 5)}, 0)" for i in range(n_h)], t_hor)
lines = [-2 + 5 * i for i in range(R_HOR)] + [W + 8] * R_SPOT
s.frames("horizon_shot/scanline:position", [f"Vector2({x}, 0)" for x in lines], t_hor)
s.frames("horizon_shot/scanline:visible", [0 <= x < W for x in lines], t_hor)
s.frames("horizon_shot/ghost:visible", [x > 0 for x in lines], t_hor)
s.frames("horizon_shot/ghost:region_rect", [f"Rect2(0, 0, {min(max(x, 1), W)}, 32)" for x in lines], t_hor)
t_spot = t_hor + R_HOR * DT
s.frames("horizon_shot/outline:visible", [i >= R_BLINK or i % 5 < 3 for i in range(R_SPOT)], t_spot)
s.key("horizon_shot/outline:visible", 0, False)
eye_dy = [None, None, 4, 1, -1] + [0] * (R_BLINK - 5) + [None] * (R_SPOT - R_BLINK)    # gone under the title
s.frames("horizon_shot/eye:visible", [d is not None for d in eye_dy], t_spot)
s.key("horizon_shot/eye:visible", 0, False)
s.frames("horizon_shot/eye:position", [f"Vector2(0, {d or 0})" for d in eye_dy], t_spot)
s.key("horizon_shot/eye:position", 0, "Vector2(0, 0)")
s.key("horizon_shot:visible", 0, False); s.key("horizon_shot:visible", t_hor, True)
# the texts on the picture: Quadrit 10 with a 1 px black outline (outline_size 2), title glyph rows
# 1..10, value rows 15..24 (moved down 3 px, 2027-01-01); both appear with the steady outline, the value blinks at once
s.subs += ['[sub_resource type="LabelSettings" id="ls_outline"]', "line_spacing = 1.0",
           f"font = {s.res('FontFile', 'res://fonts/Quadrit.ttf')}", "font_size = 10", "outline_size = 2",
           "outline_color = Color(0, 0, 0, 1)", ""]
s.n2d("texts", "horizon_shot", z=80, visible=False, desc="ENEMY SPOTTED + m8value over the spotted ship.")
s.label("title", "horizon_shot/texts", "ENEMY SPOTTED", 'SubResource("ls_outline")', RED, 0, -1, 128, 11, align=1)
s.label("value", "horizon_shot/texts", "(m8value)", 'SubResource("ls_outline")', WHITE, 0, 13, 128, 27,
        var="m8value", align=1, comma=True)
t_text = t_spot + R_BLINK * DT
s.key("horizon_shot/texts:visible", 0, False); s.key("horizon_shot/texts:visible", t_text, True)
s.frames("horizon_shot/texts/value:visible", [(j // 3) % 2 == 0 for j in range(R_SPOT - R_BLINK)], t_text)
s.write(R_LEN * DT, "ready")
print("pass", PASS)
