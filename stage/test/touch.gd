extends Node
var stage: Node
var bad := 0

func _ready() -> void:
	Engine.time_scale = 2.0
	stage = load("res://stage.tscn").instantiate()
	add_child(stage)
	await wait(0.3)
	check("starts on Ochs", stage.title.text == "Ochs")
	touch(0, Vector2(195, 686), true); await get_tree().process_frame
	for k in 20: slide(0, Vector2(195 - k * 8.4, 686), Vector2(195 - (k + 1) * 8.4, 686)); await get_tree().process_frame
	await wait(0.25)
	check("he waits while the finger is still on the dial", stage.move.is_empty() and stage.title.text == "Pflug")
	touch(0, Vector2(27, 686), false); await wait(0.3)
	check("letting go sends him straight from Ochs to Pflug", route() == "Ochs-Pflug" and stage.playing)
	await wait(2.5)
	check("and he arrives", stage.along == 1.0 and not stage.playing)
	await tap(Vector2(195 - 84, 686)); await wait(0.1); await tap(Vector2(195 - 84, 686)); await wait(3.0)
	await pick(0)
	check("Zornhut picked", stage.title.text == "Zornhut" and stage.along == 1.0)
	await tap(Vector2(195 + 168, 686))
	while stage.along < 0.2: await get_tree().process_frame
	check("Zornhut to Ochs is one move, with no Vom Tag", route() == "Zornhut-Ochs" and stage.move.via == null and stage.along > 0.0 and stage.along < 1.0)
	stage.dial.go(5)
	check("changing your mind early turns him back first", stage.heading == -1 and stage.waiting == 5)
	await wait(2.6)
	check("then straight to Alber", route() == "Zornhut-Alber" and stage.along == 1.0)
	await tap(Vector2(195, 686)); await wait(0.3)
	check("tapping the coin plays the change again", stage.playing and stage.along < 0.6)
	await drag(0, Vector2(60, 620), Vector2(195, 620), 10)
	check("dragging the line stops him halfway", absf(stage.along - 0.5) < 0.03 and not stage.playing)
	stage.dial.go(0); await wait(1.5)
	check("picking where he came from takes him back", stage.move.is_empty() and stage.guard == 0)
	await pick(5)
	await pick(0)
	await pick(2)
	await drag(0, Vector2(300, 620), Vector2(5, 620), 10)
	stage.dial.go(0); await wait(0.5)
	check("back to the start of the line, then the first guard", stage.move.is_empty() and stage.guard == 0 and stage.title.text == "Zornhut")
	await pick(5)
	check("and the next pick still works", route() == "Zornhut-Alber" and stage.along == 1.0)
	var yaw: float = stage.yaw
	await drag(0, Vector2(195, 300), Vector2(95, 300), 10)
	check("dragging the fencer turns the view", stage.yaw > yaw + 0.5)
	check("and leaves the guard alone", stage.title.text == "Alber")
	var far: float = stage.far
	touch(0, Vector2(150, 300), true); touch(1, Vector2(250, 300), true)
	for i in 10: slide(1, Vector2(250 + i * 8, 300), Vector2(258 + i * 8, 300)); await get_tree().process_frame
	touch(0, Vector2(150, 300), false); touch(1, Vector2(330, 300), false)
	check("spreading two fingers moves closer", stage.far < far * 0.8)
	await tap(Vector2(195 + 46, 790))
	await wait(0.5)
	check("Cuts tab opens the cuts", stage.mode == "cuts" and stage.title.text == "Krumphau" and stage.them.visible)
	check("and it plays", stage.playing and stage.clock > 0.1)
	await tap(Vector2(195, 686))
	var paused: float = stage.clock
	await wait(0.3)
	check("tapping the current coin pauses", not stage.playing and stage.clock == paused)
	await drag(0, Vector2(60, 620), Vector2(262, 620), 10)
	check("dragging the time line scrubs to 70%", absf(stage.clock / stage.cut.length - 0.7) < 0.03)
	await tap(Vector2(344, 790))
	check("half speed switches on", stage.rate == 0.5)
	await drag(0, Vector2(195, 686), Vector2(111, 686), 12)
	await wait(1.2)
	check("next cut loads and plays", stage.title.text == "Zwerchhau" and stage.playing)
	await drag(0, Vector2(300, 686), Vector2(174, 686), 9, 0.0)
	await wait(1.0)
	check("a flick carries on past the finger", stage.dial.goal >= 5.0)
	await tap(Vector2(195 - 46, 790))
	await wait(0.3)
	check("Guards tab goes back to Alber", stage.mode == "guards" and stage.title.text == "Alber" and not stage.them.visible)
	await pick(2)
	await tap(mid(stage.side_tabs[0])); await wait(0.1)
	check("Left sends him from Ochs right to Ochs left", route() == "Ochs-Ochs_other" and stage.playing and stage.side == 1)
	await wait(4.0)
	check("and the line under the name says who described it", stage.along == 1.0 and stage.source.text == "Described by Meyer")
	await tap(mid(stage.side_tabs[0])); await wait(0.1)
	check("tapping Left again changes nothing", not stage.playing and stage.guard == 15)
	await pick(4)
	check("the next guard stays on that side", route() == "Ochs_other-Pflug_other" and stage.title.text == "Pflug")
	stage.dial.go(5); await wait(0.15)
	await tap(mid(stage.side_tabs[0])); await wait(9.0)
	check("changing guard and side at once ends in the right place", stage.guard == 5 and stage.side == 0 and not stage.playing)
	check("Alber's sides are named by the foot", stage.side_tabs[0].text == "Left foot")
	await pick(2)
	var before: Vector3 = stage.you.centre()
	var tip: Vector3 = stage.you.on_blade(0.95)
	await tap(mid(stage.hand)); await wait(0.6)
	var now: Vector3 = stage.you.on_blade(0.95)
	check("Left-handed mirrors him where he stands", stage.lefty and absf((tip.x - before.x) + (now.x - stage.you.centre().x)) < 0.01 and absf(tip.y - now.y) < 0.001)
	check("and his Ochs is now the left one", stage.side_at(stage.data.guards[2], 0) == 0 and not stage.cover.visible)
	await pick(4)
	check("he moves like that too", stage.along == 1.0 and stage.title.text == "Pflug")
	await tap(Vector2(195 + 46, 790)); await wait(0.5)
	check("the cuts are left-handed too, attacker still on the left", stage.lefty and stage.camera.unproject_position(stage.you.centre()).x < stage.camera.unproject_position(stage.them.centre()).x)
	await tap(mid(stage.hand)); await wait(0.5)
	check("and back to right-handed", not stage.lefty and stage.source.text == "" and stage.playing)
	print("TOUCH ", "all passed" if bad == 0 else "%d failed" % bad)
	get_tree().quit()

