extends SceneTree
# Headless runner for the animation importer (the editor uses import_mpf_animations.gd).
# Loads everything after the first frame, when the MPF autoload exists.
var _done := false
func _process(_delta):
	if _done:
		return true
	_done = true
	var importer = load("res://addons/mpf_design_tools/mpf_animation_importer.gd").new()
	importer.run()
	quit(0 if importer.errors.is_empty() else 1)
	return false
