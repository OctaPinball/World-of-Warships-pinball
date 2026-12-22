@tool
extends RefCounted

## MPF yaml -> design scene importer (core logic, no editor UI).
##
## Step 2 of the yaml migration. Step 1 is the Python export:
##     E:\MPF\wows\venv\mpf\Scripts\python.exe tools\mpf_yaml_import\export_mpf_yaml.py
## which reads the yaml and writes res://tools/mpf_yaml_import/out/design_import.json.
## Every yaml decision (positions, colors, fonts, which slide a widget belongs to) is
## already made in that JSON. This script only builds Godot nodes from it and saves:
##
##   res://fonts/imported/*.tres         LabelSettings for style + font_size / bold
##   res://design/shared/<widget>.tscn   widgets used on several slides (MPFWidget root)
##   res://design/<slide>.tscn           one design scene per slide (MPFSlide root)
##   existing design scenes              missing widgets are APPENDED, nothing else changes
##
## SAFETY
##   * The import is one-way and one-time: design/ is the source afterwards and may be
##     edited by hand. A design scene that already exists is NEVER overwritten unless
##     `overwrite` is true. (The generator's "delete everything" rule does NOT apply here.)
##   * Appending to an existing design scene only adds widgets that are not there yet;
##     existing nodes are left exactly as they are.
##
## The script never refers to the GMC classes by name (MPFSlide, MPFWidget, MPFVariable):
## they depend on the MPF autoload, so it loads their scripts by path at run time. That
## way the same code also runs from a headless test.

const JSON_PATH := "res://tools/mpf_yaml_import/out/design_import.json"
const JSON_FORMAT := 1

const MPF_SLIDE_SCRIPT := "res://addons/mpf-gmc/classes/mpf_slide.gd"
const MPF_WIDGET_SCRIPT := "res://addons/mpf-gmc/classes/mpf_widget.gd"
const MPF_VARIABLE_SCRIPT := "res://addons/mpf-gmc/classes/mpf_variable.gd"

const DISPLAY_SIZE := Vector2(128, 32)
const FRAME_FPS := 10.0
## How strong FontVariation makes a "bold: true" text (Godot range -2..2).
const BOLD_EMBOLDEN := 0.6

# --- Options (set before calling run()) ---------------------------------------

## Replace design scenes and font files that already exist. Default: skip them.
var overwrite := false
## Import only these slide design scenes (plus the shared widgets they use and the
## existing scenes listed here). Empty: import everything.
var only: PackedStringArray = []

# --- Results ------------------------------------------------------------------

var errors: PackedStringArray = []
var warnings: PackedStringArray = []
var created: PackedStringArray = []
var skipped: PackedStringArray = []

var _slide_script: Script
var _widget_script: Script
var _variable_script: Script
## Shared widget scenes built in this run: path -> PackedScene (so slides can instance
## them before the editor has re-scanned the file system).
var _shared_packed := {}


# --- Public entry point -------------------------------------------------------

func run() -> bool:
	errors.clear()
	warnings.clear()
	created.clear()
	skipped.clear()
	_shared_packed.clear()

	var data := _load_json()
	if data.is_empty():
		return _finish(false)
	if not _load_gmc_scripts():
		return _finish(false)

	var scenes: Array = data.get("scenes", [])
	var shared: Array = data.get("shared_widgets", [])
	var existing: Array = data.get("existing_scene_widgets", [])

	# Which scenes to build. With `only`, shared widgets follow the slides that use them.
	if not only.is_empty():
		scenes = scenes.filter(func(s): return s["name"] in only)
		existing = existing.filter(func(s): return s["name"] in only)
		var needed := {}
		for s in scenes + existing:
			for path in s.get("instances", []):
				needed[path] = true
		shared = shared.filter(func(w): return needed.has(w["path"]) or w["name"] in only)
		for name in only:
			var known := false
			for s in data["scenes"] + data["existing_scene_widgets"] + data["shared_widgets"]:
				known = known or s["name"] == name
			if not known:
				_warn("'%s' (in `only`) is not in the JSON." % name)

	_info("Importing %d slide scene(s), %d shared widget(s), %d existing scene(s) to append to." % [scenes.size(), shared.size(), existing.size()])

	# Order matters: fonts are loaded by labels, shared widgets are instanced by slides.
	for font in data.get("fonts", []):
		_make_font(font)
	for widget_data in shared:
		_make_shared_widget(widget_data)
	for scene_data in scenes:
		_make_slide(scene_data)
	for scene_data in existing:
		_append_to_existing(scene_data)

	_info("Created %d file(s), skipped %d existing file(s)." % [created.size(), skipped.size()])
	return _finish(errors.is_empty())


