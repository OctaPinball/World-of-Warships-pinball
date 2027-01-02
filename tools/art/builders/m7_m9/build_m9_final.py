# Writes design/m9_final.tscn (2027-01-01, storyboard "mode_9 citadel-finálé, 2. terv"): the
# mode_9 finale, the 4th (citadel) shot, 5.92 s at 25 FPS, one slide cut by one AnimationPlayer:
#   aim        our triple turret from the side, the barrels rise low / mid / high, 0.2 s apart,
#              each step ends with a 1 px jolt (no text, no lamps)
#   salvo      1 white frame, three muzzle flashes, the barrels recoil, gun smoke drifts right,
#              the blast flattens the water, +-2 px shake
#   flight     the shells climb and come down with glowing trails, the camera pans after them
#              (sea 2 px / frame), the target grows on the horizon (3 sizes)
#   straddle   the target close: one column in front of it, one behind it (m7_column_wide), the
#              third shell hits the deck (spark, small smoke)
#   citadel    hard cut to the cut-away: the shell pierces the upper deck and the armour deck,
#              tumbles between the powder cans, the fuse delay, it glows; CITADEL top left
#   flash      2 white frames
#   explosion  outside again: a fire column out of the magazine, turret B's roof flies up
#              spinning (and falls into the sea far right), the halves kicked apart, tilt and
#              sink (as the mode_7 finale), debris with splashes, shockwave, +-2 px shake
#   text       the wreck fades darker (6 frames), CITADEL HIT slides in (orange), the value
#              blinks; no boxes behind the text (the user's rule)
# Discrete keys, whole pixels, one key per change. usage: build_m9_final.py <out .tscn>
import sys

OUT = sys.argv[1]
DT = 0.04
AIM, FIRE, FLIGHT, APPROACH, CUT, FLASH, BOOM = 0, 15, 28, 50, 62, 84, 86
TEXT = 121
N = 148                                           # 5.92 s; the last frame is held to the show's end
DIM = [0.08, 0.16, 0.25, 0.33, 0.42, 0.5]         # the wreck fades darker before the text
DIM_AT = TEXT - len(DIM)
BREAK_X = 63                                      # the ship breaks here (m7f halves pivot 62.5)
fr = [dict() for _ in range(N)]


def put(f, path, value):
    if 0 <= f < N:
        fr[f][path] = value


GROUPS = {"Shake/own": (AIM, FLIGHT), "Shake/flight": (FLIGHT, APPROACH), "Shake/approach": (APPROACH, CUT),
          "Shake/cut": (CUT, FLASH), "Shake/wreck": (FLASH, N)}
for f in range(N):
    for g, (a, b) in GROUPS.items():
        put(f, g + ":visible", a <= f < b)
shake = {}

# ---- aim: the barrels rise in three steps, each with a 1 px jolt
STEPS = [("low", AIM, AIM + 5), ("mid", AIM + 5, AIM + 10), ("high", AIM + 10, FLIGHT)]
for name, a, b in STEPS:
    for f in range(AIM, FLIGHT):
        put(f, f"Shake/own/barrels_{name}:visible", a <= f < b)
    put(a, f"Shake/own/barrels_{name}:position", (0, -1))
    put(a + 1, f"Shake/own/barrels_{name}:position", (0, 0))
put(AIM, "Shake/own/barrels_low:position", (0, 0))             # the first step starts at rest

# ---- the salvo: 1 white frame, flashes, recoil, smoke, the water flattened, shake
RECOIL = [(-3, 1), (-3, 1), (-2, 0), (-1, 0), (0, 0)]
for i, p in enumerate(RECOIL):
    put(FIRE + 1 + i, "Shake/own/barrels_high:position", p)
for f in range(AIM, FLIGHT):
    i = f - FIRE - 1
    put(f, "Shake/own/muzzle:visible", 0 <= i < 6)
    if 0 <= i < 6:
        put(f, "Shake/own/muzzle:frame", i)
    put(f, "Shake/own/smoke:visible", 0 <= i < 12)
    if 0 <= i < 12:
        put(f, "Shake/own/smoke:frame", i)
    put(f, "Shake/own/blast:visible", 0 <= i < 7)
    if 0 <= i < 7:
        put(f, "Shake/own/blast:frame", i)
for i, v in enumerate([2, -2, 2, -1, 1, 0]):
    shake[FIRE + 1 + i] = v

