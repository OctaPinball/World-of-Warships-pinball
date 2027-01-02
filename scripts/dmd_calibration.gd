extends Control
## DMD calibration (2026-12-28): compare output curves and test pictures by eye on the real panel.
##
## Lives in slides/dmd_window.tscn as a 128 x 32 Control scaled 2x (like the `default` display),
## so its children use DMD pixel coordinates. It builds its children itself:
##   - Curve:   full-screen ColorRect (z 4096) with scripts/dmd_output_curve.gdshader. It reads
##              the finished picture and changes what GMC captures and sends to the PIN2DMD.
##              Hidden while the curve is "unchanged" (preset 0 unless default_curve says
##              otherwise), so by default nothing changes.
##   - Picture: a test picture over the game (z 4095), from tools/dmd_calibration/pictures/*.png
##              (made by tools/dmd_calibration/make_pictures.py; read straight from disk, the
##              folder has a .gdignore so Godot does not import them).
##   - Label:   "C<curve> P<picture>" for 2 s after every change (also printed to stdout).
##
## Controls (in the GMC window; these keys are not mapped in config_keys.yaml):
##   F5 / F6  next / previous curve        F7 / F8  next / previous picture
##   F9       picture off (back to the game)
## (No MPF events: MPF does not pass an event posted over BCP, e.g. `vpin.py trigger`, back to GMC.)

## The curve used at start. Set it to the preset chosen on the panel.
@export var default_curve := 7  # C7, chosen on the panel 2026-12-28

# [lift, saturation]: out = in ^ (1 / lift), then saturation around grey (see the shader).
const CURVES := [
	[1.0, 1.0],   # C0 unchanged (what MPF's gamma ~2.5 table gets today)
	[1.25, 1.0],  # C1 panel gamma ~2.0
	[1.5, 1.0],   # C2 panel gamma ~1.7
	[1.8, 1.0],   # C3 panel gamma ~1.4
	[2.5, 1.0],   # C4 panel ~linear
	[1.5, 1.3],   # C5 = C2 + more saturation
	[1.8, 1.3],   # C6 = C3 + more saturation
	[0.8, 1.0],   # C7 darker than today (panel gamma ~3.1) — the user's pick on 2026-12-28
	# Added after C7 won: further in the darker direction.
	[0.7, 1.0],   # C8 panel gamma ~3.6
	[0.6, 1.0],   # C9 panel gamma ~4.2
	[0.8, 1.3],   # C10 = C7 + more saturation
	[0.7, 1.3],   # C11 = C8 + more saturation
]
const PICTURE_DIR := "res://tools/dmd_calibration/pictures"
const SHADER := preload("res://scripts/dmd_output_curve.gdshader")
const LABEL_SETTINGS := preload("res://fonts/font_5px.tres")

var _curve := 0
var _picture := -1            # -1 = no picture (the game shows)
var _pictures: Array[ImageTexture] = []
var _picture_names: PackedStringArray = []

var _curve_rect: ColorRect
var _material: ShaderMaterial
var _picture_rect: TextureRect
var _label_box: ColorRect
var _label: Label
var _label_timer: Timer


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST

	_picture_rect = TextureRect.new()
	_picture_rect.size = Vector2(128, 32)
	_picture_rect.stretch_mode = TextureRect.STRETCH_SCALE
	_picture_rect.z_index = 4095
	_picture_rect.visible = false
	_picture_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_picture_rect)

	_label_box = ColorRect.new()
	_label_box.color = Color.BLACK
	_label_box.position = Vector2(0, 0)
	_label_box.size = Vector2(33, 7)
	_label_box.z_index = 4095
	_label_box.visible = false
	add_child(_label_box)
	_label = Label.new()
	_label.label_settings = LABEL_SETTINGS
	_label.position = Vector2(1, -1)
	_label_box.add_child(_label)
	_label_timer = Timer.new()
	_label_timer.one_shot = true
	_label_timer.wait_time = 2.0
	_label_timer.timeout.connect(func(): _label_box.visible = false)
	add_child(_label_timer)

	# Covers the whole window (this Control is 128 x 32 scaled 2x, like the window).
	_curve_rect = ColorRect.new()
	_curve_rect.size = Vector2(128, 32)
	_curve_rect.z_index = 4096
	_curve_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_material = ShaderMaterial.new()
	_material.shader = SHADER
	_curve_rect.material = _material
	add_child(_curve_rect)

	_load_pictures()
	_set_curve(clampi(default_curve, 0, CURVES.size() - 1), false)


func _input(event: InputEvent) -> void:
	if not (event is InputEventKey) or not event.pressed or event.echo:
		return
	match event.keycode:
		KEY_F5: _set_curve(_curve + 1)
		KEY_F6: _set_curve(_curve - 1)
		KEY_F7: _set_picture(_picture + 1)
		KEY_F8: _set_picture(_picture - 1)
		KEY_F9: _set_picture(-1)
		_: return
	get_viewport().set_input_as_handled()


func _load_pictures() -> void:
	var dir := DirAccess.open(PICTURE_DIR)
	if dir == null:
		return
	var names := Array(dir.get_files()).filter(func(f): return f.get_extension() == "png")
	names.sort()
	for n in names:
		var img := Image.load_from_file(ProjectSettings.globalize_path(PICTURE_DIR.path_join(n)))
		if img:
			_pictures.append(ImageTexture.create_from_image(img))
			_picture_names.append(n.get_basename())


func _set_curve(index: int, show_label := true) -> void:
	_curve = posmod(index, CURVES.size())
	var lift: float = CURVES[_curve][0]
	var sat: float = CURVES[_curve][1]
	_material.set_shader_parameter("lift", lift)
	_material.set_shader_parameter("saturation", sat)
	# An unchanged curve costs nothing and cannot alter the picture: hide the rect.
	_curve_rect.visible = not (is_equal_approx(lift, 1.0) and is_equal_approx(sat, 1.0))
	print("[dmd_calibration] curve C%d lift %.2f saturation %.2f" % [_curve, lift, sat])
	if show_label:
		_show_label()


func _set_picture(index: int) -> void:
	if _pictures.is_empty():
		_picture = -1
	elif index < -1:
		_picture = _pictures.size() - 1
	elif index >= _pictures.size():
		_picture = -1
	else:
		_picture = index
	_picture_rect.visible = _picture >= 0
	if _picture >= 0:
		_picture_rect.texture = _pictures[_picture]
		print("[dmd_calibration] picture P%d %s" % [_picture + 1, _picture_names[_picture]])
	else:
		print("[dmd_calibration] picture off")
	_show_label()


func _show_label() -> void:
	_label.text = "C%d P%s" % [_curve, str(_picture + 1) if _picture >= 0 else "-"]
	_label_box.visible = true
	_label_timer.start()
