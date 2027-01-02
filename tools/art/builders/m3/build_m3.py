# Writes design/m3_takeoff.tscn, m3_chase.tscn, m3_sight.tscn, m3_kill.tscn: mode_3 (FIGHTER) shot
# made, a 4-part short film (storyboard 2026-12-27). Hand-made design scenes: root MPFSlide, black
# background, Sprite2D layers (art/m3_*.aseprite, exported to images/), one autoplay AnimationPlayer
# with ONE discrete key per change at 25 FPS, whole pixels.
# The scene is described once (nodes + per-frame property functions); the same description writes
# the .tscn and renders a preview GIF from the exported images, so the preview is what Godot plays.
#   python build_m3.py <repo>                       -> writes the four design scenes
#   python build_m3.py <repo> --preview <img> <out> -> GIF previews from the images in <img>
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m3_common import *

REPO = sys.argv[1]
DT = 0.04
TITLE_Y, VALUE_Y = -2, 9                       # Quadrit 10: glyph rows 0..9 and 11..20
VALUE = "30,000,000"


class Col(tuple): pass
class V(tuple): pass


def gd(v):
    if isinstance(v, Col): return f"Color({v[0] / 255:.4g}, {v[1] / 255:.4g}, {v[2] / 255:.4g}, {v[3]:g})"
    if isinstance(v, V): return f"Vector2({v[0]}, {v[1]})"
    if isinstance(v, bool): return "true" if v else "false"
    if isinstance(v, int): return str(v)
    return f"{v:.1f}"


def col(c, a=1):
    return Col(tuple(c[:3]) + (a,))


class Node:
    def __init__(self, kind, name, parent, **p):
        self.kind, self.name, self.parent, self.p = kind, name, parent, p

    @property
    def path(self):
        return self.name if self.parent == "." else f"{self.parent}/{self.name}"


