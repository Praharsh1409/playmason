extends RefCounted

# Drive the same key events as a player. Use an isolated save slot for every run.
var game
var output: String
var step := 0
var ticks := 0
var frames: Array[float] = []
var last_time := 0
var started := 0
var events := []
var captures := []
var boundary_times := []
var previous_distance := 0.0
var fastest := 0.0
var seam_ms := 0.0

func setup(scene) -> void:
	game = scene
	var args := OS.get_cmdline_user_args()
	output = args[args.find("--route") + 1]
	game.save_path = output.path_join("test.dat")
	started = Time.get_ticks_usec()
	game.get_tree().process_frame.connect(sample)

func sample() -> void:
	var now := Time.get_ticks_usec()
	if last_time and ticks > 30:
		frames.append((now - last_time) / 1000.0)
		if absf(game.walked - 32) < 1:
			seam_ms = maxf(seam_ms, frames.back())
	last_time = now

func key(code: Key, pressed: bool) -> void:
	var event := InputEventKey.new()
	event.keycode = code
	event.pressed = pressed
	Input.parse_input_event(event)

func press(code: Key) -> void:
	key(code, true)
	key(code, false)

func capture(name: String) -> void:
	if DisplayServer.get_name() == "headless":
		return
	await RenderingServer.frame_post_draw
	var image: Image = game.get_viewport().get_texture().get_image()
	if image.save_png(output.path_join(name + ".png")) == OK:
		captures.append(name)

func drive() -> void:
	ticks += 1
	if ticks > 2200:
		push_error("Rescue route stalled at step %d" % step)
		game.get_tree().quit(1)
		return
	if (game.walked >= 32) != (previous_distance >= 32):
		if game.ridge.cells.size() != 2:
			game.get_tree().quit(2)
			return
		boundary_times.append(game.walked)
	if step != 9 and step < 13:
		fastest = maxf(fastest, absf(game.walked - previous_distance) * Engine.physics_ticks_per_second)
	previous_distance = game.walked
	match step:
		0:
			if ticks == 30:
				press(KEY_E)
				step = 1
		1:
			if game.stage == 0 and game.notice == "Move closer to the beacon":
				events.append("early interaction rejected")
				key(KEY_W, true)
				step = 2
		2:
			if game.walked >= 11:
				capture("trail")
				step = 3
		3:
			key(KEY_D, game.walked >= 27 and game.lateral < 1.0)
			if game.walked >= 32:
				press(KEY_E)
				step = 4
		4:
			if game.stage == 1:
				events.append("relay activated")
				step = 5
		5:
			key(KEY_A, game.walked >= 53 and game.lateral > -.55)
			if game.walked >= 61.5:
				capture("climber")
				step = 6
		6:
			if game.walked >= 64:
				key(KEY_W, false)
				press(KEY_E)
				step = 7
		7:
			if game.stage == 2:
				events.append("climber found")
				key(KEY_W, true)
				step = 8
		8:
			if game.walked < 59:
				key(KEY_W, false)
				press(KEY_R)
				step = 9
		9:
			if game.stage == 2 and game.walked > 63.5 and game.notice == "Checkpoint restored":
				events.append("escort checkpoint restored")
				key(KEY_W, true)
				step = 10
		10:
			if game.walked < 12:
				capture("shelter")
				step = 11
		11:
			if game.walked < 1:
				key(KEY_W, false)
				press(KEY_E)
				step = 12
		12:
			if game.stage == 3 and not FileAccess.file_exists(game.save_path):
				events.append("rescue complete")
				capture("complete")
				step = 13
		13:
			if captures.size() == 4 or DisplayServer.get_name() == "headless":
				press(KEY_E)
				step = 14
		14:
			if game.stage == 0 and game.walked == 0:
				events.append("restart")
				finish()
				step = 15

func finish() -> void:
	frames.sort()
	var report := {
		"events": events, "captures": captures, "crossings": boundary_times.size(),
		"seam_peak_ms": seam_ms, "peak_forward_mps": fastest, "max_frame_ms": frames.max(),
		"frame_count": frames.size(), "elapsed_seconds": (Time.get_ticks_usec() - started) / 1e6,
		"worst_cell_ms": game.ridge.worst_load_ms, "renderer": DisplayServer.get_name(),
		"gpu": RenderingServer.get_video_adapter_name(),
		"video_bytes": RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED),
		"resolution": [game.get_viewport().size.x, game.get_viewport().size.y]
	}
	if frames.size():
		report["median_ms"] = frames[frames.size() / 2]
		report["p95_ms"] = frames[floori(frames.size() * .95)]
	var file := FileAccess.open(output.path_join("result.json"), FileAccess.WRITE)
	file.store_string(JSON.stringify(report, "  "))
	file.close()
	game.close_game()
