# Writes design/m6_load.tscn and design/m6_ready.tscn: mode_6 (HYDROAC. SEARCH) shot made,
# idea 6A v3 (storyboard 2026-12-27). Hand-made design scenes: root MPFSlide, black background,
# Sprite2D layers at 0,0 (art/m6_sonar_scope.aseprite, art/m6_underwater.aseprite), one
# autoplay AnimationPlayer with ONE discrete key per change at 25 FPS, whole pixels: the result
# is exactly the reviewed preview (anim_m6.py).
# usage: python build_m6.py <repo>
import math, os, sys

REPO = sys.argv[1]
DT = 0.04
CX, CY = 16, 16
CONTACTS = [(-8, -5), (7, -7), (-5, 8), (9, 5)]
READ = [("315", "2.4"), ("044", "2.6"), ("212", "2.5"), ("121", "2.8")]
PIPS_X = [80 + 6 * i for i in range(4)]
BLINK = lambda k: k % 10 < 6                      # 6 frames on, 4 off
T1, T2, WHITE, RED = (37, 160, 160), (37, 202, 202), (255, 255, 255), (255, 37, 0)


class Scene:
    """Collects ext resources, nodes and animation tracks, writes a .tscn."""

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

    def sprite(self, name, parent, img, z=None, visible=True, hframes=0, region=None):
        tex = self.res("Texture2D", f"images/{img}.png")
        self.node(name, "Sprite2D", parent, None if visible else "visible = false",
                  f"z_index = {z}" if z is not None else None, f"texture = {tex}", "centered = false",
                  f"hframes = {hframes}" if hframes else None, "metadata/no_anim = true" if hframes else None,
                  "region_enabled = true" if region else None,
                  f"region_rect = Rect2({region[0]}, {region[1]}, {region[2]}, {region[3]})" if region else None)

    def rect(self, name, parent, x, y, w, h, col, visible=False, z=None):
        self.node(name, "ColorRect", parent, None if visible else "visible = false",
                  f"z_index = {z}" if z is not None else None, "layout_mode = 0",
                  f"offset_left = {x}.0", f"offset_top = {y}.0", f"offset_right = {x + w}.0",
                  f"offset_bottom = {y + h}.0", "mouse_filter = 2",
                  f"color = Color({col[0] / 255:.4g}, {col[1] / 255:.4g}, {col[2] / 255:.4g}, 1)")

    def label(self, name, parent, x, y, w, h, text, font, col, visible=True, align=0, z=None,
              variable=None, alpha=1):
        props = [None if visible else "visible = false", f"z_index = {z}" if z is not None else None,
                 f"self_modulate = Color({col[0] / 255:.4g}, {col[1] / 255:.4g}, {col[2] / 255:.4g}, {alpha:g})",
                 "layout_mode = 0", f"offset_left = {x}.0", f"offset_top = {y}.0",
                 f"offset_right = {x + w}.0", f"offset_bottom = {y + h}.0", f'text = "{text}"',
                 f"label_settings = {self.res('LabelSettings', f'fonts/{font}.tres')}",
                 f"horizontal_alignment = {align}" if align else None]
        if variable:   # an MPFVariable label: the player variable, comma separated
            props += [f"script = {self.res('Script', 'addons/mpf-gmc/classes/mpf_variable.gd')}",
                      f'variable_name = "{variable}"', "comma_separate = true", "min_digits = 2"]
        self.node(name, "Label", parent, *props)

    def write(self, out, desc, frames, tracks, player, anim):
        """frames: list of dicts; tracks: [(node path:property, fn(frame) -> value)]."""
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
                'editor_description = "Hand-made (2026-12-27, written by build_m6.py), not touched by the importer or the generator. One discrete key per change at 25 FPS (0.04 s steps), whole-pixel values."',
                "libraries = {", f'&"": SubResource("lib_{self.name}")', "}", f'autoplay = "{anim}"']
        text = ["[gd_scene format=3]", ""] + self.ext + [""] + a + [
            "", f'[sub_resource type="AnimationLibrary" id="lib_{self.name}"]', "_data = {",
            f'&"{anim}": SubResource("anim_{self.name}")', "}"] + root + self.nodes + tail + [""]
        open(out, "w", encoding="utf-8", newline="\n").write("\n".join(text))
        print(out, len(frames), "frames", f"{length:.2f} s", len(tracks), "tracks")


