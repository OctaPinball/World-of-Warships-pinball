extends SceneTree
# Headless runner for the scene generator (the editor uses
# addons/mpf_design_tools/generate_all_mpf_scenes.gd instead). The generator script is
# loaded after the first frame, when the MPF autoload the GMC classes need exists.
var _done := false
func _process(_delta):
	if _done:
		return true
	_done = true
	var generator = load("res://addons/mpf_design_tools/mpf_scene_generator.gd").new()
	var ok: bool = generator.generate_all()
	quit(0 if ok else 1)
	return false
