extends MPFWidget
## mode_2 (DEF. AA) shot made picture, variant A (storyboard 2026-12-27/28, "Shot made storyboard"
## artifact, section "mode_2: hogyan működik"): side view, full sky, a formation of 5 bombers that
## is always visible. Every jet bumper hit shoots down the next living plane; 4 waves of 5 = 20.
##
## How it follows the game:
##   * The planes shot down come from MPF's player variable `m2shotmade` (0..20): wave = m2shotmade / 5,
##     the remainder = planes already missing from that wave. MPF sends every change of it, and this
##     widget shoots down (new value - planes already shot on screen) planes, up to 4 in one tick
##     (the bomb's global award gives 4 at once: all 4 AA mounts fire together). So no hit is ever
##     lost, a burst of hits makes several planes fall at the same time, and a lag catches up.
##   * When the widget is created (mode_2.yaml: slide_player + widget_player on `add_aa_slide`), the
##     hit that created it is already counted in m2shotmade. mode_2.yaml therefore saves the count
##     BEFORE that hit in `m2slide_base` (variable_player on add_aa_slide_check); the picture starts
##     from that state and animates the rest.
##   * The slide is removed by MPF 2 s after the last hit (aa_fire_expire_timer); the next hit builds
##     the same wave again from m2shotmade.
##
## Night only (2026-12-28 evening: the day skies did not work on the PIN2DMD). The waves escalate
## by light source: 1 the sunset strip (planes lit orange from below), 2 the moon (white top rims,
## a moon path on the water), 3 a plain night sky, 4 flares above and a burning sea (grey planes
## whose bellies the fire lights, flickering red-orange / orange). The ship's two searchlights sweep
## in every wave (user 2027-01-01; they were wave 3 only): a plane in a beam turns white.
## Colours: the panel-safe palette (art/README.md, "Színek a valódi panelen").
##
## Everything moves in 25 FPS ticks (0.04 s) and whole pixels. Tracers, muzzle flashes, smoke
## trails, engine fire, the searchlights, the flares, the moon path and the sea fires are drawn
## here (_draw callbacks of the *_layer nodes); planes, flak and splashes are sprites
## (art/m2_*.aseprite, m7_splash).
## The generator moves the children into "_design_layout", so they are found with find_child
## (metadata layout_aware = true on the widget).

const TICK := 0.04                 # one 25 FPS frame
const SEA_TOP := 24                # sea surface row
const SPEED := 1.0 / 3.0           # formation drift to the right, px per tick (8 px/s)
const WRAP := 152.0                # the formation wraps around over 128 + 24 px
const KILL_DELAY := 4              # ticks from the shot to the kill moment (the tracer's flight)
const WAIT_MAX := 10               # ticks a shot waits for a plane still outside the picture
const BANNER_TICKS := 20           # WAVE n/4 DOWN: 0.8 s
const ENTER_DELAY := 4             # the next wave starts flying in 0.16 s after the banner
const BLINK_TICKS := 24            # the value blinks 0.96 s after a kill (0.12 s on / 0.12 s off)
const START_X := 26.0              # formation x when the widget appears

## Muzzle points of the 4 AA mounts on m2_ship (art/m2_ship.aseprite) and their firing order:
## mid-fore, stern, bow, mid-aft, so a burst comes from different points of the ship.
const MOUNTS := [Vector2i(10, 18), Vector2i(27, 16), Vector2i(57, 12), Vector2i(70, 17)]
const ORDER := [2, 0, 3, 1]
const LIGHTS := [Vector2i(41, 11), Vector2i(52, 10)]     # searchlights on the bridge (every wave)
const MOON_X := 16                 # the moon on m2_sky_moon (centre 16,6): its path on the water
const FLARE_X := [24, 62, 104, 44, 88, 12]               # wave 4: where the next flare is dropped
const FIRES := [6, 30, 47, 70, 101]                      # wave 4: fires on the water (sea x)

