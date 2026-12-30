extends Node

var stage: Node

func _ready() -> void:
	Flags.all_on()
	stage = load("res://stage.tscn").instantiate()
	add_child(stage)
	stage.set_process(false)
	await get_tree().process_frame
	stage.spar.ring.threads = false
	stage.enter("spar")
	stage.spar.ring.random.seed = int(OS.get_environment("SEED"))
	stage.spar.restart()
	var every := int(OS.get_environment("EVERY")) if OS.has_environment("EVERY") else 6
	var from := float(OS.get_environment("FROM"))
	var until := float(OS.get_environment("TO"))
	var k := 0
	stage.fit = stage.room_needed()
	while stage.spar.ring.clock < until:
		stage._process(1.0 / 60.0)
		k += 1
		if stage.spar.ring.clock >= from and k % every == 0:
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("%s/f%05d.png" % [OS.get_environment("OUT"), k])
	for l in stage.spar.ring.log_lines:
		print("FILM ", l)
	get_tree().quit()
