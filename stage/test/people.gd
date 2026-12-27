extends Node

func _ready() -> void:
	var stage: Node3D = load("res://stage.tscn").instantiate()
	add_child(stage)
	OS.low_processor_usage_mode = false
	stage.set_process(false)
	stage.title.get_parent().visible = false
	var out := OS.get_environment("OUT")
	var ids: Array = stage.data.guards.map(func(g: Dictionary) -> String: return g.id)
	var at: Vector3 = Vector3.ZERO
	for who in OS.get_environment("WHO").split(","):
		Person.wear(stage.you.figure, stage.you.skeleton, who)
		for shot: Dictionary in JSON.parse_string(OS.get_environment("JOBS")):
			stage.settle(stage.place(ids.find(shot.guard)))
			stage.you.clear_trail()
			at = stage.you.centre()
			if shot.has("bone"):
				var sk: Skeleton3D = stage.you.skeleton
				at = sk.global_transform * sk.get_bone_global_pose(sk.find_bone(shot.bone)).origin
			at.y += shot.get("up", 0.0)
			stage.camera.fov = 30.0
			stage.camera.look_at_from_position(at + Basis(Vector3.UP, shot.yaw) * Basis(Vector3.RIGHT, -0.08) * Vector3(0, 0, shot.far), at)
			for k in 2: await get_tree().process_frame
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("%s/%s-%s.png" % [out, who, shot.name])
	print("DONE")
	get_tree().quit()
