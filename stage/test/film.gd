extends Node
func _ready() -> void:
	var stage: Node = load("res://stage.tscn").instantiate()
	add_child(stage)
	stage.enter("guards")
	await get_tree().process_frame
	stage.set_process(false)
	var n := 0
	stage.lefty = OS.get_environment("HAND") == "left"
	if OS.get_environment("SCHOOL") != "": stage.take_school(OS.get_environment("SCHOOL")); stage.passage.rest()
	if OS.get_environment("STEP") != "": stage.enter("steps")
	for one in OS.get_environment("STEP").split(",", false):
		stage.dial.rest_at(int(one)); stage.entitle(stage.STEPS[int(one)]); stage.open_step(int(one)); stage.prints.show_at(0.0, 0)
		for k in 280:
			stage.step_change(1.0 / 60.0); stage.move_camera(1.0 / 60.0); stage.oscar.draw_trail(1.0 / 60.0)
			if k % 16 == 0:
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png("%s/%03d.png" % [OS.get_environment("OUT"), n]); n += 1
	if OS.get_environment("ACTS") != "":
		stage.settle(int(OS.get_environment("FROM"))); stage.focus = stage.aim()
		for act in OS.get_environment("ACTS").split(","): stage.perform(act)
		stage.dial.rest_at(stage.guard % stage.data.guards.size()); stage.dial.queue_redraw()
	for g in OS.get_environment("PICKS").split(",", OS.get_environment("ACTS") != "" or OS.get_environment("STEP") == ""):
		if g != "": stage.dial.rest_at(int(g)); stage.on_chosen(int(g)); stage.dial.queue_redraw()
		var k := 0
		while stage.playing:
			stage.step_change(1.0 / 60.0); stage.move_camera(1.0 / 60.0); stage.oscar.draw_trail(1.0 / 60.0, stage.tempo / stage.CHANGE_PACE); stage.show_acts()
			if k % maxi(1, int(OS.get_environment("EVERY")) if OS.has_environment("EVERY") else 10) == 0:
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png("%s/%03d.png" % [OS.get_environment("OUT"), n]); n += 1
			k += 1
	get_tree().quit()