# --- Setup --------------------------------------------------------------------

func _load_json() -> Dictionary:
	if not FileAccess.file_exists(JSON_PATH):
		_error("%s does not exist. Run the Python export first (see the top of this file)." % JSON_PATH)
		return {}
	var parsed = JSON.parse_string(FileAccess.get_file_as_string(JSON_PATH))
	if not (parsed is Dictionary):
		_error("%s is not valid JSON." % JSON_PATH)
		return {}
	if int(parsed.get("format", 0)) != JSON_FORMAT:
		_error("%s has format %s, this importer reads format %d." % [JSON_PATH, parsed.get("format"), JSON_FORMAT])
		return {}
	var report: Dictionary = parsed.get("report", {})
	if not report.get("errors", {}).is_empty():
		_error("The Python export reported errors. Fix them (see tools/mpf_yaml_import/out/report.txt) and export again.")
		return {}
	return parsed


func _load_gmc_scripts() -> bool:
	_slide_script = load(MPF_SLIDE_SCRIPT)
	_widget_script = load(MPF_WIDGET_SCRIPT)
	_variable_script = load(MPF_VARIABLE_SCRIPT)
	for script in [_slide_script, _widget_script, _variable_script]:
		# A compiled script knows its native base class; a broken one returns "".
		# (Script.can_instantiate() is useless in the editor for non-@tool scripts.)
		if script == null or script.get_instance_base_type() == &"":
			_error("A GMC script is missing or does not compile. Is the mpf-gmc addon installed?")
			return false
	return true


# --- Fonts --------------------------------------------------------------------

func _make_font(spec: Dictionary) -> void:
	var path: String = spec["path"]
	if FileAccess.file_exists(path) and not overwrite:
		skipped.append(path)
		return
	var base := load(spec["base"]) as LabelSettings
	if base == null:
		_error("Font base '%s' is not a LabelSettings resource." % spec["base"])
		return
	# duplicate() copies the settings; the font file itself stays shared (referenced).
	var settings := base.duplicate() as LabelSettings
	settings.font_size = int(spec["font_size"])
	if spec.get("bold", false):
		# Godot has no "bold" switch on a font file; FontVariation draws it thicker.
		var variation := FontVariation.new()
		variation.base_font = base.font
		variation.variation_embolden = BOLD_EMBOLDEN
		settings.font = variation
	_save_resource(settings, path)


# --- Scenes -------------------------------------------------------------------

func _make_shared_widget(data: Dictionary) -> void:
	var path: String = data["path"]
	if FileAccess.file_exists(path) and not overwrite:
		skipped.append(path)
		return
	var widget := _build_widget(data)
	if widget == null:
		return
	var packed := _pack(widget, path)
	widget.free()
	if packed and _save_resource(packed, path):
		_shared_packed[path] = packed


func _make_slide(data: Dictionary) -> void:
	var path: String = data["path"]
	if FileAccess.file_exists(path) and not overwrite:
		skipped.append(path)
		return
	var root: Control = _slide_script.new()
	root.name = data["name"]
	root.size = DISPLAY_SIZE
	root.set_meta(&"mpf_source", ", ".join(data.get("sources", [])))

	# Opaque black background, the very first child (bottom of the slide, z 0).
	# mpf-mc gave every slide background_color 000000ff by default, so a yaml slide always
	# hid the slides below it; GMC draws the whole stack, so the background must be a real
	# node. Delete it in the design scene where the slide should be see-through.
	# (Same node as tools/mpf_yaml_import/add_slide_backgrounds.py; decision 2026-12-22.)
	var background := ColorRect.new()
	background.name = "background"
	background.size = DISPLAY_SIZE
	background.color = Color.BLACK
	background.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(background)

	# Slide content first: at runtime every widget draws above slide content anyway,
	# and the generator warns about content placed after widgets.
	var animated: Array[Sprite2D] = []
	for element in data.get("content", []):
		var node := _build_element(element)
		if node:
			root.add_child(node)
			if node is Sprite2D and node.hframes > 1:
				animated.append(node)
	if not animated.is_empty():
		_add_slide_frame_animation(root, animated, data)

	for widget_data in data.get("widgets", []):
		var widget := _build_widget(widget_data)
		if widget:
			root.add_child(widget)
	for instance_path in data.get("instances", []):
		_add_instance(root, instance_path)

	var packed := _pack(root, path)
	root.free()
	if packed:
		_save_resource(packed, path)


