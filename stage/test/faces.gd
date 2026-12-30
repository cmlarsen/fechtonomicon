extends Node

func _ready() -> void:
	OS.low_processor_usage_mode = false
	var stage: Node3D = load("res://stage.tscn").instantiate()
	add_child(stage)
	stage.enter("guards")
	stage.set_process(false)
	stage.title.get_parent().visible = false
	stage.slab_node.visible = false
	get_viewport().transparent_bg = true
	stage.air.background_mode = Environment.BG_CLEAR_COLOR
	RenderingServer.set_default_clear_color(Color(0, 0, 0, 0))
	stage.air.fog_enabled = false
	stage.settle(stage.place(stage.data.guards.map(func(g: Dictionary) -> String: return g.id).find("Pflug")))
	var sk: Skeleton3D = stage.oscar.skeleton
	var at := sk.global_transform * sk.get_bone_global_pose(sk.find_bone("head"))
	var look := at.origin + Vector3(0, 0.07, 0)
	for person: Dictionary in Person.PEOPLE:
		Person.wear(stage.oscar, {"who": person.id, "outfit": "plain" if person.id == "oscar" else "jacket", "dye": 0})
		for mi in sk.find_children("Oscar hand*", "", true, false):
			mi.visible = false
		stage.camera.fov = 20.0
		var front := Vector3(at.basis.z.x, 0, at.basis.z.z).normalized()
		stage.camera.look_at_from_position(look + front.rotated(Vector3.UP, float(OS.get_environment("TURN"))) * 1.35, look)
		for k in 4: await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [OS.get_environment("OUT"), person.id])
	print("DONE")
	get_tree().quit()
