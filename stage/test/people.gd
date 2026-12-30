extends Node

func _ready() -> void:
	var stage: Node3D = load("res://stage.tscn").instantiate()
	add_child(stage)
	stage.enter("guards")
	OS.low_processor_usage_mode = false
	stage.set_process(false)
	stage.title.get_parent().visible = false
	var out := OS.get_environment("OUT")
	var ids: Array = stage.data.guards.map(func(g: Dictionary) -> String: return g.id)
	var at: Vector3 = Vector3.ZERO
	for who in OS.get_environment("WHO").split(","):
		var bits := who.split(":")
		Person.wear(stage.oscar, {"who": bits[0], "outfit": bits[1], "dye": int(bits[2]) if bits.size() > 2 else 0})
		for shot: Dictionary in JSON.parse_string(OS.get_environment("JOBS")):
			if shot.has("move"):
				var track: Dictionary = stage.load_file("res://data/moves/%s.dat" % shot.move)
				stage.oscar.pose(track, track.frames, shot.frame)
				if stage.oscar.skeleton.has_node("Worn give"):
					stage.oscar.skeleton.get_node("Worn give").fresh = true
			else:
				stage.settle(ids.find(shot.guard) + (ids.size() if shot.get("left", false) else 0))
			stage.oscar.clear_trail()
			at = stage.oscar.centre()
			if shot.has("bone"):
				var sk: Skeleton3D = stage.oscar.skeleton
				at = sk.global_transform * sk.get_bone_global_pose(sk.find_bone(shot.bone)).origin
			at.y += shot.get("up", 0.0)
			stage.camera.fov = 30.0
			stage.camera.look_at_from_position(at + Basis(Vector3.UP, shot.yaw) * Basis(Vector3.RIGHT, -0.08) * Vector3(0, 0, shot.far), at)
			for k in 2: await get_tree().process_frame
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("%s/%s-%s.png" % [out, who.replace(":", "-"), shot.name])
	print("DONE")
	get_tree().quit()
