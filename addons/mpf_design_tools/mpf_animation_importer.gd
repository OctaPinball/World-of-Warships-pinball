@tool
extends RefCounted

## Migration phase 2: writes the mpf-mc widget animations into the design scenes.
##
## Input: tools/mpf_yaml_import/out/animations_import.json, made by
##     E:\MPF\wows\venv\mpf\Scripts\python.exe tools\mpf_yaml_import\export_mpf_animations.py
## All yaml decisions (timing, easing, Godot coordinates) are already made in that JSON;
## this script only finds the nodes and builds Godot objects from it.
##
## What it creates in the design scenes (res://design/**.tscn):
##   * An AnimationPlayer named "MPFAnimations" (metadata mpf_animations = true) on every
##     slide / widget that has animations, assigned to its `animation_player` property, so
##     GMC plays them:
##       created              <- mpf-mc add_to_slide (GMC: when the widget/slide appears)
##       active               <- mpf-mc show_slide   (GMC: when the slide becomes the top one)
##       <event name>         <- any other trigger; started by a widget_player entry
##                               `action: animation` (tools/mpf_yaml_import/add_animation_players.py)
##     Each element contributes value tracks (position:x, modulate:a, size:y, ...) with one
##     key per step boundary; a key's transition is the step's easing (Godot's curve).
##   * A "ValueBinding_..." node (scripts/mpf_player_value_binding.gd) under every element
##     whose animation followed a player variable (value bars).
##   * An animated font size needs its own LabelSettings: the Label gets a local copy.
##   * A slide played with `transition: type: fade` (slide_player / show) gets a `created`
##     animation fading its root in: GMC keeps the old slide until it ends = a cross-fade.
##
## Re-running is safe: players and bindings made by an earlier run (recognised by their
## metadata) are rebuilt from the JSON; nothing else in the scene is touched. Position and
## size keys follow a node that was moved by hand: they are shifted by (current value -
## the yaml value the JSON was computed from).

const JSON_PATH := "res://tools/mpf_yaml_import/out/animations_import.json"
const JSON_FORMAT := 1
const DESIGN_DIR := "res://design"
const PLAYER_NAME := "MPFAnimations"
## Keep in sync with MPF_ANIMATIONS_META in mpf_scene_generator.gd.
const META := &"mpf_animations"
const BINDING_SCRIPT := "res://scripts/mpf_player_value_binding.gd"
const MPF_WIDGET_SCRIPT := "res://addons/mpf-gmc/classes/mpf_widget.gd"

const TRANS := {
	"LINEAR": Tween.TRANS_LINEAR, "SINE": Tween.TRANS_SINE, "QUAD": Tween.TRANS_QUAD,
	"CUBIC": Tween.TRANS_CUBIC, "QUART": Tween.TRANS_QUART, "QUINT": Tween.TRANS_QUINT,
	"EXPO": Tween.TRANS_EXPO, "CIRC": Tween.TRANS_CIRC, "BACK": Tween.TRANS_BACK,
	"ELASTIC": Tween.TRANS_ELASTIC, "BOUNCE": Tween.TRANS_BOUNCE,
}
const EASE := {"IN": Tween.EASE_IN, "OUT": Tween.EASE_OUT, "IN_OUT": Tween.EASE_IN_OUT}

var errors: PackedStringArray = []
var warnings: PackedStringArray = []
var saved: PackedStringArray = []

var _binding_script: Script
var _bindings_made := {}   # value binding nodes built in this run
var _stats := {"animations": 0, "tracks": 0, "bindings": 0, "players": 0}


func run() -> bool:
	errors.clear()
	warnings.clear()
	saved.clear()
	var data := _load_json()
	if data.is_empty():
		return _finish(false)
	_binding_script = load(BINDING_SCRIPT)
	if _binding_script == null:
		_error("%s is missing." % BINDING_SCRIPT)
		return _finish(false)

	# Which design scene holds which element: read metadata/mpf_source from the files.
	var scene_of := _index_design_scenes()
	var per_scene := {}   # scene path -> {"elements": [element dict], "transitions": [dict]}
	for element in data["elements"]:
		var path: String = scene_of.get(element["source"], "")
		if path == "":
			_error("%s: no design scene node has this metadata/mpf_source." % element["source"])
			continue
		per_scene.get_or_add(path, {"elements": [], "transitions": []})["elements"].append(element)
	# Slide fade-ins (mpf-mc slide_player `transition: fade`): the design scene is named
	# after the slide.
	var scene_files := {}
	for path in _tscn_files(DESIGN_DIR):
		scene_files[path.get_file().get_basename()] = path
	for t in data.get("slide_transitions", []):
		var path: String = scene_files.get(t["slide"], "")
		if path == "":
			_error("%s: slide fade (%s), but there is no design scene for it." % [t["slide"], t["source"]])
			continue
		per_scene.get_or_add(path, {"elements": [], "transitions": []})["transitions"].append(t)

	# Scenes with players / bindings from an earlier run but nothing in the JSON any more:
	# processed too, so the leftovers are removed (see _remove_stale).
	for path in scene_files.values():
		if not per_scene.has(path) and FileAccess.get_file_as_string(path).contains("metadata/mpf_animations = true"):
			per_scene[path] = {"elements": [], "transitions": []}

	var paths := per_scene.keys()
	paths.sort()
	for path in paths:
		_process_scene(path, per_scene[path]["elements"], per_scene[path]["transitions"])
	_info("%d scene(s) saved: %d player(s), %d animation(s), %d track(s), %d value binding(s)." % [
		saved.size(), _stats.players, _stats.animations, _stats.tracks, _stats.bindings])
	return _finish(errors.is_empty())


