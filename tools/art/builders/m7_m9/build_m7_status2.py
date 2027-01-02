# Rewrites design/mode_7_shot_made.tscn, v2 (2027-01-01, user: merge the text page into the
# picture, no fraction, just LOADED): the short launcher (55 px) on the left, LOADED + the value
# on the right, like mode_4 / mode_5 and mode_9. No black text page, no clamps.
# First version (2026-12-27):
# the triple launcher seen from above (art/m7_launcher_top.aseprite), one widget per tube
# (m7_torpedo_N: torpedo + lamp, hidden until its animation runs), then the TORPEDO LOADED page
# as before. The Label nodes and the root's migrated MPFAnimations (value blink) are copied
# unchanged from the current file.
import re, sys

PATH = sys.argv[1]
old = open(PATH, encoding="utf-8").read()


def block(text, header_re):
    """The [..] block whose header matches, up to the next blank line before a '[' header."""
    m = re.search(r"(^\[" + header_re + r".*?)(?=\n\n\[|\Z)", text, re.S | re.M)
    if not m:
        raise SystemExit("block not found: " + header_re)
    return m.group(1)


import re as _re
src1 = _re.search(r'metadata/mpf_source = ".*?#1"', old).group(0)   # keep where the labels came from
src2 = _re.search(r'metadata/mpf_source = ".*?#2"', old).group(0)
anim_blink = block(old, r'sub_resource type="Animation" id="anim_4e02662301"')
lib_blink = block(old, r'sub_resource type="AnimationLibrary" id="lib_89229da9e0"')
mpf_anims = block(old, r'node name="MPFAnimations" type="AnimationPlayer" parent="\."')
X0 = 56                 # the text block: x 56..127, centred

IMG = ["m7_launcher_short"] + [f"m7_launcher_short_torpedo_{n}" for n in (1, 2, 3)] + \
      [f"m7_launcher_short_lamp_{n}" for n in (1, 2, 3)]
out = ["[gd_scene format=3]", "",
       '[ext_resource type="Script" path="res://addons/mpf-gmc/classes/mpf_slide.gd" id="1_ci3pr"]',
       '[ext_resource type="LabelSettings" path="res://fonts/font_10_b.tres" id="3_mko87"]',
       '[ext_resource type="Script" path="res://addons/mpf-gmc/classes/mpf_variable.gd" id="4_7twtr"]',
       '[ext_resource type="Script" path="res://addons/mpf-gmc/classes/mpf_widget.gd" id="5_vxngp"]']
tex = {}
for i, n in enumerate(IMG):
    rid = f"{10 + i}_{n}"
    tex[n] = f'ExtResource("{rid}")'
    out.append(f'[ext_resource type="Texture2D" path="res://images/{n}.png" id="{rid}"]')
out.append("")


def vis_track(i, path, times, vals):
    return [f'tracks/{i}/type = "value"', f"tracks/{i}/imported = false", f"tracks/{i}/enabled = true",
            f'tracks/{i}/path = NodePath("{path}")', f"tracks/{i}/interp = 0", f"tracks/{i}/loop_wrap = true",
            f"tracks/{i}/keys = {{", f'"times": PackedFloat32Array({", ".join(f"{t:g}" for t in times)}),',
            f'"transitions": PackedFloat32Array({", ".join("1" for _ in times)}),', '"update": 1,',
            f'"values": [{", ".join("true" if v else "false" for v in vals)}]', "}"]


BLINK_T = [0, 0.15, 0.3, 0.45, 0.6]           # three flashes, then it stays
BLINK_V = [True, False, True, False, True]
for n in (1, 2, 3):
    for kind, times, vals, length in (("active", BLINK_T, BLINK_V, 0.6), ("instant", [0], [True], 0.001)):
        out += [f'[sub_resource type="Animation" id="anim_m7_t{n}_{kind}"]', f"length = {length:g}"]
        out += vis_track(0, "torpedo:visible", times, vals) + vis_track(1, "lamp:visible", times, vals)
        out.append("")
    out += [f'[sub_resource type="AnimationLibrary" id="lib_m7_t{n}"]', "_data = {",
            f'&"m7_torpedo_{n}_active": SubResource("anim_m7_t{n}_active"),',
            f'&"m7_torpedo_{n}_instant": SubResource("anim_m7_t{n}_instant")', "}", ""]
