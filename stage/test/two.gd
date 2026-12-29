extends "res://test/touch.gd"

func _ready() -> void:
	stage = load("res://stage.tscn").instantiate()
	add_child(stage)
	await wait(0.4)
	var calls := []
	stage.home.chosen.connect(func(to: String) -> void: calls.append(to))
	for order in [[0, 1], [1, 0]]:
		calls.clear()
		stage.enter("home"); await wait(0.2)
		touch(0, mid(stage.home.cards.guards), true); await wait(0.1)
		touch(1, mid(stage.home.cards.steps), true); await wait(0.1)
		for i in order: touch(i, mid(stage.home.cards[["guards", "steps"][i]]), false); await wait(0.1)
		await wait(0.3)
		check("two fingers on two cards open one screen %s, now %s" % [calls, stage.mode], stage.mode == ["guards", "steps"][order[0]] and stage.dial.coins.size() == stage.shelf().size() and stage.schools.visible == (stage.mode == "guards"))
	print("TOUCH ", bad, " failed" if bad else " all passed")
	get_tree().quit(bad)
