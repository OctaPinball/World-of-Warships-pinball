# Writes design/m7_final.tscn, v2 (2027-01-01, storyboard "mode_7 finale v2"): the mode_7 finale
# (4th shot), 6.0 s at 25 FPS. Shots 1-3 as in v1 (top view, launch from the own hull, the
# run, now 1.2 s); then one camera on the target for the rest:
#   impact     three WIDE water columns where the torpedoes hit (mid-ship, x 47 / 61 / 77),
#              0.12 s apart, each with a glow at the waterline, a spray fan and later a foam ring
#   explosion  while the columns collapse: 2 white frames, the magazine blows up mid-ship
#              (fireball), the halves are kicked apart and tilt, debris flies, a shockwave runs
#              out on the water, +-2 px shake
#   sinking    the halves tilt further and sink behind the sea; smoke column and fire at the
#              break, burning oil on the water; SHIP DESTROYED slides in on top (red, on a black
#              box) and the value blinks at the bottom (no separate text page)
# Discrete keys, whole pixels, one key per change. usage: build_m7_final_v2.py <out .tscn>
import sys

OUT = sys.argv[1]
DT = 0.04
# 2027-01-01 (2nd pass, user feedback): no black boxes behind the text; a splash where each piece
# of debris falls in; the ship is only lifted a little by the blast and moves to its new (tilted)
# place in a few fast frames instead of jumping; the run and the target are one camera, so the
# wakes stay until the white flash; each column starts as its wake reaches the ship (the column's
# foam on the water swallows the wake head), not 8 frames after the torpedoes "stopped".
# 3rd pass (user feedback): no FIRE! text (it added nothing, its black box looked odd); the wreck
# fades darker over 6 frames before SHIP DESTROYED, so the white value reads against the sea.
N = 144                                           # 5.76 s; the last frame is held to the show's end
S1, S2, S3 = 0, 13, 31                            # tubes, launch, run + target (one camera)
HIT = [51 + 3 * k for k in range(3)]              # each column starts 2 frames before its wake arrives
FLASH = 65                                        # 2 white frames
BOOM = 67                                         # the explosion starts
TEXT = 97                                         # SHIP DESTROYED slides in
DIM = [0.08, 0.16, 0.25, 0.33, 0.42, 0.5]        # 3rd pass: the scene fades darker before the text
DIM_AT = TEXT - len(DIM)                          # (black overlay alpha per frame, then held)
COL_CX = (47, 61, 77)                             # where the torpedoes hit (v1: COL_X + 5)
BREAK_X = 63                                      # the ship breaks here (m7f halves pivot 62.5)
fr = [dict() for _ in range(N)]


def put(f, path, value):
    if 0 <= f < N:
        fr[f][path] = value


GROUPS = {"Shake/shot1": (S1, S2), "Shake/shot2": (S2, S3), "Shake/shot4": (S3, N)}
for f in range(N):
    for g, (a, b) in GROUPS.items():
        put(f, g + ":visible", a <= f < b)

# ---- shot 1: the torpedoes slide out of the tubes (as v1; no FIRE! text since the 3rd pass)
for f in range(S1, S2):
    dx = 0 if f - S1 < 4 else round(72 * ((f - S1 - 3) / 9) ** 2)
    for k in (1, 2, 3):
        put(f, f"Shake/shot1/torpedo_{k}:position", (dx, 0))

# ---- shot 2: the torpedoes leave the port 0.16 s apart and dive in, each with a splash (as v1)
for k in range(3):
    t0 = S2 + 4 * k
    end_dx = 14 + 9 * k
    for f in range(S2, S3):
        i = f - t0
        if i < 0:
            put(f, f"Shake/shot2/torpedo_{k + 1}:visible", False)
        elif i <= 6:
            s = i / 6
            put(f, f"Shake/shot2/torpedo_{k + 1}:visible", True)
            put(f, f"Shake/shot2/torpedo_{k + 1}:position", (round(end_dx * s), round(7 * s * s)))
        else:
            put(f, f"Shake/shot2/torpedo_{k + 1}:visible", False)
        j = i - 6
        put(f, f"Shake/shot2/splash_{k + 1}:visible", 0 <= j < 6)
        if 0 <= j < 6:
            put(f, f"Shake/shot2/splash_{k + 1}:frame", j)

# ---- the run: the wakes run up the sea to the ship (0.08 s apart; they reach it at 53 / 56 / 59)
P4 = "Shake/shot4"
WAKE_DX = (0, 14, 30)
for k in range(3):
    t0 = S3 + 3 * k
    for f in range(S3, N):
        i = max(0, f - t0)
        dy = max(0, 11 - round(11 * min(1, i / 22)))
        put(f, f"{P4}/wake_{k + 1}:position", (WAKE_DX[k], dy))
        put(f, f"{P4}/wake_{k + 1}:visible", f < FLASH)          # what is left of them goes with the flash