# --- Input --------------------------------------------------------------------

func _load_json() -> Dictionary:
	if not FileAccess.file_exists(JSON_PATH):
		_error("%s does not exist. Run export_mpf_animations.py first (see the top of this file)." % JSON_PATH)
		return {}
	var parsed = JSON.parse_string(FileAccess.get_file_as_string(JSON_PATH))
	if not (parsed is Dictionary) or int(parsed.get("format", 0)) != JSON_FORMAT:
		_error("%s is not valid (format %d expected)." % [JSON_PATH, JSON_FORMAT])
		return {}
	if not parsed.get("report", {}).get("errors", {}).is_empty():
		_error("The Python export reported errors (tools/mpf_yaml_import/out/animations_report.txt). Fix them first.")
		return {}
	return parsed


## source string -> design scene path, from the `metadata/mpf_source = "..."` lines.
func _index_design_scenes() -> Dictionary:
	var result := {}
	var re := RegEx.create_from_string('^metadata/mpf_source = "(.*)"$')
	for path in _tscn_files(DESIGN_DIR):
		for line in FileAccess.get_file_as_string(path).split("\n"):
			var m := re.search(line)
			if m and m.get_string(1).contains(" #"):   # element nodes only ("<file>: <name> #<n>")
				var source := m.get_string(1).c_unescape()
				if result.has(source) and result[source] != path:
					_warn("%s is in both %s and %s; %s is used." % [source, result[source], path, path])
				result[source] = path
	return result


func _tscn_files(dir_path: String) -> PackedStringArray:
	var out: PackedStringArray = []
	var dir := DirAccess.open(dir_path)
	if dir == null:
		return out
	for sub in dir.get_directories():
		out.append_array(_tscn_files(dir_path.path_join(sub)))
	for file in dir.get_files():
		if file.ends_with(".tscn"):
			out.append(dir_path.path_join(file))
	return out


# --- One scene ----------------------------------------------------------------

func _process_scene(path: String, elements: Array, transitions: Array = []) -> void:
	var packed := ResourceLoader.load(path, "", ResourceLoader.CACHE_MODE_IGNORE) as PackedScene
	if packed == null:
		_error("%s: could not load." % path)
		return
	# GEN_EDIT_STATE_INSTANCE keeps instanced sub-scenes (shared widgets) as instances.
	var root := packed.instantiate(PackedScene.GEN_EDIT_STATE_INSTANCE)
	root.scene_file_path = ""   # we save the file anew, not as a scene inheriting itself

	var by_source := {}
	_collect_sources(root, root, by_source)
	var players := {}   # owner node -> AnimationPlayer (rebuilt in this run)
	var ok := true
	for element in elements:
		var node: Node = by_source.get(element["source"])
		if node == null:
			_error("%s: node for %s not found." % [path, element["source"]])
			ok = false
			continue
		var owner_node := _owner_of(node, root)
		_check_owner(path, element, owner_node, root)
		if not element["animations"].is_empty():
			var player := _player_for(owner_node, players, path)
			if player == null:
				ok = false
				continue
			for anim in element["animations"]:
				_add_animation(player, owner_node, node, anim, element)
		_rebuild_bindings(node, element.get("bindings", []), element["source"])
	# A slide fade-in: the slide root's opacity 0 -> 1 as its `created` animation. GMC keeps
	# the outgoing current slide on screen until this animation ends (MPFDisplay._update_stack:
	# `await new_slide.animation_finished`), so with the old slide removed in the same event
	# it is a cross-fade. mpf-mc's `transition:` key itself is ignored by GMC.
	for t in transitions:
		var player := _player_for(root, players, path)
		if player == null:
			ok = false
			continue
		var d := float(t["duration"])
		_add_animation(player, root, root, {
			"name": "created", "loop": false, "length": d,
			"tracks": [{"property": "modulate:a", "initial": 1.0, "relative": false,
						"keys": [[0.0, 0.0, 1.0], [d, 1.0, 1.0]]}],
		}, {"source": t["source"]})
	_remove_stale(root, root, players)
	if not ok:
		root.free()
		return

	var old_uid := ResourceLoader.get_resource_uid(path)
	_set_owner(root, root)
	var new_packed := PackedScene.new()
	var err := new_packed.pack(root)
	root.free()
	if err != OK:
		_error("%s: PackedScene.pack() failed: %s" % [path, error_string(err)])
		return
	new_packed.take_over_path(path)
	err = ResourceSaver.save(new_packed, path)
	if err != OK:
		_error("%s: could not save: %s" % [path, error_string(err)])
		return
	if old_uid != ResourceUID.INVALID_ID:
		ResourceSaver.set_uid(path, old_uid)
	saved.append(path)


