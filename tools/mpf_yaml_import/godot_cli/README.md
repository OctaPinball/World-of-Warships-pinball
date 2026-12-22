# Godot command-line helpers

Run from the project folder. They load the GMC scripts only after the first frame,
because the GMC classes need the `MPF` autoload, which does not exist yet when a
`-s` script is compiled.

Import without the editor (same as File > Run on `addons/mpf_design_tools/import_mpf_yaml.gd`):

```powershell
$env:IMPORT_ONLY = "capturing_slide,captured_slide"   # empty = everything
& "E:\MPF\wows\godot\Godot_v4.5-stable_win64.exe" --headless --path . -s tools\mpf_yaml_import\godot_cli\run_import.gd
```

Render every widget of a design scene to PNG (slide content + one widget each, 4x):

```powershell
$env:RENDER_SCENE = "res://design/capturing_slide.tscn"
$env:RENDER_OUT = "$PWD\tools\mpf_yaml_import\out"
& "E:\MPF\wows\godot\Godot_v4.5-stable_win64.exe" --path . --rendering-driver opengl3 --windowed --resolution 256x64 -s tools\mpf_yaml_import\godot_cli\render_widgets.gd
```
Rendering needs a window (no `--headless`); it opens and closes by itself.

Run the scene generator without the editor (same as File > Run on
`addons/mpf_design_tools/generate_all_mpf_scenes.gd`):

```powershell
& "E:\MPF\wows\godot\Godot_v4.5-stable_win64.exe" --headless --path . -s tools\mpf_yaml_import\godot_cli\run_generator.gd
```

Import the mpf-mc animations (phase 2) without the editor (same as File > Run on
`addons/mpf_design_tools/import_mpf_animations.gd`). Run `export_mpf_animations.py` first;
afterwards run the generator:

```powershell
& "E:\MPF\wows\godot\Godot_v4.5-stable_win64.exe" --headless --path . -s tools\mpf_yaml_import\godot_cli\run_import_animations.gd
```
