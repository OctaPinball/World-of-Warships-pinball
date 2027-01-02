# Writes the mode_2 (DEF. AA) shot made design scenes, variant A (storyboard 2026-12-27/28):
#   design/mode_2_shot_made_slide.tscn : black background + the scripted widget m2_air_defense
#       (scripts/m2_air_defense.gd): skies, sea, our cruiser, draw layers, HUD panel, wave banner.
#   design/m2_final.tscn : the finale after the 20th kill (2.8 s, one autoplay AnimationPlayer,
#       one discrete key per change at 25 FPS): close-up behind the twin AA gun (0.8 s), then the
#       wide shot with crossed searchlights and RAID REPELLED (no score, user 2026-12-28).
# Usage: python build_m2.py <repo>
import os, sys

REPO = sys.argv[1]
DT = 0.04
# panel-safe palette colours (tools/art/panel_palette.py): orange, amber
K = (0, 0, 0); WHITE = (255, 255, 255); AMBER = (255, 170, 0); YELLOW = (255, 210, 0)


def col(c, a=1):
    return f"Color({c[0] / 255:.4g}, {c[1] / 255:.4g}, {c[2] / 255:.4g}, {a:g})"


class Scene:
    def __init__(self):
        self.ext, self.ids, self.nodes, self.subs = [], {}, [], []

    def res(self, typ, path):
        if path not in self.ids:
            rid = f"{len(self.ext) + 1}_{os.path.splitext(os.path.basename(path))[0]}"
            self.ext.append(f'[ext_resource type="{typ}" path="res://{path}" id="{rid}"]')
            self.ids[path] = rid
        return f'ExtResource("{self.ids[path]}")'

    def node(self, name, typ, parent, *props):
        head = f'[node name="{name}" type="{typ}"' + (f' parent="{parent}"]' if parent is not None else "]")
        self.nodes += ["", head] + [p for p in props if p]

    def sprite(self, name, parent, img, visible=True, hframes=0, frame=0, pos=None, region=False):
        tex = self.res("Texture2D", f"images/{img}_spritesheet.png" if hframes else f"images/{img}.png")
        self.node(name, "Sprite2D", parent, None if visible else "visible = false",
                  "texture_repeat = 2" if region else None,
                  f"position = Vector2({pos[0]}, {pos[1]})" if pos else None,
                  f"texture = {tex}", "centered = false",
                  f"hframes = {hframes}" if hframes else None, f"frame = {frame}" if frame else None,
                  "region_enabled = true" if region else None,
                  "region_rect = Rect2(0, 0, 128, 32)" if region else None,
                  "metadata/no_anim = true" if hframes else None)

    def label(self, name, parent, x, y, w, h, text, font, c, align=0, alpha=1, variable=None):
        props = [f"self_modulate = {col(c, alpha)}", "layout_mode = 0",
                 f"offset_left = {x}.0", f"offset_top = {y}.0", f"offset_right = {x + w}.0",
                 f"offset_bottom = {y + h}.0", f'text = "{text}"',
                 f"label_settings = {self.res('LabelSettings', f'fonts/{font}.tres')}",
                 f"horizontal_alignment = {align}" if align else None]
        if variable:
            props += [f"script = {self.res('Script', 'addons/mpf-gmc/classes/mpf_variable.gd')}",
                      f'variable_name = "{variable}"', "comma_separate = true"]
        self.node(name, "Label", parent, *props)

    def outlined(self, name, parent, x, y, text, c, alpha=1):
        """A font_10_b text centred on 128 px with a 1 px black outline (8 black copies behind)."""
        for i, (dx, dy) in enumerate([(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]):
            self.label(f"{name}_shadow_{i + 1}", parent, x + dx, y + dy, 128, 14, text, "font_10_b", K, align=1)
        self.label(f"{name}_text", parent, x, y, 128, 14, text, "font_10_b", c, align=1, alpha=alpha)

    def root(self, name, desc):
        slide = self.res("Script", "addons/mpf-gmc/classes/mpf_slide.gd")
        return ["", f'[node name="{name}" type="Control"]', "layout_mode = 3", "anchors_preset = 0",
                "offset_right = 128.0", "offset_bottom = 32.0", f"script = {slide}",
                f'editor_description = "{desc}"',
                "", '[node name="background" type="ColorRect" parent="."]', "layout_mode = 0",
                "offset_right = 128.0", "offset_bottom = 32.0", "mouse_filter = 2", "color = Color(0, 0, 0, 1)"]

    def save(self, out, root, extra_head=(), tail=()):
        text = ["[gd_scene format=3]", ""] + self.ext + [""] + list(extra_head) + root + self.nodes + list(tail) + [""]
        open(out, "w", encoding="utf-8", newline="\n").write("\n".join(text))
        print(out)


# ============================================================ the shot made slide + widget
sc = Scene()
W = "m2_air_defense"
script = sc.res("Script", "scripts/m2_air_defense.gd")
sc.node(W, "Control", ".", "anchors_preset = 0", "offset_right = 128.0",
        "offset_bottom = 32.0", "mouse_filter = 2", f"script = {script}",
        'editor_description = "Scripted widget (scripts/m2_air_defense.gd): the formation, the shots, the falls, the wave change. It follows m2shotmade; see the script header."',
        "metadata/layout_aware = true", "metadata/no_anim = true")
# night only (2026-12-28 evening): wave 1 dusk strip, 2 moon, 3 searchlights, 4 flares + burning sea
KINDS = ("dusk", "moon", "night", "fire")
for i, kind in enumerate(KINDS):
    sc.sprite(f"sky_{kind}", W, f"m2_sky_{kind}", visible=i == 0)
for n in ("beams_layer", "flak_layer", "trail_layer", "planes_layer"):
    sc.node(n, "Node2D", W)
for i, kind in enumerate(KINDS):
    sc.sprite(f"sea_{kind}", W, f"m2_sea_{kind}", visible=i == 0, region=True)
sc.node("sea_fx_layer", "Node2D", W)      # the moon path, the burning sea (behind the ship)
# Splashes go behind the ship (user 2027-01-01): the planes fall behind it, so their splashes must too.
sc.node("splash_layer", "Node2D", W)
sc.sprite("ship", W, "m2_ship")
sc.node("fx_layer", "Node2D", W)
# HUD without a black panel (user 2027-01-01): each text has a 1 px black outline (8 black copies
# behind it) in its own Node2D, so it reads over the sea and the horizon glow. The script sets the
# text of every label in "wave" and blinks "value" by the group's modulate alpha.
OUTLINE = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]
for grp, x, y, w, text, c, var in (("wave", 80, 17, 47, "WAVE 1/4", AMBER, None),
                                    ("value", 78, 23, 49, "(m2value)", WHITE, "m2value")):
    sc.node(grp, "Node2D", W, None if var is None else "modulate = Color(1, 1, 1, 0)")
    for i, (dx, dy) in enumerate(OUTLINE):
        sc.label(f"{grp}_shadow_{i + 1}", f"{W}/{grp}", x + dx, y + dy, w, 8, text, "font_5px", K, align=2, variable=var)
    sc.label(f"{grp}_text", f"{W}/{grp}", x, y, w, 8, text, "font_5px", c, align=2, variable=var)