out += [anim_blink, "", lib_blink, ""]
# after the three flashes (0.6 s) LOADED slides in from the right, overshoots 1 px and stops;
# the value appears under it when it stops (0.72 s); it blinks (the root's MPFAnimations)
out += ['[sub_resource type="Animation" id="anim_m7_text_reveal"]', "length = 0.76"]
out += vis_track(0, "Label:visible", [0, 0.6], [False, True])
xs = [X0 + d for d in (24, 24, 12, 4, -1, 0)]
out += ['tracks/1/type = "value"', "tracks/1/imported = false", "tracks/1/enabled = true",
        'tracks/1/path = NodePath("Label:position:x")', "tracks/1/interp = 0", "tracks/1/loop_wrap = true",
        "tracks/1/keys = {", '"times": PackedFloat32Array(0, 0.6, 0.64, 0.68, 0.72, 0.76),',
        '"transitions": PackedFloat32Array(1, 1, 1, 1, 1, 1),', '"update": 1,',
        f'"values": [{", ".join(f"{x}.0" for x in xs)}]', "}"]
out += vis_track(2, "Label_2:visible", [0, 0.72], [False, True])
out += ["", '[sub_resource type="AnimationLibrary" id="lib_m7_text_reveal"]', "_data = {",
        '&"text_reveal": SubResource("anim_m7_text_reveal")', "}", ""]

out += ['[node name="mode_7_shot_made" type="Control" node_paths=PackedStringArray("animation_player")]',
        "layout_mode = 3", "anchors_preset = 0", "offset_right = 128.0", "offset_bottom = 32.0",
        'script = ExtResource("1_ci3pr")', 'animation_player = NodePath("MPFAnimations")',
        'editor_description = "mode_7 status picture (reworked 2026-12-27): the triple launcher from above, the loaded torpedoes in their tubes (widgets m7_torpedo_N: _active = three flashes then steady, _instant = steady, started by refresh_m7_widgets in mode_7.yaml). Reworked 2027-01-01: the short launcher on the left, LOADED slides in on the right at 0.6 s and the blinking value appears under it at 0.72 s (no separate text page). Art: art/m7_launcher_top.aseprite (m7_launcher_short*)."',
        'metadata/mpf_source = "modes/mode_7/config/mode_7.yaml"', ""]
out += ['[node name="background" type="ColorRect" parent="."]', "layout_mode = 0", "offset_right = 128.0",
        "offset_bottom = 32.0", "mouse_filter = 2", "color = Color(0, 0, 0, 1)", ""]
out += ['[node name="launcher" type="Sprite2D" parent="."]', "z_index = 30", f"texture = {tex['m7_launcher_short']}",
        "centered = false", ""]
# the two text lines, placed like mode_4's (Quadrit 10: letters from row 5, the value from row 20)
out += ['[node name="Label" type="Label" parent="."]', "visible = false", "self_modulate = Color(0, 1, 1, 1)",
        "z_index = 80", "layout_mode = 0", f"offset_left = {X0 + 24}.0", "offset_top = 3.0", f"offset_right = {128 + 24}.0",
        "offset_bottom = 17.0", 'text = "LOADED"', 'label_settings = ExtResource("3_mko87")', "horizontal_alignment = 1",
        src1, ""]
out += ['[node name="Label_2" type="Label" parent="."]', "visible = false", "z_index = 80", "layout_mode = 0",
        f"offset_left = {X0}.0", "offset_top = 18.0", "offset_right = 128.0", "offset_bottom = 32.0",
        'text = "(m7value)"', 'label_settings = ExtResource("3_mko87")', "horizontal_alignment = 1",
        'script = ExtResource("4_7twtr")', 'variable_name = "m7value"', "comma_separate = true", "min_digits = 2",
        src2, ""]
for n in (1, 2, 3):
    out += [f'[node name="m7_torpedo_{n}" type="Control" parent="." node_paths=PackedStringArray("animation_player")]',
            "anchors_preset = 0", "offset_right = 128.0", "offset_bottom = 32.0", 'script = ExtResource("5_vxngp")',
            'animation_player = NodePath("TorpedoState")', ""]
    for part in ("torpedo", "lamp"):
        out += [f'[node name="{part}" type="Sprite2D" parent="m7_torpedo_{n}"]', "visible = false", "z_index = 40",
                f"texture = {tex[f'm7_launcher_short_{part}_{n}']}", "centered = false", ""]
    out += [f'[node name="TorpedoState" type="AnimationPlayer" parent="m7_torpedo_{n}"]',
            'editor_description = "Hand-made (2026-12-27), not rebuilt by the importer (m7_torpedo_N are in settings.HAND_MADE_WIDGETS). _active: the new torpedo flashes three times, _instant: an earlier one, steady."',
            "libraries = {", f'&"": SubResource("lib_m7_t{n}")', "}", ""]
out += [mpf_anims, ""]
out += ['[node name="TextReveal" type="AnimationPlayer" parent="."]',
        'editor_description = "Hand-made: LOADED slides in at 0.6 s (after the new torpedo flashed), the value appears at 0.72 s. Not rebuilt by the importer."',
        "libraries = {", '&"": SubResource("lib_m7_text_reveal")', "}", 'autoplay = "text_reveal"', ""]
open(PATH, "w", encoding="utf-8", newline="\n").write("\n".join(out))
print("written")
