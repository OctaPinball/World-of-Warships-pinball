"""Fixed settings and the user's decisions for the yaml -> design scene import.

Everything that is a *decision* (not something derivable from the yaml) lives here,
so it can be reviewed in one place. The canonical plan is the Claude Doc linked
from CLAUDE.md ("MPF yaml -> Godot design scene migráció").
"""

import os

# --- Paths --------------------------------------------------------------------

# tools/mpf_yaml_import/mpf_yaml/settings.py -> project root is three levels up.
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))

# MPF's own python package (the venv has no pyyaml, we use MPF's YAML loader).
MPF_SITE_PACKAGES = r"E:\MPF\wows\venv\mpf\Lib\site-packages"

OUT_DIR = os.path.join(PROJECT_ROOT, "tools", "mpf_yaml_import", "out")
JSON_FILE = "design_import.json"
REPORT_FILE = "report.txt"

# Where the yaml lives (project relative). Folders whose name contains one of the
# SKIP_DIR_MARKERS are ignored (the old "legacy[not used]" configs).
CONFIG_DIRS = ["config", "modes"]
SHOW_DIRS = ["shows"]
SKIP_DIR_MARKERS = ["legacy"]

IMAGE_DIR = "images"
DESIGN_DIR = "design"
SHARED_WIDGET_DIR = "design/shared"
# LabelSettings for style + font_size / bold combinations. Design scenes reference
# them, so this is NOT a build artifact (not "_generated", kept in git).
GENERATED_FONT_DIR = "fonts/imported"

# --- Display ------------------------------------------------------------------

W = 128
H = 32

# --- Fonts --------------------------------------------------------------------

# Style -> LabelSettings. The mpf-mc widget_styles are lost, this is the only source.
STYLE_FONTS = {
    "big": "res://fonts/font_10_b.tres",
    "medium": "res://fonts/font_8_m.tres",
    "small": "res://fonts/font_5px.tres",
}
# Font size of each base LabelSettings (read from the .tres files). Used to decide
# whether a yaml font_size actually differs from the style's own size.
STYLE_FONT_SIZES = {"big": 10, "medium": 8, "small": 10}

# A text element with no `style` gets this style, with its own font_size if it has one
# (decision 2026-12-21).
FALLBACK_STYLE = "medium"

# --- Animation ----------------------------------------------------------------

# Frame animations run at 10 FPS, unless the yaml element gives another fps: then that one
# (decision 2026-12-22, replacing "always 10": the shows are timed for the yaml fps).
# The widget gets metadata anim_fps (tools/mpf_yaml_import/apply_yaml_fps.py for existing scenes).
FRAME_FPS = 10

# --- Variables ----------------------------------------------------------------

# Names that are player variables even if no player_vars / variable_player block
# mentions them (built-in MPF player variables; decision 2026-12-21).
BUILTIN_PLAYER_VARS = {"score", "ball", "player_name", "player_num"}

# MPFVariable.variable_type values (addons/mpf-gmc/classes/const.gd).
VAR_CURRENT_PLAYER = 0
VAR_EVENT_ARG = 1
VAR_MACHINE = 2
VAR_PLAYER_1 = 4  # PLAYER_2..4 follow as 5..7

# --- Slide / widget decisions (decision log of the plan) ----------------------

# Several yaml slides combined into one design scene. The design scene gets the key's
# name, which is what the show plays (sh_mode_7_shot_made -> "mode_7_shot_made").
SLIDE_MERGES = {
    "mode_7_shot_made": ["mode_7_shot_made_slide_1", "mode_7_shot_made_slide_2"],
}

# Widgets whose slide cannot be read from widget_player / shows.
# Key: widget name or a prefix ending in "*". Value: slide name.
MANUAL_WIDGET_SLIDES = {
    # 66 not yet wired commander widgets; their c_1 variants already go there.
    "c_2*": "commander_slide",
    "c_3*": "commander_slide",
    "c_4*": "commander_slide",
    "ca_2*": "commander_slide",
    "ca_3*": "commander_slide",
    "ca_4*": "commander_slide",
    # Goes where dmg_con_timer_widget goes.
    "dmg_con_party_countdown": "dmg_con_party_slide",
    # Never added (only removed) - unfinished branch, imported like mb2/mb3_offline.
    "mb1_offline": "hc_super_slide",
    # The mode_7 torpedo widgets were not added by any widget_player/show when imported; they
    # belong to the single mode_7_shot_made design scene (decision 2026-12-21). Wired since
    # 2026-12-22: mode_7.yaml plays them on slide_mode_7_shot_made_created.
    "m7_torpedo_1": "mode_7_shot_made",
    "m7_torpedo_2": "mode_7_shot_made",
    "m7_torpedo_3": "mode_7_shot_made",
    "m7_foreground": "mode_7_shot_made",
}

# Keys that make no sense in Godot and are dropped silently.
IGNORED_ELEMENT_KEYS = {"round_anchor_x", "round_anchor_y"}

