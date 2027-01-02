# Writes design/m1_charge.tscn and design/m1_final.tscn: mode_1 (REPAIR PARTY) shot made, idea 1A
# "Karelharito csapat" (storyboard 2027-01-01, layout B, 6 s finale). Hand-made design scenes:
# root MPFSlide, black background, Sprite2D layers at 0,0 (art/m1_*.aseprite, exported with
# tools/art/export_art.py), one autoplay AnimationPlayer with ONE discrete key per change at 25 FPS,
# whole pixels. The scene writer is the one of build_m5.py (mode_5), plus an outlined LabelSettings.
#   python build_m1.py <repo>
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m1_draw import (HIT, LAMP, FIRES, WHITE, K, G_L, G_D, RED, RED_D, RED_B, GREEN, GREEN_D, AMBER)

REPO = sys.argv[1]
DT = 0.05     # v3 (2027-01-01, the user: 'nagyon gyors minden'): 20 FPS steps, everything 1.25x slower


class Col(tuple): pass          # RGB 0..255 + alpha 0..1 -> Color
class V(tuple): pass            # Vector2


def gd(v):
    if isinstance(v, Col): return f"Color({v[0] / 255:.6g}, {v[1] / 255:.6g}, {v[2] / 255:.6g}, {v[3]:g})"
    if isinstance(v, V): return f"Vector2({v[0]}, {v[1]})"
    if isinstance(v, bool): return "true" if v else "false"
    if isinstance(v, int): return str(v)
    return f"{v:.1f}"


def col(c, a=1): return Col(tuple(c[:3]) + (a,))


