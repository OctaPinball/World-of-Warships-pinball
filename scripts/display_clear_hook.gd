extends Node

## Makes an MPFDisplay remove a mode's slides and widgets when that mode stops.
##
## WHY (found 2026-12-22)
##   When a mode stops, MPF sends "slides_clear" / "widgets_clear" with the mode name, and
##   GMC's BCP server turns that into its `clear(mode_name)` signal. MPFDisplay has the
##   handler (_on_clear: drops every slide and widget whose context is that mode), but in
##   mpf_display.gd it connects the signal only AFTER an early `return` for displays
##   without an `initial_slide`:
##       if not self.initial_slide:
##           return
##       ...
##       MPF.server.connect("clear", self._on_clear)
##   Our DMD display has no initial slide, so a stopped mode's slides and widgets stayed
##   on screen forever (e.g. capturing_slide_6 after the capture hurry-up). mpf-mc always
##   cleared them, and the yaml relies on that.
##
## HOW
##   Connect the same signal to the same handler from here, unless it is connected
##   already (so this keeps working if GMC fixes it or the display gets an initial slide).
##   The GMC addon itself is not changed.

## The display to hook (in dmd_window.tscn: the "default" display).
@export var display: MPFDisplay


func _ready() -> void:
	if display == null:
		push_error("display_clear_hook: no display set, stopped modes will not clear their slides.")
		return
	# MPF is GMC's autoload; its `server` is the BCP server that emits `clear`.
	var handler := Callable(display, "_on_clear")
	if not MPF.server.is_connected("clear", handler):
		MPF.server.connect("clear", handler)
