extends "res://test/touch.gd"

const W := 390.0

func _ready() -> void:
	stage = load("res://stage.tscn").instantiate()
	add_child(stage)
	await wait(0.6)
	check("the spring is UIKit's: 0.06, 0.54, 0.88, 0.99", absf(Passage.spring(0.02) - 0.054) < 0.01 and absf(Passage.spring(0.1) - 0.545) < 0.02 and absf(Passage.spring(0.2) - 0.879) < 0.02 and Passage.spring(0.4) > 0.99)
	var lex: Lexicon = stage.lexicon
	await moves("into the Lexicon", func() -> void: stage.go("lexicon"))
	await moves("into an entry", func() -> void: lex.listed[3].row.pressed.emit())
	await moves("along a link", func() -> void: lex.follow("meyer1570.long.pflug"))
	await swipe("a short swipe on an entry", 90.0, false)
	check("  stays on the entry", lex.entry.originalTerm == "Pflug" and lex.trail.size() == 1 and stage.called(stage.guard) == "Pflug_other")
	await swipe("a long swipe on an entry", 260.0, true)
	check("  leads to the one before", lex.entry.originalTerm == "Ochs" and lex.trail.is_empty() and stage.called(stage.guard) == "Ochs")
	await moves("Open in Guards", func() -> void: lex.wanted.emit(lex.place, lex.left_side))
	await swipe("a short swipe in Guards", 90.0, false)
	check("  stays in Guards", stage.mode == "guards" and not lex.visible and stage.from_lexicon and stage.title.text == "Ochs" and stage.dial.visible)
	await moves("back to the entry", stage.go_back)
	await moves("back to the list", lex.go_back)
	await swipe("a short swipe on the list", 90.0, false)
	check("  stays on the list", lex.visible and lex.shelf.visible)
	await moves("back home", lex.go_back)
	await moves("into the guards", func() -> void: stage.go("guards"))
	await moves("back home from the guards", stage.go_back)
	await moves("into the steps", func() -> void: stage.go("steps"))
	await swipe("a flick in the steps", 60.0, true, true)
	check("  leads home", stage.mode == "home" and stage.home.visible)
	print("TOUCH ", bad, " failed" if bad else " all passed")
	get_tree().quit(bad)

func shot(what: String) -> void:
	if OS.get_environment("OUT") != "":
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/slide-%s.png" % [OS.get_environment("OUT"), what.replace(" ", "_")])

func clean() -> bool:
	return not stage.passage.running() and stage.lexicon.position.x == 0.0 and stage.controls.position.x == 0.0 and stage.camera.projection == Camera3D.PROJECTION_PERSPECTIVE and not stage.passage.frame.visible

func moves(what: String, act: Callable) -> void:
	act.call()
	var seen := {}
	var jump := 0.0
	var last := 0.0
	var moved := 0.0
	var began := Time.get_ticks_usec()
	var pictures := 0
	while stage.passage.running():
		await get_tree().process_frame
		if not stage.passage.running(): break
		var u: float = stage.passage.at
		jump = maxf(jump, u - last)
		last = u
		moved = maxf(moved, maxf(absf(stage.lexicon.position.x), absf(stage.controls.position.x)))
		seen[snappedf(u, 0.001)] = true
		if OS.get_environment("OUT") != "" and pictures < 2 and u > [0.25, 0.7][pictures]:
			pictures += 1
			await shot("%s-%d" % [what, pictures])
	check("%s: %d positions in %.2f s, largest jump %.2f" % [what, seen.size(), (Time.get_ticks_usec() - began) / 1e6, jump], seen.size() > 15 and jump < 0.2 and moved > 40 and clean())
	await wait(0.2)

func swipe(what: String, far: float, goes: bool, flick := false) -> void:
	touch(0, Vector2(8, 420), true); await get_tree().process_frame
	var n := 4 if flick else 14
	for k in n:
		slide(0, Vector2(8 + far * k / n, 420), Vector2(8 + far * (k + 1) / n, 420)); await get_tree().process_frame
	if not flick:
		await wait(0.15)
	var under: float = stage.passage.at * W
	await shot(what)
	touch(0, Vector2(8 + far, 420), false); await get_tree().process_frame; await get_tree().process_frame
	check("%s follows the finger (%.0f of %.0f)" % [what, under, far], absf(under - far) < 12.0 and stage.passage.to == (1.0 if goes else 0.0))
	while stage.passage.running(): await get_tree().process_frame
	check("  and ends clean", clean())
	await wait(0.2)