## Per wave: the light (the sky / sea pictures and the plane texture variant), plane types
## (T torpedo bomber, D dive bomber, H heavy bomber), slot offsets of the plane centres from the
## formation x, and their rows.
const WAVES := [
	{"sky": "dusk", "types": "TTTTT", "dx": [0, 18, 36, 54, 72], "dy": [10, 11, 10, 11, 10]},
	{"sky": "moon", "types": "DDDDD", "dx": [0, 14, 28, 42, 56], "dy": [6, 3, 7, 2, 5]},
	{"sky": "night", "types": "DTDTD", "dx": [0, 16, 30, 46, 60], "dy": [3, 14, 2, 15, 4]},
	{"sky": "fire", "types": "HHHHH", "dx": [0, 19, 38, 57, 76], "dy": [4, 6, 3, 7, 5]},
]
## A new wave flies in from the left: x offset per tick after it starts (1 px overshoot).
const ENTER_OFF := [-110, -82, -60, -42, -28, -18, -11, -6, -3, -1, 0, 1, 0, 0]
const BANNER_OFF := [96, 48, 16, -1, 0]                  # text slides in from the right

## Plane textures: 4 poses each (level, nose down 30 / 60 / 85 degrees), square frames. The key is
## type + "_" + light (see _tex); "_lit" = caught by a searchlight. The plain "T" / "D" are the
## wave 3 planes outside the beams; the heavy bomber (wave 4) has its two fire lights + "_lit".
const TEX := {
	"T_dusk": preload("res://images/m2_torpedo_bomber_dusk_spritesheet.png"),
	"T_night": preload("res://images/m2_torpedo_bomber_spritesheet.png"),
	"T_lit": preload("res://images/m2_torpedo_bomber_lit_spritesheet.png"),
	"D_moon": preload("res://images/m2_dive_bomber_moon_spritesheet.png"),
	"D_night": preload("res://images/m2_dive_bomber_spritesheet.png"),
	"D_lit": preload("res://images/m2_dive_bomber_lit_spritesheet.png"),
	"H_fire": preload("res://images/m2_heavy_bomber_spritesheet.png"),      # belly red-orange
	"H_glow": preload("res://images/m2_heavy_bomber_glow_spritesheet.png"), # belly orange (flicker)
	"H_lit": preload("res://images/m2_heavy_bomber_lit_spritesheet.png"),
}
const SIZE := {"T": 16, "D": 16, "H": 20}
const FLAK := preload("res://images/m2_flak_spritesheet.png")              # 16 frames of 13x9
const SPLASH := preload("res://images/m7_splash_spritesheet.png")          # 6 frames of 12x10