# ---- the flight: sea pans 2 px / frame, the target grows (3 sizes), the shells' strip
TARGET_W = (36, 50, 68)
for f in range(FLIGHT, APPROACH):
    i = f - FLIGHT
    put(f, "Shake/flight/sea:position", (-2 * i, 21))
    put(f, "Shake/flight/shells:frame", i)
    size = 0 if i < 8 else 1 if i < 15 else 2
    cx = 104 - 1.1 * i
    for s in range(3):
        put(f, f"Shake/flight/target_{s + 1}:visible", s == size)
    put(f, f"Shake/flight/target_{size + 1}:position", (round(cx - TARGET_W[size] / 2), 7))

# ---- the straddle: a column behind the ship (0), one in front of it (+1), the deck hit (+3)
COLS = {"rear": (104, 0), "front": (40, 1)}
for name, (cx, t0) in COLS.items():
    for f in range(APPROACH, CUT):
        i = f - APPROACH - t0
        put(f, f"Shake/approach/column_{name}:visible", 0 <= i < 15)
        if 0 <= i < 15:
            put(f, f"Shake/approach/column_{name}:frame", i)
        j = i - 1
        put(f, f"Shake/approach/spray_{name}:visible", 0 <= j < 6)
        if 0 <= j < 6:
            put(f, f"Shake/approach/spray_{name}:frame", j)
for f in range(APPROACH, CUT):
    i = f - APPROACH - 3
    put(f, "Shake/approach/deck_hit:visible", 0 <= i < 9)
    if 0 <= i < 9:
        put(f, "Shake/approach/deck_hit:frame", i)
shake[APPROACH + 1] = 1; shake[APPROACH + 2] = -1
shake[APPROACH + 4] = 1; shake[APPROACH + 5] = -1

# ---- the cut-away: the penetration strip, CITADEL lights up when the shell is through
for f in range(CUT, FLASH):
    i = f - CUT
    put(f, "Shake/cut/pen:frame", i)
    put(f, "Shake/cut/citadel_text:visible", i >= 6 and i != 7)    # on, a blink, then steady
shake[CUT + 2] = 1; shake[CUT + 3] = -1; shake[CUT + 5] = 1; shake[CUT + 6] = -1

for f in range(N):
    put(f, "flash:visible", f == FIRE or FLASH <= f < BOOM)