# ---- impact, three wide columns
for k in range(3):
    t0 = HIT[k]
    for f in range(S3, N):
        i = f - t0
        put(f, f"{P4}/column_{k + 1}:visible", 0 <= i < 15)
        if 0 <= i < 15:
            put(f, f"{P4}/column_{k + 1}:frame", i)
        put(f, f"{P4}/glow_{k + 1}:visible", 0 <= i < 2)
        j = i - 1
        put(f, f"{P4}/spray_{k + 1}:visible", 0 <= j < 6)
        if 0 <= j < 6:
            put(f, f"{P4}/spray_{k + 1}:frame", j)
        j = i - 9
        put(f, f"{P4}/ring_{k + 1}:visible", 0 <= j < 6)
        if 0 <= j < 6:
            put(f, f"{P4}/ring_{k + 1}:frame", j)
shake = {}
for k in range(3):                                # a 1 px knock at each hit
    shake[HIT[k] + 1] = 1
    shake[HIT[k] + 2] = -1
for i, v in enumerate([2, -2, 2, -1, 1, -2, 1, -1, 1, 0]):
    shake[BOOM + i] = v                           # the explosion: +-2 px for 0.4 s
for f in range(N):
    put(f, "Shake:position", (shake.get(f, 0), 0))
for f in range(N):
    put(f, "flash:visible", FLASH <= f < BOOM)