class Col(tuple):
    """An RGBA colour (0..255, alpha 0..1) written as a Godot Color."""


def gd(v):
    if isinstance(v, Col): return f"Color({v[0] / 255:.4g}, {v[1] / 255:.4g}, {v[2] / 255:.4g}, {v[3]:g})"
    if isinstance(v, bool): return "true" if v else "false"
    if isinstance(v, tuple): return f"Rect2({v[0]}, {v[1]}, {v[2]}, {v[3]})"
    if isinstance(v, int): return str(v)
    return f"{v:.1f}"


def read_text(i):
    return f"BRG {READ[i][0]}  RNG {READ[i][1]}" if i is not None else "BRG ---  RNG -.-"


def scope_base(sc, parent, z0=10):
    """The scope + housing, the ping, the fixed CONTACTS label (shared by both scenes)."""
    sc.sprite("scope", parent, "m6_scope", z0)
    sc.sprite("ping", parent, "m6_ping_spritesheet", z0 + 10, visible=False, hframes=16)
    sc.label("contacts_label", parent, 37, 7, 50, 8, "CONTACTS", "font_5px", T1, z=z0 + 30)


def contact_flash(sc, parent, i, z):
    x, y = CX + CONTACTS[i][0], CY + CONTACTS[i][1]
    sc.rect("contact_flash", parent, x - 1, y - 1, 4, 4, WHITE, z=z)


# ======================================================================== m6_load (shots 1-3)
def build_load():
    sc = Scene("m6_load")
    scope_base(sc, ".")
    sc.node("shots", "Control", ".", "layout_mode = 0", "offset_right = 128.0", "offset_bottom = 32.0",
            "mouse_filter = 2", f"script = {sc.res('Script', 'addons/mpf-gmc/classes/mpf_conditional_children.gd')}",
            'variable_name = "m6shotmade"',
            'editor_description = "MPFConditionalChildren: shows only the child named after m6shotmade (1, 2 or 3): the contacts found before, the echo, the new contact, its pip and readout."')
    timings = {}
    for s in range(3):
        p = f"shots/{s + 1}"
        sc.node(str(s + 1), "Node2D", "shots")
        for i in range(s):                                        # found before
            sc.sprite(f"contact_{i + 1}", p, f"m6_scope_contact_{i + 1}", 30)
            sc.sprite(f"pip_{i + 1}", p, f"m6_scope_pip_{i + 1}", 30)
        sc.sprite("echo", p, f"m6_echo_{s + 1}_spritesheet", 25, visible=False, hframes=16)
        sc.sprite("new_contact", p, f"m6_scope_contact_{s + 1}", 30, visible=False)
        sc.sprite("new_pip", p, f"m6_scope_pip_{s + 1}", 30, visible=False)
        contact_flash(sc, p, s, 35)
        sc.rect("pip_flash", p, PIPS_X[s], 11, 4, 3, WHITE, z=35)
        sc.label("read_old", p, 37, 0, 84, 8, read_text(s - 1 if s else None), "font_5px", T2, z=40)
        sc.label("read_new", p, 37, 0, 84, 8, read_text(s), "font_5px", T2, visible=False, z=40)
        dist = round(math.hypot(*CONTACTS[s])); hit = 1 + dist; back = hit + dist
        timings[s] = (hit, back)
        # per branch (the echo comes home at a different time): the centre flash and the value,
        # bottom right (x 34..127), centred: it appears when the echo is home and blinks
        sc.rect("centre_flash", p, CX - 1, CY - 1, 3, 3, WHITE, z=60)
        # The value label stays visible and blinks by its alpha: making a font_10_b MPFVariable
        # label visible stalled the GMC window for 150-300 ms in vpin (the white flashes were lost)
        sc.label("value", p, 34, 17, 94, 15, "(m6value)", "font_10_b", WHITE, align=1, z=70,
                 variable="m6value", alpha=0)
    frames = []
    for f in range(75):
        fr = {"ping": f - 2 if 2 <= f <= 17 else None}
        for s in range(3):
            hit, back = timings[s]
            done = f >= back
            on = not (back <= f < back + 40) or BLINK(f - back)
            fr[s] = dict(echo=f - hit if hit <= f <= back else None,
                         new_contact=f >= hit + 2 and (not done or on), new_pip=done and on,
                         contact_flash=hit <= f < hit + 2, pip_flash=back <= f < back + 2,
                         read_new=done, centre=f < 2 or back <= f < back + 2, value=done and on)
        frames.append(fr)
    return sc, frames, timings


