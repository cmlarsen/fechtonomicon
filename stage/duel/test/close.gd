extends Node

func _ready() -> void:
	Flags.all_on()
	var stage: Node = load("res://stage.tscn").instantiate()
	add_child(stage)
	stage.set_process(false)
	OS.low_processor_usage_mode = false
	await get_tree().process_frame
	stage.enter("duel")
	for layer: CanvasLayer in stage.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	var play: Exchange = stage.bout.play
	stage.bout.set_process(false)
	for k in 4:
		stage._process(1.0 / 60.0)
		await RenderingServer.frame_post_draw
	for job: Array in JSON.parse_string(OS.get_environment("JOBS")):
		play.open(job[1])
		while play.phase == "open":
			play.tick(1.0 / 60.0)
		for i in 18:
			play.tick(1.0 / 60.0)
		play.act(job[0])
		while play.clock < float(job[2]) and play.phase == "play":
			play.tick(1.0 / 60.0)
		play.a.clear_trail()
		play.b.clear_trail()
		var man: Man = [play.a, play.b][int(job[3])]
		var at: Vector3 = man.now.cross - (man.now.tip - man.now.cross).normalized() * 0.1
		stage.camera.fov = 30
		for v in 4:
			var way := Vector3(0, 0.35, 1.4).rotated(Vector3.UP, v * TAU / 4 + 0.4)
			stage.camera.look_at_from_position(at + way, at)
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("%s/%s_%s_%s_%d.png" % [OS.get_environment("OUT"), job[0], job[1], job[2], v])
	get_tree().quit()
