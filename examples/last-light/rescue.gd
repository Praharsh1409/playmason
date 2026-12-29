extends Node3D

const Ridge = preload("res://ridge.gd")
const STOPS = [32.0, 64.0, 0.0]
const OFFSETS = [2.1, -2.1, 0.0]
const SPEED = 7.0
var ridge := Ridge.new()
var camera := Camera3D.new()
var player := Node3D.new()
var partner := Node3D.new()
var hud := Control.new()
var lamp := OmniLight3D.new()
var stage := 0
var walked := 0.0
var stride := 0.0
var lateral := 0.0
var phase := 0.0
var notice := ""
var timeout := 0.0
var save_path := "user://rescue.dat"
var keys := {}
var beep := AudioStreamPlayer.new()
var boot := AudioStreamPlayer.new()
var wind := AudioStreamPlayer.new()
var replay

func _ready() -> void:
	Engine.max_fps = 90
	add_child(ridge)
	make_hiker(player, "ranger")
	make_hiker(partner, "climber")
	add_child(camera)
	add_child(lamp)
	lamp.light_color = Color("ff913a")
	lamp.omni_range = 6
	var layer := CanvasLayer.new()
	add_child(layer)
	layer.add_child(hud)
	hud.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hud.draw.connect(draw_hud)
	get_tree().auto_accept_quit = false
	add_child(wind)
	wind.stream = preload("res://wind.wav")
	wind.finished.connect(wind.play)
	wind.play()
	add_child(beep)
	beep.stream = preload("res://signal.wav")
	add_child(boot)
	boot.stream = preload("res://step.wav")
	var args := OS.get_cmdline_user_args()
	if args.has("--route") and args.find("--route") + 1 < args.size():
		replay = preload("res://route.gd").new()
		replay.setup(self)
	reset_position()

func close_game() -> void:
	set_physics_process(false)
	set_process_input(false)
	wind.stop()
	boot.stop()
	beep.stop()
	if replay:
		get_tree().process_frame.disconnect(replay.sample)
	# Let the audio thread release queued playback before the scene tree exits.
	await get_tree().create_timer(.4, true, false, true).timeout
	get_tree().quit()

func make_hiker(actor: Node3D, model: String) -> void:
	add_child(actor)
	var body: Node3D = load("res://" + model + ".glb").instantiate()
	body.rotation.y = PI
	actor.add_child(body)
	for side in [-1, 1]:
		var arm: Node3D = load("res://" + model + "_arm.glb").instantiate()
		var leg: Node3D = preload("res://boot.glb").instantiate()
		leg.rotation.y = PI
		ridge.place(actor, arm, Vector3(.39 * side, 1.3, 0))
		ridge.place(actor, leg, Vector3(.153 * side, .77, 0))

func animate(actor: Node3D, cycle: float, amount: float) -> void:
	var swing := sin(cycle) * amount
	actor.get_child(0).position.y = absf(swing) * .075
	for i in range(1, 5):
		actor.get_child(i).rotation.x = swing * [.0, -.51, .69, .51, -.69][i]

func notify(message: String) -> void:
	notice = message
	timeout = 1.35
	beep.play()

func reset_position() -> void:
	walked = [0.0, 32.0, 64.0, 0.0][stage]
	lateral = 0
	player.rotation.y = PI if stage == 2 else 0.0
	refresh_scene(1.0)

func _input(event: InputEvent) -> void:
	if event is InputEventKey and not event.echo:
		keys[event.keycode] = event.pressed
		if not event.pressed:
			return
		match event.keycode:
			KEY_ESCAPE:
				close_game()
			KEY_R:
				var checkpoint := FileAccess.open(save_path, FileAccess.READ)
				if checkpoint and checkpoint.get_length() == 1:
					var stored := checkpoint.get_8()
					if stored in [1, 2]:
						stage = stored
						reset_position()
						notify("Checkpoint restored")
						return
				notify("No checkpoint available")
			KEY_E:
				interact()

func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		close_game()
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		keys.clear()

func remaining() -> float:
	return Vector2(lateral - OFFSETS[stage], walked - STOPS[stage]).length()

func interact() -> void:
	if stage == 3:
		stage = 0
		reset_position()
		return
	if remaining() > 1.85:
		notify("Move closer to the beacon")
		return
	if stage < 2:
		var file := FileAccess.open(save_path + ".tmp", FileAccess.WRITE)
		if not file:
			notify("Cannot write checkpoint")
			return
		file.store_8(stage + 1)
		file.close()
		if DirAccess.rename_absolute(save_path + ".tmp", save_path) != OK:
			notify("Cannot replace checkpoint")
			return
		notify("Checkpoint saved")
	else:
		DirAccess.remove_absolute(save_path)
		beep.play()
	stage += 1
	if stage == 2:
		player.rotation.y = PI
		refresh_scene(1.0)

func axis(positive: Key, negative: Key) -> float:
	return float(keys.get(positive, false)) - float(keys.get(negative, false))