class Scene:
    def __init__(self, name):
        self.name, self.ext, self.ids, self.nodes, self.subs = name, [], {}, [], []

    def res(self, typ, path):
        if path not in self.ids:
            rid = f"{len(self.ext) + 1}_{os.path.splitext(os.path.basename(path))[0]}"
            self.ext.append(f'[ext_resource type="{typ}" path="res://{path}" id="{rid}"]')
            self.ids[path] = rid
        return f'ExtResource("{self.ids[path]}")'

    def outline_settings(self):
        if "ls_outline" not in self.ids:
            font = self.res("FontFile", "fonts/Quadrit.ttf")
            self.subs += ['[sub_resource type="LabelSettings" id="ls_outline"]', "line_spacing = 1.0",
                          f"font = {font}", "font_size = 10", "outline_size = 2", "outline_color = Color(0, 0, 0, 1)", ""]
            self.ids["ls_outline"] = True
        return 'SubResource("ls_outline")'

    def node(self, name, typ, parent, *props):
        head = f'[node name="{name}" type="{typ}"' + (f' parent="{parent}"]' if parent is not None else "]")
        self.nodes += ["", head] + [p for p in props if p]

    def group(self, name, parent, desc=None, visible=True, z=None):
        self.node(name, "Node2D", parent, None if visible else "visible = false",
                  f"z_index = {z}" if z is not None else None,
                  f'editor_description = "{desc}"' if desc else None)

    def sprite(self, name, parent, img, z=None, visible=True, hframes=0, pos=None, mod=None):
        tex = self.res("Texture2D", f"images/{img}.png")
        self.node(name, "Sprite2D", parent, None if visible else "visible = false",
                  f"z_index = {z}" if z is not None else None,
                  f"self_modulate = {gd(col(mod))}" if mod else None,
                  f"position = Vector2({pos[0]}, {pos[1]})" if pos else None,
                  f"texture = {tex}", "centered = false",
                  f"hframes = {hframes}" if hframes else None, "metadata/no_anim = true" if hframes else None)

    def rect(self, name, parent, x, y, w, h, c, visible=True, z=None):
        self.node(name, "ColorRect", parent, None if visible else "visible = false",
                  f"z_index = {z}" if z is not None else None, "layout_mode = 0",
                  f"offset_left = {x}.0", f"offset_top = {y}.0", f"offset_right = {x + w}.0",
                  f"offset_bottom = {y + h}.0", "mouse_filter = 2",
                  f"color = Color({c[0] / 255:.6g}, {c[1] / 255:.6g}, {c[2] / 255:.6g}, 1)")

    def label(self, name, parent, x, y, w, h, text, c, align=0, z=None, variable=None, alpha=1,
              outline=False, font="font_10_b"):
        # Labels stay visible and appear / blink by their alpha: making a font_10_b label visible
        # mid-animation stalled the GMC window 150-300 ms in vpin (mode_6 finding).
        ls = self.outline_settings() if outline else self.res("LabelSettings", f"fonts/{font}.tres")
        props = [f"z_index = {z}" if z is not None else None, f"self_modulate = {gd(col(c, alpha))}",
                 "layout_mode = 0", f"offset_left = {x}.0", f"offset_top = {y}.0",
                 f"offset_right = {x + w}.0", f"offset_bottom = {y + h}.0", f'text = "{text}"',
                 f"label_settings = {ls}", f"horizontal_alignment = {align}" if align else None]
        if variable:
            props += [f"script = {self.res('Script', 'addons/mpf-gmc/classes/mpf_variable.gd')}",
                      f'variable_name = "{variable}"', "comma_separate = true", "min_digits = 2"]
        self.node(name, "Label", parent, *props)

    def conditional(self, name, parent, variable, desc):
        self.node(name, "Control", parent, "layout_mode = 0", "offset_right = 128.0", "offset_bottom = 32.0",
                  "mouse_filter = 2", f"script = {self.res('Script', 'addons/mpf-gmc/classes/mpf_conditional_children.gd')}",
                  f'variable_name = "{variable}"', f'editor_description = "{desc}"')

    def write(self, out, desc, n, tracks, player, anim):
        length = n * DT
        a = [f'[sub_resource type="Animation" id="anim_{self.name}"]', f"length = {length:.2f}"]
        for i, (path, fn) in enumerate(tracks):
            times, vals, last = [], [], object()
            for k in range(n):
                v = fn(k)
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
                'editor_description = "Hand-made (2027-01-01, written by build_m1.py), not touched by the importer or the generator. One discrete key per change at 20 FPS (0.05 s steps), whole-pixel values."',
                "libraries = {", f'&"": SubResource("lib_{self.name}")', "}", f'autoplay = "{anim}"']
        text = ["[gd_scene format=3]", ""] + self.ext + [""] + self.subs + a + [
            "", f'[sub_resource type="AnimationLibrary" id="lib_{self.name}"]', "_data = {",
            f'&"{anim}": SubResource("anim_{self.name}")', "}"] + root + self.nodes + tail + [""]
        open(out, "w", encoding="utf-8", newline="\n").write("\n".join(text))
        print(out, n, "frames", f"{length:.2f} s", len(tracks), "tracks")


def blink(f, f0, on=3, off=3): return f >= f0 and ((f - f0) % (on + off)) < on
def slide_in(g): return [96, 48, 16, -1, 0][min(max(g, 0), 4)]
CAPTION = {1: "LEAK SEALED", 2: "FIRE OUT", 3: "TURRET FIXED"}


# ============================================================== shared pieces
# v3 impact (frames of DT): the shell streaks in over SHELL_N frames, 1 white frame, then the big
# 32x32 blast, 8 frames held BLAST_HOLD frames each, with a shake; the hole stays to the end (E0 / ENG0)
SHELL_N, FLASH_F, BLAST0, BLAST_N, BLAST_HOLD = 6, 6, 7, 8, 2
IMPACT_N = BLAST0 + BLAST_N * BLAST_HOLD + 3            # 26 frames = 1.30 s


def impact_nodes(sc, parent, shot):
    hx, hy = HIT[shot]
    sc.sprite("hole", parent, "m1_hole", 20, visible=False, pos=(hx - 8, hy - 8))
    sc.sprite("blast", parent, "m1_blast_spritesheet", 30, visible=False, hframes=BLAST_N, pos=(hx - 16, hy - 16))
    sc.sprite("shell", parent, "m1_shell", 30, pos=(hx - 8, hy - 8))


