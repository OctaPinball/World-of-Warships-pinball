extends SceneTree
# Rebuild of the hand-made slides in slides/ that animated with an AnimatedTexture (2026-12-22):
# mode_N_start, container_add_a_ball/dmg/jet/x, mode_1_shot_made_1, mode_3_shot_made.
#
# An AnimatedTexture runs on its own clock from the moment the resource is loaded, not when
# the slide appears, and every instance of the cached scene shares it: a one_shot one played
# once, and a slide shown a second time showed the animation frozen on a frame. Now: the
# spritesheet on a Sprite2D (hframes) stepped by an autoplaying AnimationPlayer, which every
# new slide instance starts from frame 0, at 10 FPS (the gifs' 0.1 s per frame).
#
# The animation plays once and stays on its last frame (like the one_shot AnimatedTexture),
# except mode_N_start: after its 1.5 s animation the mode's text image is shown, as in the
# original mpf-mc show (sh_mode_N_start: the gif, then mode_N_start_text at +1.5 s), which the
# rework had dropped. Safe to run again.
#
#   & "E:\MPF\wows\godot\Godot_v4.5-stable_win64.exe" --headless --path . -s tools\mpf_yaml_import\godot_cli\rebuild_hand_made_slides.gd

const FPS := 10.0
var _done := false


func _process(_d):
	if _done:
		return true
	_done = true
	# slide file -> [sprite node, spritesheet (images/<name>_spritesheet.png), text image after the animation ("" = none)]
	var slides := {
		"container_add_a_ball": ["ContainerBall", "container_ball", ""],
		"container_dmg": ["ContainerDmg", "container_dmg", ""],
		"container_jet": ["ContainerJet", "container_jet", ""],
		"container_x": ["ContainerX", "container_x", ""],
		"mode_1_shot_made_1": ["Cons11", "cons_1_1", ""],
		"mode_3_shot_made": ["Cons3", "cons_3", ""],
	}
	for n in range(1, 11):
		slides["mode_%d_start" % n] = ["Mode%dStart" % n, "mode_%d_start" % n, "mode_%d_start_text" % n]
	var failed := 0
	for slide_name in slides:
		var s: Array = slides[slide_name]
		if not _rebuild(slide_name, s[0], s[1], s[2]):
			failed += 1
	print("[hand-made slides] done, %d failed" % failed)
	quit(1 if failed else 0)
	return false


func _rebuild(slide_name: String, sprite_name: String, sheet_name: String, text_name: String) -> bool:
	var path := "res://slides/%s.tscn" % slide_name
	var packed := ResourceLoader.load(path, "", ResourceLoader.CACHE_MODE_IGNORE) as PackedScene
	var root := packed.instantiate(PackedScene.GEN_EDIT_STATE_INSTANCE)
	root.scene_file_path = ""   # saved anew, not as a scene inheriting itself
	var sprite := root.get_node_or_null(sprite_name) as Sprite2D
	if sprite == null:
		push_error("%s: no Sprite2D '%s'" % [path, sprite_name])
		return false

	var sheet: Texture2D = load("res://images/%s_spritesheet.png" % sheet_name)
	var frames := int(sheet.get_width() / 128)   # horizontal strip of 128 x 32 frames
	sprite.texture = sheet
	sprite.hframes = frames
	sprite.frame = 0
	sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST

	# The text image shown after the animation (mode_N_start only).
	var old_text := root.get_node_or_null("text")
	if old_text:
		root.remove_child(old_text)
		old_text.free()
	if text_name != "":
		var text := Sprite2D.new()
		text.name = "text"
		text.texture = load("res://images/%s.png" % text_name)
		text.position = sprite.position
		text.visible = false
		root.add_child(text)

	# The player: steps the frames, and swaps to the text at the end.
	var old_player := root.get_node_or_null("FrameAnimation")
	if old_player:
		root.remove_child(old_player)
		old_player.free()
	var anim := Animation.new()
	anim.resource_scene_unique_id = "hand_made_anim"   # stable id: re-runs give no diff
	var length := frames / FPS
	anim.length = length
	anim.step = 1.0 / FPS
	var t := anim.add_track(Animation.TYPE_VALUE)
	anim.track_set_path(t, NodePath("%s:frame" % sprite.name))
	anim.value_track_set_update_mode(t, Animation.UPDATE_DISCRETE)   # whole frames, no blending
	for f in frames:
		anim.track_insert_key(t, f / FPS, f)
	if text_name != "":
		for pair in [[String(sprite.name), true], ["text", false]]:
			var v := anim.add_track(Animation.TYPE_VALUE)
			anim.track_set_path(v, NodePath("%s:visible" % pair[0]))
			anim.value_track_set_update_mode(v, Animation.UPDATE_DISCRETE)
			anim.track_insert_key(v, 0.0, pair[1])
			anim.track_insert_key(v, length, not pair[1])
	var lib := AnimationLibrary.new()
	lib.resource_scene_unique_id = "hand_made_lib"
	lib.add_animation(&"start", anim)
	var player := AnimationPlayer.new()
	player.name = "FrameAnimation"
	player.add_animation_library("", lib)
	player.autoplay = "start"   # Godot starts it when the slide enters the tree
	root.add_child(player)

	for c in root.get_children():
		c.owner = root   # pack() saves only nodes owned by the root
	var uid := ResourceLoader.get_resource_uid(path)
	var out := PackedScene.new()
	if out.pack(root) != OK:
		push_error("%s: pack failed" % path)
		root.free()
		return false
	root.free()
	out.take_over_path(path)
	if ResourceSaver.save(out, path) != OK:
		push_error("%s: save failed" % path)
		return false
	if uid != ResourceUID.INVALID_ID:
		ResourceSaver.set_uid(path, uid)   # keep the scene's UID
	print("[hand-made slides] %s: %d frames (%.1f s)%s" % [path, frames, length, ", then the text" if text_name != "" else ""])
	return true
