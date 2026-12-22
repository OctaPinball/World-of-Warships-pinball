@tool
extends EditorScript

## Runner for the mpf-mc animation importer (migration phase 2).
##
## 1. Export the animations first (in a terminal, from the project folder):
##        E:\MPF\wows\venv\mpf\Scripts\python.exe tools\mpf_yaml_import\export_mpf_animations.py
##    and read tools/mpf_yaml_import/out/animations_report.txt.
## 2. Open this file in Godot's Script editor, then File > Run (Ctrl+Shift+X).
##    Results are printed to the Output panel at the bottom of the editor.
## 3. Run generate_all_mpf_scenes.gd.
## Safe to run again: it rebuilds only the players / bindings it made itself.

const Importer := preload("res://addons/mpf_design_tools/mpf_animation_importer.gd")


func _run() -> void:
	# The importer rewrites design scenes, so save open edits first.
	EditorInterface.save_all_scenes()
	Importer.new().run()
	EditorInterface.get_resource_filesystem().scan()
