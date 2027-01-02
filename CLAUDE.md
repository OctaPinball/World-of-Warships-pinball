# wows-godot — guide for Claude Code

A World of Warships pinball machine. **MPF 0.80** runs the game logic, **GMC (Godot Media
Controller)** drives the display, on **Godot 4.5**. Active branch: `migrate-to-0.80`.

The project is mid-migration: the old MPF-MC `slides:` / `widgets:` yaml blocks are being
replaced by Godot scenes. The detailed plan lives here, and **you must read it before touching
anything migration-related**: https://claude.ai/artifact/DNu7HDVrFQTmcT9124SzcZ

## Environment

| What | Where |
| --- | --- |
| Godot 4.5 | `E:\MPF\wows\godot\Godot_v4.5-stable_win64.exe` (4.3 and 4.7.2 are also present — **4.5 is the one in use**) |
| MPF 0.80 venv | `E:\MPF\wows\venv\mpf`, python at `E:\MPF\wows\venv\mpf\Scripts\python.exe` |
| Python packages | `requirements.txt` (every version pinned, Python 3.14; a new venv: `python -m venv <dir>`, then `pip install -r requirements.txt`). Keep it machine-independent. After adding or upgrading a package in the venv, update the pins (`pip freeze`). |
| mpf-mc | **NOT installed.** Old MC semantics (widget defaults, `widget_styles`) cannot be verified from source. If such a question comes up, ask the user — do not guess. |

The venv has **no `pyyaml`**. Read the config yaml with MPF's own loader, and note it must be
instantiated — `load` is not a classmethod:

```python
import sys; sys.path.insert(0, r"E:\MPF\wows\venv\mpf\Lib\site-packages")
from mpf.file_interfaces.yaml_interface import YamlInterface
data = YamlInterface().load(path)   # YamlInterface.load(path) raises
```

A `shows/*.yaml` file's root is a **list**, not a dict — any parser must handle both.

## The display

The DMD resolution is **128 × 32**. `slides/dmd_window.tscn` renders it at 2× scale inside a
256 × 64 window. Every position calculation is against the 128 × 32 canvas.

**The real panel is a colour PIN2DMD, and it shows colours differently from a monitor.** GMC
captures the window and sends it to MPF, and MPF's `pin2dmd` platform puts every channel through
a gamma ≈ 2.5 table, keeping 6 bits (`GAMMA_TABLE` in `mpf/platforms/pin2dmd.py`).
- Inputs 0–7 → black, 8–53 → level 1, 54–70 → level 2, 128 → level 11 of 63.
- So colours whose channels are all below ~128 come out dim and nearly the same, e.g. the grey
  planes on the mode_2 day sky.
- Judge colours on the panel, not on screenshots.
- Calibration (2026-12-28): `scripts/dmd_calibration.gd` lives in `dmd_window.tscn`. In the GMC
  window, F5 / F6 step through output curves (`scripts/dmd_output_curve.gdshader` on the
  captured picture) and F7 / F8 / F9 step through the test pictures of
  `tools/dmd_calibration/make_pictures.py`. Its `default_curve` is the curve in use; 0 means
  unchanged.

## The design → generated pipeline

```
design/*.tscn  ──(mpf_design_tools)──>  slides/_generated/  +  widgets/_generated/
```

- **`design/` is the source.** A design scene's root is an `MPFSlide` (the widgets are its
  direct children, so the whole composition can be authored in one scene) or an `MPFWidget`
  (a shared widget, `design/shared/`, named after its file). A slide may *instance* a shared
  widget to compose with it; the instance is dropped from the output, so any per-instance
  override or added child is a generator error.
- **The `_generated` directories are build artifacts** (gitignored). Never edit them by hand and
  never treat them as source. Every run is a full rebuild: the contents are deleted and rewritten.
- Deletion is gated by the `.mpf_generated` marker file. Without it the generator deletes nothing.
- **To run it:** open `addons/mpf_design_tools/generate_all_mpf_scenes.gd` in the Godot editor,
  then **File → Run** (Ctrl+Shift+X). Headless: `tools/mpf_yaml_import/godot_cli/run_generator.gd`
  (see the README there — GMC classes must be loaded after the first frame).
- The generator wraps each widget's contents in an inner `Control` named `_design_layout`. That
  is not cosmetic — see the GMC pitfalls below.

**Hand-drawn art (Aseprite, since 2026-12-23):** `art/*.aseprite` are versioned sources;
`tools/art/export_art.py` (venv python) writes every layer to `images/` under the layer's name
(`<layer>.png`, or `<layer>_spritesheet.png` + `<layer>.gif` when animated), skipping `ref*` / `_*`
layers. It only overwrites images listed in `art/exported.txt`. Scene pieces are drawn on the full
128 × 32 canvas at their final place, so they sit at (0,0) in Godot. Rules for the user:
`art/README.md` (Hungarian). The palette is `art/palette/wows_dmd.gpl`.

