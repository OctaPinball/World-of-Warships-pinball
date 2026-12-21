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

# Frame animations always run at 10 FPS. The yaml fps is only checked.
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
    # The mode_7 torpedo widgets are not added by any widget_player/show; they belong
    # to the single mode_7_shot_made design scene (decision 2026-12-21).
    "m7_torpedo_1": "mode_7_shot_made",
    "m7_torpedo_2": "mode_7_shot_made",
    "m7_torpedo_3": "mode_7_shot_made",
    "m7_foreground": "mode_7_shot_made",
}

# Keys that make no sense in Godot and are dropped silently.
IGNORED_ELEMENT_KEYS = {"round_anchor_x", "round_anchor_y"}

# Section entries that are MPF directives, not slides or widgets.
DIRECTIVE_KEYS = {"_overwrite"}
