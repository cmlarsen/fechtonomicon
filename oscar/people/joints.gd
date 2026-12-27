extends SceneTree

func _init() -> void:
	var man: Node3D = load("res://oscar.glb").instantiate()
	root.add_child(man)
	var sk: Skeleton3D = man.find_children("*", "Skeleton3D", true, false)[0]
	var out := {}
	for i in sk.get_bone_count():
		var o := sk.get_bone_global_rest(i).origin
		out[sk.get_bone_name(i)] = [o.x, -o.z, o.y]
	FileAccess.open(OS.get_environment("OUT"), FileAccess.WRITE).store_string(JSON.stringify(out, "\t"))
	quit()
