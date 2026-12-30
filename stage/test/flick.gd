extends Node
func _ready() -> void:
	var stage: Node = load("res://stage.tscn").instantiate()
	add_child(stage)
	stage.enter("guards")
	await get_tree().create_timer(0.3).timeout
	var k: float = get_window().size.x / 390.0
	var out := []
	var y: float = stage.dial.global_position.y + 38.0
	for n in 12:
		stage.dial.rest_at(8)
		await get_tree().process_frame
		var e := InputEventScreenTouch.new(); e.index = 0; e.position = Vector2(60, y) * k; e.pressed = true; Input.parse_input_event(e)
		await get_tree().process_frame
		for i in 6:
			var d := InputEventScreenDrag.new(); d.index = 0; d.position = Vector2(60 + 28 * (i + 1), y) * k; d.relative = Vector2(28, 0) * k; d.velocity = d.relative * 60; Input.parse_input_event(d)
			await get_tree().process_frame
		if n % 2 == 1: OS.delay_msec(50); await get_tree().process_frame
		e = InputEventScreenTouch.new(); e.index = 0; e.position = Vector2(228, y) * k; Input.parse_input_event(e)
		await get_tree().process_frame; await get_tree().process_frame
		out.append("%.1f%s" % [stage.dial.speed, " after a hitch" if n % 2 == 1 else ""])
	print("FLICK speed at release, guards a second: ", ", ".join(out))
	print("FLICK ", "every flick coasts" if out.all(func(o: String) -> bool: return o.to_float() < -5.0) else "FAIL some flicks stop dead")
	get_tree().quit()