def write_load():
    sc, frames, timings = build_load()
    tracks = [("ping:visible", lambda fr: fr["ping"] is not None),
              ("ping:frame", lambda fr: fr["ping"] if fr["ping"] is not None else 0)]
    for s in range(3):
        p = f"shots/{s + 1}"
        tracks += [(f"{p}/echo:visible", lambda fr, s=s: fr[s]["echo"] is not None),
                   (f"{p}/echo:frame", lambda fr, s=s: fr[s]["echo"] if fr[s]["echo"] is not None else 0),
                   (f"{p}/new_contact:visible", lambda fr, s=s: fr[s]["new_contact"]),
                   (f"{p}/new_pip:visible", lambda fr, s=s: fr[s]["new_pip"]),
                   (f"{p}/contact_flash:visible", lambda fr, s=s: fr[s]["contact_flash"]),
                   (f"{p}/pip_flash:visible", lambda fr, s=s: fr[s]["pip_flash"]),
                   (f"{p}/read_old:visible", lambda fr, s=s: not fr[s]["read_new"]),
                   (f"{p}/read_new:visible", lambda fr, s=s: fr[s]["read_new"]),
                   (f"{p}/centre_flash:visible", lambda fr, s=s: fr[s]["centre"]),
                   (f"{p}/value:self_modulate", lambda fr, s=s: Col(WHITE + (1 if fr[s]["value"] else 0,)))]
    desc = ("mode_6 shot made, shots 1-3 (hand-made 2026-12-27, idea 6A v3): the hydrophone operator's "
            "sonar scope; a ping ring spreads, the echo comes back from the new contact; when it is home the "
            "readout shows its bearing / range, its pip lights and the shot value (m6value) appears bottom "
            "right; contact, pip and value blink together 4 times, then hold. Which contact is new comes from "
            "m6shotmade (the shots MPFConditionalChildren shows child 1, 2 or 3). Art: "
            "art/m6_sonar_scope.aseprite (export with tools/art/export_art.py). Timing: LoadAnim, written by "
            "build_m6.py, 3.0 s.")
    sc.write(os.path.join(REPO, "design", "m6_load.tscn"), desc, frames, tracks, "LoadAnim", "load")


# ======================================================================== m6_ready (shot 4)
RAMP = [1, 2, 3, 4, 5, 6, 7, 7, 8, 8, 9, 9, 9, 10, 10, 10]   # the slowed 4th ping (radius / frame)
DOME = (16, 5)


def reveal_x(R, ymid):
    dy = ymid - DOME[1]
    return -1 if R <= abs(dy) else int(DOME[0] + math.sqrt(R * R - dy * dy))