class Film:
    """A design scene: nodes, tracks (node path, property, fn(frame) -> value), frame count."""

    def __init__(self, name, frames, desc):
        self.name, self.n, self.desc, self.nodes, self.tracks = name, frames, desc, [], []

    def add(self, kind, name, parent=".", **p):
        nd = Node(kind, name, parent, **p); self.nodes.append(nd); return nd.path

    def group(self, name, parent=".", desc=None, z=0):
        return self.add("group", name, parent, desc=desc, z=z)

    def sprite(self, name, parent, img, z=0, hframes=0, pos=(0, 0), region=None, mod=None):
        return self.add("sprite", name, parent, img=img, z=z, hframes=hframes, pos=pos, region=region, mod=mod)

    def rect(self, name, parent, x, y, w, h, c, z=0):
        return self.add("rect", name, parent, x=x, y=y, w=w, h=h, c=c, z=z)

    def label(self, name, parent, x, y, w, text, c, z=60, variable=None, outline=False):
        return self.add("label", name, parent, x=x, y=y, w=w, text=text, c=c, z=z, variable=variable, outline=outline)

    def track(self, path, prop, fn):
        self.tracks.append((path, prop, fn))

    # ---------------------------------------------------------------- .tscn
    def write(self, out):
        ext, ids = [], {}
        def res(typ, path):
            if path not in ids:
                rid = f"{len(ext) + 1}_{os.path.splitext(os.path.basename(path))[0]}"
                ext.append(f'[ext_resource type="{typ}" path="res://{path}" id="{rid}"]'); ids[path] = rid
            return f'ExtResource("{ids[path]}")'
        subs = []
        if any(n.kind == "label" and n.p["outline"] for n in self.nodes):
            subs += ['[sub_resource type="LabelSettings" id="ls_outline"]', "line_spacing = 1.0",
                     f"font = {res('FontFile', 'fonts/Quadrit.ttf')}", "font_size = 10", "outline_size = 2",
                     "outline_color = Color(0, 0, 0, 1)", ""]
        body = []
        for n in self.nodes:
            p = n.p
            head = f'[node name="{n.name}" type="%s" parent="{n.parent}"]'
            if n.kind == "group":
                body += ["", head % "Node2D"] + ([f"z_index = {p['z']}"] if p["z"] else []) + \
                        ([f'editor_description = "{p["desc"]}"'] if p["desc"] else [])
            elif n.kind == "sprite":
                body += ["", head % "Sprite2D"] + ([f"z_index = {p['z']}"] if p["z"] else []) + \
                        ([f"self_modulate = {gd(col(p['mod']))}"] if p["mod"] else []) + \
                        ([f"position = Vector2({p['pos'][0]}, {p['pos'][1]})"] if p["pos"] != (0, 0) else []) + \
                        [f"texture = {res('Texture2D', 'images/' + p['img'] + '.png')}", "centered = false"]
                if p["region"]:
                    body += ["region_enabled = true", "region_rect = Rect2(%d, %d, %d, %d)" % p["region"]]
                if p["hframes"]:
                    body += [f"hframes = {p['hframes']}", "metadata/no_anim = true"]
            elif n.kind == "rect":
                c = p["c"]
                body += ["", head % "ColorRect"] + ([f"z_index = {p['z']}"] if p["z"] else []) + [
                    "layout_mode = 0", f"offset_left = {p['x']}.0", f"offset_top = {p['y']}.0",
                    f"offset_right = {p['x'] + p['w']}.0", f"offset_bottom = {p['y'] + p['h']}.0", "mouse_filter = 2",
                    f"color = Color({c[0] / 255:.4g}, {c[1] / 255:.4g}, {c[2] / 255:.4g}, 1)"]
            elif n.kind == "label":
                # Labels stay visible and appear / blink by their alpha: making a font_10_b label
                # visible mid-animation stalled the GMC window 150-300 ms (mode_6 finding).
                ls = 'SubResource("ls_outline")' if p["outline"] else res("LabelSettings", "fonts/font_10_b.tres")
                body += ["", head % "Label", f"z_index = {p['z']}", f"self_modulate = {gd(col(p['c'], 0))}",
                         "layout_mode = 0", f"offset_left = {p['x']}.0", f"offset_top = {p['y']}.0",
                         f"offset_right = {p['x'] + p['w']}.0", f"offset_bottom = {p['y'] + 14}.0",
                         f'text = "{p["text"]}"', f"label_settings = {ls}", "horizontal_alignment = 1"]
                if p["variable"]:
                    body += [f"script = {res('Script', 'addons/mpf-gmc/classes/mpf_variable.gd')}",
                             f'variable_name = "{p["variable"]}"', "comma_separate = true", "min_digits = 2"]
        a = [f'[sub_resource type="Animation" id="anim_{self.name}"]', f"length = {self.n * DT:.2f}"]
        for i, (path, prop, fn) in enumerate(self.tracks):
            times, vals, last = [], [], object()
            for f in range(self.n):
                v = fn(f)
                if v != last: times.append(round(f * DT, 2)); vals.append(gd(v)); last = v
            a += [f'tracks/{i}/type = "value"', f"tracks/{i}/imported = false", f"tracks/{i}/enabled = true",
                  f'tracks/{i}/path = NodePath("{path}:{prop}")', f"tracks/{i}/interp = 0",
                  f"tracks/{i}/loop_wrap = true", f"tracks/{i}/keys = {{",
                  f'"times": PackedFloat32Array({", ".join(f"{t:g}" for t in times)}),',
                  f'"transitions": PackedFloat32Array({", ".join("1" for _ in times)}),',
                  '"update": 1,', f'"values": [{", ".join(vals)}]', "}"]
        slide = res("Script", "addons/mpf-gmc/classes/mpf_slide.gd")
        root = ["", f'[node name="{self.name}" type="Control"]', "layout_mode = 3", "anchors_preset = 0",
                "offset_right = 128.0", "offset_bottom = 32.0", f"script = {slide}",
                f'editor_description = "{self.desc}"',
                "", '[node name="background" type="ColorRect" parent="."]', "layout_mode = 0",
                "offset_right = 128.0", "offset_bottom = 32.0", "mouse_filter = 2", "color = Color(0, 0, 0, 1)"]
        tail = ["", '[node name="FilmAnim" type="AnimationPlayer" parent="."]',
                'editor_description = "Hand-made (2026-12-27, written by build_m3.py), not touched by the importer or the generator. One discrete key per change at 25 FPS (0.04 s steps), whole-pixel values."',
                "libraries = {", f'&"": SubResource("lib_{self.name}")', "}", 'autoplay = "film"']
        text = ["[gd_scene format=3]", ""] + ext + [""] + subs + a + [
            "", f'[sub_resource type="AnimationLibrary" id="lib_{self.name}"]', "_data = {",
            f'&"film": SubResource("anim_{self.name}")', "}"] + root + body + tail + [""]
        open(out, "w", encoding="utf-8", newline="\n").write("\n".join(text))
        print(out, self.n, "frames", f"{self.n * DT:.2f} s", len(self.tracks), "tracks")

    # ---------------------------------------------------------------- preview
    def render(self, img_dir):
        from PIL import Image, ImageDraw, ImageFont
        big = ImageFont.truetype(os.path.join(REPO, "fonts", "Quadrit.ttf"), 10)
        cache = {}
        def L(n):
            if n not in cache:
                p = os.path.join(img_dir, n + ".png")
                if not os.path.exists(p): p = os.path.join(REPO, "images", n + ".png")
                cache[n] = Image.open(p).convert("RGBA")
            return cache[n]
        by_path = {n.path: n for n in self.nodes}
        out = []
        for f in range(self.n):
            st = {n.path: dict(visible=True, position=None, frame=0, flip_h=False, self_modulate=None, size=None)
                  for n in self.nodes}
            for path, prop, fn in self.tracks: st[path][prop] = fn(f)
            items = []
            for i, n in enumerate(self.nodes):
                # effective visibility, offset and z through the parents
                vis, ox, oy, z, q = True, 0, 0, 0, n
                while True:
                    s = st[q.path]; vis = vis and s["visible"]
                    if q.kind == "group":
                        px_, py_ = s["position"] or (0, 0); ox += px_; oy += py_
                    z += q.p.get("z", 0) or 0
                    if q.parent == ".": break
                    q = by_path[q.parent]
                if vis and n.kind != "group": items.append((z, i, n, ox, oy))
            im = Image.new("RGBA", (W, H), K)
            for z, i, n, ox, oy in sorted(items, key=lambda t: (t[0], t[1])):
                s, p = st[n.path], n.p
                if n.kind == "sprite":
                    src = L(p["img"])
                    if p["region"]:
                        x, y, w, h = p["region"]; src = src.crop((x, y, x + w, y + h))
                    if p["hframes"]:
                        fw = src.width // p["hframes"]; src = src.crop((s["frame"] * fw, 0, s["frame"] * fw + fw, src.height))
                    if s["flip_h"]: src = src.transpose(Image.FLIP_LEFT_RIGHT)
                    m = s["self_modulate"] or (col(p["mod"]) if p["mod"] else None)
                    if m:
                        src = src.copy(); pxs = src.load()
                        for yy in range(src.height):
                            for xx in range(src.width):
                                r, g, b, a = pxs[xx, yy]
                                if a: pxs[xx, yy] = (r * m[0] // 255, g * m[1] // 255, b * m[2] // 255, round(a * m[3]))
                    x, y = s["position"] or p["pos"]
                    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); layer.paste(src, (x + ox, y + oy)); im.alpha_composite(layer)
                elif n.kind == "rect":
                    x, y = s["position"] or (p["x"], p["y"]); w, h = s["size"] or (p["w"], p["h"])
                    if w > 0 and h > 0:
                        ImageDraw.Draw(im).rectangle((x + ox, y + oy, x + ox + w - 1, y + oy + h - 1), fill=p["c"])
                elif n.kind == "label":
                    m = s["self_modulate"] or col(p["c"], 0)
                    if m[3] <= 0: continue
                    x, y = s["position"] or (p["x"], p["y"])
                    d = ImageDraw.Draw(im); d.fontmode = "1"
                    txt = VALUE if p["variable"] else p["text"]
                    tx = x + ox + (p["w"] - int(d.textlength(txt, font=big))) // 2
                    if p["outline"]:
                        for dx in (-1, 0, 1):
                            for dy in (-1, 0, 1): d.text((tx + dx, y + oy + dy), txt, fill=K, font=big)
                    d.text((tx, y + oy), txt, fill=tuple(m[:3]) + (255,), font=big)
            out.append(im)
        return out


