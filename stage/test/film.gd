extends Node
func _ready() -> void:
	var stage: Node = load("res://stage.tscn").instantiate()
	add_child(stage)
	await get_tree().process_frame
	stage.set_process(false)
	var n := 0
	for g in OS.get_environment("PICKS").split(","):
		stage.dial.goal = int(g); stage.dial.value = int(g); stage.on_chosen(int(g)); stage.dial.queue_redraw()
		var k := 0
		while stage.playing:
			stage.step_change(1.0 / 60.0); stage.move_camera(1.0 / 60.0); stage.you.draw_trail(1.0 / 60.0)
			if k % 10 == 0:
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png("%s/%03d.png" % [OS.get_environment("OUT"), n]); n += 1
			k += 1
	get_tree().quit()