func _append_to_existing(data: Dictionary) -> void:
	var path: String = data["path"]
	var packed := ResourceLoader.load(path, "", ResourceLoader.CACHE_MODE_IGNORE) as PackedScene
	if packed == null:
		_error("%s: could not load the existing design scene." % path)
		return
	# GEN_EDIT_STATE_INSTANCE keeps instanced sub-scenes as instances when packed again.
	var root := packed.instantiate(PackedScene.GEN_EDIT_STATE_INSTANCE)
	# The instantiated root remembers the file it came from. Packing it like that would
	# make the scene "inherit" from itself, so forget it: we save the file anew.
	root.scene_file_path = ""
	var present := {}
	for child in root.get_children():
		present[String(child.name)] = true

	var added := 0
	for widget_data in data.get("widgets", []):
		if present.has(widget_data["name"]):
			continue
		var widget := _build_widget(widget_data)
		if widget:
			root.add_child(widget)
			added += 1
	for instance_path in data.get("instances", []):
		if present.has(instance_path.get_file().get_basename()):
			continue
		if _add_instance(root, instance_path):
			added += 1

	if added == 0:
		_info("%s: nothing to append, every widget is already there." % path)
		root.free()
		skipped.append(path)
		return
	# Keep the scene's UID: saving a new PackedScene would otherwise give it a new one
	# (or none, outside the editor), breaking anything that refers to it by UID.
	var old_uid := ResourceLoader.get_resource_uid(path)
	var new_packed := _pack(root, path)
	root.free()
	if new_packed and _save_resource(new_packed, path):
		if old_uid != ResourceUID.INVALID_ID:
			ResourceSaver.set_uid(path, old_uid)
		_info("%s: appended %d widget(s)." % [path, added])


# --- Nodes --------------------------------------------------------------------

func _build_widget(data: Dictionary) -> Control:
	var widget: Control = _widget_script.new()
	widget.name = data["name"]
	# The generator moves the design placement into "_design_layout"; the widget root
	# itself stays at (0, 0) and covers the display.
	widget.size = DISPLAY_SIZE
	widget.set_meta(&"mpf_source", data.get("source", ""))
	# Read by the generator's automatic frame animation (see mpf_scene_generator.gd).
	for key in data.get("meta", {}):
		widget.set_meta(StringName(key), data["meta"][key])
	if data.has("expire"):
		# Informational: the expire moves to widget_player in the yaml step.
		widget.set_meta(&"mpf_expire", data["expire"])
	for element in data.get("elements", []):
		var node := _build_element(element)
		if node:
			widget.add_child(node)
	return widget


