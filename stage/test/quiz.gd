extends "res://test/picker.gd"

var quiz: Quiz

func _ready() -> void:
	seed(int(OS.get_environment("SEED")) if OS.get_environment("SEED") != "" else 3)
	Engine.max_fps = 60
	Engine.time_scale = 2.0
	quiet()
	stage = load("res://stage.tscn").instantiate()
	add_child(stage)
	await calm()
	await wait(0.4)
	quiz = stage.quiz
	var t := int(OS.get_environment("BOOK"))
	Record.file = "user://quiz-test-%d.json" % t
	DirAccess.remove_absolute(Record.file)
	for r: Array in [[9, 6.2], [4, 8.0], [10, 7.1], [8, 5.5], [6, 4.4]].slice(0, 5 - t * 2): Record.add(Tradition.ALL[t].school, r[0], r[1])
	if t > 0: stage.take_tradition(t); await wait(0.5)
	var name: String = Tradition.ALL[t].name
	var was: String = stage.called(stage.guard)
	var left_at: float = stage.guard_dial[stage.school]
	await shot("home-" + name)
	await go("quiz"); await wait(0.9)
	check("%s: the card opens the quiz" % name, stage.mode == "quiz" and quiz.visible and quiz.at == 0 and stage.called(stage.guard) == stage.called(quiz.place()))
	check("nothing on the screen gives the name away", not [stage.title, stage.subtitle, stage.dial, stage.story, stage.gear, stage.timeline, stage.slow, stage.peers].any(func(c: Control) -> bool: return c.visible))
	var kinds := {}
	for i in 10:
		var q: Dictionary = quiz.deck[i]
		await wait(2.6)
		check("%d %s: he stands in %s" % [i + 1, q.kind, q.guard], stage.called(stage.guard) == stage.called(q.place) and stage.along in [0.0, 1.0] and not stage.playing)
		var feet: float = stage.camera.unproject_position(Vector3(stage.focus.x, 0, stage.focus.z)).y / scale()
		var tip: float = stage.camera.unproject_position(stage.oscar.on_blade(0.75 if stage.oscar.one_hand else 0.98)).y / scale()
		if feet > quiz.head.get_global_rect().position.y + 2 or tip < quiz.tally.get_global_rect().end.y - 4: check("  he fits between the count and the question (%d, %d)" % [tip, feet], false)
		var side: float = stage.camera.unproject_position(stage.oscar.on_blade(0.75 if stage.oscar.one_hand else 0.98)).x / scale()
		if side < 4 or side > 386: check("  the point is on the screen (%d)" % side, false)
		var line := quiz.clock.get_global_rect()
		if absf(line.position.x) > 0.01 or absf(line.size.x - 390) > 0.01 or line.position.y < quiz.head.get_global_rect().end.y or line.end.y > quiz.grid.get_global_rect().position.y: check("  the clock is a line across the screen under the question", false)
		if quiz.choices.any(func(b: Button) -> bool: return b.get_global_rect().end.x > 390 or b.size.y > 60): check("  the answers fit", false)
		if not kinds.has(q.kind): await shot("%s-%s-ask" % [name, q.kind])
		var pick: int = q.right if i % 3 != 1 else (int(q.right) + 1) % 4
		var spot := quiz.choices[pick].global_position
		await tap(mid(quiz.choices[pick])); await wait(0.4)
		if quiz.marks.size() != i + 1 or quiz.marks[i] != (pick == q.right) or quiz.next.visible != (pick != q.right): check("  the answer counts", false)
		if quiz.head.text != q.ask or quiz.below.text != "": check("  the question stays and nothing is added", false)
		if pick != q.right and not under(): check("  Next is under the answers", false)
		if quiz.choices[pick].global_position != spot: check("  the answers stay where they are", false)
		await tap(mid(quiz.choices[(pick + 1) % 4])); await wait(0.1)
		if quiz.picked != pick: check("  one answer is enough", false)
		var key: String = q.kind + ("" if pick == q.right else "-wrong")
		if not kinds.has(key): await shot("%s-%s-told" % [name, key])
		kinds[q.kind] = true
		kinds[key] = true
		if pick == q.right:
			await wait(1.0)
			if quiz.at != i + 1: check("  a right answer goes on by itself", false)
		else:
			await wait(1.6)
			if quiz.at != i: check("  a wrong one waits for Next", false)
			await tap(mid(quiz.next)); await wait(0.1)
	await wait(0.6)
	check("the result says 7 of 10 and what was missed", quiz.over() and quiz.head.text == "7 of 10" and quiz.missed().size() > 0 and quiz.missed().all(func(g: String) -> bool: return g in quiz.below.text) and not quiz.grid.visible)
	await shot(name + "-result")
	var rows := Record.rows(quiz.rounds)
	check("this round is among the earlier ones, with its time (%s)" % [rows.map(func(r: Dictionary) -> String: return "%d: %d, %.1f s" % [r.rank, r.right, r.time])], quiz.board.visible and not quiz.clock.visible and quiz.rounds.size() == 6 - t * 2 and rows.any(func(r: Dictionary) -> bool: return r.latest and r.right == 7 and r.time > 0.0 and r.time < 15.0))
	check("and it is kept in the file once", Record.read()[stage.school].size() == 6 - t * 2)
	check("Done and Play again stand side by side under the board", quiz.leave.get_global_rect().end.x < quiz.next.get_global_rect().position.x and quiz.next.get_global_rect().end.x <= 374 and quiz.board.get_global_rect().end.y < quiz.next.get_global_rect().position.y and quiz.head.get_global_rect().position.y > 300)
	await tap(mid(quiz.next)); await wait(0.5)
	check("Play again deals a new round", quiz.at == 0 and quiz.marks.is_empty() and quiz.grid.visible and not quiz.leave.visible and not quiz.board.visible and quiz.next.offset_left == Quiz.EDGE)
	await tap(mid(quiz.choices[wrong(0)])); await wait(0.3)
	check("and Next is under the answers in the second round too", under())
	await tap(mid(quiz.next)); await wait(0.2)
	await tap(mid(quiz.choices[wrong(1)])); await tap(mid(quiz.next)); await wait(0.2)
	await tap(mid(quiz.choices[wrong(2)])); await tap(mid(quiz.next)); await wait(4.5)
	var full: float = Quiz.TIME[quiz.deck[3].kind]
	check("the clock runs once he stands (%.1f of %d)" % [quiz.left, full], quiz.left < full and quiz.left > full - 4.5)
	check("a quick hand leaves him in the right guard", quiz.at == 3 and stage.called(stage.guard) == stage.called(quiz.place()) and not stage.playing)
	touch(0, Vector2(4, 300), true); await get_tree().process_frame
	for k in 4: slide(0, Vector2(4 + k * 20, 300), Vector2(24 + k * 20, 300)); await get_tree().process_frame
	await wait(0.6)
	var held: float = quiz.left
	await wait(0.6)
	check("the clock stands still during a swipe", quiz.left == held)
	touch(0, Vector2(84, 300), false); await wait(0.9)
	check("a short swipe from the edge keeps the question", stage.mode == "quiz" and quiz.visible and quiz.at == 3 and stage.called(stage.guard) == stage.called(quiz.place()))
	quiz.left = 5.05; await wait(0.3); await shot(name + "-hurry")
	quiz.left = 0.2; await wait(0.8)
	check("when it runs out the answer is shown and counts as wrong", quiz.head.text == quiz.deck[3].ask and quiz.marks.size() == 4 and not quiz.marks[3] and quiz.next.visible and under())
	await shot(name + "-late")
	await tap(mid(quiz.choices[quiz.deck[3].right])); await wait(0.2)
	check("and a late tap changes nothing", quiz.marks.size() == 4 and not quiz.marks[3])
	await tap(mid(stage.back)); await wait(0.9)
	check("Back leads home, in the guard he stands in there", stage.mode == "home" and not quiz.visible and stage.called(stage.guard) == was and stage.title.visible)
	await go("guards"); await wait(0.9)
	check("and Guards is as it was", stage.guard_dial[stage.school] == left_at and stage.called(stage.guard) == stage.called(stage.place(int(left_at))) and stage.dial.visible and stage.title.visible and not quiz.visible)
	await tap(mid(stage.back)); await wait(0.9)
	await go("quiz"); await wait(0.9)
	check("the next quiz begins anew", quiz.at == 0 and quiz.marks.is_empty() and quiz.left > 13.0)
	check("a round that was left is not counted", Record.read()[stage.school].size() == 6 - t * 2)
	DirAccess.remove_absolute(Record.file)
	print("TOUCH ", bad, " failed" if bad else " all passed")
	get_tree().quit(bad)

func wrong(i: int) -> int:
	return (int(quiz.deck[i].right) + 1) % 4

func under() -> bool:
	return quiz.next.get_global_rect().position.y >= quiz.grid.get_global_rect().end.y + 8 and quiz.next.get_global_rect().end.y <= stage.get_viewport().get_visible_rect().size.y - 30
