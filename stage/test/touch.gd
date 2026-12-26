extends Node
var stage: Node
var bad := 0

func _ready() -> void:
	Engine.max_fps = 60
	Engine.time_scale = 2.0
	stage = load("res://stage.tscn").instantiate()
	add_child(stage)
	await wait(0.3)
	check("starts on Ochs", stage.title.text == "Ochs")
	await drag(0, Vector2(330, 686), Vector2(60, 686), 20)
	check("scrolling the row picks nothing", stage.move.is_empty() and stage.title.text == "Ochs" and stage.dial.goal == 2)
	var left_at: float = stage.dial.value
	await wait(1.2)
	check("and the row stays where he left it", stage.dial.value > 4.5 and absf(stage.dial.value - left_at) < 0.2)
	await drag(0, Vector2(330, 686), Vector2(60, 686), 20)
	await tap(coin(8)); await wait(0.2)
	check("a tap far down the row goes straight there from Ochs", route() == "Ochs-Hangetort_other" and stage.playing and stage.title.text == "Hengetort")
	await wait(3.0)
	check("and he arrives, with the coin in the middle", stage.along == 1.0 and not stage.playing and absf(coin(8).x - 195) < 1.0)
	await drag(0, Vector2(60, 686), Vector2(230, 686), 6, 0.0)
	var thrown: float = stage.dial.value
	await wait(0.2)
	check("a flick coasts on", stage.dial.value < thrown - 0.3 and stage.dial.speed != 0.0)
	await tap(Vector2(195, 686)); await wait(0.5)
	check("touching the coasting row only stops it", stage.dial.speed == 0.0 and stage.dial.goal == 8 and not stage.playing)
	await drag(0, Vector2(30, 686), Vector2(380, 686), 8, 0.0); await drag(0, Vector2(30, 686), Vector2(380, 686), 8, 0.0); await wait(1.5)
	check("the row ends at the first guard", absf(coin(0).x - 52) < 1.0 and stage.dial.goal == 8)
	touch(0, coin(1), true); await get_tree().process_frame; slide(0, coin(1), coin(1) + Vector2(30, 0)); await get_tree().process_frame; touch(0, coin(1), false); await wait(0.3)
	check("a small drag is no tap", stage.dial.goal == 8)
	await pick(0)
	check("Zornhut picked", stage.title.text == "Zornhut" and stage.along == 1.0)
	await tap(coin(2))
	while stage.along < 0.2: await get_tree().process_frame
	check("Zornhut to Ochs is one move, with no Vom Tag", route() == "Zornhut-Ochs" and stage.move.via == null and stage.along > 0.0 and stage.along < 1.0)
	stage.dial.go(5)
	check("changing your mind early turns him back first", stage.heading == -1 and stage.waiting == 5)
	await wait(2.6)
	check("then straight to Alber", route() == "Zornhut-Alber" and stage.along == 1.0)
	await tap(coin(5)); await wait(0.3)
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
	await tap(mid(stage.tabs[1]))
	await wait(0.5)
	check("Cuts tab opens the cuts", stage.mode == "cuts" and stage.title.text == "Krumphau" and stage.them.visible)
	check("and it plays", stage.playing and stage.clock > 0.1)
	await tap(coin(2))
	var paused: float = stage.clock
	await wait(0.3)
	check("tapping the current coin pauses", not stage.playing and stage.clock == paused)
	await drag(0, Vector2(60, 620), Vector2(262, 620), 10)
	check("dragging the time line scrubs to 70%", absf(stage.clock / stage.cut.length - 0.7) < 0.03)
	await tap(Vector2(344, 790))
	check("half speed switches on", stage.rate == 0.5)
	await drag(0, Vector2(300, 686), Vector2(174, 686), 9)
	await wait(0.5)
	check("scrolling the cuts leaves the cut alone", stage.title.text == "Krumphau" and stage.dial.goal == 2)
	await tap(coin(3)); await wait(1.0)
	check("a tapped cut loads and plays", stage.title.text == "Zwerchhau" and stage.playing)
	await tap(mid(stage.tabs[0]))
	await wait(0.3)
	check("Guards tab goes back to Alber", stage.mode == "guards" and stage.title.text == "Alber" and not stage.them.visible)
	await pick(2)
	await tap(mid(stage.side_tabs[0])); await wait(0.1)
	check("Left sends him from Ochs right to Ochs left", route() == "Ochs-Ochs_other" and stage.playing and stage.tab == 0)
	await wait(4.0)
	check("and he arrives on the left", stage.along == 1.0 and stage.guard == 15)
	await tap(mid(stage.side_tabs[0])); await wait(0.1)
	check("tapping Left again changes nothing", not stage.playing and stage.guard == 15)
	await pick(4)
	check("the next guard stays on that side", route() == "Ochs_other-Pflug" and stage.title.text == "Pflug")
	check("with the hands on the left of the body", hands() < 0.0)
	await pick(1)
	check("Vom Tag keeps to the left too", route() == "Pflug-Tag_other" and stage.tab == 0)
	await pick(0)
	check("and so does Zornhut after it", route() == "Tag_other-Zornhut_other" and stage.tab == 0)
	stage.dial.go(5); await wait(0.15)
	await tap(mid(stage.side_tabs[1])); await wait(9.0)
	check("changing guard and side at once ends in the right place", stage.called(stage.guard) == "Alber" and stage.tab == 1 and not stage.playing)
	check("the hands are on the right of the body", hands() > 0.0)
	await pick(2)
	var before: float = stage.you.on_blade(0.0).x - stage.you.centre().x
	await tap(mid(stage.hand)); await wait(0.6)
	check("Left-handed keeps the guard and the side", stage.lefty and stage.tab == 1 and stage.title.text == "Ochs" and stage.called(stage.guard) == "Ochs_other" and not stage.cover.visible)
	check("and he faces the other way", signf(stage.you.on_blade(0.0).x - stage.you.centre().x) == -signf(before))
	await pick(4)
	check("he moves like that too", stage.along == 1.0 and stage.title.text == "Pflug")
	await tap(mid(stage.tabs[1])); await wait(0.5)
	check("the cuts are left-handed too, attacker still on the left", stage.lefty and stage.camera.unproject_position(stage.you.centre()).x < stage.camera.unproject_position(stage.them.centre()).x)
	await tap(mid(stage.hand)); await wait(0.5)
	check("and back to right-handed", not stage.lefty and stage.playing)
	print("TOUCH ", "all passed" if bad == 0 else "%d failed" % bad)
	get_tree().quit()

func coin(i: int) -> Vector2: return Vector2(stage.dial.place_of(i), 686)
func mid(b: Control) -> Vector2: return b.get_global_rect().get_center()
func hands() -> float: return (stage.you.on_blade(-0.15) - stage.you.centre()).dot(Basis(Vector3.UP, stage.FACING) * Vector3.BACK)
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