def text_tracks(film, f0, cx, w, c=TXT, outline=False):
    """the shared text beat: the title slides in from the right at f0 (4 frames, 1 px overshoot),
    the value (m3value) appears when it has landed and blinks 0.12 / 0.12 s from its first frame"""
    x0 = cx - w // 2
    film.label("title", ".", x0, TITLE_Y, w, TITLE[film.name], c, outline=outline)
    film.label("value", ".", x0, VALUE_Y, w, "(m3value)", WHITE, variable="m3value", outline=outline)
    film.track("title", "position", lambda f: V((x0 + slide(f - f0), TITLE_Y)))
    film.track("title", "self_modulate", lambda f: col(c, 1 if f >= f0 else 0))
    film.track("value", "self_modulate", lambda f: col(WHITE, 1 if blink(f - f0 - 3) else 0))

TITLE = {"m3_takeoff": "FIGHTER UP", "m3_chase": "ATTACK DIVE", "m3_sight": "IN MY SIGHTS", "m3_kill": "SKY CLEAR"}


def sea_pair(film, parent, y, speed_fn, z=5, region=None, name="sea"):
    film.sprite(f"{name}_a", parent, "m7f_sea", z, region=region)
    film.sprite(f"{name}_b", parent, "m7f_sea", z, region=region)
    film.track(f"{parent}/{name}_a", "position", lambda f: V((-(speed_fn(f) % W), y)))
    film.track(f"{parent}/{name}_b", "position", lambda f: V((W - (speed_fn(f) % W), y)))