func mid(b: Control) -> Vector2: return b.get_global_rect().get_center()
func route() -> String: return "" if stage.move.is_empty() else "%s-%s" % [stage.move.from, stage.move.to]
func pick(i: int) -> void:
	stage.dial.go(i); await wait(3.6)
func check(what: String, ok: bool) -> void:
	if not ok: bad += 1
	print("TOUCH ", "ok   " if ok else "FAIL ", what)
func wait(s: float) -> void: await get_tree().create_timer(s).timeout
func touch(i: int, at: Vector2, down: bool) -> void:
	var e := InputEventScreenTouch.new(); e.index = i; e.position = at * scale(); e.pressed = down; Input.parse_input_event(e)
func slide(i: int, a: Vector2, b: Vector2) -> void:
	var e := InputEventScreenDrag.new(); e.index = i; e.position = b * scale(); e.relative = (b - a) * scale(); e.velocity = e.relative * 60; Input.parse_input_event(e)
func scale() -> float: return get_window().size.x / 390.0
func tap(at: Vector2) -> void:
	touch(0, at, true); await get_tree().process_frame; await get_tree().process_frame; touch(0, at, false); await get_tree().process_frame; await get_tree().process_frame
func drag(i: int, a: Vector2, b: Vector2, n: int, rest := 0.25) -> void:
	touch(i, a, true); await get_tree().process_frame
	for k in n: slide(i, a.lerp(b, k / float(n)), a.lerp(b, (k + 1) / float(n))); await get_tree().process_frame
	await wait(rest)
	touch(i, b, false); await get_tree().process_frame; await get_tree().process_frame
