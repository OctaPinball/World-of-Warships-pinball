extends MPFWidget
## The bomb award picture (2026-12-22): a crane carries a cargo from the port onto the ship.
## Three pen target hits make one bomb (main_play.yaml, counter bomb_counter):
##   step 1 = lift the cargo at the port, step 2 = carry it over the ship, step 3 = lower it
##   onto the ship (bomb awarded).
## A ball often hits two or three targets in a row, so the steps are QUEUED here and played one
## after the other: every hit calls add_step() (widget_player `action: method`) with its step
## number, and a hit that comes while a step is animating is played when that step ends.
## Once step 3 is queued, nothing more is played in this run (the cargo has arrived); later
## hits still count for the next bomb in MPF, they just get no animation now.
## When the queue is empty, the picture stays LINGER seconds, then this widget posts
## `bomb_cargo_done` to MPF, whose slide_player removes bomb_advance_slide.
##
## The widget can be created by any step (e.g. the 2nd hit long after the 1st): it then starts
## from the pose before that step.

const LINGER := 1.0           # seconds the last pose stays before the slide is removed

## Where the crane trolley (mover x) and the cargo (container x, y) are after each step.
## Pixel positions of the 128x32 picture, from the old mpf-mc widgets.
const POSES := [
	{"mover_x": 7.0, "cargo": Vector2(5, 4)},       # 0: cargo on the quay
	{"mover_x": 7.0, "cargo": Vector2(5, -11)},     # 1: lifted
	{"mover_x": 111.0, "cargo": Vector2(109, -11)}, # 2: over the ship
	{"mover_x": 111.0, "cargo": Vector2(109, 2)},   # 3: on the ship
]

var _shown := -1                  # pose on screen (0..3); -1 until the first add_step
var _queue: Array[int] = []       # steps waiting to be played
var _playing := false
var _mover: Sprite2D
var _cargo: Sprite2D
var _anim: AnimationPlayer
var _progress: Label
var _total: Label
var _linger: Timer
var _bombs := 0                   # TOTAL BOMBS as shown
var _bombs_latest := 0            # MPF's bomb_number as last received


func _ready() -> void:
	# (MPFSceneBase has no _ready of its own; its setup runs in _enter_tree.)
	# find_child: the generator moves the children into an inner "_design_layout" node.
	_mover = find_child("consumable_bomb_mover", true, false)
	_cargo = find_child("consumable_bomb_container", true, false)
	_anim = find_child("CargoAnimations", true, false)
	_progress = find_child("progress", true, false)
	_total = find_child("total", true, false)
	_anim.animation_finished.connect(_on_step_finished)
	_linger = Timer.new()
	_linger.one_shot = true
	_linger.timeout.connect(_on_linger_timeout)
	add_child(_linger)
	# MPF's bomb_number reaches GMC as its own message, before or after the step that awards
	# the bomb; follow it, but count a new bomb only once its landing step is on screen.
	_bombs_latest = int(MPF.game.player.get("bomb_number", 0))
	_bombs = _bombs_latest
	MPF.game.player_update.connect(_on_player_update)


func _exit_tree() -> void:
	if MPF.game.player_update.is_connected(_on_player_update):
		MPF.game.player_update.disconnect(_on_player_update)


func _on_player_update(variable_name: String, value) -> void:
	if variable_name != "bomb_number":
		return
	_bombs_latest = int(value)
	if not (_queue.has(3) and _shown < 3):   # no landing waiting: show it now
		_bombs = _bombs_latest
	_update_texts()


## Called by widget_player `action: method, method: add_step, tokens: {step: "<n>"}`.
func add_step(settings: Dictionary, _kwargs: Dictionary = {}) -> void:
	var tokens = settings.get("tokens")
	var step := int(tokens.get("step", "0")) if tokens is Dictionary else 0
	if step < 1 or step > 3:
		return
	if _shown < 0:
		_set_pose(step - 1)            # first call: start from the pose before this hit
	var last: int = _queue.back() if not _queue.is_empty() else _shown
	if last == 3:
		return                         # the cargo has arrived: nothing more in this run
	if step != last + 1:
		return                         # not the next step (should not happen); ignore
	_queue.append(step)
	_linger.stop()                     # a new step after the linger started: keep the slide
	_update_texts()
	if not _playing:
		_play_next()


func _play_next() -> void:
	if _queue.is_empty():
		_playing = false
		_linger.start(LINGER)
		return
	_playing = true
	_anim.play("step_%d" % _queue[0])


func _on_step_finished(anim_name: StringName) -> void:
	if not String(anim_name).begins_with("step_"):
		return
	_set_pose(_queue.pop_front())
	_play_next()


func _on_linger_timeout() -> void:
	# MPF removes the slide on this event (main_play.yaml slide_player).
	MPF.server.send_event("bomb_cargo_done")


func _set_pose(pose: int) -> void:
	_shown = pose
	if pose == 3:
		_bombs = _bombs_latest        # the landed cargo is the new bomb
	_mover.position.x = POSES[pose]["mover_x"]
	_cargo.position = POSES[pose]["cargo"]
	_update_texts()


## The texts follow what is on SCREEN, not MPF's counter, which is already ahead in a burst.
func _update_texts() -> void:
	if _shown < 0:
		return
	_progress.text = "BOMB AWARDED" if _shown == 3 else "%d MORE FOR BOMB" % (3 - _shown)
	_total.text = "TOTAL BOMBS: %d" % _bombs