**The palette is made for the real panel (2026-12-28), not for a monitor.** Source of truth:
`tools/art/panel_palette.py` (`NEW` = the palette, `OLD_TO_NEW` = the map from the old monitor
palette, which is kept as `art/palette/wows_dmd_v1_monitor.gpl`); running it rewrites the `.gpl`.
Rules learned by eye on the PIN2DMD (curve C7):
- Neighbouring tones must differ about 2× in panel brightness, or they merge. Greys are
  0 / 40 / 110 / 135 / 160 / 200 / 255; below ~16 is black, and 36 / 53 / 71 looked the same.
- A secondary channel below ~100 vanishes (255,37,0 and 255,90,0 were the same red).
- Dark scenes on black read well. Bright, daytime backgrounds could not be saved, so mode_2
  is night only.
- Use colours from the palette. Recolouring tools, for when the palette changes:
  `tools/art/recolour_art.py` (every cel of every `.aseprite`, then re-export) and
  `tools/art/recolour_scenes.py` (`Color` / `Color8` literals in scenes). The panel rules for
  the user are in `art/README.md` ("Színek a valódi panelen").

**Before a new animation job, read `docs/dmd-animation-lessons.md`**: what the shot made rework
taught about process, pace, text, effects and wiring (the user wanted every first version slower,
no score-only slides, no boxes behind text).

Scenes under `design/` are meant to be hand-edited. The migration importer writes into this
directory and will not overwrite an existing design scene unless explicitly told to.

**The yaml migration** is two steps: `tools/mpf_yaml_import/export_mpf_yaml.py` (venv python;
yaml → `out/design_import.json` + `out/report.txt`, all yaml decisions live in
`mpf_yaml/settings.py`), then `addons/mpf_design_tools/import_mpf_yaml.gd` (File → Run;
JSON → `design/`). Font variants go to `fonts/imported/` — referenced by design scenes, so
versioned, not generated.

**The animation migration (phase 2)** is three steps, all safe to re-run:
`tools/mpf_yaml_import/export_mpf_animations.py` (yaml `animations:` blocks, also from the
commented-out `#~` blocks → `out/animations_import.json` + `out/animations_report.txt`; rules in
`mpf_yaml/animations.py`), then `addons/mpf_design_tools/import_mpf_animations.gd` (File → Run, or
`godot_cli/run_import_animations.gd`; JSON → design scenes), then
`tools/mpf_yaml_import/add_animation_players.py --apply` (widget_player entries for event-started
animations). What it builds:
- an `AnimationPlayer` named `MPFAnimations` (metadata `mpf_animations`) on each animated slide /
  widget, set as its `animation_player`: `created` ← `add_to_slide`, `active` ← `show_slide`,
  any other trigger → an animation named after the event, started by
  `widget_player: <event>: <widget>: {action: animation, animation: <event>, slide: ...}`.
  The importer rebuilds only what it made (by that metadata); don't hand-edit these players —
  change the yaml or the rules and re-run, or delete the metadata to take one over by hand.