# Section entries that are MPF directives, not slides or widgets.
DIRECTIVE_KEYS = {"_overwrite"}


# --- Phase 2: animations (decisions 2026-12-22) ---------------------------------

ANIM_JSON_FILE = "animations_import.json"
ANIM_REPORT_FILE = "animations_report.txt"

# A step without `duration:`. The mpf-mc default is not known (mpf-mc is not installed and
# the user does not remember it); the user asked for a short, pleasant transition.
# Only the value-bar steps (player_* / advance_*_progress) lack a duration.
DEFAULT_STEP_DURATION = 0.3

# mpf-mc (Kivy) easing -> Godot key transition, decision: Godot's own curve, one key per
# step (not baked keys). Godot's ease(x, c): c > 1 eases in (x^c), 0 < c < 1 eases out
# (1 - (1-x)^(1/c)), c < 0 eases in AND out with power -c.
# Expo has no power equivalent; 5 matches it at the midpoint (2^-5 = 0.5^5).
EASING_TRANSITIONS = {
    "linear": 1.0,
    "in_quad": 2.0, "out_quad": 0.5, "in_out_quad": -2.0,
    "in_cubic": 3.0, "out_cubic": 1 / 3, "in_out_cubic": -3.0,
    "in_quart": 4.0, "out_quart": 0.25, "in_out_quart": -4.0,
    "in_quint": 5.0, "out_quint": 0.2, "in_out_quint": -5.0,
    "in_expo": 5.0, "out_expo": 0.2, "in_out_expo": -5.0,
}

# Sizes at which each style's pixel font draws whole pixels (measured 2026-12-22 by rendering
# with smoothing on: no half-lit pixel). Minecraftia (medium) at 8 has 7 px tall digits,
# smallest_pixel-7 (small) at 10 only 5 px, Quadrit (big) at 10 10 px.
# An animated font size below a style's smallest native size is raised to it: the
# super_timer / wizard value pop ended at font_size 7, which Minecraftia draws distorted
# (decision 2026-12-22: end at 8, the size optimised for 7 px tall characters).
NATIVE_FONT_SIZES = {"medium": (8, 16), "big": (10, 20), "small": (10, 20)}

# Animation triggers that are mpf-mc "magic" events -> GMC core animation names
# (MPFSceneBase.CoreAnimation). Any other trigger is an MPF event: the animation is named
# after it and a widget_player `action: animation` entry starts it.
CORE_ANIMATION_TRIGGERS = {
    "add_to_slide": "created",   # widget added to a slide / slide created
    "show_slide": "active",      # slide becomes the top slide
}

# Value bars (decision: a reusable binding node, scripts/mpf_player_value_binding.gd).
# `player_<var>` triggers follow that player variable directly. These events instead move a
# bar by a relative amount each time they are posted; each one is posted by
# `player_<var>{value >= 0}` (modes/mode_wizard/config/mode_wizard.yaml, event_player), and
# the variable starts at the given value (variable_player on mode_mode_wizard_started).
# So the bar is a function of the variable. Decision 2026-12-22: the bar empties COMPLETELY
# between the start value and 0 — it travels `travel` pixels, travel / start per unit. The
# yaml's fixed -4 per hit only fits a start of 4 (16 px bars); m10 starts at 1, and -4 only
# took a quarter of its bar before the square disappeared.
PROGRESS_EVENTS = {   # event -> (player variable, start value, travel in pixels)
    "advance_m1_progress": ("m1_shot_need", 4, 16),
    "advance_m3_progress": ("m3_shot_need", 4, 16),
    "advance_m4_progress": ("m4_shot_need", 4, 16),
    "advance_m5_progress": ("m5_shot_need", 4, 16),
    "advance_m6_progress": ("m6_shot_need", 4, 16),
    "advance_m7_progress": ("m7_shot_need", 4, 16),
    "advance_m8_progress": ("m8_shot_need", 4, 16),
    "advance_m9_progress": ("m9_shot_need", 4, 16),
    "advance_m10_progress": ("m10_shot_need", 1, 16),
}

# Widgets replaced by hand-made design (their migrated yaml animations are not imported any more).
# bomb_*: rebuilt 2026-12-22 as one queued widget, design/bomb_advance_slide.tscn
# (bomb_cargo_widget, scripts/bomb_cargo.gd).
# m7_torpedo_*: the mode_7 status picture, reworked 2026-12-27 (design/mode_7_shot_made.tscn,
# art/m7_launcher_top.aseprite); m7_foreground was dropped then.
HAND_MADE_WIDGETS = {"bomb_1_advance_widget", "bomb_2_advance_widget", "bomb_3_advance_widget",
                     "bomb_advance_widget", "bomb_complete_widget",
                     "m7_torpedo_1", "m7_torpedo_2", "m7_torpedo_3", "m7_foreground"}