# ---- the explosion and the halves (the mode_7 finale's motion: lifted 2 px and kicked apart
# in 3 frames, then tilted and settled in 3, then drifting apart and sinking slowly)
W_ = "Shake/wreck"
KICK = [(0, -1, 1), (0, -2, 2), (0, -2, 3), (1, 1, 3), (1, 2, 3), (1, 3, 3)]   # (stage, dy, sep)
for f in range(FLASH, N):
    i = f - BOOM
    whole = f < BOOM
    put(f, f"{W_}/ship:visible", whole)
    sinkA = 0 if i < 15 else min(8, (i - 15) // 6)
    if whole:
        stage, dy, sep = 0, 0, 0
    elif i < len(KICK):
        stage, dy, sep = KICK[i]
    else:
        stage = 1 if i < 23 else 2
        dy = (4 if stage == 1 else 7) + sinkA
        sep = 3 + min(5, (i - 2) // 12)
    for st in (0, 1, 2):
        base = (12, 1) if st == 0 else (0, 0)
        put(f, f"{W_}/left_{st}:visible", not whole and st == stage)
        put(f, f"{W_}/right_{st}:visible", not whole and st == stage)
        put(f, f"{W_}/left_{st}:position", (base[0] - sep, base[1] + dy))
        put(f, f"{W_}/right_{st}:position", (base[0] + sep, base[1] + dy))
    sink = max(0, dy)
    put(f, f"{W_}/column:visible", 0 <= i < 18)
    if 0 <= i < 18:
        put(f, f"{W_}/column:frame", i)
    put(f, f"{W_}/shockwave:visible", 0 <= i < 7)
    if 0 <= i < 7:
        put(f, f"{W_}/shockwave:frame", i)
    put(f, f"{W_}/fire:visible", i >= 11)
    put(f, f"{W_}/fire:frame", (max(i, 0) // 2) % 6)
    put(f, f"{W_}/fire:position", (BREAK_X - 6, 6 + sink))
    put(f, f"{W_}/smoke:visible", i >= 14)
    put(f, f"{W_}/smoke:frame", (max(i, 0) // 2) % 8)
    for k in range(3):
        put(f, f"{W_}/oil_{k + 1}:visible", i >= 15 + 3 * k)
        put(f, f"{W_}/oil_{k + 1}:frame", (max(i, 0) // 2 + k) % 4)
for i, v in enumerate([2, -2, 2, -1, 2, -2, 1, -1, 1, -1, 1, 0]):
    shake[BOOM + i] = v                           # +-2 px for 0.5 s
for f in range(N):
    put(f, "Shake:position", (shake.get(f, 0), 0))

# turret B's roof: thrown up out of the column, off the top of the screen, back down far right
G = 0.22
ROOF0, ROOF_V = (62, 4), (1.6, -3.2)
roof_hit = None
for f in range(FLASH, N):
    t = f - BOOM - 1
    if t < 0:
        put(f, f"{W_}/roof:visible", False)
        continue
    x, y = ROOF0[0] + ROOF_V[0] * t, ROOF0[1] + ROOF_V[1] * t + G * t * t / 2
    put(f, f"{W_}/roof:visible", y < 18)
    put(f, f"{W_}/roof:position", (round(x), round(y)))
    put(f, f"{W_}/roof:frame", (t // 2) % 4)
    if y >= 18 and roof_hit is None:
        roof_hit = (f, round(x))
for f in range(FLASH, N):
    j = f - roof_hit[0] if roof_hit else -1
    put(f, f"{W_}/roof_splash:visible", 0 <= j < 6)
    if 0 <= j < 6:
        put(f, f"{W_}/roof_splash:frame", j)
        put(f, f"{W_}/roof_splash:position", (roof_hit[1] - 2, 12))

# debris: six pieces on ballistic arcs, each with a splash where it falls in
DEBRIS = [(1, -1.4, 2.6), (2, 1.2, 3.0), (3, -2.2, 1.8), (4, 2.0, 2.2), (3, 0.6, 3.4), (1, 2.8, 1.4)]
SPLASH_AT = []
for n, (piece, vx, vy) in enumerate(DEBRIS):
    x0, y0 = BREAK_X - 2 + n % 3, 9
    hit = None
    for f in range(FLASH, N):
        t = f - BOOM - 1
        if t < 0:
            put(f, f"{W_}/debris_{n + 1}:visible", False)
            continue
        x, y = x0 + vx * t, y0 - vy * t + G * t * t / 2
        put(f, f"{W_}/debris_{n + 1}:visible", y < 20)
        put(f, f"{W_}/debris_{n + 1}:position", (round(x), round(y)))
        if y >= 20 and hit is None:
            hit = (f, round(x))
    SPLASH_AT.append(hit)
for n, hit in enumerate(SPLASH_AT):
    for f in range(FLASH, N):
        j = f - hit[0] if hit else -1
        put(f, f"{W_}/dsplash_{n + 1}:visible", 0 <= j < 6)
        if 0 <= j < 6:
            put(f, f"{W_}/dsplash_{n + 1}:frame", j)
            put(f, f"{W_}/dsplash_{n + 1}:position", (hit[1] - 6, 12))

# ---- the wreck fades darker, then the text (CITADEL HIT slides in, the value blinks)
for f in range(N):
    i = f - DIM_AT
    put(f, "dim:visible", i >= 0)
    put(f, "dim:color", (0, 0, 0, DIM[min(max(i, 0), len(DIM) - 1)]))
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
anim = ['[sub_resource type="Animation" id="anim_m9_final"]', f"length = {LENGTH:g}"]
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
IMG = ["m9f_own_ship", "m9f_barrels_low", "m9f_barrels_mid", "m9f_barrels_high", "m9f_citadel", "m9f_sea_long",
       "m9f_target_1", "m9f_target_2", "m9f_target_3", "m9_muzzle_flash_spritesheet", "m9_gun_smoke_spritesheet",
       "m9_flight_spritesheet", "m9_deck_hit_spritesheet", "m9_pen_spritesheet", "m9_mag_column_spritesheet",
       "m9_roof_spin_spritesheet", "m7f_sea", "enemy_ship", "enemy_ship_left", "enemy_ship_right",
       "m7f_ship_left_t1", "m7f_ship_left_t2", "m7f_ship_right_t1", "m7f_ship_right_t2",
       "m7_column_wide_spritesheet", "m7_spray_fan_spritesheet", "m7_shockwave_spritesheet",
       "m7_break_fire_spritesheet", "m7_smoke_column_spritesheet", "m7_oil_fire_spritesheet",
       "m7_splash_spritesheet", "m7_debris_1", "m7_debris_2", "m7_debris_3", "m7_debris_4"]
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


def group(name, parent, visible=True):
    s = [f'[node name="{name}" type="Node2D" parent="{parent}"]']
    if not visible: s.append("visible = false")
    node(s)


def label(name, parent, text, color, top, z, left=0, right=128, align=1, extra=()):
    """Quadrit 10 (font_10_b), letters from row top + 2."""
    s = [f'[node name="{name}" type="Label" parent="{parent}"]', f"self_modulate = Color({color})", f"z_index = {z}",
         "layout_mode = 0", f"offset_left = {left}.0", f"offset_top = {top}.0", f"offset_right = {right}.0",
         f"offset_bottom = {top + 14}.0", f'text = "{text}"', 'label_settings = ExtResource("3_mko87")',
         f"horizontal_alignment = {align}"] + list(extra)
    node(s)


nodes += ['[node name="m9_final" type="Control"]', "layout_mode = 3", "anchors_preset = 0", "offset_right = 128.0",
          "offset_bottom = 32.0", 'script = ExtResource("1_slide")',
          'editor_description = "mode_9 citadel finale, 4th shot (hand-made 2027-01-01, storyboard: mode_9 citadel-finálé, 2. terv): aim (the barrels rise in 3 steps), salvo (muzzle flashes, recoil, smoke), flight (camera pan, the target grows), straddle (columns in front of / behind the target, a deck hit), the cut-away (the shell through the armour deck into the magazine, CITADEL), white flash, the magazine explosion (fire column, turret roof flies, halves kicked apart, debris with splashes), the wreck fades darker, CITADEL HIT + blinking value (no boxes). 5.92 s. One slide, cut by the FinaleAnim player (25 FPS discrete keys). Art: art/m9_final, m9f_sea_long, m9f_target, m9_muzzle_flash, m9_gun_smoke, m9_flight, m9_deck_hit, m9_pen, m9_mag_column, m9_roof_spin, and the mode_7 finale effects (.aseprite). Built by a script (build_m9_final.py); edit the keys or rebuild."']
rect("background", ".", 0, 0, 128, 32, "0, 0, 0, 1", 0)
group("Shake", ".")
# aim + salvo. z: own ship 20, barrels 25, smoke 30, sea 50, blast 55, muzzle flash 60
group("own", "Shake")
sprite("ship", "Shake/own", "m9f_own_ship", 20)
for name in ("low", "mid", "high"):
    sprite(f"barrels_{name}", "Shake/own", f"m9f_barrels_{name}", 25, visible=name == "low")
sprite("smoke", "Shake/own", "m9_gun_smoke_spritesheet", 30, pos=(76, -11), visible=False, hframes=12)
sprite("sea", "Shake/own", "m7f_sea", 50)
sprite("blast", "Shake/own", "m7_shockwave_spritesheet", 55, pos=(30, 20), visible=False, hframes=7)
sprite("muzzle", "Shake/own", "m9_muzzle_flash_spritesheet", 60, pos=(75, -10), visible=False, hframes=6)
# flight. z: target 20, sea 50, shells 60
group("flight", "Shake", False)
for s in range(3):
    sprite(f"target_{s + 1}", "Shake/flight", f"m9f_target_{s + 1}", 20, visible=False)
sprite("sea", "Shake/flight", "m9f_sea_long", 50, pos=(0, 21))
sprite("shells", "Shake/flight", "m9_flight_spritesheet", 60, hframes=22)
# straddle. z: rear column 15, ship 20, deck hit 45, sea 50, front column 58, spray 60
group("approach", "Shake", False)
sprite("column_rear", "Shake/approach", "m7_column_wide_spritesheet", 15, pos=(104 - 13, -10), visible=False, hframes=15)
sprite("ship", "Shake/approach", "enemy_ship", 20, pos=(12, 1))
sprite("deck_hit", "Shake/approach", "m9_deck_hit_spritesheet", 45, pos=(86, 4), visible=False, hframes=9)
sprite("sea", "Shake/approach", "m7f_sea", 50)
sprite("column_front", "Shake/approach", "m7_column_wide_spritesheet", 58, pos=(40 - 13, -10), visible=False, hframes=15)
for name, (cx, _) in COLS.items():
    sprite(f"spray_{name}", "Shake/approach", "m7_spray_fan_spritesheet", 60, pos=(cx - 16, 14), visible=False, hframes=6)
# the cut-away. z: citadel 10, penetration 20 (CITADEL is outside the shake group's dimming: z 85)
group("cut", "Shake", False)
sprite("citadel", "Shake/cut", "m9f_citadel", 10)
sprite("pen", "Shake/cut", "m9_pen_spritesheet", 20, hframes=22)
label("citadel_text", "Shake/cut", "CITADEL", "1, 0, 0, 1", 7, 85, left=4, right=80, align=0)
# the wreck. z: ship 20, smoke 30, fire 35, column 40, sea 50, oil / shockwave 55, spray 60,
# debris / roof 65
group("wreck", "Shake", False)
sprite("ship", W_, "enemy_ship", 20, pos=(12, 1))
sprite("left_0", W_, "enemy_ship_left", 20, pos=(12, 1), visible=False)
sprite("right_0", W_, "enemy_ship_right", 20, pos=(12, 1), visible=False)
for st in (1, 2):
    sprite(f"left_{st}", W_, f"m7f_ship_left_t{st}", 20, visible=False)
    sprite(f"right_{st}", W_, f"m7f_ship_right_t{st}", 20, visible=False)
sprite("smoke", W_, "m7_smoke_column_spritesheet", 30, pos=(BREAK_X - 10, -5), visible=False, hframes=8)
sprite("fire", W_, "m7_break_fire_spritesheet", 35, pos=(BREAK_X - 6, 7), visible=False, hframes=6)
sprite("column", W_, "m9_mag_column_spritesheet", 40, pos=(BREAK_X - 20, -6), visible=False, hframes=18)
sprite("sea", W_, "m7f_sea", 50)
for k, x in enumerate((BREAK_X - 14, BREAK_X - 4, BREAK_X + 6)):
    sprite(f"oil_{k + 1}", W_, "m7_oil_fire_spritesheet", 55, pos=(x, 17), visible=False, hframes=4)
sprite("shockwave", W_, "m7_shockwave_spritesheet", 55, pos=(BREAK_X - 48, 20), visible=False, hframes=7)
sprite("roof", W_, "m9_roof_spin_spritesheet", 65, visible=False, hframes=4)
sprite("roof_splash", W_, "m7_splash_spritesheet", 60, visible=False, hframes=6)
for n, (piece, _, _) in enumerate(DEBRIS):
    sprite(f"debris_{n + 1}", W_, f"m7_debris_{piece}", 65, visible=False)
    sprite(f"dsplash_{n + 1}", W_, "m7_splash_spritesheet", 60, visible=False, hframes=6)
# outside the shake: the dim, the white flash and the text
rect("dim", ".", 0, 0, 128, 32, "0, 0, 0, 0", 80, visible=False)      # darkens the wreck under the text
rect("flash", ".", 0, 0, 128, 32, "1, 1, 1, 1", 90, visible=False)
group("title", ".", False)
label("text", "title", "CITADEL HIT", "1, 0.509804, 0, 1", -1, 85)
group("value", ".", False)
label("text", "value", "(m9value)", "1, 1, 1, 1", 18, 85,
      extra=('script = ExtResource("4_7twtr")', 'variable_name = "m9value"', "comma_separate = true", "min_digits = 2"))
nodes += ["", '[node name="FinaleAnim" type="AnimationPlayer" parent="."]',
          'editor_description = "Hand-made (2027-01-01): the whole finale, one discrete key per change at 25 FPS. Not touched by the importer or the generator."',
          "libraries = {", '&"": SubResource("lib_m9_final")', "}", 'autoplay = "finale"']

text = ["[gd_scene format=3]", ""] + ext + [""] + anim + ["", '[sub_resource type="AnimationLibrary" id="lib_m9_final"]',
        "_data = {", '&"finale": SubResource("anim_m9_final")', "}"] + nodes + [""]
open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(text))
print(N, "frames", LENGTH, "s,", len(paths), "tracks; roof falls in at", roof_hit, "debris", SPLASH_AT)