- `scripts/mpf_player_value_binding.gd` nodes (`ValueBinding_*`) for value bars: a property
  follows a player variable (`value * factor + offset`, short Tween of ONE value, applied in
  whole pixels — tweening size and position separately made a bar's fixed edge flicker).
- An animated font size gives that Label its own LabelSettings copy.
- The generator still adds the frame animation to such a widget, in a second autoplaying player
  named `FrameAnimation` (one AnimationPlayer plays one animation at a time).
Decisions: easing = Godot's key transition curve (approximate, one key per step); a step without
`duration` takes 0.3 s (mpf-mc's default is unknown); a progress bar (`settings.PROGRESS_EVENTS`)
empties completely between its start value and 0, whatever the yaml's fixed step was.

## Sound

MPF 0.80 ignores the mpf-mc `sound_system` / `sounds` sections ("removed in MPF 0.80"); the
old ones are kept commented out in `config/primary/config_sound_music.yaml` (no longer included
by `config.yaml`). Sound setup since 2026-12-22:
- **Buses** = `default_bus_layout.tres` (volumes) + `gmc.cfg [sound_system]` (type, channels):
  `music` (solo), `sfx` (simultaneous 8, **default** — a sound without `bus:` plays here),
  `voice` (sequential), `critical_dmg` (simultaneous 1). `music`, `sfx`, `voice` send to
  `main_mix`, which `critical_dmg` ducks (ducking hits one bus, so this lowers all three).
- **Per-sound bus / volume / ducking** go on the `sound_player` entry or show `sounds:` step
  that plays it (GMC's `MPFSoundAsset` has no volume). GMC ducking `attenuation` is the
  fraction taken away (−13 dB → 0.78), not dB.
- **A stopping mode silences its sounds at once** (GMC clears them by context; mpf-mc's
  `mode_end_action: stop_looping`, which let a loop finish its pass, does not exist in MPF 0.80).
  Music that must outlive a mode is played from a longer-running one: the HC battle music is in
  `modes/game/config/game.yaml`, because MPF stops `hc_multiball` during the HC super.
- GMC finds a sound by file basename under `sounds/` (like slides); a sound name with no file
  is an assert at runtime — `match_sound` / `no_match_sound` are commented out for that reason.

## Testing in the running game (vpin)

`tools/vpin/vpin.py` (venv python, see its README) launches the GMC window + MPF and plays the
virtual machine through MPF's BCP port 5051 (switches, events, waiting for events / modes,
placeholders); the GMC window saves every changed DMD picture with a wall-clock time
(`scripts/dmd_capture.gd`, an autoload that is inert without `-- --dmd-capture=<dir>`). Use it
to check a change in a real game instead of asking the user to play it (the README's
"Checking a change" is the workflow; `sh tools/vpin/run_all.sh` replays every scenario). Never connect to port
5050 to see whether GMC runs: GMC takes that connection as MPF and quits when it closes.

## GMC pitfalls

**GMC looks scenes up by file basename only.** `media.gd` walks `res://slides`, `res://widgets`,
`modes/*/slides|widgets` and GMC's own bundled defaults, building a `<basename> → PackedScene`
dictionary. Two `.tscn` files with the same basename **silently override each other**, so every
slide and widget name must be globally unique.

**`MPFWidget.initialize()` overwrites the root node's `position`** with the widget_player `x`/`y`
values (0,0 by default in MPF 0.80). The design-time position must therefore never live on the
widget root — that is why the generator emits the `_design_layout` wrapper.

**`MPFSlide.process_widget()`** puts widgets into a `_<name>_widgets` container that is added
*after* all slide content, so at runtime a widget always draws above the slide beneath it.

**Slides stack differently from mpf-mc: read `docs/gmc-slide-stacking.md` before touching slide
order, z, backgrounds, widget removes or slide hand-overs.** In short: GMC keeps every slide of
the stack on screen and Godot's `z_index` is global (fixed by z bands and black slide
backgrounds, see Conventions); stopped modes only clear their slides thanks to
`scripts/display_clear_hook.gd` (keep it); a widget `remove` needs `slide:`; a slide hand-over
goes into **one event, play first, then remove bottom-up**, otherwise the slide below flashes.
Slide transitions: GMC has none; a `transition: type: fade` would be built as a fade-in
`created` animation, but it greys the DMD halfway and the user prefers hard cuts — none are
used (doc §6 says how one would have to be wired).
`.claude/rules/slide-yaml.md` (loaded for yaml files) has the yaml rules, the `slide-flicker`
skill the diagnosis recipe, and `tools/find_slide_flicker.py` finds flashes in an MPF log.

**The `animation_player` export** (on `MPFSceneBase`) drives the `created` / `active` /
`inactive` / `removed` animations and the widget_player `action: animation` call. If it is empty,
none of those work.

**`MPFVariable.variable_type` enum order** (`addons/mpf-gmc/classes/const.gd`):
`CURRENT_PLAYER=0`, `EVENT_ARG=1`, `MACHINE_VAR=2`, `SETTING=3`, `PLAYER_1=4` … `PLAYER_4=7`.

## Godot editor pitfalls

**`Script.can_instantiate()` returns false inside the editor for every non-`@tool` script.** The
GMC classes are not `@tool`, so this cannot be used to check whether they loaded. Use
`script.get_instance_base_type() != &""` and `script.get_global_name()` instead.

**Never animate with an `AnimatedTexture`.** It runs on its own clock from the moment the resource
is loaded, not when the slide / widget appears, and all instances of a scene share it (GMC caches
the PackedScene): a `one_shot` one played once and then showed frozen on later uses. Use a
spritesheet `Sprite2D` (hframes) stepped by an autoplaying `AnimationPlayer` — every instance
starts at frame 0. All 16 hand-made slides in `slides/` were rebuilt that way
(`tools/mpf_yaml_import/godot_cli/rebuild_hand_made_slides.gd`, which also restored the
original text image after the 1.5 s animation).

**`PackedScene.pack(root)`** only saves nodes whose `owner` is the root. After reparenting a node
you must set its owner again.

**`PackedScene.instantiate(PackedScene.GEN_EDIT_STATE_INSTANCE)`** preserves nested sub-scenes as
instances; a plain `instantiate()` flattens them.

## Conventions

- Slide and widget names must match `^[a-z0-9_]+$`. The generator enforces this, and uses a
  valid widget node name unchanged (Godot's `to_snake_case()` would turn `mb1_aiming` into
  `mb_1_aiming`; only other names, e.g. PascalCase, are converted). After generating,
  `tools/check_player_names.py` (venv python) lists every slide / widget the yaml players or
  shows ask for that has no scene — otherwise that only shows at runtime as GMC's
  "Unknown widget name".
- Spritesheets are horizontal strips. The frame count is derivable:
  `hframes = width of <name>_spritesheet.png / width of <name>.gif`, `vframes = 1`.
- **Frame animations run at 10 FPS, unless the yaml image element gave another `fps`** — then
  that rate, as widget metadata `anim_fps` (decision 2026-12-22, replacing "always 10": the shows
  were timed for it, e.g. the mode end transitions at 20 / 33 FPS were cut off halfway at 10;
  `tools/mpf_yaml_import/apply_yaml_fps.py` set it on the existing scenes). The generator creates one
  automatically for any widget that contains a multi-frame `Sprite2D` but has no `AnimationPlayer`
  of its own. Override via metadata on the widget node: `anim_fps`, `anim_name`, `anim_loop`,
  `anim_autoplay`, `anim_hide_at_end`, `no_anim` (the last also works on an individual `Sprite2D`).
- The generator never touches a hand-authored `AnimationPlayer`.
- A widget may have its own script extending `MPFWidget` (e.g. `scripts/bomb_cargo.gd`, called
  by widget_player `action: method`). It must find its children with `find_child` or
  `%UniqueName` (the generator moves them into `_design_layout`); metadata
  `layout_aware = true` on the widget tells the generator so and silences its warning.
- **DMD text is never smoothed** (decision 2026-12-22): the pixel fonts in use (Minecraftia,
  Quadrit, pixelmix, smallest_pixel-7) are imported with antialiasing, hinting and subpixel
  positioning off (`fonts/*.ttf.import`), so every font size, also mid-animation, is whole lit
  pixels. A new font gets the same import settings. Native sizes (whole-pixel glyphs, measured):
  Minecraftia / pixelmix 8 and 16 (7 / 14 px digits), Quadrit 10 and 20 (10 / 20 px),
  smallest_pixel-7 10 and 20 (5 / 10 px); other sizes are crisp but distorted. Animated font
  sizes below a style's smallest native size are raised to it (`settings.NATIVE_FONT_SIZES`).
- Style → font mapping, replacing the lost mpf-mc `widget_styles`:
  `big` = `fonts/font_10_b.tres`, `medium` = `fonts/font_8_m.tres`, `small` = `fonts/font_5px.tres`.
- In the yaml (mpf-mc ≥ 0.50, the machine ran 0.54), `loops: -1` — also the default when
  `loops` is missing — loops forever; `loops: 0` and `loops: 1` both play **once**
  (decision 2026-12-22, replacing the earlier "0 = forever").
- A **non-looping** generated frame animation hides the widget's contents when it ends
  (e.g. the HC super gun turns in, then the static gun widget below it shows). Metadata
  `anim_hide_at_end = false` on the widget keeps it on its last frame instead (that is mpf-mc's
  behaviour). Set on the 30 mode end transitions (`end_mode_*_transition`, 2026-12-22): a show
  adds the next picture only after the animation ends (e.g. 36 frames at 33 FPS = 1.09 s, next
  picture at 1.6 s), and hiding uncovered the previous picture in between. Use it wherever a
  one-shot animation hands over to something that a show adds later.
- **Z bands:** each slide owns 100 z values (the slide root's z is set at runtime by
  `scripts/slide_z_bands.gd`; the design root stays 0). Inside a design scene the **effective**
  z of every element (own + parents') must be **0..99**, the generator warns otherwise. Level
  rule per slide: 0 = background, the other values 10 apart around 50, 5 apart above 9 levels,
  100 never (`tools/mpf_yaml_import/normalize_z.py`). Details: `docs/gmc-slide-stacking.md` §2.
- **Slide backgrounds:** every slide migrated from yaml has a black full-screen `ColorRect`
  named `background` as its first child (z 0). Delete it where a slide should be see-through.
  The hand-made slides in `slides/` (mode_N_start, container_*) have one too (2026-12-22):
  their GIFs are transparent, the score showed through. Details: `docs/gmc-slide-stacking.md` §3.

## Working style

- **The user communicates in Hungarian — reply in Hungarian.** They are not an expert in Godot
  editor tooling, so explain Godot-specific APIs briefly and comment generated code generously.
- Do not guess at the GMC or MPF API. The installed GMC source is under `addons/mpf-gmc/` and MPF
  is in the venv. Read them instead of working from memory.
- `logs/` and `.godot/` are not version-controlled.