# ---- the explosion and the halves. The tilted drawings (m7f_ship_*_t1 / _t2) are rotated about
# the bottom of the break, so their ends stand 5 / 11 px out of the water: they are shifted down
# (t1 +4, t2 +7) so the ends stay near the waterline and the break goes under. The blast lifts the
# straight halves 2 px and kicks them apart for 3 frames, then they tilt and settle in 3 frames.
KICK = [(0, -1, 1), (0, -2, 2), (0, -2, 3), (1, 1, 3), (1, 2, 3), (1, 3, 3)]   # (stage, dy, sep)
for f in range(S3, N):
    put(f, f"{P4}/ship:visible", f < BOOM)
    i = f - BOOM
    whole = f < BOOM
    sinkA = 0 if i < 15 else min(8, (i - 15) // 6)                    # then it goes down slowly
    if whole:
        stage, dy, sep = 0, 0, 0
    elif i < len(KICK):
        stage, dy, sep = KICK[i]
    else:
        stage = 1 if i < 23 else 2
        dy = (4 if stage == 1 else 7) + sinkA          # t2: the ends 3 px higher than t1's, no jump down
        sep = 3 + min(5, (i - 2) // 12)                               # drifting apart
    for st in (0, 1, 2):
        base = (12, 1) if st == 0 else (0, 0)
        put(f, f"{P4}/left_{st}:visible", not whole and st == stage)
        put(f, f"{P4}/right_{st}:visible", not whole and st == stage)
        put(f, f"{P4}/left_{st}:position", (base[0] - sep, base[1] + dy))
        put(f, f"{P4}/right_{st}:position", (base[0] + sep, base[1] + dy))
    sink = max(0, dy)
    fb = i if i < 10 else 10 + (i - 10) // 2        # the last 4 frames (smoke) held twice as long
    put(f, f"{P4}/fireball:visible", 0 <= i < 18)
    if 0 <= i < 18:
        put(f, f"{P4}/fireball:frame", fb)
    put(f, f"{P4}/shockwave:visible", 0 <= i < 7)
    if 0 <= i < 7:
        put(f, f"{P4}/shockwave:frame", i)
    # fire at the break and the smoke column from 0.44 s after the blast, the oil a little later
    put(f, f"{P4}/fire:visible", i >= 11)
    put(f, f"{P4}/fire:frame", (max(i, 0) // 2) % 6)
    put(f, f"{P4}/fire:position", (BREAK_X - 6, 6 + sink))
    put(f, f"{P4}/smoke:visible", i >= 11)
    put(f, f"{P4}/smoke:frame", (max(i, 0) // 2) % 8)
    for k in range(3):
        put(f, f"{P4}/oil_{k + 1}:visible", i >= 15 + 3 * k)
        put(f, f"{P4}/oil_{k + 1}:frame", (max(i, 0) // 2 + k) % 4)
# debris: six pieces on ballistic arcs from the blast, gone when they hit the water
DEBRIS = [(1, -1.4, 2.6), (2, 1.2, 3.0), (3, -2.2, 1.8), (4, 2.0, 2.2), (3, 0.6, 3.4), (1, 2.8, 1.4)]
G = 0.22
SPLASH_AT = []                                    # (frame, x) where each piece falls in
for n, (piece, vx, vy) in enumerate(DEBRIS):
    x0, y0 = BREAK_X - 2 + n % 3, 9
    hit = None
    for f in range(S3, N):
        t = f - BOOM - 1
        if t < 0:
            put(f, f"{P4}/debris_{n + 1}:visible", False)
            continue
        x, y = x0 + vx * t, y0 - vy * t + G * t * t / 2
        put(f, f"{P4}/debris_{n + 1}:visible", y < 20)
        put(f, f"{P4}/debris_{n + 1}:position", (round(x), round(y)))
        if y >= 20 and hit is None:
            hit = (f, round(x))
    SPLASH_AT.append(hit)
# a small splash (m7_splash, 6 frames) where each piece falls in
for n, hit in enumerate(SPLASH_AT):
    for f in range(S3, N):
        j = f - hit[0] if hit else -1
        put(f, f"{P4}/dsplash_{n + 1}:visible", 0 <= j < 6)
        if 0 <= j < 6:
            put(f, f"{P4}/dsplash_{n + 1}:frame", j)
            put(f, f"{P4}/dsplash_{n + 1}:position", (hit[1] - 6, 12))

# ---- the wreck fades darker over 6 frames so the text (the white value above all) stands out
for f in range(N):
    i = f - DIM_AT
    put(f, "dim:visible", i >= 0)
    put(f, "dim:color", (0, 0, 0, DIM[min(max(i, 0), len(DIM) - 1)]))

# ---- text over the wreck: SHIP DESTROYED slides in from the right (1 px overshoot), the value
# appears when it stops and blinks (3 frames on, 3 off)
SLIDE = [40, 20, 6, -1, 0]
for f in range(N):
    i = f - TEXT
    put(f, "title:visible", i >= 0)
    put(f, "title:position", (SLIDE[min(max(i, 0), 4)], 0))
    j = f - TEXT - 4
    put(f, "value:visible", j >= 0 and ((j // 3) % 2 == 0 or f >= N - 3))   # ends lit (held)

LENGTH = round(N * DT, 2)


def gd(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, tuple) and len(v) == 4:
        return f"Color({v[0]}, {v[1]}, {v[2]}, {v[3]})"
    if isinstance(v, tuple):
        return f"Vector2({v[0]}, {v[1]})"
    return str(int(v))


paths = []
for d in fr:
    for p in d:
        if p not in paths:
            paths.append(p)
anim = ['[sub_resource type="Animation" id="anim_m7_final"]', f"length = {LENGTH:g}"]
for ti, p in enumerate(paths):
    times, vals, last, cur = [], [], object(), None
    for f, d in enumerate(fr):
        if p in d:
            cur = d[p]
        if cur is None:
            continue
        if cur != last:
            times.append(round(f * DT, 2)); vals.append(gd(cur)); last = cur
    anim += [f'tracks/{ti}/type = "value"', f"tracks/{ti}/imported = false", f"tracks/{ti}/enabled = true",
             f'tracks/{ti}/path = NodePath("{p}")', f"tracks/{ti}/interp = 0", f"tracks/{ti}/loop_wrap = true",
             f"tracks/{ti}/keys = {{", f'"times": PackedFloat32Array({", ".join(f"{t:g}" for t in times)}),',
             f'"transitions": PackedFloat32Array({", ".join("1" for _ in times)}),', '"update": 1,',
             f'"values": [{", ".join(vals)}]', "}"]

# ------------------------------------------------------------------ nodes
IMG = ["m7_launcher_top", "m7_launcher_clamps", "m7_launcher_torpedo_1", "m7_launcher_torpedo_2",
       "m7_launcher_torpedo_3", "m7_launcher_lamp_1", "m7_launcher_lamp_2", "m7_launcher_lamp_3",
       "m7_own_hull", "m7f_torpedo", "m7f_sea", "m7_splash_spritesheet", "enemy_ship", "m7f_wake",
       "m7f_ship_left_t1", "m7f_ship_left_t2", "m7f_ship_right_t1", "m7f_ship_right_t2",
       "m7_break_fire_spritesheet", "m7_column_wide_spritesheet", "m7_spray_fan_spritesheet",
       "m7_foam_ring_spritesheet", "m7_big_explosion_spritesheet", "m7_shockwave_spritesheet",
       "m7_smoke_column_spritesheet", "m7_oil_fire_spritesheet", "m7_debris_1", "m7_debris_2",
       "m7_debris_3", "m7_debris_4", "enemy_ship_left", "enemy_ship_right"]
ext = ['[ext_resource type="Script" path="res://addons/mpf-gmc/classes/mpf_slide.gd" id="1_slide"]',
       '[ext_resource type="LabelSettings" path="res://fonts/font_10_b.tres" id="3_mko87"]',
       '[ext_resource type="Script" path="res://addons/mpf-gmc/classes/mpf_variable.gd" id="4_7twtr"]']
tex = {}
for i, n in enumerate(IMG):
    tex[n] = f'ExtResource("{10 + i}_{n}")'
    ext.append(f'[ext_resource type="Texture2D" path="res://images/{n}.png" id="{10 + i}_{n}"]')

nodes = []


def node(lines):
    nodes.extend([""] + lines)


def sprite(name, parent, img, z, pos=(0, 0), visible=True, hframes=None):
    s = [f'[node name="{name}" type="Sprite2D" parent="{parent}"]']
    if not visible: s.append("visible = false")
    s.append(f"z_index = {z}")
    if pos != (0, 0): s.append(f"position = Vector2({pos[0]}, {pos[1]})")
    s += [f"texture = {tex[img]}", "centered = false"]
    if hframes: s.append(f"hframes = {hframes}")
    node(s)


def rect(name, parent, x, y, w, h, color, z, visible=True):
    s = [f'[node name="{name}" type="ColorRect" parent="{parent}"]']
    if not visible: s.append("visible = false")
    s += [f"z_index = {z}", "layout_mode = 0", f"offset_left = {x}.0", f"offset_top = {y}.0", f"offset_right = {x + w}.0",
          f"offset_bottom = {y + h}.0", "mouse_filter = 2", f"color = Color({color})"]
    node(s)


def group(name, parent, visible=True, z=None):
    s = [f'[node name="{name}" type="Node2D" parent="{parent}"]']
    if not visible: s.append("visible = false")
    if z is not None: s.append(f"z_index = {z}")
    node(s)


def label(name, parent, text, color, top, z, extra=()):
    """Quadrit 10, centred on the screen, letters from row top + 2."""
    s = [f'[node name="{name}" type="Label" parent="{parent}"]', f"self_modulate = Color({color})", f"z_index = {z}",
         "layout_mode = 0", f"offset_top = {top}.0", "offset_right = 128.0", f"offset_bottom = {top + 14}.0",
         f'text = "{text}"', 'label_settings = ExtResource("3_mko87")', "horizontal_alignment = 1"] + list(extra)
    node(s)


nodes += ['[node name="m7_final" type="Control"]', "layout_mode = 3", "anchors_preset = 0", "offset_right = 128.0",
          "offset_bottom = 32.0", 'script = ExtResource("1_slide")',
          'editor_description = "mode_7 finale, 4th shot, v2 (hand-made 2027-01-01, storyboard: mode_7 finale v2): top view (torpedoes slide out), launch from the own hull, run (1.2 s, the same camera as the target), then: three wide water columns where the torpedoes hit (mid-ship), a common big explosion from the middle (white flash, fireball, halves kicked apart, debris, shockwave, shake), the halves tilt and sink with smoke and burning oil, the wreck fades darker, SHIP DESTROYED + blinking value over it (no boxes), debris splashes, the halves lifted a little and moved in a few frames. 5.76 s (3rd pass 2027-01-01: no FIRE!, dim before the text). One slide, cut by the FinaleAnim player (25 FPS discrete keys). Art: art/m7_final, m7_column_wide, m7_spray_fan, m7_foam_ring, m7_big_explosion, m7_shockwave, m7_smoke_column, m7_oil_fire, m7_debris, m7_break_fire, m7_splash, m7_launcher_top, m7_own_hull, enemy_ship (.aseprite). Built by a script (build_m7_final_v2.py); edit the keys or rebuild."']
rect("background", ".", 0, 0, 128, 32, "0, 0, 0, 1", 0)
group("Shake", ".")
# shot 1
group("shot1", "Shake")
sprite("launcher", "Shake/shot1", "m7_launcher_top", 30)
for k in (1, 2, 3):
    sprite(f"torpedo_{k}", "Shake/shot1", f"m7_launcher_torpedo_{k}", 40)
    sprite(f"lamp_{k}", "Shake/shot1", f"m7_launcher_lamp_{k}", 40)
sprite("clamps", "Shake/shot1", "m7_launcher_clamps", 50)
# shot 2
group("shot2", "Shake", False)
sprite("hull", "Shake/shot2", "m7_own_hull", 20)
for k in (1, 2, 3):
    sprite(f"torpedo_{k}", "Shake/shot2", "m7f_torpedo", 30, visible=False)
sprite("sea", "Shake/shot2", "m7f_sea", 50)
for k in range(3):
    cx = 41 + 12 + 14 + 9 * k
    sprite(f"splash_{k + 1}", "Shake/shot2", "m7_splash_spritesheet", 60, pos=(cx - 6, 12), visible=False, hframes=6)
# shot 4: the run and the target, impact to sinking. z: ship 20, smoke 30, fire 35, fireball 40,
# sea 50, wakes 52, oil / rings / shockwave 55, columns / spray / splashes 60, debris 65
group("shot4", "Shake", False)
sprite("ship", P4, "enemy_ship", 20, pos=(12, 1))
sprite("left_0", P4, "enemy_ship_left", 20, pos=(12, 1), visible=False)
sprite("right_0", P4, "enemy_ship_right", 20, pos=(12, 1), visible=False)
for k in range(3):
    sprite(f"wake_{k + 1}", P4, "m7f_wake", 52, pos=(WAKE_DX[k], 11))
for st in (1, 2):
    sprite(f"left_{st}", P4, f"m7f_ship_left_t{st}", 20, visible=False)
    sprite(f"right_{st}", P4, f"m7f_ship_right_t{st}", 20, visible=False)
sprite("smoke", P4, "m7_smoke_column_spritesheet", 30, pos=(BREAK_X - 10, -5), visible=False, hframes=8)
sprite("fire", P4, "m7_break_fire_spritesheet", 35, pos=(BREAK_X - 6, 7), visible=False, hframes=6)
sprite("fireball", P4, "m7_big_explosion_spritesheet", 40, pos=(BREAK_X - 24, -5), visible=False, hframes=14)
sprite("sea", P4, "m7f_sea", 50)
for k, x in enumerate((BREAK_X - 14, BREAK_X - 4, BREAK_X + 6)):
    sprite(f"oil_{k + 1}", P4, "m7_oil_fire_spritesheet", 55, pos=(x, 17), visible=False, hframes=4)
sprite("shockwave", P4, "m7_shockwave_spritesheet", 55, pos=(BREAK_X - 48, 20), visible=False, hframes=7)
for k, cx in enumerate(COL_CX):
    sprite(f"ring_{k + 1}", P4, "m7_foam_ring_spritesheet", 55, pos=(cx - 16, 20), visible=False, hframes=6)
    rect(f"glow_{k + 1}", P4, cx - 1, 19, 3, 2, "1, 0.509804, 0, 1", 45, visible=False)
    sprite(f"column_{k + 1}", P4, "m7_column_wide_spritesheet", 58, pos=(cx - 13, -10), visible=False, hframes=15)
    sprite(f"spray_{k + 1}", P4, "m7_spray_fan_spritesheet", 60, pos=(cx - 16, 14), visible=False, hframes=6)
for n, (piece, _, _) in enumerate(DEBRIS):
    sprite(f"debris_{n + 1}", P4, f"m7_debris_{piece}", 65, visible=False)
    sprite(f"dsplash_{n + 1}", P4, "m7_splash_spritesheet", 60, visible=False, hframes=6)
# the flash and the text outside the shake
rect("dim", ".", 0, 0, 128, 32, "0, 0, 0, 0", 80, visible=False)      # darkens the wreck under the text
rect("flash", ".", 0, 0, 128, 32, "1, 1, 1, 1", 90, visible=False)
group("title", ".", False)
label("text", "title", "SHIP DESTROYED", "1, 0, 0, 1", -1, 85)
group("value", ".", False)
label("text", "value", "(m7value)", "1, 1, 1, 1", 18, 85,
      ('script = ExtResource("4_7twtr")', 'variable_name = "m7value"', "comma_separate = true", "min_digits = 2"))
nodes += ["", '[node name="FinaleAnim" type="AnimationPlayer" parent="."]',
          'editor_description = "Hand-made (2027-01-01, v2): the whole finale, one discrete key per change at 25 FPS. Not touched by the importer or the generator."',
          "libraries = {", '&"": SubResource("lib_m7_final")', "}", 'autoplay = "finale"']

text = ["[gd_scene format=3]", ""] + ext + [""] + anim + ["", '[sub_resource type="AnimationLibrary" id="lib_m7_final"]',
        "_data = {", '&"finale": SubResource("anim_m7_final")', "}"] + nodes + [""]
open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(text))
print(N, "frames", LENGTH, "s,", len(paths), "tracks")
