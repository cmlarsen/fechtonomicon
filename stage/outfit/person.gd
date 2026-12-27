class_name Person

const FLESH := ["body", "eyes", "hair", "brows"]
const BARE := ["head", "neck", "hand"]

static var loaded := {}

static func wear(man: Node3D, skeleton: Skeleton3D, id: String) -> void:
	for old in skeleton.get_children():
		if String(old.name).begins_with("Worn"):
			skeleton.remove_child(old)
			old.queue_free()
	var hand: Material = null
	var oscar := id.begins_with("oscar-")
	if oscar:
		id = id.replace("oscar-", "man-a-")
	if id != "":
		if not loaded.has(id):
			loaded[id] = open(id)
		var binds := {}
		for part: Dictionary in loaded[id].parts:
			if oscar and part.name in FLESH:
				continue
			var node := MeshInstance3D.new()
			node.name = "Worn " + part.name
			node.mesh = part.mesh
			var skin := Skin.new()
			for bone: String in part.bones:
				var at := skeleton.find_bone(bone)
				skin.add_bind(at, skeleton.get_bone_global_rest(at).affine_inverse())
			node.skin = skin
			skeleton.add_child(node, true)
			node.skeleton = NodePath("..")
		hand = null if oscar else loaded[id].hand
	for mi: MeshInstance3D in man.find_children("Oscar*", "MeshInstance3D", true, false):
		var is_hand := String(mi.name).begins_with("Oscar hand")
		var kind := String(mi.name).trim_prefix("Oscar ").trim_suffix("_R").trim_suffix("_L")
		mi.visible = id == "" or is_hand or (oscar and kind in BARE)
		mi.material_override = hand if is_hand else null

static func open(id: String) -> Dictionary:
	var scene: Node = load("res://people/%s.glb" % id).instantiate()
	var parts := []
	var hand := StandardMaterial3D.new()
	hand.roughness = 0.55
	for mi: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		var bones := []
		for i in mi.skin.get_bind_count():
			bones.append(String(mi.skin.get_bind_name(i)))
		var m := mi.mesh.surface_get_material(0) as StandardMaterial3D
		if mi.mesh.surface_get_material(0).resource_name.begins_with("sewn"):
			for s in mi.mesh.get_surface_count():
				var cloth := mi.mesh.surface_get_material(s) as StandardMaterial3D
				cloth.cull_mode = BaseMaterial3D.CULL_DISABLED
				if cloth.resource_name == "sewn wire":
					cloth.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
					cloth.cull_mode = BaseMaterial3D.CULL_BACK
					cloth.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		if mi.name in ["hair", "brows"]:
			m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
			m.alpha_scissor_threshold = 0.35
			m.alpha_antialiasing_mode = BaseMaterial3D.ALPHA_ANTIALIASING_ALPHA_TO_COVERAGE
			m.cull_mode = BaseMaterial3D.CULL_DISABLED
		if mi.name == "body":
			hand.albedo_color = tone(mi, m)
		parts.append({"name": String(mi.name), "mesh": mi.mesh, "bones": bones})
	scene.free()
	return {"parts": parts, "hand": hand}

static func tone(mi: MeshInstance3D, m: StandardMaterial3D) -> Color:
	var image := m.albedo_texture.get_image()
	if image.is_compressed():
		image.decompress()
	var a := mi.mesh.surface_get_arrays(0)
	var points: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var uvs: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]
	var sum := Vector3.ZERO
	var count := 0
	for i in points.size():
		if absf(points[i].x) > 0.37 and points[i].y < 1.0:
			var c := image.get_pixelv(Vector2i((uvs[i].posmod(1.0) * Vector2(image.get_size() - Vector2i.ONE))))
			sum += Vector3(c.r, c.g, c.b)
			count += 1
	return Color(0.75, 0.6, 0.5) if count == 0 else Color(sum.x / count * 0.95, sum.y / count * 0.88, sum.z / count * 0.84)