# ======================================================================== part 1: takeoff
def takeoff():
    fm = Film("m3_takeoff", P1_FRAMES,
              "mode_3 shot made, shot 1 of 4 (hand-made 2026-12-27, the FIGHTER short film): close-up of our "
              "cruiser's catapult, the alarm lamp blinks, the fighter shoots off the rail with a puff (0.8 s); "
              "wide: it dips toward the sea and climbs away, three bomber dots on the horizon; FIGHTER UP and "
              "the shot value (m3value). Art: art/m3_takeoff, m3_fighter_big, m3_fighter_far .aseprite; the sea "
              "is images/m7f_sea.png 6 px lower. Timing: FilmAnim, written by build_m3.py, 3.0 s.")
    dx = lambda f: p1_dx(f - P1_LAUNCH) if f >= P1_LAUNCH else 0
    fm.group("close", desc="Shot 1 (0-0.8 s): the catapult close-up, the launch at 0.48 s.")
    fm.track("close", "visible", lambda f: f < P1_WIDE)
    fm.track("close", "position", lambda f: V((0, 1 if f - P1_LAUNCH in (0, 2) else 0)))
    sea_pair(fm, "close", 6, lambda f: f // 2)
    fm.sprite("bg", "close", "m3_cat_bg", 10)
    fm.sprite("lamp", "close", "m3_cat_lamp_on", 11)
    fm.track("close/lamp", "visible", lambda f: f >= P1_LAUNCH or blink(f))
    fm.sprite("trolley", "close", "m3_cat_trolley", 20)
    fm.track("close/trolley", "position", lambda f: V((min(dx(f), CAT_RAIL_END - TROLLEY[2]), 0)))
    fm.group("plane", "close", "The big fighter (art/m3_fighter_big), centre (28, 16) of its 56 x 32 canvas.", z=30)
    fm.sprite("body", "close/plane", "m3_fighter_big")
    fm.sprite("prop", "close/plane", "m3_fighter_big_prop_spritesheet", 1, hframes=2)
    fm.track("close/plane", "position", lambda f: V((CAT_PLANE[0] - 28 + dx(f), CAT_PLANE[1] - 16)))
    fm.track("close/plane/prop", "frame", lambda f: f % 2)
    for i, y in enumerate((7, 11, 14)):                        # speed lines behind the plane
        p = fm.rect(f"line_{i}", "close", 0, y, 1, 1, G10 if i % 2 else WHITE, z=25)
        fm.track(p, "visible", lambda f: dx(f) > 8)
        fm.track(p, "position", lambda f, y=y: V((CAT_PLANE[0] + dx(f) - 24 - min(dx(f), 30), y)) if dx(f) > 8 else V((0, y)))
        fm.track(p, "size", lambda f: V((min(dx(f), 30) + 5, 1)) if dx(f) > 8 else V((1, 1)))
    fm.sprite("puff", "close", "m3_cat_puff_spritesheet", 40, hframes=8)
    fm.track("close/puff", "visible", lambda f: P1_LAUNCH <= f < P1_WIDE)
    fm.track("close/puff", "frame", lambda f: min(7, max(0, f - P1_LAUNCH)))

    fm.group("wide", desc="Shot 2 (0.8-3.0 s): wide, our cruiser; the fighter dips toward the sea, climbs away; bomber dots on the horizon.")
    fm.track("wide", "visible", lambda f: f >= P1_WIDE)
    sea_pair(fm, "wide", 6, lambda f: f // 2)
    fm.sprite("cruiser", "wide", "m3_cruiser", 10)
    fm.sprite("dots", "wide", "m3_bomber_dots", 12)
    fm.track("wide/dots", "position", lambda f: V((p1_dots_dx(f), 0)))
    fm.sprite("puff", "wide", "m3_cruiser_puff_spritesheet", 15, hframes=8)
    fm.track("wide/puff", "frame", lambda f: min(7, max(0, f - P1_WIDE)))
    fm.sprite("fighter", "wide", "m3_fighter_far_spritesheet", 20, hframes=9)
    far = lambda f: p1_far(f - P1_WIDE) if f >= P1_WIDE else p1_far(0)
    fm.track("wide/fighter", "visible", lambda f: far(f) is not None)
    fm.track("wide/fighter", "position", lambda f: V((far(f)[0] - 8, far(f)[1] - 6)) if far(f) else V((W, 0)))
    fm.track("wide/fighter", "frame", lambda f: fighter_frame(far(f)[2]) if far(f) else 4)
    text_tracks(fm, P1_TITLE, P1_TITLE_CX, 76)
    return fm


# ======================================================================== part 2: chase
def chase():
    fm = Film("m3_chase", P2_FRAMES,
              "mode_3 shot made, shot 2 of 4 (hand-made 2026-12-27, the FIGHTER short film): the pilot close-up "
              "(1.2 s): he looks down, the bomber formation slides into his goggle lenses, he shoves the stick "
              "forward and the horizon tilts; hard cut: the dive onto the formation low over a parallax sea; "
              "ATTACK DIVE and the shot value (m3value). Art: art/m3_pilot, m3_stick, m3_goggles, m3_bomber, "
              "m3_fighter .aseprite; the sea bands are rows of images/m7f_sea.png. Timing: FilmAnim, written by "
              "build_m3.py, 3.0 s.")
    in_pilot = lambda f: f < P2_GOGGLES or P2_STICK <= f < P2_DIVE
    k = lambda f: f - P2_STICK
    fm.group("pilot", desc="Shots 1 and 3 (0-0.4 s, 0.84-1.2 s): the pilot; he looks down at 0.24 s; then the stick goes forward, the horizon rises and tilts.")
    fm.track("pilot", "visible", in_pilot)
    fm.track("pilot", "position", lambda f: V((1 if k(f) in (2, 4) else 0, 0)))
    fm.sprite("horizon", "pilot", "m3_pilot_horizon_spritesheet", 5, hframes=HORIZON_STATES)
    fm.track("pilot/horizon", "frame", lambda f: min(HORIZON_STATES - 1, max(0, k(f))) if f >= P2_STICK else 0)
    fm.sprite("canopy", "pilot", "m3_pilot_canopy", 10)
    lean = lambda f: V((1 if f >= P2_STICK + 2 else 0, 0))
    fm.sprite("ahead", "pilot", "m3_pilot", 20)
    fm.track("pilot/ahead", "visible", lambda f: f < P2_LOOK_DOWN)
    fm.sprite("down", "pilot", "m3_pilot_down", 20)
    fm.track("pilot/down", "visible", lambda f: f >= P2_LOOK_DOWN)
    fm.track("pilot/down", "position", lean)
    fm.sprite("stick", "pilot", "m3_stick_spritesheet", 30, hframes=len(STICK_STATES))
    fm.track("pilot/stick", "visible", lambda f: f >= P2_STICK)
    fm.track("pilot/stick", "frame", lambda f: P2_STICK_SEQ[min(8, max(0, k(f)))])

    fm.group("goggles", desc="Shot 2 (0.4-0.84 s): the goggles; the formation slides into both lenses, a glint runs over them.")
    fm.track("goggles", "visible", lambda f: P2_GOGGLES <= f < P2_STICK)
    fm.sprite("frame", "goggles", "m3_goggles", 10)
    fm.sprite("reflect", "goggles", "m3_goggles_reflect_spritesheet", 20, hframes=P2_STICK - P2_GOGGLES)
    fm.track("goggles/reflect", "frame", lambda f: min(P2_STICK - P2_GOGGLES - 1, max(0, f - P2_GOGGLES)))

    fm.group("dive", desc="Shot 4 (1.2-3.0 s): the dive from top left onto the three bombers; the sea in three bands at 1, 2 and 3 px per frame.")
    fm.track("dive", "visible", lambda f: f >= P2_DIVE)
    for i, (row, rows, spd) in enumerate(SEA2_BANDS):
        sea_pair(fm, "dive", SEA2_TOP + i, lambda f, spd=spd: f * spd, region=(0, row, W, rows), name=f"sea{i}")
    for i, (cx, cy, ph) in enumerate(FORM):
        p = fm.sprite(f"bomber_{i}", "dive", "m3_bomber", 20)
        fm.track(p, "position", lambda f, cx=cx, cy=cy, ph=ph: V((cx - 16, cy - 6 + p2_bob(f, ph))))
    fm.sprite("fighter", "dive", "m3_fighter_spritesheet", 30, hframes=9)
    fd = lambda f: p2_fighter(max(0, f - P2_DIVE))
    fm.track("dive/fighter", "position", lambda f: V((fd(f)[0] - 12, fd(f)[1] - 8)))
    fm.track("dive/fighter", "frame", lambda f: fighter_frame(fd(f)[2]))
    text_tracks(fm, P2_TITLE, 64, 128)
    return fm


# ======================================================================== part 3: sight
def sight():
    fm = Film("m3_sight", P3_FRAMES,
              "mode_3 shot made, shot 3 of 4 (hand-made 2026-12-27, the FIGHTER short film): the pilot's view "
              "through the ring reflector sight (the mode_3 icon's green ring): the bomber jinks, the ring "
              "tightens, the bomber fills it (1.84 s); cut: the thumb flips up the fire button's safety cover, "
              "IN MY SIGHTS and the shot value (m3value), cut (the shot fires in part 4). Art: art/m3_sight, "
              "m3_sight_ring, m3_bomber_rear, m3_grip, m3_thumb .aseprite. Timing: FilmAnim, written by "
              "build_m3.py, 3.0 s.")
    j = lambda f: p3_jink(f)
    fm.group("sight", desc="Shot 1 (0-1.84 s): the sight; the bomber (seen from behind) jinks and grows, the horizon tilts with our bank, the ring tightens 15 -> 12 px and flashes white when the bomber fills it.")
    fm.track("sight", "visible", lambda f: f < P3_GRIP)
    fm.sprite("horizon", "sight", "m3_sight_horizon_spritesheet", 5, hframes=len(SIGHT_ANGLES))
    fm.track("sight/horizon", "frame", lambda f: max(-9, min(9, round(-j(f)[2] * 0.6))) + 9)
    fm.sprite("bomber", "sight", "m3_bomber_rear_spritesheet", 20, hframes=14)
    fm.track("sight/bomber", "position", lambda f: V((RC[0] + j(f)[0] - 16, RC[1] + j(f)[1] - 12)))
    fm.track("sight/bomber", "frame", lambda f: rear_frame(p3_span_i(f), j(f)[2])[0])
    fm.track("sight/bomber", "flip_h", lambda f: rear_frame(p3_span_i(f), j(f)[2])[1])
    fm.sprite("frame", "sight", "m3_sight_frame", 40)
    fm.sprite("ring", "sight", "m3_sight_ring_spritesheet", 50, hframes=len(RING_RADII), mod=MINT)
    fm.track("sight/ring", "frame", lambda f: 15 - p3_ring(f))
    fm.track("sight/ring", "self_modulate", lambda f: col(WHITE if f in P3_FLASH else MINT))

    fm.group("grip", desc="Shot 2 (1.84-3.0 s): the stick grip; the thumb reaches for the safety cover and flips it up (2.24 s), the red button glints.")
    fm.track("grip", "visible", lambda f: f >= P3_GRIP)
    fm.sprite("grip", "grip", "m3_grip", 10)
    fm.sprite("cover", "grip", "m3_grip_cover_spritesheet", 20, hframes=3)
    fm.track("grip/cover", "frame", p3_cover)
    fm.sprite("glint", "grip", "m3_grip_glint", 25)
    fm.track("grip/glint", "visible", lambda f: f in (57, 58))
    fm.sprite("thumb", "grip", "m3_thumb_spritesheet", 30, hframes=len(THUMB_TIPS))
    fm.track("grip/thumb", "frame", p3_thumb)
    text_tracks(fm, P3_TITLE, P3_TITLE_CX, 82)
    return fm


# ======================================================================== part 4: kill
def kill():
    fm = Film("m3_kill", P4_FRAMES,
              "mode_3 shot made, shot 4 of 4 (hand-made 2026-12-27, the FIGHTER short film): through the sight: "
              "tracers, the engine catches fire, a wing breaks off and the bomber drops (0.96 s); wide: it "
              "spirals into the sea, white frame, water column and splash, our fighter pulls up past the camera; "
              "SKY CLEAR and the shot value (m3value). Art: art/m3_sight, m3_sight_ring, m3_bomber_rear, "
              "m3_kill_fx, m3_bomber_fall, m3_kill_trail, m3_engine_fire (cut from m7_break_fire), m3_fighter_big "
              ".aseprite; images/m7f_sea, m7_water_column, m7_splash. Timing: FilmAnim, written by build_m3.py, 3.52 s; "
              "sh_mode_3_shot_made_4 restarts mode_finish so COMPLETED comes at 3.5 s.")
    roll = lambda f: p4_roll(f)
    drop = lambda f: p4_drop(min(f, P4_WIDE - 1))
    fm.group("sight", desc="Shot 1 (0-0.96 s): the sight; the guns fire, tracers converge, the right engine catches fire, the left wing breaks off, the bomber rolls and drops out.")
    fm.track("sight", "visible", lambda f: f < P4_WIDE)
    fm.track("sight", "position", lambda f: V(((1 if f % 4 == 0 else -1) if f < P4_WING and f % 2 == 0 else 0, 0)))
    fm.sprite("horizon", "sight", "m3_sight_horizon_spritesheet", 5, hframes=len(SIGHT_ANGLES))
    fm.track("sight/horizon", "frame", lambda f: 9)
    fm.track("sight/horizon", "position", lambda f: V((0, drop(f) // 3)))
    fm.sprite("bomber", "sight", "m3_bomber_rear_spritesheet", 20, hframes=14)
    fm.track("sight/bomber", "frame", lambda f: 6 if f < P4_WING else 9 + round(roll(f) / 10))
    fm.track("sight/bomber", "position", lambda f: V((RC[0] - 16, RC[1] - 12 + drop(f))))
    fm.sprite("fire", "sight", "m3_engine_fire_spritesheet", 25, hframes=6)
    eng = lambda f: rear_engine(RC[0], RC[1] + drop(f), REAR_SPANS[2], roll(f))
    fm.track("sight/fire", "visible", lambda f: f >= 6)
    fm.track("sight/fire", "frame", lambda f: (f // 2) % 6)
    fm.track("sight/fire", "position", lambda f: V((eng(f)[0] - 4, eng(f)[1] - 7)))
    fm.sprite("fx", "sight", "m3_kill_fx_spritesheet", 30, hframes=P4_WIDE)
    fm.track("sight/fx", "frame", lambda f: min(f, P4_WIDE - 1))
    fm.sprite("frame", "sight", "m3_sight_frame", 40)
    fm.sprite("ring", "sight", "m3_sight_ring_spritesheet", 50, hframes=len(RING_RADII), mod=MINT)
    fm.track("sight/ring", "frame", lambda f: 3)

    J = lambda f: f - P4_WIDE
    fm.group("wide", desc="Shot 2 (0.96-3.52 s): wide; the bomber spirals into the sea trailing smoke, white frame, water column, splash, ripples, 2 px shake; our fighter pulls up past the camera; SKY CLEAR.")
    fm.track("wide", "visible", lambda f: f >= P4_WIDE)
    fm.track("wide", "position", lambda f: V(((J(f) % 2) * 2 - 1 if 18 < J(f) < 26 else 0, 0)))
    sea_pair(fm, "wide", 0, lambda f: f // 3)
    fm.sprite("trail", "wide", "m3_kill_trail_spritesheet", 10, hframes=24)
    fm.track("wide/trail", "visible", lambda f: 0 <= J(f) // 2 < 24)
    fm.track("wide/trail", "frame", lambda f: max(0, min(23, J(f) // 2)))
    fp = lambda f: p4_fall(max(0, min(17, J(f))))
    fm.sprite("bomber", "wide", "m3_bomber_fall_spritesheet", 20, hframes=9)
    fm.track("wide/bomber", "visible", lambda f: J(f) < 18)
    fm.track("wide/bomber", "frame", lambda f: max(0, min(8, J(f) // 2)))
    fm.track("wide/bomber", "position", lambda f: V((round(fp(f)[0]) - 18, round(fp(f)[1]) - 16)))
    fm.sprite("fire", "wide", "m3_engine_fire_spritesheet", 22, hframes=6)
    fm.track("wide/fire", "visible", lambda f: J(f) < 18)
    fm.track("wide/fire", "frame", lambda f: (f // 2) % 6)
    fm.track("wide/fire", "position", lambda f: V((round(fp(f)[0]) - 2, round(fp(f)[1]) - 6)))
    fm.sprite("column", "wide", "m7_water_column_spritesheet", 30, hframes=8, pos=(SPLASH_X - 4, 2))
    fm.track("wide/column", "visible", lambda f: J(f) > 18)
    fm.track("wide/column", "frame", lambda f: max(0, min(7, J(f) - 19)))
    fm.sprite("splash", "wide", "m7_splash_spritesheet", 31, hframes=6, pos=(SPLASH_X - 5, 19))
    fm.track("wide/splash", "visible", lambda f: J(f) > 18)
    fm.track("wide/splash", "frame", lambda f: max(0, min(5, (J(f) - 19) // 2)))
    for i in range(5):                                        # ripple rings on the surface
        rr = 1 + 4 * i
        for side, sx in (("l", SPLASH_X - 2 * rr), ("r", SPLASH_X + 2 * rr)):
            p = fm.rect(f"ripple_{i}{side}", "wide", sx, 22, 3, 1, SEA_LL, z=32)
            fm.track(p, "visible", lambda f, rr=rr: J(f) > 18 and rr < min(J(f) - 19, 18))
    fm.sprite("pass", "wide", "m3_fighter_big_climb", 40)
    pp = lambda f: p4_pass(max(0, min(7, J(f) - (P4_PASS - P4_WIDE))))
    fm.track("wide/pass", "visible", lambda f: P4_PASS <= f < P4_PASS + 8)
    fm.track("wide/pass", "position", lambda f: V((pp(f)[0] - 28, pp(f)[1] - 17)))
    fm.rect("white", "wide", 0, 0, W, H, WHITE, z=90)
    fm.track("wide/white", "visible", lambda f: f == P4_WHITE)
    text_tracks(fm, P4_TITLE, 64, 128, outline=True)
    return fm


FILMS = [takeoff, chase, sight, kill]

if "--preview" in sys.argv:
    from PIL import Image
    i = sys.argv.index("--preview"); img, out = sys.argv[i + 1], sys.argv[i + 2]
    os.makedirs(out, exist_ok=True)
    for mk in FILMS:
        fm = mk(); frames = fm.render(img)
        big = [f.convert("RGB").resize((W * 4, H * 4), Image.NEAREST) for f in frames]
        big[0].save(os.path.join(out, fm.name + ".gif"), save_all=True, append_images=big[1:], duration=40, loop=0, disposal=1)
        cols = 5; rows = (len(frames) + cols - 1) // cols
        sh = Image.new("RGB", (cols * (W * 2 + 2), rows * (H * 2 + 2)), (60, 0, 60))
        for k, fr in enumerate(frames):
            sh.paste(fr.convert("RGB").resize((W * 2, H * 2), Image.NEAREST), ((k % cols) * (W * 2 + 2), (k // cols) * (H * 2 + 2)))
        sh.save(os.path.join(out, "_" + fm.name + "_sheet.png"))
        print(fm.name, len(frames))
else:
    for mk in FILMS:
        fm = mk(); fm.write(os.path.join(REPO, "design", fm.name + ".tscn"))
