class_name MPFPlayerValueBinding
extends Node

## Makes one property of its PARENT follow a player variable: a "value bar".
##
## Replaces the mpf-mc animations that followed a player variable, e.g. a countdown bar
## whose height is the remaining time (`player_<var>: property: height, value: (value)`),
## or a progress bar that shrinks on every shot (decision 2026-12-22, migration phase 2).
##
##     parent.<property> = value * factor + offset
##
## Changes are animated with a short Tween (`duration`, `transition`, `easing`). The first
## value (when the widget appears) is applied at once, without animation.
##
## Add it as a child of the node to move (a ColorRect, Label, Sprite2D...). The migration
## importer (addons/mpf_design_tools/import_mpf_animations.gd) creates these; they can also
## be added and tuned by hand in the Inspector.

## The player variable to follow (current player), e.g. "dmg_con_timer_display".
@export var variable_name: String = ""
## The parent's property, as a property path: "size:y", "size:x", "position:y",
## "position:x" or "modulate:a".
@export var property: String = "size:y"
## Godot value = player value * factor + offset.
@export var factor: float = 1.0
@export var offset: float = 0.0
## For a size property: which edge stays in place while the size changes.
## "none" = top / left stays (Godot's default), "bottom" or "right" (moves the position too).
@export_enum("none", "bottom", "right") var keep_end: String = "none"
## Seconds per change. 0 = jump.
@export var duration: float = 0.3
## Tween curve (Godot's exact Penner curves, same names as mpf-mc's easing).
@export var transition: Tween.TransitionType = Tween.TRANS_LINEAR
@export var easing: Tween.EaseType = Tween.EASE_IN_OUT

var _target: CanvasItem
var _end_edge: float   # the bottom / right edge to keep, in the parent's parent space
var _shown: float      # the value currently drawn (the tween moves this one number)
var _tween: Tween


func _ready() -> void:
	_target = get_parent() as CanvasItem
	if _target == null or variable_name == "" or property == "":
		push_warning("MPFPlayerValueBinding '%s': needs a CanvasItem parent, a variable_name and a property." % get_path())
		return
	if keep_end == "bottom" and _target is Control:
		_end_edge = _target.position.y + _target.size.y
	elif keep_end == "right" and _target is Control:
		_end_edge = _target.position.x + _target.size.x
	_shown = float(_target.get_indexed(NodePath(property)))
	# The `MPF` autoload exists at runtime; in the editor nothing happens.
	if Engine.is_editor_hint():
		return
	# Untyped on purpose: the autoload's script is GMC's, not known to this file statically.
	var mpf = get_node_or_null("/root/MPF")
	if mpf == null:
		return
	# A variable's first value is stored without a signal, so read it now.
	if mpf.game.player.has(variable_name):
		_apply(mpf.game.player[variable_name], false)
	mpf.game.player_update.connect(_on_player_update)


func _on_player_update(var_name: String, value: Variant) -> void:
	if var_name == variable_name:
		_apply(value, true)


func _apply(value: Variant, animate: bool) -> void:
	var target_value := float(value) * factor + offset
	if _tween:
		_tween.kill()
	if not animate or duration <= 0.0:
		_show(target_value)
		return
	# ONE number is tweened and every property is derived from it in _show(). Tweening the
	# size and the position separately let their rounding differ frame by frame, so the
	# edge that should stay put (the bottom of a bar) flickered.
	_tween = create_tween().set_trans(transition).set_ease(easing)
	_tween.tween_method(_show, _shown, target_value, duration)


func _show(v: float) -> void:
	_shown = v
	if property == "modulate:a":
		_target.set_indexed(property, clampf(v, 0.0, 1.0))
		return
	# Whole pixels: the DMD has no half pixels, and a fractional edge shimmers when scaled.
	var px := roundf(v)
	_target.set_indexed(property, px)
	# Keep the anchored edge: the position moves by exactly the size change.
	if keep_end == "bottom" and property == "size:y":
		_target.set_indexed("position:y", _end_edge - px)
	elif keep_end == "right" and property == "size:x":
		_target.set_indexed("position:x", _end_edge - px)
