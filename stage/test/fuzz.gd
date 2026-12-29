extends Node
var stage: Node
var rng := RandomNumberGenerator.new()
var down := {}
var count := 0
var recent: Array = []

func _ready() -> void:
	rng.seed = int(OS.get_environment("SEED"))
	if OS.get_environment("FLAGS") == "all": Flags.all_on()
	stage = load("res://stage.tscn").instantiate()
	add_child(stage)
	var end := Time.get_ticks_msec() + int(OS.get_environment("MS"))
	while Time.get_ticks_msec() < end:
		act()
		for i in rng.randi_range(0, 4): await get_tree().process_frame
		check()
	print("FUZZ seed ", rng.seed, ": ", count, " touches, mode ", stage.mode, ", ", stage.school, ", side ", ["left", "right"][stage.tab], ", left-handed ", stage.lefty, ", nodes ", get_tree().get_node_count(), ", memory ", OS.get_static_memory_usage() / 1048576, " MB")
	get_tree().quit()

func spot() -> Vector2:
	match rng.randi_range(0, 15):
		0, 1, 2, 3: return Vector2(rng.randf_range(0, 390), rng.randf_range(650, 725))
		4: return Vector2(rng.randf_range(0, 390), rng.randf_range(600, 640))
		5: return Vector2([57, 123, 189, 255, 344][rng.randi_range(0, 4)], 790) if rng.randf() < 0.9 else stage.looks.done.get_global_rect().get_center()
		6: return Vector2([50, 110, 150][rng.randi_range(0, 2)], 155)
		7: return stage.gear.get_global_rect().get_center()
		15: return Vector2([202, 275][rng.randi_range(0, 1)], 155)
		8: return Vector2([110, 280][rng.randi_range(0, 1)], [600, 655, 720][rng.randi_range(0, 2)])
		9, 10: return Vector2(rng.randf_range(0, 390), 577)
		_: return Vector2(rng.randf_range(-20, 410), rng.randf_range(-20, 864))

func act() -> void:
	count += 1
	var i := rng.randi_range(0, 2 if rng.randf() < 0.3 else 0)
	var k := get_window().size.x / 390.0
	if not down.has(i):
		down[i] = spot()
		var e := InputEventScreenTouch.new(); e.index = i; e.position = down[i] * k; e.pressed = true; e.double_tap = rng.randf() < 0.1; send(e)
	elif rng.randf() < 0.55:
		var to: Vector2 = down[i] + Vector2(rng.randfn(0, 40), rng.randfn(0, 12))
		var e := InputEventScreenDrag.new(); e.index = i; e.relative = (to - down[i]) * k; e.position = to * k; down[i] = to; send(e)
	else:
		var e := InputEventScreenTouch.new(); e.index = i; e.position = down[i] * k; e.pressed = false; e.canceled = rng.randf() < 0.1; down.erase(i); send(e)

func send(e: InputEvent) -> void:
	recent.append(e.as_text().left(110)); if recent.size() > 8: recent.pop_front()
	Input.parse_input_event(e)

func check() -> void:
	stage.move_camera(0.0)
	var c: Vector3 = stage.pair()[0].centre()
	if not c.is_finite() or c.y < 0.3 or c.y > 1.6 or not stage.camera.global_position.is_finite() or stage.camera.global_position.distance_to(stage.focus) > 25 or stage.alone() and Vector2(c.x - stage.focus.x, c.z - stage.focus.z).length() > 1.0:
		print("FUZZ BAD seed ", rng.seed, " after ", count, " centre ", c, " camera ", stage.camera.global_position, " mode ", stage.mode, " along ", stage.along, " clock ", stage.clock, "\n  ", "\n  ".join(recent)); get_tree().quit()