def impact_tracks(path, shot):
    hx, hy = HIT[shot]
    def shell_pos(f):
        t = (min(f, SHELL_N - 1) + 1) / SHELL_N
        sx, sy = hx + (127 - hx) * (1 - t) + 6 - 6, hy - 10 * (1 - t)
        return V((int(round(sx)) - 8, int(round(sy)) - 8))
    return [(f"{path}/hole:visible", lambda f: f >= BLAST0),
            (f"{path}/blast:visible", lambda f: BLAST0 <= f < BLAST0 + BLAST_N * BLAST_HOLD),
            (f"{path}/blast:frame", lambda f: min(max(f - BLAST0, 0) // BLAST_HOLD, BLAST_N - 1)),
            (f"{path}/shell:visible", lambda f: f < SHELL_N),
            (f"{path}/shell:position", shell_pos)]


def impact_shake(f):
    if f < BLAST0: return V((0, 0))
    k = f - BLAST0; d = [2, -2, 2, -2, 1, -1, 1, -1, 0][min(k, 8)]
    return V((d, -d if k < 4 else 0))


def lamp_nodes(sc, parent):
    sc.sprite("lamp_off", parent, "m1_lamp_off", 15)
    sc.sprite("lamp_red", parent, "m1_lamp_red", 15)
    sc.sprite("lamp_green", parent, "m1_lamp_green", 15, visible=False)


def lamp_tracks(path, fixed_at, e0):
    # red blinking 0.24 s on / 0.24 s off, steady green once fixed (e = frame - e0)
    return [(f"{path}/lamp_red:visible", lambda f: (f - e0) < fixed_at and ((f - e0) % 12) < 6),
            (f"{path}/lamp_off:visible", lambda f: (f - e0) < fixed_at and ((f - e0) % 12) >= 6),
            (f"{path}/lamp_green:visible", lambda f: (f - e0) >= fixed_at)]


def sil_nodes(sc, parent):
    for i in range(1, 5):
        sc.sprite(f"comp_{i}", parent, f"m1_sil_comp_{i}", 20, mod=RED)
    sc.sprite("outline", parent, "m1_sil_outline", 21, mod=G_L)


# ============================================================== m1_charge (shots 1-3)
E0 = IMPACT_N; S0 = E0 + 34; N_CHARGE = S0 + 31   # interior from 1.30 s, the silhouette from 3.00 s, 4.55 s
LEAK_SLAM, WELD0, WELD1, LEAK_FIXED = 9, 11, 28, 28
FIRE_T0 = [6, 10, 16, 22]              # the water reaches fire i; it dies in 8 frames, then steam 7 frames
FIRE_FIXED = 30
HITS = (9, 17, 25)                     # wrench strikes (turret)
TURRET_FIXED = 27


def write_charge():
    sc = Scene("m1_charge")
    # -- impact
    sc.group("impact", ".", "0-1.30 s: the impact on our cruiser (the whole ship on the night sea, as in the finale): the shell streaks in (6 frames), 1 white frame, the big blast (8 frames x 2), +-2 px shake; the hole stays. Where it lands depends on the shot (m1shotmade).")
    sc.sprite("hull", "impact", "m1_hull_side", 10)
    sc.conditional("hits", "impact", "m1shotmade", "MPFConditionalChildren: the hit point of shot 1, 2 or 3 (m1shotmade): waterline, superstructure, turret.")
    for s in (1, 2, 3):
        sc.group(str(s), "impact/hits"); impact_nodes(sc, f"impact/hits/{s}", s)
    sc.rect("flash", ".", 0, 0, 128, 32, WHITE, visible=False, z=90)
    # -- interiors
    sc.group("interior", ".", "0.40-1.76 s: the damage control team: 1 welds the leak, 2 puts out the fire, 3 fixes the turret (m1shotmade).", visible=False)
    sc.conditional("shots", "interior", "m1shotmade", "MPFConditionalChildren: the repair of shot 1, 2 or 3 (m1shotmade).")
    # shot 1: the leak
    p = "interior/shots/1"; sc.group("1", "interior/shots")
    sc.sprite("room", p, "m1_room", 10); sc.sprite("wall", p, "m1_wall", 11); sc.sprite("wall_hole", p, "m1_wall_hole", 12)
    lamp_nodes(sc, p)
    sc.sprite("puddle", p, "m1_puddle_spritesheet", 13, hframes=12)
    sc.sprite("jet", p, "m1_leak_jet_spritesheet", 30, hframes=12)
    sc.sprite("spurt", p, "m1_leak_spurt_spritesheet", 30, visible=False, hframes=12)
    sc.sprite("patch", p, "m1_patch", 20, visible=False)
    sc.sprite("seam", p, "m1_weld_seam_spritesheet", 21, visible=False, hframes=12)
    sc.sprite("sparks", p, "m1_weld_sparks_spritesheet", 31, visible=False, hframes=12)
    sc.sprite("carrier", p, "m1_carrier", 25, pos=(27, 0))
    sc.sprite("crew_stand", p, "m1_crew_stand", 25, visible=False)
    sc.sprite("crew_wave", p, "m1_crew_wave", 25, visible=False)
    sc.sprite("welder_idle", p, "m1_welder_idle", 26, pos=(10, 0))
    sc.sprite("welder", p, "m1_welder", 26, visible=False)
    # shot 2: the fire
    p = "interior/shots/2"; sc.group("2", "interior/shots")
    sc.sprite("room", p, "m1_room", 10); sc.sprite("wall", p, "m1_wall", 11)
    lamp_nodes(sc, p)
    sc.sprite("smoke", p, "m1_ceiling_smoke_spritesheet", 12, hframes=16)
    for i, fx in enumerate(FIRES):
        sc.sprite(f"fire_{i + 1}", p, "m7_break_fire_spritesheet", 20, hframes=6, pos=(fx, 17))
        sc.sprite(f"die_{i + 1}", p, "m1_fire_die_spritesheet", 20, visible=False, hframes=8, pos=(fx, 17))
        sc.sprite(f"steam_{i + 1}", p, "m1_steam_puff_spritesheet", 21, visible=False, hframes=8, pos=(fx, 15))
    sc.sprite("hose_crew", p, "m1_hose_crew", 25)
    sc.sprite("spray", p, "m1_spray_spritesheet", 30, hframes=16)
    # shot 3: the turret, on deck
    p = "interior/shots/3"; sc.group("3", "interior/shots")
    sc.sprite("smoke", p, "m1_turret_smoke_spritesheet", 10, hframes=5)
    sc.sprite("barrels", p, "m1_barrels_droop_spritesheet", 11, hframes=5)
    sc.sprite("turret", p, "m1_turret_side", 12)
    sc.sprite("deck", p, "m1_deck", 12)
    for n in ("m1_mount_lamp_off", "m1_mount_lamp_red", "m1_mount_lamp_green"):
        sc.sprite(n.replace("m1_mount_", ""), p, n, 15, visible=n.endswith("red"))
    sc.sprite("wrench_up", p, "m1_wrench_up", 25)
    sc.sprite("wrench_down", p, "m1_wrench_down", 25, visible=False)
    sc.sprite("deck_crew", p, "m1_deck_crew", 25)
    sc.sprite("deck_crew_wave", p, "m1_deck_crew_wave", 25, visible=False)
    sc.sprite("sparks", p, "m1_sparks_spritesheet", 30, visible=False, hframes=7, pos=(23 - 8, 12 - 8))
    # -- the silhouette (layout B)
    sc.group("status", ".", "1.76-3.00 s: the full-size cons_1 silhouette, 4 compartments stern -> bow: this shot's compartment blinks red, 2 white frames, turns green; at 2.16 s it dims and the caption (top) and the value (bottom) go on it, outlined.", visible=False)
    sc.conditional("sils", "status", "m1shotmade", "MPFConditionalChildren: the compartments and the caption of shot 1, 2 or 3 (m1shotmade).")
    for s in (1, 2, 3):
        p = f"status/sils/{s}"; sc.group(str(s), "status/sils"); sil_nodes(sc, p)
        sc.group("cap", p)
        sc.label("caption", f"{p}/cap", 0, -1, 128, 14, CAPTION[s], GREEN, align=1, z=60, alpha=0, outline=True)
    sc.label("value", "status", 0, 19, 128, 14, "(m1value)", WHITE, align=1, z=60, variable="m1value", alpha=0, outline=True)

    T = []
    T += [("impact:visible", lambda f: f < E0 and f != FLASH_F), ("impact:position", impact_shake),
          ("flash:visible", lambda f: f == FLASH_F)]
    for s in (1, 2, 3): T += impact_tracks(f"impact/hits/{s}", s)
    T += [("interior:visible", lambda f: E0 <= f < S0)]
    e = lambda f: f - E0
    # leak
    p = "interior/shots/1"
    T += lamp_tracks(p, LEAK_FIXED, E0)
    T += [(f"{p}:position", lambda f: V((1, 0)) if e(f) == LEAK_SLAM else V((0, 0))),
          (f"{p}/wall_hole:visible", lambda f: e(f) < LEAK_SLAM),
          (f"{p}/puddle:frame", lambda f: min(11, max(0, e(f)) * 12 // 34)),
          (f"{p}/jet:visible", lambda f: e(f) < LEAK_SLAM),
          (f"{p}/jet:frame", lambda f: max(0, e(f)) % 12),
          (f"{p}/spurt:visible", lambda f: LEAK_SLAM <= e(f) < 20),
          (f"{p}/spurt:frame", lambda f: min(11, max(0, e(f) - LEAK_SLAM))),
          (f"{p}/patch:visible", lambda f: e(f) >= LEAK_SLAM),
          (f"{p}/seam:visible", lambda f: e(f) >= WELD0),
          (f"{p}/seam:frame", lambda f: min(8, max(0, e(f) - WELD0) * 9 // (WELD1 - WELD0)) if e(f) < WELD1
                                          else min(11, 9 + (e(f) - WELD1) // 2)),
          (f"{p}/sparks:visible", lambda f: WELD0 <= e(f) < WELD1 and e(f) % 2 == 0),
          (f"{p}/sparks:frame", lambda f: min(8, max(0, e(f) - WELD0) * 9 // (WELD1 - WELD0))),
          (f"{p}/carrier:visible", lambda f: e(f) < LEAK_SLAM),
          (f"{p}/carrier:position", lambda f: V((max(0, 27 - 3 * max(0, e(f))), 0))),
          (f"{p}/crew_stand:visible", lambda f: LEAK_SLAM <= e(f) < LEAK_FIXED),
          (f"{p}/crew_wave:visible", lambda f: e(f) >= LEAK_FIXED),
          (f"{p}/welder_idle:visible", lambda f: not (WELD0 <= e(f) < WELD1)),
          (f"{p}/welder_idle:position", lambda f: V((10, 0)) if e(f) < WELD0 else V((0, 0))),
          (f"{p}/welder:visible", lambda f: WELD0 <= e(f) < WELD1)]
    # fire
    p = "interior/shots/2"
    T += lamp_tracks(p, FIRE_FIXED, E0)
    T += [(f"{p}/smoke:frame", lambda f: max(0, e(f)) % 12 if e(f) < 24 else min(15, 12 + (e(f) - 24) // 2))]
    for i, t0 in enumerate(FIRE_T0):
        T += [(f"{p}/fire_{i + 1}:visible", lambda f, t0=t0: e(f) < t0),
              (f"{p}/fire_{i + 1}:frame", lambda f, i=i: (max(0, e(f)) + 2 * i) % 6),
              (f"{p}/die_{i + 1}:visible", lambda f, t0=t0: t0 <= e(f) < t0 + 8),
              (f"{p}/die_{i + 1}:frame", lambda f, t0=t0: min(7, max(0, e(f) - t0))),
              (f"{p}/steam_{i + 1}:visible", lambda f, t0=t0: t0 + 8 <= e(f) < t0 + 15),
              (f"{p}/steam_{i + 1}:frame", lambda f, t0=t0: min(7, max(0, e(f) - t0 - 8)))]
    def target(f):
        for i, t0 in enumerate(FIRE_T0):
            if e(f) < t0 + 8: return i
        return 3
    T += [(f"{p}/spray:visible", lambda f: e(f) < FIRE_FIXED),
          (f"{p}/spray:frame", lambda f: target(f) * 4 + max(0, e(f)) % 4)]
    # turret
    p = "interior/shots/3"
    def struck(f): return sum(1 for h in HITS if e(f) >= h)
    T += [(f"{p}:position", lambda f: V((1, 0)) if e(f) in HITS else V((0, 0))),
          (f"{p}/smoke:visible", lambda f: e(f) < 25),
          (f"{p}/smoke:frame", lambda f: max(0, e(f)) % 5),
          (f"{p}/barrels:frame", lambda f: 4 if e(f) == HITS[-1] + 1 else struck(f)),
          (f"{p}/lamp_red:visible", lambda f: e(f) < TURRET_FIXED and (e(f) % 12) < 6),
          (f"{p}/lamp_off:visible", lambda f: e(f) < TURRET_FIXED and (e(f) % 12) >= 6),
          (f"{p}/lamp_green:visible", lambda f: e(f) >= TURRET_FIXED),
          (f"{p}/wrench_up:visible", lambda f: not any(0 <= e(f) - h < 2 for h in HITS)),
          (f"{p}/wrench_down:visible", lambda f: any(0 <= e(f) - h < 2 for h in HITS)),
          (f"{p}/deck_crew:visible", lambda f: e(f) < TURRET_FIXED),
          (f"{p}/deck_crew_wave:visible", lambda f: e(f) >= TURRET_FIXED),
          (f"{p}/sparks:visible", lambda f: any(0 <= e(f) - h < 3 for h in HITS)),
          (f"{p}/sparks:frame", lambda f: next((e(f) - h for h in HITS if 0 <= e(f) - h < 3), 0))]
    # the silhouette
    T += [("status:visible", lambda f: f >= S0)]
    s_ = lambda f: f - S0
    for s in (1, 2, 3):
        p = f"status/sils/{s}"
        for i in range(4):
            def comp(f, i=i, s=s):
                g = s_(f); dim = g >= 10
                if i < s - 1: return col(GREEN_D if dim else GREEN)
                if i > s - 1: return col(RED_D if dim else RED)
                if g < 6: return col(RED_B if (max(g, 0) // 2) % 2 == 0 else RED_D)
                if g < 8: return col(WHITE)
                return col(GREEN_D if dim else GREEN)
            T.append((f"{p}/comp_{i + 1}:self_modulate", comp))
        T += [(f"{p}/outline:self_modulate", lambda f: col(G_D if s_(f) >= 10 else G_L)),
              (f"{p}/cap:position", lambda f: V((slide_in(s_(f) - 10), 0))),
              (f"{p}/cap/caption:self_modulate", lambda f: col(WHITE if s_(f) - 10 < 2 else GREEN, 1 if s_(f) >= 10 else 0))]
    T += [("status/value:self_modulate", lambda f: col(WHITE, 1 if blink(s_(f), 15) else 0))]
    sc.write(os.path.join(REPO, "design", "m1_charge.tscn"),
             "mode_1 shot made, shots 1-3 (hand-made 2027-01-01, idea 1A): impact on our cruiser (1.30 s), the damage control team (1.70 s: 1 leak + welding, 2 fire + hoses, 3 turret on deck; m1shotmade picks the branch), the full-size cons_1 silhouette with 4 compartments, this one turning green, then LEAK SEALED / FIRE OUT / TURRET FIXED + m1value on the dimmed silhouette (1.55 s). Art: art/m1_*.aseprite. Timing: ChargeAnim, written by build_m1.py, 4.55 s.",
             N_CHARGE, T, "ChargeAnim", "charge")


# ============================================================== m1_final (shot 4), 6.0 s
ENG0 = IMPACT_N; SIL0 = ENG0 + 40; SEA0 = SIL0 + 25; REST0 = SEA0 + 35; N_FINAL = REST0 + 34   # 160 frames, 8.0 s
WHEEL_STEPS, LEVER, ENGINE_GREEN = (8, 12, 16), 20, 30
CR_W, CR_STOP, CR_Y = 94, 62 - 94, 10


def engine_k(e):
    if e < LEVER: return 0
    t = e - LEVER            # 1 step every 4, 3, 2, then 1 frame: the engine speeds up
    return (t // 4 if t < 8 else 2 + (t - 8) // 3 if t < 14 else 4 + (t - 14) // 2 if t < 20 else 7 + (t - 20)) % 4


def write_final():
    sc = Scene("m1_final")
    sc.group("impact", ".", "0-1.30 s: the last hit, in the 4th compartment at the waterline (the engine room).")
    sc.sprite("hull", "impact", "m1_hull_side", 10)
    sc.group("hit", "impact"); impact_nodes(sc, "impact/hit", 4)
    sc.rect("flash", ".", 0, 0, 128, 32, WHITE, visible=False, z=90)
    sc.group("engine", ".", "0.40-2.00 s: the engine room (mode_5's engine): steam from the broken main, the crewman turns the valve wheel in 3 steps, the chief pulls the start lever, the pistons start and speed up, the lamp turns green.", visible=False)
    p = "engine"
    sc.sprite("room", p, "m1_room", 10); lamp_nodes(sc, p)
    sc.sprite("steam_main", p, "m1_steam_main", 12)
    sc.sprite("wheel", p, "m1_valve_wheel_spritesheet", 13, hframes=5)
    sc.sprite("jet", p, "m1_steam_jet_spritesheet", 30, hframes=5)
    sc.sprite("lever_up", p, "m1_lever_up", 14); sc.sprite("lever_down", p, "m1_lever_down", 14, visible=False)
    sc.sprite("wheel_crew", p, "m1_wheel_crew", 25)
    sc.sprite("chief", p, "m1_chief", 25); sc.sprite("chief_wave", p, "m1_chief_wave", 25, visible=False)
    sc.sprite("engine", p, "m1_engine_bg_spritesheet", 20, hframes=4)
    sc.group("sil", ".", "2.00-3.00 s: the full-size silhouette: the 4th compartment blinks red, white, green; a white sweep runs stern -> bow, then 2 white frames.", visible=False)
    sil_nodes(sc, "sil")
    sc.sprite("sweep", "sil", "m1_sil_sweep_spritesheet", 30, visible=False, hframes=12)
    sc.group("sea", ".", "3.00-6.00 s: our cruiser bursts out of the smoke bank (stern stays off the left edge), the WoWS-style HP bar fills red -> amber -> green (to 4.40 s), then SHIP RESTORED + m1value.", visible=False)
    sc.sprite("water", "sea", "m5_sea", 10)
    sc.group("ship", "sea", z=20)
    sc.sprite("cruiser", "sea/ship", "m1_cruiser", 0)
    sc.sprite("bow_wave", "sea/ship", "m1_bow_wave_spritesheet", 1, hframes=3)
    sc.sprite("smoke", "sea", "m1_smoke_bank_spritesheet", 40, hframes=10)
    sc.group("hp", "sea", "The HP bar: frame, black inside, the fill (width and colour keyed), segment ticks.", z=50)
    sc.label("hp_label", "sea/hp", 1, -2, 12, 10, "HP", G_L, font="font_5px")
    sc.rect("frame", "sea/hp", 13, 1, 114, 6, G_D)
    sc.rect("inside", "sea/hp", 14, 2, 112, 4, K)
    sc.rect("fill", "sea/hp", 14, 2, 25, 4, RED)
    for x in (42, 70, 98): sc.rect(f"tick_{x}", "sea/hp", x, 2, 1, 1, K)
    sc.group("restored", "sea", z=60)
    sc.group("cap", "sea/restored")
    sc.label("caption", "sea/restored/cap", 0, -1, 128, 14, "SHIP RESTORED", GREEN, align=1, alpha=0, outline=True)
    sc.label("value", "sea/restored", 0, 13, 127, 14, "(m1value)", WHITE, align=2, variable="m1value", alpha=0, outline=True)

    T = [("impact:visible", lambda f: f < ENG0 and f != FLASH_F), ("impact:position", impact_shake),
         ("flash:visible", lambda f: f == FLASH_F)] + impact_tracks("impact/hit", 4)
    e = lambda f: f - ENG0
    T += [("engine:visible", lambda f: ENG0 <= f < SIL0),
          ("engine:position", lambda f: V((1, 0)) if e(f) == LEVER else V((0, 0)))]
    T += lamp_tracks("engine", ENGINE_GREEN, ENG0)
    def jet(f):
        x = e(f)
        return (x % 2) if x < 8 else 2 if x < 12 else 3 if x < 16 else 4
    T += [("engine/wheel:frame", lambda f: sum(1 for w in WHEEL_STEPS if e(f) >= w)),
          ("engine/jet:visible", lambda f: e(f) < LEVER),
          ("engine/jet:frame", jet),
          ("engine/lever_up:visible", lambda f: e(f) < LEVER), ("engine/lever_down:visible", lambda f: e(f) >= LEVER),
          ("engine/chief:visible", lambda f: e(f) < ENGINE_GREEN), ("engine/chief_wave:visible", lambda f: e(f) >= ENGINE_GREEN),
          ("engine/engine:frame", lambda f: engine_k(max(0, e(f))))]
    g = lambda f: f - SIL0
    T += [("sil:visible", lambda f: SIL0 <= f < SEA0)]
    for i in range(4):
        def comp(f, i=i):
            x = g(f)
            if 22 <= x < 24: return col(WHITE)
            if i < 3: return col(GREEN)
            if x < 6: return col(RED_B if (max(x, 0) // 2) % 2 == 0 else RED_D)
            if x < 8: return col(WHITE)
            return col(GREEN)
        T.append((f"sil/comp_{i + 1}:self_modulate", comp))
    T += [("sil/outline:self_modulate", lambda f: col(WHITE if 22 <= g(f) < 24 else G_L)),
          ("sil/sweep:visible", lambda f: 10 <= g(f) < 22),
          ("sil/sweep:frame", lambda f: min(11, max(0, g(f) - 10)))]
    h = lambda f: f - SEA0
    def ship_pos(f):
        x = h(f)
        t = min(1.0, max(0, x) / 18.0); ease = 1 - (1 - t) ** 3
        sx = int(round(-CR_W + ease * (CR_STOP + CR_W))) + (1 if 18 <= x < 20 else 0)
        return V((sx, CR_Y + (1 if (f // 6) % 2 else 0)))
    def frac(f): return 0.22 + 0.78 * min(1.0, max(0.0, (h(f) - 4) / 21.0))
    def fill_col(f):
        if 25 <= h(f) < 27: return col(WHITE)
        v = frac(f); return col(RED if v < 0.34 else AMBER if v < 0.67 else GREEN)
    r = lambda f: f - REST0
    T += [("sea:visible", lambda f: f >= SEA0),
          ("sea/ship:position", ship_pos),
          ("sea/ship/bow_wave:frame", lambda f: (f // 2) % 3),
          ("sea/smoke:visible", lambda f: h(f) < 50),
          ("sea/smoke:frame", lambda f: min(9, max(0, h(f)) // 5)),
          ("sea/hp:visible", lambda f: f < REST0),
          ("sea/hp/fill:offset_right", lambda f: float(14 + int(round(112 * frac(f))))),
          ("sea/hp/fill:color", fill_col),
          ("sea/restored/cap:position", lambda f: V((slide_in(r(f)), 0))),
          ("sea/restored/cap/caption:self_modulate", lambda f: col(WHITE if r(f) < 2 else GREEN, 1 if r(f) >= 0 else 0)),
          ("sea/restored/value:self_modulate", lambda f: col(WHITE, 1 if blink(r(f), 5) else 0))]
    sc.write(os.path.join(REPO, "design", "m1_final.tscn"),
             "mode_1 shot made, shot 4 (hand-made 2027-01-01, idea 1A, 8.0 s): the last hit (1.30 s), the engine room repair (2.00 s), the last compartment turns green + white sweep on the full silhouette (1.25 s), our cruiser bursts out of the smoke while the HP bar fills (1.75 s), SHIP RESTORED + m1value (1.70 s). COMPLETED comes from the 8 s mode_finish_m1 timer (mode_manager.yaml / mode_timer.yaml). Art: art/m1_*.aseprite. Timing: FinalAnim, written by build_m1.py.",
             N_FINAL, T, "FinalAnim", "final")


if __name__ == "__main__":
    write_charge()
    write_final()
