# Writes the mode_9 load scenes (2026-12-27), hand-made design scenes like the mode_7 ones:
#   design/m9_load.tscn          the breech close-up: shell rammed, powder rammed, block slams up
#   design/mode_9_shot_made.tscn the turret from above (shells per gun as widgets) + SHELL LOADED
# usage: build_m9.py <design dir>
# Everything moves by whole pixels on discrete keys at 25 FPS (one key per change).
import os, sys

DESIGN = sys.argv[1]
DT = 0.04
SHELL_X, POWDER_X = 84, 64           # rammed positions the layers are drawn at (m9art.py)
SHELL_TRAY, POWDER_TRAY = 30, 34     # base x of the shell / the powder lying on the tray
HIDDEN = -88                         # rammer offset with its head off the left edge
BLOCK_UP = -11                       # the open block (rows 22..31) moved up to closed (rows 11..20)


def gd(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    return f"{v:.1f}"


def track(i, path, times, vals):
    return [f'tracks/{i}/type = "value"', f"tracks/{i}/imported = false", f"tracks/{i}/enabled = true",
            f'tracks/{i}/path = NodePath("{path}")', f"tracks/{i}/interp = 0", f"tracks/{i}/loop_wrap = true",
            f"tracks/{i}/keys = {{", f'"times": PackedFloat32Array({", ".join(f"{t:g}" for t in times)}),',
            f'"transitions": PackedFloat32Array({", ".join("1" for _ in times)}),', '"update": 1,',
            f'"values": [{", ".join(gd(v) for v in vals)}]', "}"]


def rect(name, parent, x, y, w, h, col, z=None):
    s = [f'[node name="{name}" type="ColorRect" parent="{parent}"]']
    if z is not None:
        s.append(f"z_index = {z}")
    s += [f"offset_left = {x}.0", f"offset_top = {y}.0", f"offset_right = {x + w}.0", f"offset_bottom = {y + h}.0",
          "mouse_filter = 2", f"color = Color({col[0] / 255:.6g}, {col[1] / 255:.6g}, {col[2] / 255:.6g}, 1)"]
    return s


# ======================================================================= m9_load (close-up)
frames = []


def F(**kw):
    frames.append(kw)


# 2027-01-01: slowed down (user, on the panel: "very fast, especially the powder and the block
# closing"). 1.44 s -> 2.56 s; most of the extra time went to the powder and the block.
# the shell lies on the tray, the rammer comes in from the left and meets it
for _ in range(2):
    F(shell=SHELL_TRAY, r=HIDDEN)
for r in (-78, -66):
    F(shell=SHELL_TRAY, r=r)
F(shell=SHELL_TRAY, r=SHELL_TRAY - SHELL_X)          # head against the shell base
# stroke 1: the shell is rammed, accelerating, and stops dead in the forcing cone
N = 7
for i in range(1, N + 1):
    x = round(SHELL_TRAY + (SHELL_X - SHELL_TRAY) * (i / N) ** 1.7)
    F(shell=x, r=x - SHELL_X, streaks=i >= 3)
F(shell=SHELL_X, r=0, shake=1)                        # seated: a thud
F(shell=SHELL_X, r=0)
for r in (-15, -40, HIDDEN):                          # rammer runs back, clears the tray
    F(shell=SHELL_X, r=r)
# the powder bags are lowered onto the tray from the hoist, slowing down, and rest a moment
for dy in (-12, -9, -6, -3, -1, 0, 0, 0):
    F(shell=SHELL_X, r=HIDDEN, pw=POWDER_TRAY, pwy=dy)
# stroke 2: the rammer comes back and pushes the bags in behind the shell, softly
for r in (-78, -64):
    F(shell=SHELL_X, r=r, pw=POWDER_TRAY)
F(shell=SHELL_X, r=POWDER_TRAY - SHELL_X, pw=POWDER_TRAY)
N = 12
for i in range(1, N + 1):
    t = i / N
    x = round(POWDER_TRAY + (POWDER_X - POWDER_TRAY) * (1 - (1 - t) ** 3 * (1 + 3 * t)))
    F(shell=SHELL_X, r=x - SHELL_X, pw=x)
F(shell=SHELL_X, r=POWDER_X - SHELL_X, pw=POWDER_X)
for r in (-30, -45, -62, HIDDEN):
    F(shell=SHELL_X, r=r, pw=POWDER_X)
for _ in range(2):                                    # a beat with the breech still open
    F(shell=SHELL_X, r=HIDDEN, pw=POWDER_X)
# the block rises, speeding up, and slams home (CLANK: sparks, 1 px shake) ...
for by in (-1, -2, -4, -7):
    F(shell=SHELL_X, r=HIDDEN, pw=POWDER_X, by=by)
F(shell=SHELL_X, r=HIDDEN, pw=POWDER_X, by=BLOCK_UP, shake=1, spark="a")
F(shell=SHELL_X, r=HIDDEN, pw=POWDER_X, by=BLOCK_UP, shake=-1, spark="b")
F(shell=SHELL_X, r=HIDDEN, pw=POWDER_X, by=BLOCK_UP, shake=1)
for _ in range(3):
    F(shell=SHELL_X, r=HIDDEN, pw=POWDER_X, by=BLOCK_UP)
# ... then it locks: a small second knock, and the lamp comes on
F(shell=SHELL_X, r=HIDDEN, pw=POWDER_X, by=BLOCK_UP, lamp=True, shake=1)
for _ in range(6):
    F(shell=SHELL_X, r=HIDDEN, pw=POWDER_X, by=BLOCK_UP, lamp=True)
LENGTH = len(frames) * DT


def full(f):
    return dict(shell=f["shell"], r=f.get("r", HIDDEN), pw=f.get("pw"), pwy=f.get("pwy", 0),
                by=f.get("by", 0), lamp=f.get("lamp", False), shake=f.get("shake", 0),
                spark=f.get("spark", ""), streaks=f.get("streaks", False))


frames = [full(f) for f in frames]
TRACKS = [
    ("Shake:position:x", lambda f: float(f["shake"])),
    ("Shake/shell:position:x", lambda f: float(f["shell"] - SHELL_X)),
    ("Shake/shell/streaks:visible", lambda f: f["streaks"]),
    ("Shake/rammer:position:x", lambda f: float(f["r"])),
    ("Shake/powder:visible", lambda f: f["pw"] is not None),
    ("Shake/powder:position:x", lambda f: float((f["pw"] if f["pw"] is not None else POWDER_TRAY) - POWDER_X)),
    ("Shake/powder:position:y", lambda f: float(f["pwy"])),
    # the block is one sprite (block_open) moved up; block_mid / block_closed stay hidden
    ("Shake/block_open:position:y", lambda f: float(f["by"])),
    ("Shake/lamp:visible", lambda f: f["lamp"]),
    ("Shake/spark_a:visible", lambda f: f["spark"] == "a"),
    ("Shake/spark_b:visible", lambda f: f["spark"] == "b"),
]
anim = ['[sub_resource type="Animation" id="anim_m9_load"]', f"length = {LENGTH:.2f}"]
for i, (path, fn) in enumerate(TRACKS):
    times, vals, last = [], [], object()
    for k, fr in enumerate(frames):
        v = fn(fr)
        if v != last:
            times.append(round(k * DT, 2)); vals.append(v); last = v
    anim += track(i, path, times, vals)

IMG = ["m9_breech", "m9_rammer", "m9_powder", "m9_breech_shell", "m9_breech_block_open",
       "m9_breech_block_mid", "m9_breech_block_closed", "m9_breech_light_on"]
ext = ['[ext_resource type="Script" path="res://addons/mpf-gmc/classes/mpf_slide.gd" id="1_slide"]']
ext += [f'[ext_resource type="Texture2D" path="res://images/{n}.png" id="{i + 2}_{n}"]' for i, n in enumerate(IMG)]
tex = {n: f'ExtResource("{i + 2}_{n}")' for i, n in enumerate(IMG)}
f0 = frames[0]


def sprite(name, img, z, parent="Shake", visible=True, x=0, y=0):
    s = [f'[node name="{name}" type="Sprite2D" parent="{parent}"]']
    if not visible:
        s.append("visible = false")
    s.append(f"z_index = {z}")
    if x or y:
        s.append(f"position = Vector2({x}, {y})")
    s += [f"texture = {tex[img]}", "centered = false"]
    return s


GREY9, GREY7 = (200, 200, 200), (160, 160, 160)   # panel palette (2026-12-28)
WHITE, YELLOW, ORANGE = (255, 255, 255), (255, 255, 0), (255, 130, 0)
nodes = ['[node name="m9_load" type="Control"]', "layout_mode = 3", "anchors_preset = 0",
         "offset_right = 128.0", "offset_bottom = 32.0", 'script = ExtResource("1_slide")',
         f'editor_description = "mode_9 shell load close-up (hand-made 2026-12-27): the gun breech in section; the chain rammer rams the shell from the loading tray into the chamber (it seats with a thud), runs back, the two powder bags drop onto the tray and are rammed in behind it, the sliding block rises and slams home (sparks, 1 px shake), then locks with a small knock and the lamp comes on. {LENGTH:.2f} s (slowed down 2027-01-01). Art: art/m9_breech.aseprite (export with tools/art/export_art.py). Timing: the LoadAnim player, 25 FPS, one discrete key per change; built by a script, so edit the keys by hand only if you take it over."']
nodes += ["", '[node name="background" type="ColorRect" parent="."]', "layout_mode = 0", "offset_right = 128.0",
          "offset_bottom = 32.0", "mouse_filter = 2", "color = Color(0, 0, 0, 1)"]
nodes += ["", '[node name="Shake" type="Node2D" parent="."]',
          'editor_description = "Everything that shakes at the thud and the CLANK (LoadAnim moves this node by 1 px)."']
nodes += [""] + sprite("breech", "m9_breech", 20)
nodes += [""] + sprite("powder", "m9_powder", 30, visible=False, x=POWDER_TRAY - POWDER_X)
nodes += [""] + sprite("shell", "m9_breech_shell", 30, x=f0["shell"] - SHELL_X)
nodes += ["", '[node name="streaks" type="Node2D" parent="Shake/shell"]', "visible = false",
          'editor_description = "Speed lines above and below the rammer chain while the shell is fast."']
for k, (y, ln, col) in enumerate(((13, 12, GREY9), (19, 8, GREY7))):
    nodes += [""] + rect(f"streak_{k + 1}", "Shake/shell/streaks", SHELL_X - 4 - ln, y, ln, 1, col)
nodes += [""] + sprite("rammer", "m9_rammer", 40, x=f0["r"])
nodes += [""] + sprite("block_open", "m9_breech_block_open", 60)
nodes += [""] + sprite("block_mid", "m9_breech_block_mid", 60, visible=False)
nodes += [""] + sprite("block_closed", "m9_breech_block_closed", 60, visible=False)
nodes += [""] + sprite("lamp", "m9_breech_light_on", 70, visible=False)
for name, pts in (("spark_a", [(58, 9, WHITE), (60, 8, YELLOW), (55, 11, WHITE), (62, 9, ORANGE), (57, 6, YELLOW),
                               (64, 10, WHITE)]),
                  ("spark_b", [(56, 7, WHITE), (61, 6, YELLOW), (53, 10, ORANGE), (63, 7, WHITE)])):
    nodes += ["", f'[node name="{name}" type="Node2D" parent="Shake"]', "visible = false", "z_index = 80",
              'editor_description = "Sparks where the block meets the ring, one frame."']
    for k, (x, y, col) in enumerate(pts):
        nodes += [""] + rect(f"p{k + 1}", f"Shake/{name}", x, y, 1, 1, col)
nodes += ["", '[node name="LoadAnim" type="AnimationPlayer" parent="."]',
          'editor_description = "Hand-made (2026-12-27), not touched by the importer or the generator. One discrete key per change at 25 FPS (0.04 s steps), whole-pixel positions."',
          "libraries = {", '&"": SubResource("lib_m9_load")', "}", 'autoplay = "load"']
text = ["[gd_scene format=3]", ""] + ext + [""] + anim + ["", '[sub_resource type="AnimationLibrary" id="lib_m9_load"]',
        "_data = {", '&"load": SubResource("anim_m9_load")', "}", ""] + nodes + [""]
open(os.path.join(DESIGN, "m9_load.tscn"), "w", encoding="utf-8", newline="\n").write("\n".join(text))
print("m9_load:", len(frames), "frames,", f"{LENGTH:.2f} s")

# ======================================================================= mode_9_shot_made (status)
# 2027-01-01 (user: merge the text page into the picture, no fraction, just LOADED): the short
# turret (55 px, art/m9_turret_top.aseprite m9_turret_short*) on the left, LOADED and the value on
# the right, like mode_4 / mode_5. No black text page any more.
X0 = 56                                        # the text block: x 56..127, centred
IMG = ["m9_turret_short"] + [f"m9_turret_short_shell_{n}" for n in (1, 2, 3)] + [f"m9_turret_short_lamp_{n}" for n in (1, 2, 3)]
out = ["[gd_scene format=3]", "",
       '[ext_resource type="Script" path="res://addons/mpf-gmc/classes/mpf_slide.gd" id="1_slide"]',
       '[ext_resource type="LabelSettings" path="res://fonts/font_10_b.tres" id="2_big"]',
       '[ext_resource type="Script" path="res://addons/mpf-gmc/classes/mpf_variable.gd" id="3_var"]',
       '[ext_resource type="Script" path="res://addons/mpf-gmc/classes/mpf_widget.gd" id="4_widget"]']
tex = {}
for i, n in enumerate(IMG):
    rid = f"{10 + i}_{n}"
    tex[n] = f'ExtResource("{rid}")'
    out.append(f'[ext_resource type="Texture2D" path="res://images/{n}.png" id="{rid}"]')
out.append("")
BLINK_T = [0, 0.15, 0.3, 0.45, 0.6]           # three flashes, then it stays
BLINK_V = [True, False, True, False, True]
for n in (1, 2, 3):
    for kind, times, vals, length in (("active", BLINK_T, BLINK_V, 0.6), ("instant", [0], [True], 0.001)):
        out += [f'[sub_resource type="Animation" id="anim_m9_g{n}_{kind}"]', f"length = {length:g}"]
        out += track(0, "shell:visible", times, vals) + track(1, "lamp:visible", times, vals)
        out.append("")
    out += [f'[sub_resource type="AnimationLibrary" id="lib_m9_g{n}"]', "_data = {",
            f'&"m9_turret_gun_{n}_active": SubResource("anim_m9_g{n}_active"),',
            f'&"m9_turret_gun_{n}_instant": SubResource("anim_m9_g{n}_instant")', "}", ""]
# the value blinks (0.1 s on, 0.1 s off) from the slide's creation, like mode_7's (migrated) one
out += ['[sub_resource type="Animation" id="anim_m9_value_blink"]', "length = 0.2", "loop_mode = 1"]
out += track(0, "Label_2:self_modulate:a", [0, 0.1], [1.0, 0.0])
out += ["", '[sub_resource type="AnimationLibrary" id="lib_m9_slide"]', "_data = {",
        '&"created": SubResource("anim_m9_value_blink")', "}", ""]
# after the three flashes (0.6 s) LOADED slides in from the right, overshoots 1 px and stops;
# the value appears under it when it stops (0.72 s) and blinks from there on
SLIDE_T = [0, 0.6, 0.64, 0.68, 0.72, 0.76]
SLIDE_X = [float(X0 + d) for d in (24, 24, 12, 4, -1, 0)]
out += ['[sub_resource type="Animation" id="anim_m9_text_reveal"]', "length = 0.76"]
out += track(0, "Label:visible", [0, 0.6], [False, True])
out += track(1, "Label:position:x", SLIDE_T, SLIDE_X)
out += track(2, "Label_2:visible", [0, 0.72], [False, True])
out += ["", '[sub_resource type="AnimationLibrary" id="lib_m9_text_reveal"]', "_data = {",
        '&"text_reveal": SubResource("anim_m9_text_reveal")', "}", ""]

out += ['[node name="mode_9_shot_made" type="Control" node_paths=PackedStringArray("animation_player")]',
        "layout_mode = 3", "anchors_preset = 0", "offset_right = 128.0", "offset_bottom = 32.0",
        'script = ExtResource("1_slide")', 'animation_player = NodePath("SlideAnimations")',
        'editor_description = "mode_9 status picture (hand-made 2026-12-27), after the m9_load close-up: the triple turret from above with the roof cut away, the shells already loaded in their chambers (widgets m9_turret_gun_N: _active = three flashes then steady, _instant = steady, started by refresh_m9_widgets in mode_9.yaml). Reworked 2027-01-01: the short turret on the left, LOADED slides in on the right at 0.6 s and the blinking value appears under it at 0.72 s (no separate text page). Art: art/m9_turret_top.aseprite (m9_turret_short*)."',
        "", '[node name="background" type="ColorRect" parent="."]', "layout_mode = 0", "offset_right = 128.0",
        "offset_bottom = 32.0", "mouse_filter = 2", "color = Color(0, 0, 0, 1)", ""]
out += ['[node name="turret" type="Sprite2D" parent="."]', "z_index = 30", f"texture = {tex['m9_turret_short']}",
        "centered = false", ""]
# the two text lines, placed like mode_4's (Quadrit 10: letters from row 5, the value from row 20)
out += ['[node name="Label" type="Label" parent="."]', "visible = false", "self_modulate = Color(1, 0.509804, 0, 1)",
        "z_index = 80", "layout_mode = 0", f"offset_left = {X0 + 24}.0", "offset_top = 3.0", f"offset_right = {128 + 24}.0",
        "offset_bottom = 17.0", 'text = "LOADED"', 'label_settings = ExtResource("2_big")', "horizontal_alignment = 1", ""]
out += ['[node name="Label_2" type="Label" parent="."]', "visible = false", "z_index = 80", "layout_mode = 0",
        f"offset_left = {X0}.0", "offset_top = 18.0", "offset_right = 128.0", "offset_bottom = 32.0",
        'text = "(m9value)"', 'label_settings = ExtResource("2_big")', "horizontal_alignment = 1",
        'script = ExtResource("3_var")', 'variable_name = "m9value"', "comma_separate = true", "min_digits = 2", ""]
for n in (1, 2, 3):
    out += [f'[node name="m9_turret_gun_{n}" type="Control" parent="." node_paths=PackedStringArray("animation_player")]',
            "anchors_preset = 0", "offset_right = 128.0", "offset_bottom = 32.0", 'script = ExtResource("4_widget")',
            'animation_player = NodePath("GunState")', ""]
    for part, img in (("shell", f"m9_turret_short_shell_{n}"), ("lamp", f"m9_turret_short_lamp_{n}")):
        out += [f'[node name="{part}" type="Sprite2D" parent="m9_turret_gun_{n}"]', "visible = false", "z_index = 40",
                f"texture = {tex[img]}", "centered = false", ""]
    out += [f'[node name="GunState" type="AnimationPlayer" parent="m9_turret_gun_{n}"]',
            'editor_description = "Hand-made (2026-12-27), no yaml source. _active: the new shell flashes three times, _instant: an earlier one, steady."',
            "libraries = {", f'&"": SubResource("lib_m9_g{n}")', "}", ""]
out += ['[node name="SlideAnimations" type="AnimationPlayer" parent="."]',
        'editor_description = "Hand-made (2026-12-27): created = the value blinks (GMC plays it when the slide is added)."',
        "libraries = {", '&"": SubResource("lib_m9_slide")', "}", ""]
out += ['[node name="TextReveal" type="AnimationPlayer" parent="."]',
        'editor_description = "Hand-made: LOADED slides in at 0.6 s (after the new shell flashed), the value appears at 0.72 s."',
        "libraries = {", '&"": SubResource("lib_m9_text_reveal")', "}", 'autoplay = "text_reveal"', ""]
open(os.path.join(DESIGN, "mode_9_shot_made.tscn"), "w", encoding="utf-8", newline="\n").write("\n".join(out))
print("mode_9_shot_made written")