func _build_element(e: Dictionary) -> Node:
	var node: CanvasItem
	match e.get("type"):
		"Sprite2D":
			var sprite := Sprite2D.new()
			sprite.texture = load(e["texture"])
			if sprite.texture == null:
				_error("%s: texture '%s' could not be loaded." % [e["src"], e["texture"]])
				sprite.free()
				return null
			sprite.centered = false  # position is the top-left corner, like the JSON
			sprite.hframes = int(e.get("hframes", 1))
			sprite.position = _vec(e["position"])
			node = sprite
		"ColorRect":
			var rect := ColorRect.new()
			rect.position = _vec(e["position"])
			rect.size = _vec(e["size"])
			rect.color = _color(e["color"])
			rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
			node = rect
		"Label":
			var label: Label
			if e.has("variable"):
				label = _variable_script.new()  # a Label with the MPFVariable script
				var v: Dictionary = e["variable"]
				label.set("variable_type", int(v["type"]))
				label.set("variable_name", v["name"])
				label.set("template_string", v.get("template", ""))
				label.set("comma_separate", v.get("comma_separate", false))
				label.set("min_digits", int(v.get("min_digits", -1)))
			else:
				label = Label.new()
			label.text = e.get("text", "")
			label.label_settings = load(e["label_settings"])
			if label.label_settings == null:
				_error("%s: font '%s' could not be loaded." % [e["src"], e["label_settings"]])
			label.horizontal_alignment = int(e["h_align"])
			label.vertical_alignment = int(e["v_align"])
			var o: Array = e["offsets"]
			label.offset_left = o[0]
			label.offset_top = o[1]
			label.offset_right = o[2]
			label.offset_bottom = o[3]
			label.grow_horizontal = int(e["grow_h"])
			label.grow_vertical = int(e["grow_v"])
			_align_to_ink(label)
			label.mouse_filter = Control.MOUSE_FILTER_IGNORE
			node = label
		_:
			_error("%s: unknown node type '%s'." % [e.get("src", "?"), e.get("type")])
			return null

	node.name = e["name"]
	node.z_index = int(e.get("z_index", 0))
	if e.has("self_modulate"):
		node.self_modulate = _color(e["self_modulate"])
	if e.has("modulate_a"):
		node.modulate.a = float(e["modulate_a"])
	# Where the element came from, shown at the bottom of the Inspector.
	node.set_meta(&"mpf_source", e.get("src", ""))
	return node


## TEXT ALIGNMENT (decision 2026-12-21)
## A Godot Label line is taller than its letters: there is empty space above the capitals
## (the font's ascent) and below the baseline (descent). mpf-mc put the LETTERS against
## the anchor (the yaml layouts rely on it, e.g. three 10 px lines at y 0 / 11 / 22).
## The JSON box edge is the anchor, so the box is shifted by the empty space:
##   top    : capital top  -> anchor
##   bottom : baseline     -> anchor
##   middle : capital centre -> anchor centre
func _align_to_ink(label: Label) -> void:
	if label.label_settings == null:
		return
	var m := _ink_metrics(label.label_settings)
	if m.is_empty():
		return
	var shift := 0.0
	match label.vertical_alignment:
		VERTICAL_ALIGNMENT_TOP:
			shift = -m["cap_top"]
		VERTICAL_ALIGNMENT_BOTTOM:
			shift = m["line_h"] - m["baseline"]
		VERTICAL_ALIGNMENT_CENTER:
			shift = floorf(m["line_h"] / 2.0 - (m["cap_top"] + m["baseline"]) / 2.0)
	label.offset_top += shift
	label.offset_bottom += shift
	label.set_meta(&"mpf_ink_shift", shift)


var _ink_cache := {}


## Where the letters really are inside one line of this LabelSettings, in pixels from the
## top of the line: {cap_top, baseline, line_h}. Measured on the capital "H" from the
## glyph's own pixels in the font cache, so it needs no rendering and also works in the
## editor. (The glyph rectangle the font API reports has padding, the pixels do not.)
func _ink_metrics(settings: LabelSettings) -> Dictionary:
	var key := settings.resource_path if settings.resource_path != "" else str(settings.get_instance_id())
	if _ink_cache.has(key):
		return _ink_cache[key]
	var result := {}
	var ts := TextServerManager.get_primary_interface()
	var size := settings.font_size
	# Shape "H" exactly as a Label would, to get the font and glyph that are really used.
	var shaped := ts.create_shaped_text()
	ts.shaped_text_add_string(shaped, "H", settings.font.get_rids(), size)
	var glyphs := ts.shaped_text_get_glyphs(shaped)
	if not glyphs.is_empty():
		var g: Dictionary = glyphs[0]
		var rid: RID = g["font_rid"]
		var index: int = g["index"]
		var sz := Vector2i(size, 0)
		ts.font_render_glyph(rid, sz, index)  # make sure the glyph is in the cache texture
		var uv := ts.font_get_glyph_uv_rect(rid, sz, index)
		var image := ts.font_get_texture_image(rid, sz, ts.font_get_glyph_texture_idx(rid, sz, index))
		var first := -1
		var last := -1
		for y in int(uv.size.y):
			for x in int(uv.size.x):
				if image.get_pixelv(Vector2i(uv.position) + Vector2i(x, y)).a > 0.5:
					if first < 0:
						first = y
					last = y
		if first >= 0:
			var glyph_top := ts.shaped_text_get_ascent(shaped) + ts.font_get_glyph_offset(rid, sz, index).y
			result = {
				"cap_top": glyph_top + first,
				"baseline": glyph_top + last + 1,
				"line_h": ts.shaped_text_get_ascent(shaped) + ts.shaped_text_get_descent(shaped),
			}
	ts.free_rid(shaped)
	if result.is_empty():
		_warn("Could not measure the letters of %s; its texts keep the plain box alignment." % key)
	_ink_cache[key] = result
	return result


