extends Node

var stage: Node
var bad := 0

func _ready() -> void:
	Engine.time_scale = 2.0
	Flags.all_on()
	stage = load("res://stage.tscn").instantiate()
	add_child(stage)
	await wait(0.3)
	await tap(stage.tabs[3])
	await shot("0-ready")
	check("the Duel tab opens the duel", stage.mode == "duel" and stage.title.text == "Barring Alber" and stage.bout.visible)
	check("guards, cuts and their controls are away", not stage.oscar.visible and not stage.bart.visible and not stage.dial.visible and not stage.timeline.visible and not stage.slow.visible and not stage.sides.visible)
	check("the tab row fits beside the half-speed button", stage.tabs[3].get_global_rect().end.x < stage.slow.get_global_rect().position.x)
	for action in 3:
		await fight(action)
		var r: Dictionary = stage.bout.play.result()
		check("%s ends as the rules say" % r.key, r.won == r.expected and stage.title.text == Bout.VERDICT[r.won])
		await shot("%d-end" % (action + 1))
		await tap(button("Slow replay"))
		check("slow replay runs", stage.bout.play.phase == "play" and stage.bout.speed < 0.3)
		while stage.bout.play.phase != "over":
			await get_tree().process_frame
		check("and ends the same", stage.bout.play.result().won == r.won)
		await tap(button("Again"))
	await fight(0)
	stage.change_hands()
	await wait(0.6)
	check("left-handed in the duel, you stay on the left", stage.lefty and screen_x(0) < screen_x(1))
	await tap(button("Again"))
	await choice()
	await shot("4-left")
	await tap(button("Longpoint"))
	while stage.bout.play.phase != "over":
		await get_tree().process_frame
	var l: Dictionary = stage.bout.play.result()
	check("a left-handed exchange ends as the rules say", l.won == l.expected)
	await tap(button("Again"))
	await wait(0.5)
	await tap(stage.tabs[1])
	await wait(0.3)
	check("leaving in the middle opens the cuts", stage.mode == "cuts" and stage.bart.visible and not stage.bout.visible and not stage.bout.panel.visible and stage.dial.visible and stage.playing)
	await tap(stage.tabs[3])
	check("and coming back starts at the beginning", stage.bout.play.phase == "ready" and button("Fall on the sword") != null)
	stage.change_hands()
	await wait(0.5)
	await tap(stage.tabs[0])
	await wait(0.3)
	check("guards are as before", stage.mode == "guards" and stage.title.text == "Ochs" and stage.oscar.visible and stage.sides.visible and stage.dial.visible)
	print("DUEL ", "all passed" if bad == 0 else "%d failed" % bad)
	get_tree().quit()

func fight(action: int) -> void:
	if stage.bout.play.phase == "ready":
		await tap(button("Fall on the sword"))
	await choice()
	if action == 0:
		await shot("1-choice")
	await tap(button(["Bar", "Longpoint", "Cut"][action]))
	while stage.bout.play.phase != "over":
		await get_tree().process_frame

func choice() -> void:
	while stage.bout.play.phase != "choice":
		await get_tree().process_frame
	await wait(0.3)

func button(name: String) -> Button:
	for b: Button in stage.bout.panel.find_children("*", "Button", true, false):
		if b.find_children("*", "Label", true, false)[0].text == name:
			return b
	return null

func screen_x(i: int) -> float:
	return stage.camera.unproject_position(stage.pair()[i].centre()).x

func check(what: String, ok: bool) -> void:
	bad += 0 if ok else 1
	print("DUEL ", "ok   " if ok else "FAIL ", what)

func wait(s: float) -> void:
	await get_tree().create_timer(s).timeout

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

func shot(name: String) -> void:
	var out := OS.get_environment("OUT")
	if out == "":
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, name])
