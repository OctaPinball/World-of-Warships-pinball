extends Node
## DMD frame capture for automated testing (tools/vpin, 2026-12-22).
##
## Inert unless the game is started with the user argument `--dmd-capture=<folder>`:
##     Godot.exe --path . -- --dmd-capture=E:/some/folder
## (Godot passes everything after a lone `--` to OS.get_cmdline_user_args()).
##
## When on, it reads the rendered window after every drawn frame and saves a PNG only when the
## picture CHANGED, so every distinct picture that reached the screen is kept (also a flash of a
## single frame), at a few kB each. Each saved frame gets a line in `frames.csv`:
##     <file name>,"<wall clock time with ms, same format as the MPF log>",<ms since capture start>
## so a picture can be matched with the MPF log events around it.
##
## Registered as an autoload in project.godot ("DmdCapture"). Without the argument it removes
## itself from processing and costs nothing.

var _dir := ""           # output folder, "" = capture off
var _csv: FileAccess     # frames.csv, kept open and flushed per line
var _last_hash := 0      # hash of the last saved picture's bytes
var _start_msec := 0     # Time.get_ticks_msec() when capturing started
var _count := 0          # saved frames


func _ready() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--dmd-capture="):
			_dir = arg.trim_prefix("--dmd-capture=")
	if _dir == "":
		set_process(false)
		return
	DirAccess.make_dir_recursive_absolute(_dir)
	_csv = FileAccess.open(_dir.path_join("frames.csv"), FileAccess.WRITE)
	if _csv == null:
		push_error("dmd_capture: cannot write %s, capture off" % _dir)
		_dir = ""
		set_process(false)
		return
	_csv.store_line("file,wall_time,ms")
	_start_msec = Time.get_ticks_msec()
	# frame_post_draw fires after the frame is rendered, so the viewport texture holds the
	# picture that is on screen now.
	RenderingServer.frame_post_draw.connect(_on_frame_post_draw)
	print("dmd_capture: saving changed frames to ", _dir)


func _on_frame_post_draw() -> void:
	var image := get_viewport().get_texture().get_image()
	if image == null:
		return
	var h := hash(image.get_data())
	if h == _last_hash:
		return
	_last_hash = h
	var ms := Time.get_ticks_msec() - _start_msec
	var file := "%08d.png" % ms
	image.save_png(_dir.path_join(file))
	# The wall time contains a comma (MPF log format), so it is quoted.
	_csv.store_line("%s,\"%s\",%d" % [file, _wall_time(), ms])
	_csv.flush()
	_count += 1


## Local time like the MPF log: 2026-12-22 21:31:28,212
func _wall_time() -> String:
	var unix := Time.get_unix_time_from_system()
	var d := Time.get_datetime_dict_from_unix_time(int(unix) + _utc_offset_sec())
	return "%04d-%02d-%02d %02d:%02d:%02d,%03d" % [d.year, d.month, d.day, d.hour, d.minute,
		d.second, int(fmod(unix, 1.0) * 1000)]


func _utc_offset_sec() -> int:
	return Time.get_time_zone_from_system().bias * 60