func _add_instance(root: Node, path: String) -> bool:
	var packed: PackedScene = _shared_packed.get(path)
	if packed == null:
		packed = load(path) as PackedScene
	if packed == null:
		_error("%s: shared widget scene %s does not exist." % [root.name, path])
		return false
	var instance := packed.instantiate(PackedScene.GEN_EDIT_STATE_INSTANCE)
	root.add_child(instance)
	return true


## Slide content is not handled by the generator's automatic frame animation (that
## only runs for widgets), so animated sprites directly on a slide get their player here.
func _add_slide_frame_animation(root: Node, sprites: Array[Sprite2D], data: Dictionary) -> void:
	var animation := Animation.new()
	animation.step = 1.0 / FRAME_FPS
	var loop := false
	for element in data.get("content", []):
		if element.has("frame_anim"):
			loop = loop or element["frame_anim"]["loop"]
	animation.loop_mode = Animation.LOOP_LINEAR if loop else Animation.LOOP_NONE
	var length := 0.0
	for sprite in sprites:
		var track := animation.add_track(Animation.TYPE_VALUE)
		animation.track_set_path(track, NodePath("%s:frame" % sprite.name))
		# Discrete: the frame jumps to the next whole number instead of being interpolated.
		animation.value_track_set_update_mode(track, Animation.UPDATE_DISCRETE)
		for frame in sprite.hframes:
			animation.track_insert_key(track, frame / FRAME_FPS, frame)
		length = maxf(length, sprite.hframes / FRAME_FPS)
	animation.length = length
	var library := AnimationLibrary.new()
	library.add_animation(&"frames", animation)
	var player := AnimationPlayer.new()
	player.name = "FrameAnimation"
	root.add_child(player)
	player.add_animation_library("", library)
	player.autoplay = "frames"


# --- Saving -------------------------------------------------------------------

func _pack(root: Node, path: String) -> PackedScene:
	_set_owner(root, root)
	var packed := PackedScene.new()
	var err := packed.pack(root)
	if err != OK:
		_error("%s: PackedScene.pack() failed: %s" % [path, error_string(err)])
		return null
	return packed


## PackedScene.pack() only saves nodes whose `owner` is the root. Nodes inside an
## instanced sub-scene keep their own owner, so they are stored as an instance.
func _set_owner(node: Node, root: Node) -> void:
	for child in node.get_children():
		child.owner = root
		if child.scene_file_path == "":
			_set_owner(child, root)


func _save_resource(resource: Resource, path: String) -> bool:
	var err := DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	if err != OK and err != ERR_ALREADY_EXISTS:
		_error("Could not create %s: %s" % [path.get_base_dir(), error_string(err)])
		return false
	# If an old version is still in Godot's cache (open in the editor), take its place.
	resource.take_over_path(path)
	err = ResourceSaver.save(resource, path)
	if err != OK:
		_error("Could not save %s: %s" % [path, error_string(err)])
		return false
	created.append(path)
	return true


# --- Helpers ------------------------------------------------------------------

static func _vec(a: Array) -> Vector2:
	return Vector2(float(a[0]), float(a[1]))


static func _color(a: Array) -> Color:
	return Color(float(a[0]), float(a[1]), float(a[2]), float(a[3]) if a.size() > 3 else 1.0)


func _finish(success: bool) -> bool:
	_info("%s. %d error(s), %d warning(s)." % ["Done" if success else "FAILED", errors.size(), warnings.size()])
	return success


func _info(message: String) -> void:
	print("[MPF Import] ", message)


func _warn(message: String) -> void:
	warnings.append(message)
	print_rich("[color=yellow][MPF Import] WARNING: %s[/color]" % message)


func _error(message: String) -> void:
	errors.append(message)
	print_rich("[color=red][MPF Import] ERROR: %s[/color]" % message)
