extends "res://test/touch.gd"

func _ready() -> void:
	stage = load("res://stage.tscn").instantiate()
	add_child(stage)
	await wait(0.6)
	var lex: Lexicon = stage.lexicon
	await fades("into the Lexicon", func() -> void: stage.go("lexicon"))
	await fades("into an entry", func() -> void: lex.listed[3].row.pressed.emit())
	await fades("along a link", func() -> void: lex.follow("meyer1570.long.ochs"))
	await fades("back to the entry", lex.go_back)
	await fades("back to the list", lex.go_back)
	await fades("back home", lex.go_back)
	await fades("into the Lexicon again", func() -> void: stage.go("lexicon"))
	await fades("home again", lex.go_back)
	await fades("into the guards", func() -> void: stage.go("guards"))
	await fades("back home from the guards", stage.go_back)
	await fades("into the steps", func() -> void: stage.go("steps"))
	await fades("back home from the steps", stage.go_back)
	print("TOUCH ", bad, " failed" if bad else " all passed")
	get_tree().quit(bad)

func fades(what: String, act: Callable) -> void:
	var began := Time.get_ticks_usec()
	act.call()
	var worked := (Time.get_ticks_usec() - began) / 1000.0
	var steps := {}
	var last := Time.get_ticks_usec()
	var longest := 0.0
	var over: Control = stage.lexicon if stage.cover.get_index() < stage.lexicon.get_index() else stage.cover
	for k in 200:
		await get_tree().process_frame
		longest = maxf(longest, (Time.get_ticks_usec() - last) / 1000.0)
		last = Time.get_ticks_usec()
		if not stage.passing.is_running(): break
		if stage.cover.modulate.a < 0.999: steps[snappedf(stage.cover.modulate.a, 0.01)] = true
		elif stage.home.get_parent().modulate.a < 0.999: steps[snappedf(stage.home.get_parent().modulate.a, 0.01)] = true
		elif over.position.x > 0.5: steps[roundi(over.position.x)] = true
		if OS.get_environment("OUT") != "" and k in [4, 9, 15]:
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("%s/slide-%s-%02d.png" % [OS.get_environment("OUT"), what.replace(" ", "_"), k])
	check("%s: %d steps, %.0f ms of work, longest frame %.0f ms" % [what, steps.size(), worked, longest], steps.size() >= 8 and stage.cover.size == stage.get_viewport().get_visible_rect().size and stage.lexicon.position.x == 0.0 and stage.lexicon.modulate == Color.WHITE and stage.home.get_parent().modulate.a == 1.0 and not stage.cover.visible)
	await wait(0.3)
