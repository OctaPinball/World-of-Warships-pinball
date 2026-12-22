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

Scenes under `design/` are meant to be hand-edited. The migration importer writes into this
directory and will not overwrite an existing design scene unless explicitly told to.

**The yaml migration** is two steps: `tools/mpf_yaml_import/export_mpf_yaml.py` (venv python;
yaml → `out/design_import.json` + `out/report.txt`, all yaml decisions live in
`mpf_yaml/settings.py`), then `addons/mpf_design_tools/import_mpf_yaml.gd` (File → Run;
JSON → `design/`). Font variants go to `fonts/imported/` — referenced by design scenes, so
versioned, not generated.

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

**GMC renders the whole slide stack** (`mpf_display.gd`): every slide in the stack stays on
screen, sorted by priority, and lower slides are never hidden. mpf-mc was different: slides
defaulted to an opaque black background, so only the top slide was visible. A slide with no
background of its own shows the slides beneath it.

**Godot's `z_index` is global to the canvas**, not per slide: a high-z element of a lower slide
draws over a higher slide. Hence the z bands under Conventions.

**MPFDisplay only listens to MPF's mode `clear` if it has an `initial_slide`**: `mpf_display.gd`
connects `MPF.server.clear` after an early `return` for displays without one. Ours has none,
so stopped modes never removed their slides and widgets. `scripts/display_clear_hook.gd` (a node
next to the display in `slides/dmd_window.tscn`) connects it; keep it unless GMC fixes this.

**A `widget_player` `remove` without `slide:` only looks at the current (top) slide**
(`MPFDisplay.process_widget` → `get_slide(null)`). A widget sitting on a lower slide is not found
and stays. Give every remove the slide its play used
(`tools/mpf_yaml_import/fix_widget_removes.py` did this for the 225 yaml removes; run it again
after adding new ones). A remove whose slide is not on screen only logs a GMC warning.

**Slide hand-overs: one event, play first, then remove bottom-up.** One slide_player event
reaches GMC as one BCP message and is handled within one frame, so nothing flashes inside it.
Between two events there is a ~20–60 ms BCP round trip, and the slide below shows meanwhile:
e.g. an `expire` (GMC's own timer) racing a show event, or `slide_X_removed` → MPF stops the
mode → `clear` comes back later. So put "remove the old" into the same event as "play the new"
(and lengthen the old one's `expire`). Inside the event the yaml order is kept: `remove` re-sorts
the stack immediately (`MPFDisplay.action_remove`), `play` only at the end of the message, so
list the `play` first, then the removes from the covered slides up to the visible one —
otherwise a lower slide becomes active for an instant and posts `slide_…_active` (which can
restart shows). Examples: `config_support_hc.yaml` super transitions, `capture_hurryup.yaml`
`remove_captured_slide`.

**The `animation_player` export** (on `MPFSceneBase`) drives the `created` / `active` /
`inactive` / `removed` animations and the widget_player `action: animation` call. If it is empty,
none of those work.

**`MPFVariable.variable_type` enum order** (`addons/mpf-gmc/classes/const.gd`):
`CURRENT_PLAYER=0`, `EVENT_ARG=1`, `MACHINE_VAR=2`, `SETTING=3`, `PLAYER_1=4` … `PLAYER_4=7`.

## Godot editor pitfalls

**`Script.can_instantiate()` returns false inside the editor for every non-`@tool` script.** The
GMC classes are not `@tool`, so this cannot be used to check whether they loaded. Use
`script.get_instance_base_type() != &""` and `script.get_global_name()` instead.

**`PackedScene.pack(root)`** only saves nodes whose `owner` is the root. After reparenting a node
you must set its owner again.

**`PackedScene.instantiate(PackedScene.GEN_EDIT_STATE_INSTANCE)`** preserves nested sub-scenes as
instances; a plain `instantiate()` flattens them.

## Conventions

- Slide and widget names must match `^[a-z0-9_]+$`. The generator enforces this.
- Spritesheets are horizontal strips. The frame count is derivable:
  `hframes = width of <name>_spritesheet.png / width of <name>.gif`, `vframes = 1`.
- **Frame animations always run at 10 FPS**, no exceptions. The generator creates one
  automatically for any widget that contains a multi-frame `Sprite2D` but has no `AnimationPlayer`
  of its own. Override via metadata on the widget node: `anim_fps`, `anim_name`, `anim_loop`,
  `anim_autoplay`, `anim_hide_at_end`, `no_anim` (the last also works on an individual `Sprite2D`).
- The generator never touches a hand-authored `AnimationPlayer`.
- Style → font mapping, replacing the lost mpf-mc `widget_styles`:
  `big` = `fonts/font_10_b.tres`, `medium` = `fonts/font_8_m.tres`, `small` = `fonts/font_5px.tres`.
- In the yaml (mpf-mc ≥ 0.50, the machine ran 0.54), `loops: -1` — also the default when
  `loops` is missing — loops forever; `loops: 0` and `loops: 1` both play **once**
  (decision 2026-12-22, replacing the earlier "0 = forever").
- A **non-looping** generated frame animation hides the widget's contents when it ends
  (e.g. the HC super gun turns in, then the static gun widget below it shows). Metadata
  `anim_hide_at_end = false` on the widget keeps it on its last frame instead.
- **Z bands:** each slide owns 100 z values. The slide root gets `100 × its place in the stack`
  (set at runtime by `scripts/slide_z_bands.gd`, a node next to the display in
  `slides/dmd_window.tscn`; it reads GMC's slide container, the addon is untouched; the
  design root's own z stays 0), and
  every element adds its z on top (`z_as_relative`). Inside a design scene the **effective**
  z of every element (own + parents') must be **0..99**; the generator warns otherwise.
  Level rule per slide: 0 = bottom / background, the other distinct values 10 apart around
  50 (1 → 50, 3 → 40 50 60, 9 → 10..90), 5 apart above 9 levels (high_caliber: 30..75),
  100 never. Slides that share a widget are levelled together.
  `tools/mpf_yaml_import/normalize_z.py` applies it (the rule: `mpf_yaml/z_levels.py`, also
  used by the yaml export).
- **Slide backgrounds:** every slide migrated from yaml has a black full-screen `ColorRect`
  named `background` as its first child (z 0), replacing mpf-mc's default opaque
  `background_color`. Delete it where a slide should be see-through. The importer adds it to
  new slides; `tools/mpf_yaml_import/add_slide_backgrounds.py` added it to the existing ones.
  Hand-made design scenes (no `metadata/mpf_source` on the root) are not touched.

## Working style

- **The user communicates in Hungarian — reply in Hungarian.** They are not an expert in Godot
  editor tooling, so explain Godot-specific APIs briefly and comment generated code generously.
- Do not guess at the GMC or MPF API. The installed GMC source is under `addons/mpf-gmc/` and MPF
  is in the venv. Read them instead of working from memory.
- `logs/` and `.godot/` are not version-controlled.
