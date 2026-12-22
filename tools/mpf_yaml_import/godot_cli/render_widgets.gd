extends SceneTree
# Renders every widget of a design scene separately (slide content + that one widget)
# into PNGs, for a visual check without opening the editor.
var _state := 0
var _vp: SubViewport
var _root: Node
var _widgets: Array = []
var _i := -1
var _wait := 0
var _out: String
func _process(_delta):
	if _state == 0:
		_state = 1
		_out = OS.get_environment("RENDER_OUT")
		_vp = SubViewport.new()
		_vp.size = Vector2i(128, 32)
		_vp.transparent_bg = false
		_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		get_root().add_child(_vp)
		var bg := ColorRect.new(); bg.color = Color(0.15, 0.15, 0.15); bg.size = Vector2(128, 32); bg.z_index = -4000
		_vp.add_child(bg)
		_root = load(OS.get_environment("RENDER_SCENE")).instantiate()
		# MPFVariable labels clear their text when they enter the tree (until MPF sends a
		# value). Keep the placeholder text, so the layout can be checked.
		for n in _all(_root):
			if "initialize_empty" in n:
				n.initialize_empty = false
		_vp.add_child(_root)
		for c in _root.get_children():
			if c.get_script() and c.get_script().resource_path.ends_with("mpf_widget.gd"):
				_widgets.append(c)
		return false
	if _wait > 0:
		_wait -= 1
		return false
	if _i >= 0:
		var img := _vp.get_texture().get_image()
		img.resize(512, 128, Image.INTERPOLATE_NEAREST)
		var name := "content" if _i >= _widgets.size() else String(_widgets[_i].name)
		img.save_png("%s/%s__%s.png" % [_out, _root.name, name])
	_i += 1
	if _i > _widgets.size():
		quit()
		return true
	for j in _widgets.size():
		_widgets[j].visible = (j == _i)
	_wait = 3
	return false

func _all(node: Node) -> Array:
	var result := [node]
	for c in node.get_children():
		result.append_array(_all(c))
	return result