const BAYER := [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
# Palette colours (art/palette/wows_dmd.gpl).
const C_WHITE := Color(1, 1, 1)
const C_YELLOW_L := Color8(255, 255, 0)      # yellow
const C_YELLOW := Color8(255, 210, 0)        # amber
const C_ORANGE := Color8(255, 130, 0)        # red-orange
const C_ORANGE_D := Color8(255, 130, 0)
const C_ORANGE_L := Color8(255, 170, 0)      # orange
const C_RED := Color8(255, 0, 0)             # red bright
const C_RED_M := Color8(210, 0, 0)           # red
const C_RED_D := Color8(160, 0, 0)           # red dark
const C_G3 := Color8(110, 110, 110)          # grey dark
const C_G5 := Color8(135, 135, 135)          # grey mid-dark
const C_G7 := Color8(200, 200, 200)          # grey light
const C_ST2 := Color8(100, 140, 170)         # steel
const C_ST3 := Color8(140, 180, 210)         # steel light
const C_ST4 := Color8(190, 220, 240)         # steel highlight

var _tick := 0
var _acc := 0.0
var _wave := 0                     # 0..3
var _alive := [true, true, true, true, true]       # still flying in the formation
var _targeted := [false, false, false, false, false]
var _enter_tick := -999            # when the current wave started flying in
var _origin_x := START_X           # formation x of slot offset 0 at _origin_tick
var _origin_tick := 0
var _banner_tick := -999
var _banner_wave := 0              # the wave number the banner names (1..3)
var _last_kill := -999
var _shown := 0                    # planes shot at on screen (counts with m2shotmade)
var _target := 0                   # m2shotmade as MPF last sent it
var _waiting := 0                  # ticks the next shot has been waiting for its target
var _rr := 0                       # round robin over ORDER
var _kills: Array = []             # active kill animations (Dictionaries)
var _sea_sprites: Array = []

var _sky := {}
var _sea := {}
var _beams: Node2D
var _sea_fx: Node2D
var _flak_layer: Node2D
var _trails: Node2D
var _planes_layer: Node2D
var _splash_layer: Node2D
var _fx: Node2D
var _wave_labels: Array = []      # "WAVE n/4" and its 8 black outline copies
var _value_group: Node2D          # m2value + its outline copies, blinked by modulate alpha
var _banner: Node2D
var _banner_labels: Array = []
var _banner_text: Label
var _plane_sprites: Array = []     # the 5 formation sprites


func _ready() -> void:
	# (MPFSceneBase has no _ready of its own.) find_child: see the header.
	for w in WAVES:
		_sky[w.sky] = find_child("sky_" + w.sky, true, false)
		_sea[w.sky] = find_child("sea_" + w.sky, true, false)
	_beams = find_child("beams_layer", true, false)
	_sea_fx = find_child("sea_fx_layer", true, false)
	_flak_layer = find_child("flak_layer", true, false)
	_trails = find_child("trail_layer", true, false)
	_planes_layer = find_child("planes_layer", true, false)
	_splash_layer = find_child("splash_layer", true, false)
	_fx = find_child("fx_layer", true, false)
	for c in find_child("wave", true, false).get_children():
		if c is Label:
			_wave_labels.append(c)
	_value_group = find_child("value", true, false)
	_banner = find_child("banner", true, false)
	for c in _banner.get_children():
		if c is Label:
			_banner_labels.append(c)
	_banner_text = _banner.find_child("banner_text", false, false)
	_beams.draw.connect(_draw_beams.bind(_beams))
	_sea_fx.draw.connect(_draw_sea_fx.bind(_sea_fx))
	_trails.draw.connect(_draw_trails.bind(_trails))
	_fx.draw.connect(_draw_fx.bind(_fx))
	for i in 5:
		var s := Sprite2D.new()
		s.centered = false
		s.hframes = 4
		_planes_layer.add_child(s)
		_plane_sprites.append(s)
	# The state before the hit that created the slide (see the header), then the current count.
	var player: Dictionary = MPF.game.player
	var base := clampi(int(player.get("m2slide_base", 0)), 0, 20)
	_target = clampi(int(player.get("m2shotmade", base)), 0, 20)
	_set_state(mini(base, _target))
	MPF.game.player_update.connect(_on_player_update)
	_refresh()


func _exit_tree() -> void:
	if MPF.game.player_update.is_connected(_on_player_update):
		MPF.game.player_update.disconnect(_on_player_update)


func _on_player_update(variable_name: String, value) -> void:
	if variable_name != "m2shotmade":
		return
	_target = clampi(int(value), 0, 20)
	if _target < _shown:               # cannot happen in a game; rebuild instead of going back
		_kills.clear()
		_set_state(_target)


## Builds the formation for `count` planes already shot down, with nothing in flight.
func _set_state(count: int) -> void:
	_shown = count
	_wave = mini(count / 5, 3)
	var down := count - _wave * 5      # 0..5 (5 only after the 20th)
	for i in 5:
		# The front plane (largest slot offset) goes first, see _next_target().
		_alive[i] = i < 5 - down
		_targeted[i] = not _alive[i]
	_enter_tick = -999


func _process(delta: float) -> void:
	_acc += delta
	var steps := 0
	while _acc >= TICK and steps < 8:  # catch up after a hitch, but at most 8 ticks at once
		_acc -= TICK
		_step()
		steps += 1
	if _acc >= TICK:
		_acc = 0.0
	if steps:
		_refresh()


func _step() -> void:
	_tick += 1
	# Shots for every plane MPF counted but the picture has not shot at yet, up to 4 per tick.
	var fired := 0
	while _shown < _target and fired < 4:
		if not _fire():
			break
		fired += 1
	for k in _kills:
		var t: int = _tick - k.t0
		if t == KILL_DELAY:
			_kill_moment(k)
		if t >= KILL_DELAY:
			_fall(k, t - KILL_DELAY)
	_kills = _kills.filter(func(k): return not k.done)


## Fires at the next plane; false when it has to wait (no target in the picture yet).
func _fire() -> bool:
	var slot := _next_target()
	if slot < 0:
		return false                   # the next wave has not appeared yet
	var pos := _slot_pos(slot, _tick + KILL_DELAY)
	if (pos.x < -4 or pos.x > 131 or _tick < _enter_tick) and _waiting < WAIT_MAX:
		_waiting += 1
		return false
	_waiting = 0
	_targeted[slot] = true
	var mount: int = ORDER[_rr % 4]
	_rr += 1
	_shown += 1
	print("[m2_air_defense] shot %d: wave %d plane %d mount %d" % [_shown, _wave + 1, slot, mount])
	_kills.append({"t0": _tick, "slot": slot, "wave": _wave, "mount": mount, "typ": WAVES[_wave].types[slot],
		"tx": pos.x, "ty": pos.y, "x": float(pos.x), "y": float(pos.y), "vx": SPEED + 0.3, "vy": -0.3,
		"trail": [], "sprite": null, "flak": null, "splash": null, "splash_t": -1, "angle": 0.0, "done": false})
	return true


## The front plane of the formation that nobody shot at yet; -1 if none.
func _next_target() -> int:
	for i in range(4, -1, -1):
		if _alive[i] and not _targeted[i]:
			return i
	return -1


## Where a plane of the current wave is at a tick: the formation drifts right from _origin_x
## (set when the wave appears) and wraps around; while a new wave flies in, it is not wrapped.
func _slot_pos(slot: int, tick: int) -> Vector2i:
	var w: Dictionary = WAVES[_wave]
	var x: float = _origin_x + w.dx[slot] + (tick - _origin_tick) * SPEED
	var k := tick - _enter_tick
	if k >= 0 and k < ENTER_OFF.size():
		return Vector2i(roundi(x) + ENTER_OFF[k], w.dy[slot])
	return Vector2i(roundi(fposmod(x + 24.0, WRAP) - 24.0), w.dy[slot])


## The flak hits: the plane leaves the formation and starts to fall.
func _kill_moment(k: Dictionary) -> void:
	_last_kill = _tick
	if k.wave == _wave:
		_alive[k.slot] = false
	k.sprite = Sprite2D.new()
	k.sprite.centered = false
	k.sprite.hframes = 4
	k.sprite.texture = _tex(k.typ, k.wave, false)
	_planes_layer.add_child(k.sprite)
	k.flak = Sprite2D.new()
	k.flak.centered = false
	k.flak.hframes = 16
	k.flak.texture = FLAK
	k.flak.position = Vector2(k.tx + 1 - 4, k.ty - 4)
	_flak_layer.add_child(k.flak)
	# The last plane of a wave: the banner, the next light, the next wave flies in.
	if k.wave == _wave and not _alive.has(true) and _wave < 3:
		_banner_tick = _tick
		_banner_wave = _wave + 1
		_wave += 1
		_enter_tick = _tick + ENTER_DELAY
		# the new formation settles with its rear plane at x 6 when the fly-in ends
		_origin_tick = _enter_tick + 10
		_origin_x = 6.0
		for i in 5:
			_alive[i] = true
			_targeted[i] = false
		for l in _banner_labels:
			l.text = "WAVE %d/4 DOWN" % _banner_wave


## One tick of a falling plane (i = ticks since the kill moment), its flak puff and its splash.
func _fall(k: Dictionary, i: int) -> void:
	if k.flak:
		if i < 16:
			k.flak.frame = i
		else:
			k.flak.queue_free()
			k.flak = null
	if k.splash_t < 0:
		k.trail.append(Vector2i(roundi(k.x) - 6, roundi(k.y)))
		var ang := minf(75.0, i * 6.0) + (8.0 * sin(i * 0.9) if i > 6 else 0.0)
		var half: int = SIZE[k.typ] / 2
		k.sprite.position = Vector2(roundi(k.x) - half, roundi(k.y) - half)
		if k.typ == "H":
			k.sprite.texture = _fire_tex(k.slot)
		k.sprite.frame = 0 if ang < 15 else (1 if ang < 45 else (2 if ang < 72 else 3))
		k["angle"] = ang
		k.vy += 0.11
		k.x += k.vx
		k.y += k.vy
		if k.y >= SEA_TOP + 1:         # it hits the sea: splash
			k.sprite.queue_free()
			k.sprite = null
			k.splash_t = 0
			k.splash = Sprite2D.new()
			k.splash.centered = false
			k.splash.hframes = 6
			k.splash.texture = SPLASH
			k.splash.position = Vector2(roundi(k.x) - 6, SEA_TOP - 7)
			_splash_layer.add_child(k.splash)
	else:
		k.splash_t += 1
		if k.splash_t < 6:
			k.splash.frame = k.splash_t
		elif k.splash:
			k.splash.queue_free()
			k.splash = null
	# Finished when the splash is over, the puff is gone and the smoke has faded.
	if k.splash_t >= 6 and k.flak == null and i > k.trail.size() + 18:
		k.done = true


## Puts everything on screen for the current tick.
func _refresh() -> void:
	var sky: String = WAVES[_wave].sky
	for kind in _sky:
		_sky[kind].visible = kind == sky
		_sea[kind].visible = kind == sky
		_sea[kind].region_rect.position.x = _sea_scroll()   # the sea rolls slowly
	for i in 5:
		var s: Sprite2D = _plane_sprites[i]
		var t: String = WAVES[_wave].types[i]
		s.visible = _alive[i] and _tick >= _enter_tick
		if s.visible:
			var p := _slot_pos(i, _tick)
			var lit := _in_beam(p)
			s.texture = _tex(t, _wave, lit)
			if t == "H" and not lit:
				s.texture = _fire_tex(i)
			s.frame = 0
			s.position = Vector2(p.x - SIZE[t] / 2, p.y - SIZE[t] / 2)
	# Texts: the wave number flips when the banner leaves; the value blinks after a kill.
	var b := _tick - _banner_tick
	var hud_wave := _wave + (0 if b < BANNER_TICKS else 1)
	for l in _wave_labels:
		l.text = "WAVE %d/4" % hud_wave
	var v := _tick - _last_kill
	_value_group.modulate.a = 0.0 if _last_kill < 0 else (1.0 if v >= BLINK_TICKS or (v / 3) % 2 == 0 else 0.0)
	if b < BANNER_TICKS:
		_banner.modulate.a = 1.0
		_banner.position.x = BANNER_OFF[mini(b, BANNER_OFF.size() - 1)]
		_banner_text.self_modulate = C_WHITE if b < 2 else C_YELLOW
	else:
		_banner.modulate.a = 0.0
	_beams.queue_redraw()
	_sea_fx.queue_redraw()
	_trails.queue_redraw()
	_fx.queue_redraw()


## The texture of a plane of type t in wave w (lit: caught by a searchlight).
func _tex(t: String, w: int, lit: bool) -> Texture2D:
	if lit:
		return TEX[t + "_lit"]
	return TEX[t + "_" + WAVES[w].sky]


## Wave 4: the firelight on a heavy bomber's belly flickers, each plane on its own (every 2 ticks).
func _fire_tex(slot: int) -> Texture2D:
	return TEX["H_glow"] if _hash(slot, _tick / 2, 3) < 6 else TEX["H_fire"]


func _sea_scroll() -> int:
	return (_tick / 3) % 128


# ------------------------------------------------------------------------------- drawing
func _hash(a: int, b: int, c: int) -> int:
	return absi((a * 73856093) ^ (b * 19349663) ^ (c * 83492791)) % 16

func _dith(v: float, x: int, y: int) -> bool:
	return v * 16.0 > BAYER[y & 3][x & 3] + 0.5


func _px(node: Node2D, x: int, y: int, c: Color) -> void:
	if x >= 0 and x < 128 and y >= 0 and y < 32:
		node.draw_rect(Rect2(x, y, 1, 1), c)


func _beam_angles() -> Array:
	var t := _tick * TICK
	return [-90.0 + 38.0 * sin(t * 2.1), -90.0 + 38.0 * sin(t * 2.1 + 2.4)]


func _in_beam(p: Vector2i) -> bool:
	var angles := _beam_angles()
	for i in 2:
		var l: Vector2i = LIGHTS[i]
		var d := Vector2(p - l)
		var r := maxf(d.length(), 1.0)
		var off := absf(wrapf(rad_to_deg(d.angle()) - angles[i], -180.0, 180.0))
		if off < rad_to_deg(atan((1.0 + r / 9.0 + 4.0) / r)):
			return true
	return false


## Behind the planes: the searchlights (every wave), wave 4's flares.
func _draw_beams(node: Node2D) -> void:
	_draw_searchlights(node)
	if WAVES[_wave].sky == "fire":
		_draw_flares(node)


## Two searchlight beams sweeping out of phase (dithered, brighter core).
func _draw_searchlights(node: Node2D) -> void:
	var angles := _beam_angles()
	for i in 2:
		var l: Vector2i = LIGHTS[i]
		var a := deg_to_rad(angles[i])
		var c := cos(a)
		var s := sin(a)
		for r in range(2, 60):
			var w := int(1.0 + r / 9.0)
			for o in range(-w, w + 1):
				var x := roundi(l.x + c * r - s * o)
				var y := roundi(l.y + s * r + c * o)
				if y < SEA_TOP:
					var core := o == 0
					if _dith(0.75 if core else 0.35, x, y):
						_px(node, x, y, C_ST4 if core else C_ST2)


## Wave 4: three parachute flares sink slowly (1 px every 5 ticks), flickering, with a smoke line
## above; each one burns out at row 17 and the next is dropped at the top (FLARE_X).
func _draw_flares(node: Node2D) -> void:
	for i in 3:
		var t := _tick + i * 33
		var n := t / 100                  # which drop of this flare
		var x: int = FLARE_X[(n * 3 + i) % FLARE_X.size()] + (t % 100) / 25
		var y := -1 + (t % 100) / 5
		if y > 17:
			continue
		for j in range(2, 8):             # the smoke line, thinning upwards
			if _dith(1.0 - j / 8.0, x, y - j):
				_px(node, x, y - j, C_G3)
		var f := _hash(i, t / 2, 7)
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			_px(node, x + d.x, y + d.y, C_YELLOW if f < 10 else C_ORANGE_L)
		if f < 6:                         # the bigger glow flickers
			for d in [Vector2i(2, 0), Vector2i(-2, 0), Vector2i(0, 2), Vector2i(1, 1), Vector2i(-1, 1)]:
				_px(node, x + d.x, y + d.y, C_ORANGE)
		_px(node, x, y, C_WHITE)


## On the water, behind the ship: wave 2's moon path, wave 4's fires (they drift with the sea).
func _draw_sea_fx(node: Node2D) -> void:
	match WAVES[_wave].sky:
		"moon":
			for y in range(SEA_TOP + 1, 32):
				var w := 1 + (y - SEA_TOP) / 3
				for x in range(MOON_X - w, MOON_X + w + 1):
					var h := _hash(x, y, _tick / 4)
					if h < 5:
						_px(node, x, y, C_WHITE if h < 2 else C_ST4)
					elif h < 7:
						_px(node, x, y, C_ST3)
		"fire":
			var s := _sea_scroll()
			for i in FIRES.size():
				var fx := posmod(FIRES[i] - s, 128)
				var base := 31 - (i % 3)          # nearer fires sit lower
				for dx in range(-2, 3):
					var hgt := 1 + _hash(i, dx, _tick / 2) / 5 - absi(dx) / 2
					for j in hgt + 1:
						var c := C_RED_D if j == 0 else (C_RED_M if j == 1 else (C_ORANGE if j == 2 else C_YELLOW_L))
						if j == hgt and j > 0:
							c = C_ORANGE_L if j < 3 else C_YELLOW_L
						_px(node, fx + dx, base - j, c)


## Smoke trails of the falling planes: light grey at first, then darker and dithered away.
func _draw_trails(node: Node2D) -> void:
	for k in _kills:
		var n: int = k.trail.size()
		var now: int = _tick - k.t0 - KILL_DELAY
		for j in n:
			var age: int = now - j
			if age >= 18:
				continue
			var v := 1.0 if age < 4 else maxf(0.0, 1.0 - (age - 4) / 12.0)
			var p: Vector2i = k.trail[j]
			if _dith(v, p.x, p.y):
				_px(node, p.x, p.y, C_G7 if age < 4 else C_G5)
				if age < 10:
					_px(node, p.x, p.y - 1, C_G3)


## Muzzle flashes, tracers (glowing, it is night) and the burning engines.
func _draw_fx(node: Node2D) -> void:
	var night := true
	for k in _kills:
		var t: int = _tick - k.t0
		var m: Vector2i = MOUNTS[k.mount]
		if t == 0:
			for d in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, -1), Vector2i(2, -2)]:
				_px(node, m.x + d.x, m.y + d.y, C_WHITE if d == Vector2i.ZERO else C_YELLOW_L)
		elif t == 1:
			for d in [Vector2i(0, 0), Vector2i(1, -1), Vector2i(-1, 0), Vector2i(0, -1)]:
				_px(node, m.x + d.x, m.y + d.y, C_YELLOW if d == Vector2i.ZERO else C_ORANGE)
		if t < KILL_DELAY:
			_tracer(node, m, Vector2i(k.tx, k.ty), t, night)
		if k.sprite and t > KILL_DELAY:   # the burning engine flickers
			var half: int = SIZE[k.typ] / 2
			var a := deg_to_rad(k.angle)
			var sc := 0.55 if k.typ == "T" else (0.5 if k.typ == "D" else 0.75)
			var ex := roundi(k.sprite.position.x + half - 0.5 + 3.0 * sc * cos(a))
			var ey := roundi(k.sprite.position.y + half - 0.5 + 3.0 * sc * sin(a))
			var f := t % 2 == 0
			_px(node, ex, ey, C_YELLOW_L if f else C_YELLOW)
			_px(node, ex - 1, ey, C_ORANGE if f else C_RED)
			_px(node, ex - 1, ey - 1, C_RED if f else C_ORANGE)


## 3 short dashes running from the mount to the target in 4 ticks (k = 0..3).
func _tracer(node: Node2D, a: Vector2i, b: Vector2i, k: int, glow: bool) -> void:
	var length := maxf(Vector2(b - a).length(), 1.0)
	for j in 3:
		var t := (k + 1) / 4.0 - j * 0.12
		if t <= 0.0 or t > 1.0:
			continue
		var parts := [[0.0, C_YELLOW_L if glow else C_YELLOW], [2.0 / length, C_ORANGE]]
		if glow:
			parts.append([4.0 / length, C_ORANGE_D])
		for part in parts:
			var tt: float = t - part[0]
			if tt <= 0.0:
				continue
			var x := roundi(a.x + (b.x - a.x) * tt)
			var y := roundi(a.y + (b.y - a.y) * tt)
			_px(node, x, y, part[1])
			if glow and part[0] == 0.0:
				for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
					_px(node, x + d.x, y + d.y, C_ORANGE_D)