func _physics_process(delta: float) -> void:
	if replay:
		replay.drive()
	timeout -= delta
	if stage == 3:
		hud.queue_redraw()
		return
	var move := Vector2(axis(KEY_D, KEY_A), axis(KEY_W, KEY_S)).limit_length()
	if stage == 2:
		move = -move
	var previous := Vector2(lateral, walked)
	var step := move * SPEED * delta
	# Follow the curving trail while allowing the player to choose a line on it.
	var slope := 6.0 * PI / 32.0 * cos(walked * PI / 32.0)
	var limit := 32.0 if stage == 0 else 64.0
	walked = clampf(walked + step.y / sqrt(1 + slope * slope), 0, limit)
	lateral = clampf(lateral + step.x, -3.25, 3.25)
	var travel := previous.distance_to(Vector2(lateral, walked))
	stride += travel
	if stride >= 2.35:
		stride -= 2.35
		boot.play()
	phase += travel * 2.67
	if move.length() > 0:
		player.rotation.y = lerp_angle(player.rotation.y, atan2(-move.x - slope * move.y, move.y), .24)
	animate(player, phase, minf(travel / delta / SPEED, 1))
	refresh_scene(minf(delta * 9, 1))

func refresh_scene(blend: float) -> void:
	ridge.update_cells(walked)
	player.position = Ridge.point(Ridge.trail(walked) + lateral, walked)
	ridge.snow.position = player.position + Vector3.UP * 4
	var facing := -1 if stage == 2 else 1
	var guide := clampf(walked + facing * 6, -2, 68)
	var view := Ridge.point(lerpf(player.position.x, Ridge.trail(guide), .45), guide)
	var cam_pos := player.position + Vector3(0, 3.7, facing * 5.6)
	camera.position = camera.position.lerp(cam_pos, blend)
	camera.look_at(view + Vector3.UP * 1.05)
	camera.fov = 62
	if stage < 2:
		partner.position = Ridge.point(-2.1, 64)
		partner.rotation.y = PI
		partner.scale.y = .75
	else:
		partner.scale.y = 1
		var follow := walked + 1.55
		partner.position = Ridge.point(Ridge.trail(follow) + clampf(lateral + 1.2, -3, 3), follow)
		partner.rotation.y = player.rotation.y
		animate(partner, phase + 1.2, absf(player.get_child(2).rotation.x))
	var dest: float = STOPS[stage]
	lamp.position = Ridge.point(Ridge.trail(dest) + OFFSETS[stage], dest) + Vector3.UP * 1.5
	lamp.light_energy = 3 + sin(Time.get_ticks_msec() * .005)
	hud.queue_redraw()

func label(x: float, y: float, message: String, size: int, color := Color.WHITE, width := -1) -> void:
	var align := HORIZONTAL_ALIGNMENT_LEFT if width < 0 else HORIZONTAL_ALIGNMENT_CENTER
	hud.draw_string(ThemeDB.fallback_font, Vector2(x, y), message, align, width, size, color)

func draw_hud() -> void:
	var ink := Color("102339eb")
	var orange := Color("ffae47")
	if stage == 3:
		hud.draw_rect(Rect2(0, 0, 1280, 720), Color("07182bc4"))
		label(0, 280, "E C H O   R I D G E     /     02  SAFE", 18, orange, 1280)
		label(0, 353, "Rescue complete", 54, Color.WHITE, 1280)
		label(0, 401, "Both hikers reached the shelter.", 21, Color.WHITE, 1280)
		label(0, 475, "E   New rescue        Esc   Quit", 17, orange, 1280)
		return
	hud.draw_rect(Rect2(30, 28, 330, 92), ink)
	hud.draw_rect(Rect2(30, 28, 5, 92), orange)
	label(53, 58, "LAST LIGHT     /     ECHO RIDGE", 15, orange)
	label(53, 94, ["Reach the relay", "Find the climber", "Escort to shelter"][stage], 25)
	var target := lamp.position + Vector3.UP * 1.8
	if not camera.is_position_behind(target):
		var anchor := camera.unproject_position(target)
		anchor.x = clampf(anchor.x, 68, 1212)
		anchor.y = clampf(anchor.y, 153, 510)
		hud.draw_rect(Rect2(anchor - Vector2(41, 27), Vector2(82, 34)), ink)
		label(anchor.x - 41, anchor.y - 3, "%d m" % ceili(remaining()), 18, orange, 82)
		hud.draw_colored_polygon(PackedVector2Array([anchor + Vector2(-9, 7), anchor + Vector2(9, 7), anchor + Vector2(0, 19)]), orange)
	var action: String = ["Activate relay", "Help climber", "Enter shelter"][stage]
	var at_stop := absf(walked - STOPS[stage]) < .5
	if remaining() <= 1.85 or timeout > 0 or at_stop:
		var hint := notice
		if at_stop:
			var right: bool = (OFFSETS[stage] > lateral) != (stage == 2)
			hint = "D    Move right" if right else "A    Move left"
		hud.draw_rect(Rect2(449, 551, 382, 50), ink)
		label(449, 584, "E    " + action if remaining() <= 1.85 else hint, 21, Color.WHITE, 382)
	hud.draw_rect(Rect2(30, 643, 503, 48), ink)
	label(48, 674, "WASD   Move      E   Interact      R   Reload      Esc   Quit", 17)
