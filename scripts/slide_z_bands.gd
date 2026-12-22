extends Node

## Gives every slide of an MPFDisplay its own z band, so slides keep their stack order.
##
## WHY (decision 2026-12-22)
##   GMC keeps every slide of the stack on screen (transparency works, and we keep it),
##   but Godot's z_index is global to the canvas: an element with z 90 on a LOWER slide
##   would draw over the background (z 0) of the slide above it. We want:
##     1. the slide's place in the stack decides first,
##     2. z_index decides only inside one slide,
##     3. the widget priority decides only between equal z values (GMC orders widgets).
##
## HOW
##   GMC parents every slide to one container node ("_<display>_slides") and keeps the
##   children in stack order: it moves them with move_child() whenever the stack changes
##   (play, remove, priority sort, an outgoing slide kept at the bottom...). Every change
##   of that order fires the container's `child_order_changed` signal. On each one this
##   script sets
##       slide root z_index = Z_BAND * (the slide's index in the container)
##   and because z_as_relative is on, every element of a slide adds its own z (0..99,
##   checked by the design generator) on top of that. So a lower slide can never reach
##   the band of the slide above it, while empty areas stay transparent.
##
##   Nothing in the GMC addon is changed. The script sits next to the display in
##   slides/dmd_window.tscn and only reads the display's slide container.
##
## LIMITS
##   Godot clamps z_index to -4096..4096 and GMC's widget overlay slide uses z 4000, so
##   the top slide root may use at most Z_MAX_ROOT (40 slides on screen at once). Beyond
##   that the extra slides share the top band and a warning is printed (once).

## The z values one slide owns. Must match Z_BAND in addons/mpf_design_tools/mpf_scene_generator.gd.
const Z_BAND := 100
## Highest z for a slide root: its elements (+0..99) must stay below GMC's overlay (4000).
const Z_MAX_ROOT := 3900

## The display whose slides get z bands (in dmd_window.tscn: the "default" display).
@export var display: MPFDisplay

var _container: Node
var _warned_overflow := false


func _ready() -> void:
	if display == null:
		push_error("slide_z_bands: no display set, slides will not get z bands.")
		return
	# MPFDisplay creates its slide container in its own _ready(). Siblings get _ready()
	# in tree order, so depending on where this node sits the display may not be ready
	# yet: then wait for its `ready` signal (emitted right after its _ready()).
	if display.is_node_ready():
		_hook_container()
	else:
		display.ready.connect(_hook_container, CONNECT_ONE_SHOT)


func _hook_container() -> void:
	# `_slides` is the display's container of slide nodes (see mpf_display.gd). It is a
	# private variable by convention only; GDScript lets us read it.
	_container = display._slides
	if _container == null:
		push_error("slide_z_bands: display '%s' has no slide container." % display.name)
		return
	_container.child_order_changed.connect(_apply_bands)
	_apply_bands()   # the initial slide may already be there


## Sets every slide root's z from its position in the container (= stack order).
func _apply_bands() -> void:
	if not is_instance_valid(_container):
		return
	var index := 0
	for child in _container.get_children():
		if not (child is CanvasItem):
			continue
		var z := index * Z_BAND
		if z > Z_MAX_ROOT:
			z = Z_MAX_ROOT
			if not _warned_overflow:
				_warned_overflow = true
				push_warning("slide_z_bands: more than %d slides on display '%s'; the top ones share one z band." % [Z_MAX_ROOT / Z_BAND + 1, display.name])
		child.z_as_relative = true
		child.z_index = z
		index += 1
