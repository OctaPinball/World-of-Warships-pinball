extends SceneTree
# Headless runner for the importer (the editor uses import_mpf_yaml.gd instead).
# Loads everything after the first frame, when the MPF autoload exists.
var _done := false
func _process(_delta):
	if _done:
		return true
	_done = true
	var importer = load("res://addons/mpf_design_tools/mpf_yaml_importer.gd").new()
	var only := OS.get_environment("IMPORT_ONLY")
	if only != "":
		importer.only = PackedStringArray(only.split(","))
	importer.run()
	quit(0 if importer.errors.is_empty() else 1)
	return false