## Nodes of this scene (not inside instanced sub-scenes) by metadata/mpf_source.
func _collect_sources(node: Node, root: Node, out: Dictionary) -> void:
	if node.has_meta(&"mpf_source"):
		out[str(node.get_meta(&"mpf_source"))] = node
	for child in node.get_children():
		if child.owner == root or child.owner == null:
			_collect_sources(child, root, out)


## The slide (root) or widget that owns the node's animations: the nearest MPFWidget
## ancestor (or the node itself), else the slide root.
func _owner_of(node: Node, root: Node) -> Node:
	var n := node
	while n != null:
		if _is_widget(n):
			return n
		if n == root:
			return root
		n = n.get_parent()
	return root


func _is_widget(node: Node) -> bool:
	var script: Script = node.get_script()
	while script != null:
		if script.resource_path == MPF_WIDGET_SCRIPT:
			return true
		script = script.get_base_script()
	return false


func _check_owner(path: String, element: Dictionary, owner_node: Node, root: Node) -> void:
	var expected: String = element["owner"]
	var kind: String = element["owner_kind"]
	var name := String(owner_node.name) if owner_node != root else path.get_file().get_basename()
	if kind == "widget" and (not _is_widget(owner_node) or (name != expected and path.get_file().get_basename() != expected)):
		_warn("%s: %s belongs to widget '%s' in the yaml, but sits in '%s' here." % [path, element["source"], expected, name])


func _player_for(owner_node: Node, players: Dictionary, path: String) -> AnimationPlayer:
	if players.has(owner_node):
		return players[owner_node]
	var current = owner_node.get("animation_player")
	if current != null and not current.get_meta(META, false):
		_error("%s: '%s' already has a hand-made animation_player ('%s'); its MPF animations were not added." % [path, owner_node.name, current.name])
		return null
	# Throw away the player of an earlier run: it is rebuilt from the JSON.
	for child in owner_node.get_children():
		if child is AnimationPlayer and child.get_meta(META, false):
			owner_node.remove_child(child)
			child.free()
	var player := AnimationPlayer.new()
	player.name = PLAYER_NAME
	player.set_meta(META, true)
	player.editor_description = "Migrated mpf-mc animations (import_mpf_animations.gd). Rebuilt on every import run."
	owner_node.add_child(player)
	var library := AnimationLibrary.new()
	library.resource_scene_unique_id = _stable_id("lib", String(owner_node.name))
	player.add_animation_library("", library)
	owner_node.set("animation_player", player)
	players[owner_node] = player
	_stats.players += 1
	return player


# --- Animations ---------------------------------------------------------------

func _add_animation(player: AnimationPlayer, owner_node: Node, node: Node, anim: Dictionary, element: Dictionary) -> void:
	var library := player.get_animation_library("")
	var anim_name := StringName(anim["name"])
	var animation: Animation
	if library.has_animation(anim_name):
		animation = library.get_animation(anim_name)
	else:
		animation = Animation.new()
		animation.resource_scene_unique_id = _stable_id("anim", "%s/%s" % [owner_node.name, anim_name])
		animation.length = 0.001
		library.add_animation(anim_name, animation)
		_stats.animations += 1
	animation.length = maxf(animation.length, float(anim["length"]))
	if anim["loop"]:
		animation.loop_mode = Animation.LOOP_LINEAR

	var node_path := String(owner_node.get_path_to(node))
	for track_data in anim["tracks"]:
		var prop: String = track_data["property"]
		if prop == "label_settings:font_size":
			_make_label_settings_local(node, "%s/%s" % [owner_node.name, node_path])
		var shift := 0.0
		if track_data["relative"]:
			shift = float(node.get_indexed(NodePath(prop))) - float(track_data["initial"])
		var track := animation.add_track(Animation.TYPE_VALUE)
		animation.track_set_path(track, NodePath("%s:%s" % [node_path, prop]))
		animation.value_track_set_update_mode(track, Animation.UPDATE_CONTINUOUS)
		for key in track_data["keys"]:
			# key = [time, value, transition]; the transition shapes the way to the NEXT key.
			animation.track_insert_key(track, float(key[0]), float(key[1]) + shift, float(key[2]))
		_stats.tracks += 1


