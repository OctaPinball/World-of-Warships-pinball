# Writes design/m7_load.tscn: the mode_7 torpedo load close-up, a hand-made design scene.
# Everything moves by whole pixels on discrete keys at 25 FPS (one key per frame), so the
# timing is exactly the reviewed animatic.
import sys

OUT = sys.argv[1]
DT = 0.04                                      # 25 FPS
TLEN = 85                                      # m7_torpedo_side_long: tail x0 .. nose x84
TAIL_END = 34                                  # tail of the loaded torpedo (rammer layer drawn for it)

# ---- timeline: one dict of property values per frame
frames = []
def F(**kw):
    frames.append(kw)
start = -TLEN - 2
# 2027-01-01: the first part was too fast on the panel (user): 4 idle frames instead of 2, the
# slide-in 20 frames instead of 12 and eased in and out, the rammer pulls back in 6 frames, not 4.
for _ in range(4):                             # idle: tube open, tray empty
    F(tx=start, rx=start - TAIL_END)
N = 20                                         # slide in: speeds up, slows down, 1 px overshoot
for i in range(1, N + 1):
    t = i / N
    e = 1 - (1 - t) ** 3 * (1 + 3 * t)         # starts and stops softly, fastest at t = 1/3
    x = round(start + (TAIL_END + 1 - start) * e)
    F(tx=x, rx=x - TAIL_END, streaks=0.15 < t < 0.6)
F(tx=TAIL_END, rx=0)                           # settle back 1 px
for off in (-4, -10, -18, -30, -45, -60):      # rammer pulls back
    F(tx=TAIL_END, rx=off)
F(tx=TAIL_END, rvis=False, hatch="mid")        # CLANK: the hatch slams in 2 frames
F(tx=TAIL_END, rvis=False, hatch="closed", lamp=True, shake=1, spark="a")
F(tx=TAIL_END, rvis=False, hatch="closed", lamp=True, shake=-1, spark="b")
F(tx=TAIL_END, rvis=False, hatch="closed", lamp=True, shake=1)
for _ in range(5):                             # hold
    F(tx=TAIL_END, rvis=False, hatch="closed", lamp=True)
LENGTH = len(frames) * DT


def full(fr):
    return dict(tx=fr["tx"], rx=fr.get("rx", -60), rvis=fr.get("rvis", True), hatch=fr.get("hatch", "open"),
                lamp=fr.get("lamp", False), shake=fr.get("shake", 0), spark=fr.get("spark", ""),
                streaks=fr.get("streaks", False))


frames = [full(f) for f in frames]
TRACKS = [  # (node path:property, value function, is float)
    ("Shake:position:x", lambda f: float(f["shake"])),
    ("Shake/torpedo:position:x", lambda f: float(f["tx"])),
    ("Shake/torpedo/streaks:visible", lambda f: f["streaks"]),
    ("Shake/rammer:position:x", lambda f: float(f["rx"])),
    ("Shake/rammer:visible", lambda f: f["rvis"]),
    ("Shake/hatch_open:visible", lambda f: f["hatch"] == "open"),
    ("Shake/hatch_mid:visible", lambda f: f["hatch"] == "mid"),
    ("Shake/hatch_closed:visible", lambda f: f["hatch"] == "closed"),
    ("Shake/lamp:visible", lambda f: f["lamp"]),
    ("Shake/spark_a:visible", lambda f: f["spark"] == "a"),
    ("Shake/spark_b:visible", lambda f: f["spark"] == "b"),
]


