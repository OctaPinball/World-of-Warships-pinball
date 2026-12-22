---
paths:
  - "design/**/*.tscn"
  - "addons/mpf_design_tools/**"
---

# Editing design scenes or the generator

The full rules are in CLAUDE.md ("The design → generated pipeline", Conventions) and
`docs/gmc-slide-stacking.md`; these are the checks to run afterwards.

- **Names are the link to the yaml.** The design FILE name is the slide name; a widget's NODE
  name (a direct `MPFWidget` child of the slide) is the widget name, used unchanged when it is
  already `^[a-z0-9_]+$`. Renaming a node or file, adding a widget, or changing how the
  generator derives names can silently break a `widget_player` / `slide_player` / show.
- **After such a change:** run the generator (headless: `tools/mpf_yaml_import/godot_cli/README.md`),
  then `E:\MPF\wows\venv\mpf\Scripts\python.exe tools/check_player_names.py`. It must report
  `0 unknown name(s)`; otherwise it lists each missing name and the yaml file asking for it.
  A widget the yaml plays or removes must be an `MPFWidget`, not a plain node on the slide
  (the old `hc_score` Label was such a case).
- The generator must finish with 0 errors. Its z-band warnings mean an effective z outside
  0..99 (see the Z bands convention).
