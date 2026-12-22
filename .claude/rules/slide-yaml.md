---
paths:
  - "modes/**/*.yaml"
  - "config/**/*.yaml"
  - "shows/**/*.yaml"
---

# Writing slide_player / widget_player yaml for GMC

Background and the reasons: `docs/gmc-slide-stacking.md`. A flicker to diagnose: the
`slide-flicker` skill.

- **Hand-overs in one event.** When a new slide replaces an old one, play the new slide and
  remove the old one(s) in the **same** `slide_player` event: first the `play`, then the
  `remove`s from the covered slides up to the visible one. Two separate events (an `expire`
  racing a show step, or `slide_X_removed` → mode stop → `clear`) let the slide below flash for
  ~20–60 ms.
- **No slide transitions:** don't add `transition:` (GMC ignores it; the fade the importer
  can build greys the whole DMD halfway, rejected by the user 2026-12-22). If one is ever
  wanted, it needs the later-removal wiring in `docs/gmc-slide-stacking.md` §6.
- **An `expire` that a later event replaces** must be longer than that event's timing (safety net
  only); the event removes the slide.
- **Reacting to `slide_X_removed`** (stop a mode, post the next step): first make sure no other
  slide of the same mode is left below it, or remove those in the event that removes slide X.
- **A widget can only go on a slide that is on the display.** GMC drops it otherwise and logs
  "Unable to add widget ... target slide ... is not on this display". Play it on
  `slide_<slide>_active` (with a condition if it depends on state, e.g.
  `{mode.mode_2.active}`, `{game.num_players > 1}`), or in the same event after the slide's
  play. Prefer the same event for a slide that appears together with its widgets:
  `slide_<slide>_active` is a round trip to MPF, so the slide shows empty for one frame first
  (a black blink on a slide with a black background; status report, 2026-12-22). In one event
  MPF runs slide_player before widget_player. Watch MPF's event order: events posted while one is handled are queued, so a widget
  event posted before the slide's event runs first (mode_2.yaml `sw_bumper_hit`).
  The same warning for a `remove` means the slide was already gone (usually its `expire`):
  give the widget its own `expire` instead of a late remove (capture.yaml).
- **Every widget `remove` names its `slide:`**, the one its `play` used. Without it GMC only
  looks at the top slide. `tools/mpf_yaml_import/fix_widget_removes.py` adds missing ones.
- **Slides of one mode that can be on screen together get different `priority` values**;
  GMC's priority sort is not stable.
- **A slide or widget name in a player or show must exist as a scene** (GMC looks it up by the
  `.tscn` file's basename; a missing one only shows at runtime as "Unknown widget name" in the
  Godot log). After adding or renaming a name, run
  `E:\MPF\wows\venv\mpf\Scripts\python.exe tools/check_player_names.py` (needs the generated
  folders; exit code 1 and a list if anything is missing). Fix the yaml or the design scene,
  never the `_generated` output.
- **Removing a widget whose value bar or animation should finish first** (e.g. a bar that
  shrinks to 0 when its variable hits 0): don't `remove` it in that same event; `play` it with
  `expire: <animation time + a little>` instead — `play` on a widget that is already shown only
  sets an expire timer (GMC `process_action`). Example: `player_m1_shot_need{value == 0 and
  change < 0}` in `modes/mode_wizard/config/mode_wizard.yaml`.
- After such a change, `tools/find_slide_flicker.py` on the next MPF log should report no
  `FLASH` / `BLIP` for the slides involved.