sc.node("banner", "Node2D", W, "modulate = Color(1, 1, 1, 0)")
sc.outlined("banner", f"{W}/banner", 0, -1, "WAVE 1/4 DOWN", YELLOW)
sc.save(os.path.join(REPO, "design", "mode_2_shot_made_slide.tscn"),
        sc.root("mode_2_shot_made_slide",
                "mode_2 (DEF. AA) shot made, variant A (2026-12-28, storyboard): hand-made, not touched by the importer. Everything is in the scripted widget m2_air_defense, played by mode_2.yaml on add_aa_slide."))

# ============================================================ the finale
CLOSE = 20                     # close-up frames (0.8 s)
TOTAL = 70                     # 2.8 s
TITLE = 30                     # RAID REPELLED slides in (k = 10 of the wide shot)
fs = Scene()
fs.sprite("sky", ".", "m2_sky_night")
fs.node("wide", "Node2D", ".", "visible = false")
# the wide shot has its own night sky 4 px lower, so its horizon sits on the sea (row 28)
fs.sprite("sky_low", "wide", "m2_sky_night", pos=(0, 4))
fs.sprite("beams", "wide", "m2_final_beams", hframes=12)
PUFFS = [(20, 8), (104, 5), (88, 14), (38, 15)]
for i, (x, y) in enumerate(PUFFS):
    fs.sprite(f"puff_{i + 1}", "wide", "m2_flak", hframes=16, frame=9, pos=(x - 4, y - 4))
