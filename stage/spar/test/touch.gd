extends Node

var stage: Node
var bad := 0
var jumps := 0.0
var longest := 0.0

func _ready() -> void:
	Engine.max_fps = 60
	Flags.all_on()
	stage = load("res://stage.tscn").instantiate()
	add_child(stage)
	await wait(1.2)
	await tap(stage.tabs[4])
	var spar: Spar = stage.spar
	check("the Spar tab opens the fight", stage.mode == "spar" and spar.visible and spar.panel.visible and stage.title.text == "Spar")
	check("the other tabs are away", not stage.oscar.visible and not stage.bart.visible and not stage.dial.visible and not stage.timeline.visible and not stage.sides.visible and not stage.bout.visible and not stage.bout.panel.visible)
	check("five tabs fit beside the half-speed button", stage.tabs[4].get_global_rect().end.x < stage.slow.get_global_rect().position.x and stage.slow.visible)
	check("the words and buttons lie above the tabs", spar.panel.get_global_rect().end.y <= stage.tabs[4].get_global_rect().position.y)
	var calls := [0]
	spar.ring.called.connect(func(_i: int, _w: Dictionary) -> void: calls[0] += 1)
	await wait(12.0, true)
	check("both fight on their own (%d choices in 12 s)" % calls[0], calls[0] > 3)
	check("the slowest of these frames took %.0f ms" % (longest * 1000), longest < 0.06)
	var before: float = spar.ring.clock
	await wait(2.0)
	var full: float = spar.ring.clock - before
	await tap(stage.slow)
	before = spar.ring.clock
	await wait(2.0)
	check("half speed is slower (%.2f against %.2f s)" % [spar.ring.clock - before, full], spar.ring.clock - before < 1.2 and spar.ring.clock - before > 0.3)
	await tap(stage.slow)
	await tap(spar.skills[0])
	check("a tap makes Beige a Master", spar.skills[0].text == "Master" and spar.ring.men[0].see == Spar.SKILL[2].see and spar.skills[1].text == "Skilled")
	await tap(spar.skills[1]); await tap(spar.skills[1])
	check("two taps make Blue a Novice", spar.skills[1].text == "Novice" and spar.ring.men[1].care == Spar.SKILL[0].care)
	stage.change_hands()
	await wait(0.8)
	check("left-handed mirrors Beige only", stage.lefty and spar.ring.men[0].skeleton.global_transform.basis.determinant() < 0.0 and spar.ring.men[1].skeleton.global_transform.basis.determinant() > 0.0)
	check("Beige stays on the left", screen_x(0) < screen_x(1))
	await wait(3.0)
	stage.change_hands()
	await wait(0.4)
	check("and back", not stage.lefty and spar.ring.men[0].skeleton.global_transform.basis.determinant() > 0.0)
	for k in 3:
		await tap(stage.tabs[k])
		await wait(0.3)
		check("%s comes back clean" % stage.tabs[k].text, not spar.visible and not spar.panel.visible and stage.oscar.visible)
		await tap(stage.tabs[4])
		await wait(0.7)
		check("and Spar again", spar.visible and spar.ring.clock > 0.3 and not stage.oscar.visible)
	await tap(stage.tabs[3])
	await wait(0.4)
	check("Duel comes back clean", stage.bout.visible and not spar.visible)
	await tap(stage.tabs[4])
	var most := 0.0
	var seen := 0
	before = spar.ring.clock
	while spar.ring.clock < before + 14.0:
		await get_tree().process_frame
		for man in spar.ring.men:
			var at: Vector2 = stage.camera.unproject_position(man.centre())
			seen += 1
			if at.x < 20 or at.x > 370:
				most += 1
	check("both stay in the picture", most / seen < 0.01)
	print("SPAR ", "all passed" if bad == 0 else "%d FAILED" % bad)
	get_tree().quit(bad)

func wait(seconds: float, measure := false) -> void:
	var until := Time.get_ticks_msec() + seconds * 1000.0
	var last := Time.get_ticks_usec()
	while Time.get_ticks_msec() < until:
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		if measure:
			longest = maxf(longest, (now - last) / 1e6)
			if now - last > 30000:
				print("SPAR slow frame %d ms at %.2f: %s" % [(now - last) / 1000, stage.spar.ring.clock, stage.spar.ring.log_lines.slice(-2)])
		last = now

func tap(on: Control) -> void:
	await get_tree().process_frame
	var at := on.get_global_rect().get_center() * (get_window().size.x / 390.0)
	for down in [true, false]:
		var e := InputEventScreenTouch.new()
		e.position = at
		e.pressed = down
		Input.parse_input_event(e)
		await get_tree().process_frame
		await get_tree().process_frame

func check(what: String, ok: bool) -> void:
	print("SPAR ", "ok   " if ok else "FAIL ", what)
	if not ok:
		bad += 1

func screen_x(i: int) -> float:
	return stage.camera.unproject_position(stage.pair()[i].centre()).x