def gd(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    return f"{v:.1f}"


anim = [f'[sub_resource type="Animation" id="anim_m7_load"]', f"length = {LENGTH:.2f}"]
for i, (path, fn, ) in enumerate((p, f) for p, f in TRACKS):
    # keep only the frames where the value changes (plus frame 0); discrete keys hold until the next
    times, vals, last = [], [], object()
    for k, fr in enumerate(frames):
        v = fn(fr)
        if v != last:
            times.append(round(k * DT, 2)); vals.append(gd(v)); last = v
    anim += [f'tracks/{i}/type = "value"', f"tracks/{i}/imported = false", f"tracks/{i}/enabled = true",
             f'tracks/{i}/path = NodePath("{path}")', f"tracks/{i}/interp = 0", f"tracks/{i}/loop_wrap = true",
             f"tracks/{i}/keys = {{",
             f'"times": PackedFloat32Array({", ".join(f"{t:g}" for t in times)}),',
             f'"transitions": PackedFloat32Array({", ".join("1" for _ in times)}),',
             '"update": 1,',
             f'"values": [{", ".join(vals)}]', "}"]

IMG = ["m7_loading_tray", "m7_torpedo_side_long", "m7_torpedo_rammer", "m7_tube",
       "m7_tube_hatch_open", "m7_tube_hatch_mid", "m7_tube_hatch_closed", "m7_tube_light_on"]
ext = ['[ext_resource type="Script" path="res://addons/mpf-gmc/classes/mpf_slide.gd" id="1_slide"]']
ext += [f'[ext_resource type="Texture2D" path="res://images/{n}.png" id="{i + 2}_{n}"]' for i, n in enumerate(IMG)]
tex = {n: f'ExtResource("{i + 2}_{n}")' for i, n in enumerate(IMG)}

f0 = frames[0]


def sprite(name, img, z, parent="Shake", visible=True, x=0.0):
    s = [f'[node name="{name}" type="Sprite2D" parent="{parent}"]']
    if not visible:
        s.append("visible = false")
    s += [f"z_index = {z}"]
    if x:
        s.append(f"position = Vector2({x:.0f}, 0)")
    s += [f"texture = {tex[img]}", "centered = false"]
    return s


def rect(name, parent, x, y, w, h, col, z=None):
    s = [f'[node name="{name}" type="ColorRect" parent="{parent}"]']
    if z is not None:
        s.append(f"z_index = {z}")
    s += [f"offset_left = {x}.0", f"offset_top = {y}.0", f"offset_right = {x + w}.0", f"offset_bottom = {y + h}.0",
          "mouse_filter = 2", f"color = Color({col[0] / 255:.6g}, {col[1] / 255:.6g}, {col[2] / 255:.6g}, 1)"]
    return s


GREY9, GREY7 = (200, 200, 200), (160, 160, 160)   # panel palette (2026-12-28)
WHITE, YELLOW = (255, 255, 255), (255, 255, 0)
nodes = []
nodes += ['[node name="m7_load" type="Control"]', "layout_mode = 3", "anchors_preset = 0",
          "offset_right = 128.0", "offset_bottom = 32.0", 'script = ExtResource("1_slide")',
          'editor_description = "mode_7 torpedo load close-up (hand-made 2026-12-27): the torpedo slides in on the loading tray, the chain rammer pushes it home and pulls back, the hatch slams shut (2 frames), lamp on, 1 px shake. Slowed down 2027-01-01: 1.6 s. Art: art/m7_tube_side.aseprite (export with tools/art/export_art.py). Timing: the LoadAnim player, 25 FPS, one discrete key per change."']
nodes += [""] + ['[node name="background" type="ColorRect" parent="."]', "layout_mode = 0", "offset_right = 128.0",
                 "offset_bottom = 32.0", "mouse_filter = 2", "color = Color(0, 0, 0, 1)"]
nodes += ["", '[node name="Shake" type="Node2D" parent="."]',
          'editor_description = "Everything that shakes at the CLANK (LoadAnim moves this node by 1 px)."']
nodes += [""] + sprite("tray", "m7_loading_tray", 20)
nodes += [""] + sprite("torpedo", "m7_torpedo_side_long", 30, x=f0["tx"])
nodes += ["", '[node name="streaks" type="Node2D" parent="Shake/torpedo"]', "visible = false",
          'editor_description = "Speed lines behind the tail while the torpedo is fast."']
for k, (y, ln, col) in enumerate(((12, 10, GREY9), (15, 16, GREY9), (18, 8, GREY7))):
    nodes += [""] + rect(f"streak_{k + 1}", "Shake/torpedo/streaks", -2 - ln, y, ln, 1, col)
nodes += [""] + sprite("rammer", "m7_torpedo_rammer", 40, x=f0["rx"])
nodes += [""] + sprite("tube", "m7_tube", 50)
nodes += [""] + sprite("hatch_open", "m7_tube_hatch_open", 60)
nodes += [""] + sprite("hatch_mid", "m7_tube_hatch_mid", 60, visible=False)
nodes += [""] + sprite("hatch_closed", "m7_tube_hatch_closed", 60, visible=False)
nodes += [""] + sprite("lamp", "m7_tube_light_on", 70, visible=False)
for name, pts in (("spark_a", [(26, 20, WHITE), (25, 18, YELLOW), (24, 22, WHITE), (27, 24, YELLOW), (23, 19, WHITE)]),
                  ("spark_b", [(23, 17, WHITE), (21, 21, YELLOW), (24, 25, WHITE)])):
    nodes += ["", f'[node name="{name}" type="Node2D" parent="Shake"]', "visible = false", "z_index = 80",
              'editor_description = "Sparks at the hatch latch, one frame."']
    for k, (x, y, col) in enumerate(pts):
        nodes += [""] + rect(f"p{k + 1}", f"Shake/{name}", x, y, 1, 1, col)
nodes += ["", '[node name="LoadAnim" type="AnimationPlayer" parent="."]',
          'editor_description = "Hand-made (2026-12-27), not touched by the importer or the generator. One discrete key per change at 25 FPS (0.04 s steps), whole-pixel positions."',
          "libraries = {", '&"": SubResource("lib_m7_load")', "}", 'autoplay = "load"']

text = ["[gd_scene format=3]", ""] + ext + [""] + anim + ["", '[sub_resource type="AnimationLibrary" id="lib_m7_load"]',
        "_data = {", '&"load": SubResource("anim_m7_load")', "}", ""] + nodes + [""]
open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(text))
print(len(frames), "frames,", f"{LENGTH:.2f} s")