fs.sprite("sea", "wide", "m2_sea_night", pos=(0, 4))
fs.sprite("ship", "wide", "match_ship", pos=(28, 19))
fs.node("close", "Node2D", ".")
for i, (x, y) in enumerate([(96, 6), (70, 3), (112, 14)]):
    fs.sprite(f"puff_{i + 1}", "close", "m2_flak", hframes=16, frame=8 + i, pos=(x - 4, y - 4))
fs.sprite("barrels_high", "close", "m2_gun_barrels_high")
fs.sprite("barrels_mid", "close", "m2_gun_barrels_mid", visible=False)
fs.sprite("barrels_low", "close", "m2_gun_barrels_low", visible=False)
fs.sprite("gun_fx", "close", "m2_gun_fx", hframes=20)
fs.sprite("gunner", "close", "m2_gunner")
# The title stays visible all the time and appears by its alpha (a font_10_b Label made visible
# mid-animation stalled GMC 150-300 ms, mode_6 finding).
fs.node("title", "Node2D", ".", "modulate = Color(1, 1, 1, 0)")
fs.outlined("title", "title", 0, 4, "RAID REPELLED", WHITE)


def v2(x, y): return f"Vector2({x}, {y})"


tracks = [
    ("close:visible", lambda f: "true" if f < CLOSE else "false"),
    ("wide:visible", lambda f: "true" if f >= CLOSE else "false"),
    ("close/barrels_high:visible", lambda f: "true" if f < 8 else "false"),
    ("close/barrels_mid:visible", lambda f: "true" if 8 <= f < 12 else "false"),
    ("close/barrels_low:visible", lambda f: "true" if f >= 12 else "false"),
    ("close/gun_fx:frame", lambda f: str(min(f, 19))),
    ("wide/beams:frame", lambda f: str(min(max(f - CLOSE, 0), 11))),
    ("title:modulate", lambda f: "Color(1, 1, 1, 1)" if f >= TITLE else "Color(1, 1, 1, 0)"),
    ("title:position", lambda f: v2([96, 48, 16, -1, 0][min(max(f - TITLE, 0), 4)], 0)),
    ("title/title_text:self_modulate", lambda f: col(WHITE) if f < TITLE + 2 else col(AMBER)),
] + [(f"wide/puff_{i + 1}:position", (lambda x, y: lambda f: v2(x - 4 + max(f - CLOSE, 0) // 6, y - 4))(x, y))
     for i, (x, y) in enumerate(PUFFS)]

a = ['[sub_resource type="Animation" id="anim_final"]', f"length = {TOTAL * DT:.2f}"]
for i, (path, fn) in enumerate(tracks):
    times, vals, last = [], [], None
    for f in range(TOTAL):
        v = fn(f)
        if v != last:
            times.append(round(f * DT, 2)); vals.append(v); last = v
    a += [f'tracks/{i}/type = "value"', f"tracks/{i}/imported = false", f"tracks/{i}/enabled = true",
          f'tracks/{i}/path = NodePath("{path}")', f"tracks/{i}/interp = 0", f"tracks/{i}/loop_wrap = true",
          f"tracks/{i}/keys = {{", f'"times": PackedFloat32Array({", ".join(f"{t:g}" for t in times)}),',
          f'"transitions": PackedFloat32Array({", ".join("1" for _ in times)}),', '"update": 1,',
          f'"values": [{", ".join(vals)}]', "}"]
head = a + ["", '[sub_resource type="AnimationLibrary" id="lib_final"]', "_data = {",
            '&"final": SubResource("anim_final")', "}"]
tail = ["", '[node name="FinalAnimation" type="AnimationPlayer" parent="."]',
        'editor_description = "Hand-made (2026-12-28, written by build_m2.py), not touched by the importer or the generator. One discrete key per change at 25 FPS."',
        "libraries = {", '&"": SubResource("lib_final")', "}", 'autoplay = "final"']
fs.save(os.path.join(REPO, "design", "m2_final.tscn"),
        fs.root("m2_final", "mode_2 finale after the 20th kill (2026-12-28, storyboard): close-up behind the twin AA gun 0.8 s, then the wide shot, RAID REPELLED from 1.2 s; no score. Played by shows/sh_mode_2_final.yaml 1.2 s after the 20th hit."),
        extra_head=head, tail=tail)