def write_ready():
    sc = Scene("m6_ready")
    sc.node("scope_shot", "Node2D", ".", 'editor_description = "Shot 1: the scope, the 4th ping slows down; cut when it reaches the 4th contact (0.8 s)."')
    scope_base(sc, "scope_shot")
    for i in range(3):
        sc.sprite(f"contact_{i + 1}", "scope_shot", f"m6_scope_contact_{i + 1}", 30)
        sc.sprite(f"pip_{i + 1}", "scope_shot", f"m6_scope_pip_{i + 1}", 30)
    contact_flash(sc, "scope_shot", 3, 35)
    sc.label("read", "scope_shot", 37, 0, 84, 8, read_text(2), "font_5px", T2, z=40)
    sc.rect("centre_flash", "scope_shot", CX - 1, CY - 1, 3, 3, WHITE, z=60)
    sc.node("underwater", "Node2D", ".", "visible = false",
            'editor_description = "Shot 2: underwater cross-section; the sonar wave from the own dome reveals the torpedoes and the submarine (region reveal following the wave front), then their outline blinks red with the shot value."')
    sc.sprite("water", "underwater", "m6_underwater", 10)
    sc.sprite("torpedoes", "underwater", "m6_torpedoes", 20, region=(0, 0, 0, 32))
    sc.sprite("torpedoes_red", "underwater", "m6_torpedoes_red", 20, visible=False, region=(0, 0, 128, 32))
    sc.sprite("sub", "underwater", "m6_sub", 30, region=(0, 0, 0, 32))
    sc.sprite("sub_red", "underwater", "m6_sub_red", 30, visible=False)
    sc.sprite("wave", "underwater", "m6_sonar_wave_spritesheet", 40, hframes=30)
    sc.sprite("keel", "underwater", "m6_own_keel", 50)
    sc.label("value", "underwater", 27, 1, 80, 14, "(m6value)", "font_10_b", RED, z=70,
             variable="m6value", alpha=0)       # blinks by its alpha (see m6_load)

    frames = []
    for f in range(2): frames.append(dict(shot=0, ping=None, centre=True, flash=False))
    for r in RAMP: frames.append(dict(shot=0, ping=r - 1, centre=False, flash=False))
    for f in range(2): frames.append(dict(shot=0, ping=9, centre=False, flash=True))
    for k in range(67):
        R = 4 * k - 4; shift = k // 3
        fr = dict(shot=1, ping=None, centre=False, flash=False, shift=shift)
        if k < 30:
            tx = reveal_x(R, 20)
            fr.update(wave=k, torp=(shift, 0, max(0, min(tx, 128 - shift)), 32),
                      sub=(0, 0, max(0, reveal_x(R, 23)), 32), red=False, value=False, wave_on=True)
        else:
            on = k - 30 >= 30 or BLINK(k - 30)
            fr.update(wave=29, torp=(shift, 0, 128 - shift, 32), sub=(0, 0, 128, 32), red=on, value=on,
                      wave_on=False)
        frames.append(fr)
    uw = lambda fr: fr["shot"] == 1
    tracks = [("scope_shot:visible", lambda fr: fr["shot"] == 0),
              ("scope_shot/ping:visible", lambda fr: fr["ping"] is not None),
              ("scope_shot/ping:frame", lambda fr: fr["ping"] if fr["ping"] is not None else 0),
              ("scope_shot/centre_flash:visible", lambda fr: fr["centre"]),
              ("scope_shot/contact_flash:visible", lambda fr: fr["flash"]),
              ("underwater:visible", uw),
              ("underwater/wave:visible", lambda fr: uw(fr) and fr["wave_on"]),
              ("underwater/wave:frame", lambda fr: fr["wave"] if uw(fr) else 0),
              ("underwater/torpedoes:visible", lambda fr: not uw(fr) or not fr["red"]),
              ("underwater/torpedoes:region_rect", lambda fr: fr["torp"] if uw(fr) else (0, 0, 0, 32)),
              ("underwater/torpedoes_red:visible", lambda fr: uw(fr) and fr["red"]),
              ("underwater/torpedoes_red:region_rect", lambda fr: fr["torp"] if uw(fr) else (0, 0, 128, 32)),
              ("underwater/sub:visible", lambda fr: not uw(fr) or not fr["red"]),
              ("underwater/sub:region_rect", lambda fr: fr["sub"] if uw(fr) else (0, 0, 0, 32)),
              ("underwater/sub_red:visible", lambda fr: uw(fr) and fr["red"]),
              ("underwater/value:self_modulate", lambda fr: Col(RED + (1 if uw(fr) and fr["value"] else 0,)))]
    desc = ("mode_6 shot made, shot 4 (hand-made 2026-12-27, idea 6A v3): the 4th ping slows down on the "
            "scope, cut when it reaches the 4th contact (0.8 s); underwater cross-section: the sonar wave "
            "from the own dome reveals three torpedoes and the submarine (1.2 s); their outlines blink red "
            "with the shot value (m6value) top left of the sail, then hold (1.48 s). Art: art/m6_sonar_scope.aseprite, "
            "art/m6_underwater.aseprite (export with tools/art/export_art.py). Timing: ReadyAnim, written by "
            "build_m6.py, 3.48 s.")
    sc.write(os.path.join(REPO, "design", "m6_ready.tscn"), desc, frames, tracks, "ReadyAnim", "ready")


write_load()
write_ready()
