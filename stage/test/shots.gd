extends Node
func _ready() -> void:
	var stage: Node3D = load("res://stage.tscn").instantiate()
	add_child(stage)
	stage.enter("guards")
	var jobs: Array = JSON.parse_string(OS.get_environment("JOBS"))
	for j in jobs:
		if j.mode in ["guards", "cuts"]: stage.tab = 0 if j.get("side", "right") == "left" else 1
		if bool(j.get("lefty", false)) != stage.lefty: stage.change_hands(); stage.passage.rest()
		stage.take_school(j.get("school", stage.school))
		stage.enter(j.mode)
		if j.has("yaw"): stage.yaw = j.yaw
		if j.has("pitch"): stage.pitch = j.pitch
		if j.mode == "guards":
			var ids: Array = stage.data.guards.map(func(g: Dictionary) -> String: return g.id)
			var from: int = ids.find(j.from); var to: int = ids.find(j.get("to", j.from))
			from = stage.place(from); to = stage.place(to)
			stage.settle(from); stage.focus = stage.aim(); stage.dial.rest_at(to % ids.size()); stage.entitle(stage.data.guards[to % ids.size()])
			for act in j.get("acts", []): stage.perform(act)
			if j.has("acts"):
				stage.play(false)
				for k in 12: stage.walk(j.u - (11 - k) * 0.025 / stage.move.length); stage.oscar.draw_trail(0.025)
				stage.move_camera(0.0); stage.show_acts()
			elif from != to:
				stage.begin(from, to); stage.play(false)
				for k in 12: stage.walk(j.u - (11 - k) * 0.025); stage.oscar.draw_trail(0.025)
		elif j.mode == "steps":
			stage.dial.rest_at(int(j.at)); stage.entitle(stage.STEPS[int(j.at)]); stage.open_step(int(j.at)); stage.play(false)
			for k in 12: stage.walk(j.u - (11 - k) * 0.025 / stage.move.length); stage.oscar.draw_trail(0.025)
		elif j.mode == "cuts":
			stage.dial.rest_at(int(j.at)); stage.cut_dial[stage.school] = j.at; stage.open_cut(int(j.at)); stage.play(false)
			for k in 14: stage.seek(j.t - (13 - k) * 0.022); stage.oscar.draw_trail(0.022); stage.bart.draw_trail(0.022)
		stage.dial.queue_redraw()
		if j.mode == "cuts": stage.entitle(stage.cut_list[int(j.at)])
		if j.has("scroll"): stage.dial.value = j.scroll
		if j.get("bare", false): stage.title.get_parent().visible = false
		for k in int(j.get("run", 4)): await get_tree().process_frame
		if not stage.alone(): stage.focus = stage.aim()
		stage.fit = stage.room_needed()
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [OS.get_environment("OUT"), j.name])
	print("fps ", Engine.get_frames_per_second())
	get_tree().quit()
