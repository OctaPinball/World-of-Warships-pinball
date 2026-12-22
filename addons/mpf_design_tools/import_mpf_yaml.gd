@tool
extends EditorScript

## Runner for the MPF yaml -> design scene importer.
##
## 1. Export the yaml first (in a terminal, from the project folder):
##        E:\MPF\wows\venv\mpf\Scripts\python.exe tools\mpf_yaml_import\export_mpf_yaml.py
##    and read tools/mpf_yaml_import/out/report.txt.
## 2. Set ONLY / OVERWRITE below if needed.
## 3. Open this file in Godot's Script editor, then File > Run (Ctrl+Shift+X).
##    Results are printed to the Output panel at the bottom of the editor.
## 4. Check the new scenes in design/, then run generate_all_mpf_scenes.gd.

const Importer := preload("res://addons/mpf_design_tools/mpf_yaml_importer.gd")

## Import only these slides (design scene names). Shared widgets they use come along.
## Empty array = import everything. Example: ["capturing_slide", "captured_slide"]
const ONLY: Array[String] = []

## true = replace design scenes / fonts that already exist. Leave it false unless you
## really want to throw away hand edits in design/.
const OVERWRITE := false


func _run() -> void:
	# The importer may append to existing design scenes, so save open edits first.
	EditorInterface.save_all_scenes()

	var importer := Importer.new()
	importer.only = PackedStringArray(ONLY)
	importer.overwrite = OVERWRITE
	importer.run()

	# Re-read the project folder so the FileSystem dock shows the new files.
	EditorInterface.get_resource_filesystem().scan()