## A font size track would change every Label sharing the LabelSettings resource, so the
## animated Label gets its own copy (saved inside the scene).
func _make_label_settings_local(node: Node, key: String) -> void:
	var label := node as Label
	if label == null or label.label_settings == null:
		_warn("%s: font size animation, but it is not a Label with LabelSettings." % node.name)
		return
	var settings := label.label_settings
	if settings.resource_path == "" or settings.resource_path.contains("::"):
		return   # already local to this scene (an earlier run)
	label.label_settings = settings.duplicate()
	# key = "<owner>/<path from owner>": unique in the scene (get_path() needs a scene tree).
	label.label_settings.resource_scene_unique_id = _stable_id("font", key)


## Removes players and value bindings made by an earlier run that this run did not rebuild
## (their yaml animation or transition is gone), and clears an animation_player property that
## pointed at a removed player.
func _remove_stale(node: Node, root: Node, players: Dictionary) -> void:
	for child in node.get_children():
		if child.owner != root and child.owner != null:
			continue   # inside an instanced sub-scene
		if child.get_meta(META, false):
			var stale := false
			if child is AnimationPlayer:
				stale = not players.values().has(child)
				if stale and node.get("animation_player") == child:
					node.set("animation_player", null)
			elif child.get_script() == _binding_script:
				stale = not _bindings_made.has(child)
			if stale:
				_info("%s: removed leftover '%s'." % [root.name, root.get_path_to(child)])
				node.remove_child(child)
				child.free()
				continue
		_remove_stale(child, root, players)


# --- Value bindings -----------------------------------------------------------

func _rebuild_bindings(node: Node, bindings: Array, source: String) -> void:
	for child in node.get_children():
		if child.get_meta(META, false) and child.get_script() == _binding_script:
			node.remove_child(child)
			child.free()
	for b in bindings:
		# Untyped: its exported properties come from the script, not from Node.
		var binding = _binding_script.new()
		binding.name = "ValueBinding_%s" % String(b["property"]).replace(":", "_")
		binding.set_meta(META, true)
		binding.editor_description = "From %s (import_mpf_animations.gd)." % source
		var prop: String = b["property"]
		var shift := 0.0
		if prop.begins_with("position:") or prop.begins_with("size:"):
			shift = float(node.get_indexed(NodePath(prop))) - float(b["initial"])
		binding.variable_name = b["variable"]
		binding.property = prop
		binding.factor = float(b["factor"])
		binding.offset = float(b["offset"]) + shift
		binding.keep_end = b["keep_end"]
		binding.duration = float(b["duration"])
		binding.transition = TRANS.get(b["trans"], Tween.TRANS_LINEAR)
		binding.easing = EASE.get(b["ease"], Tween.EASE_IN_OUT)
		node.add_child(binding)
		_bindings_made[binding] = true
		_stats.bindings += 1


# --- Helpers ------------------------------------------------------------------

## A sub-resource id that stays the same on every run (Godot would pick a random one on each
## save, turning a re-run into a big, meaningless diff). Unique within a scene because the
## owner name / node path is part of it.
static func _stable_id(kind: String, key: String) -> String:
	return "%s_%s" % [kind, key.md5_text().substr(0, 10)]

## PackedScene.pack() only saves nodes whose `owner` is the root.
func _set_owner(node: Node, root: Node) -> void:
	for child in node.get_children():
		if child.owner == null:
			child.owner = root
		if child.scene_file_path == "":
			_set_owner(child, root)


func _finish(success: bool) -> bool:
	_info("%s. %d error(s), %d warning(s)." % ["Done" if success else "FAILED", errors.size(), warnings.size()])
	return success


func _info(message: String) -> void:
	print("[MPF Animations] ", message)


func _warn(message: String) -> void:
	warnings.append(message)
	print_rich("[color=yellow][MPF Animations] WARNING: %s[/color]" % message)


func _error(message: String) -> void:
	errors.append(message)
	print_rich("[color=red][MPF Animations] ERROR: %s[/color]" % message)
