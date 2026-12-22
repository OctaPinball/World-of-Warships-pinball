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
- **An `expire` that a later event replaces** must be longer than that event's timing (safety net
  only); the event removes the slide.
- **Reacting to `slide_X_removed`** (stop a mode, post the next step): first make sure no other
  slide of the same mode is left below it, or remove those in the event that removes slide X.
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
- After such a change, `tools/find_slide_flicker.py` on the next MPF log should report no
  `FLASH` / `BLIP` for the slides involved.
