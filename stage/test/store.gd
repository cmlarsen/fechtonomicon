extends "res://test/picker.gd"

func _ready() -> void:
	seed(int(OS.get_environment("SEED")) if OS.get_environment("SEED") != "" else 3)
	Engine.max_fps = 60
	quiet()
	stage = load("res://stage.tscn").instantiate()
	add_child(stage)
	await calm()
	Record.file = "user://store-quiz.json"
	DirAccess.remove_absolute(Record.file)
	var looks: Looks = stage.looks
	var lex: Lexicon = stage.lexicon
	if OS.get_environment("ONLY") == "icon":
		await icon()
		return
	await wait(0.6); await shot("1-home")
	await go("guards"); await wait(0.9)
	await pick(at("Zornhut")); await shot("2-guard")
	stage.story.put(stage.story.dock()); await wait(0.5)
	stage.story.put(stage.story.dock() + stage.story.box.get_child(0).size.y - 70.0); await wait(0.5); await shot("3-original")
	stage.story.put(0.0); await wait(0.5)
	await tap(mid(stage.back)); await wait(0.8)
	await go("steps"); await wait(1.0)
	stage.dial.go(8); await wait(0.6); stage.play(false)
	for k in 12: stage.walk(0.3 - (11 - k) * 0.025 / stage.move.length); stage.oscar.draw_trail(0.025)
	await wait(0.4); await shot("4-footwork")
	await tap(mid(stage.back)); await wait(0.8)
	await go("lexicon"); await wait(0.9)
	lex.read_entry(lex.books[0].filter(func(e: Dictionary) -> bool: return e.originalTerm == "Ochs")[0]); await wait(1.5); await shot("6-lexicon")
	await tap(mid(lex.back)); await wait(0.8); await tap(mid(lex.back)); await wait(0.8)
	await go("quiz"); await wait(3.2); await shot("7-quiz")
	stage.enter("home"); await wait(0.8)
	await tap(mid(stage.gear)); await wait(0.7)
	await tap(mid(looks.people[2])); await wait(0.5)
	await tap(mid(looks.outfits[1])); await wait(0.6); await shot("8-settings")
	await tap(mid(looks.outfits[2])); await wait(0.6)
	await tap(mid(looks.done)); await wait(0.6)
	stage.take_tradition(2); await wait(1.2)
	await go("guards"); await wait(0.9); await shot("5-messer")
	get_tree().quit()

func icon() -> void:
	await go("guards"); await wait(1.0)
	for c in stage.get_children():
		if c is CanvasLayer: c.visible = false
	stage.slab_node.visible = false
	stage.set_process(false)
	stage.air.fog_enabled = false
	stage.camera.h_offset = 0.0; stage.camera.v_offset = 0.0
	stage.camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	stage.camera.size = 1.95
	stage.camera.global_position = Vector3(stage.oscar.centre().x, 0.0, stage.oscar.centre().z) + stage.camera.global_basis.z * 5.0 + Vector3.UP * 0.82
	OS.low_processor_usage_mode = false
	await wait(0.4); await shot("icon")
	get_tree().quit()

func scale() -> float:
	return minf(get_window().size.x / 390.0, get_window().size.y / 844.0)
