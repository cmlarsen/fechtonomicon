class_name Person

const PEOPLE := [
	{"id": "oscar", "name": "Plain figure"},
	{"id": "man-a", "name": "Man 1"},
	{"id": "man-b", "name": "Man 2"},
	{"id": "woman-a", "name": "Woman 1"},
	{"id": "woman-b", "name": "Woman 2"},
]
const OUTFITS := [
	{"id": "plain", "name": "Plain", "parts": []},
	{"id": "kit", "name": "Mask", "parts": ["body cut", "eyes", "brows", "hair tucked", "stockings", "shoes03", "plunder", "band", "jacket", "sleeves", "mask"]},
	{"id": "jacket", "name": "Jacket", "parts": ["body cut", "eyes", "brows", "hair", "stockings", "shoes03", "plunder", "band", "jacket", "sleeves"]},
	{"id": "braces", "name": "Braces", "parts": ["body cut", "eyes", "brows", "hair", "shirt", "collar", "braces", "stockings", "shoes03", "plunder", "band"]},
	{"id": "norse", "name": "Tunic", "parts": ["body", "eyes", "brows", "hair", "tunic", "pants", "boots"]},
]
const CLAYS := [
	{"name": "Beige", "dye": Color("e0a873"), "joint": Color("b9824f")},
	{"name": "Blue", "dye": Color("6d8ba3"), "joint": Color("4d6a82")},
	{"name": "Green", "dye": Color("7f9a72"), "joint": Color("5f7a53")},
	{"name": "Rose", "dye": Color("c48a86"), "joint": Color("a06a66")},
	{"name": "Bone", "dye": Color("d8d0c0"), "joint": Color("b3aa98")},
	{"name": "Slate", "dye": Color("6a6f78"), "joint": Color("4c5058")},
]
const DYES := [
	{"name": "Red", "dye": Color("b5161c")},
	{"name": "Blue", "dye": Color("1d4a9c")},
	{"name": "Green", "dye": Color("22683a")},
	{"name": "Gold", "dye": Color("d29a22")},
	{"name": "White", "dye": Color("d9d4c8")},
	{"name": "Black", "dye": Color("2a2a2f")},
]
const FLESH := ["body", "body cut", "eyes", "hair", "hair tucked", "brows"]
const HAIR := ["hair", "hair tucked", "brows"]
const BARE := ["head", "neck", "hand"]
const FIRM := ["head", "neck"]
const DYED := ["red", "tunic"]
const CLOTH := {
	"red": ["b5161c", "herringbone", 0.62], "black": ["0d0d10", "herringbone", 0.6], "shirt": ["b9b5aa", "linen", 0.9], "stockings": ["141418", "wool", 0.95],
	"jacket": ["1b1b1f", "herringbone", 0.8], "webbing": ["0a0a0c", "herringbone", 0.5], "bib": ["111114", "herringbone", 0.75],
	"buckle": ["08080a", "", 0.35], "rubber": ["0c0c0e", "", 0.35], "stud": ["d8dadd", "", 0.25],
}
const PRESSED := {"plunder": 0.006, "band": 0.004, "jacket": 0.0, "shirt": 0.010, "braces": 0.0, "tunic": 0.0, "pants": 0.008, "body": 0.014, "mask": 0.0}
const FACE := Vector3(0.17, 0.25, 0.21)

static var loaded := {}

static func shades(look: Dictionary) -> Array:
	return CLAYS if look.outfit == "plain" else DYES

static func wear(fencer: Fencer, look: Dictionary) -> void:
	var skeleton := fencer.skeleton
	for old in skeleton.get_children():
		if String(old.name).begins_with("Worn"):
			skeleton.remove_child(old)
			old.queue_free()
	var outfit: Dictionary = OUTFITS.filter(func(o: Dictionary) -> bool: return o.id == look.outfit)[0]
	var oscar: bool = look.who == "oscar"
	var plain: bool = outfit.parts.is_empty()
	var dye: Dictionary = shades(look)[look.dye]
	var clay: Dictionary = dye if plain else CLAYS[look.get("clay", 0)]
	fencer.repaint(clay.dye, clay.joint)
	var hand: Material = null
	if not plain:
		var from := "man-a" if oscar else String(look.who)
		if not loaded.has(from):
			loaded[from] = open(from)
		var person: Dictionary = loaded[from]
		var give := Give.new()
		give.name = "Worn give"
		give.fit(skeleton)
		for name: String in outfit.parts:
			if oscar and name in FLESH:
				continue
			give.cloth.append_array(put_on(skeleton, person.parts[name], name, dye.dye))
		if "mask" in outfit.parts:
			give.cage = person.cage
		elif not oscar:
			give.cage = AABB(Vector3(-FACE.x / 2.0, person.crown - FACE.y, person.middle - FACE.z / 2.0), FACE)
		skeleton.add_child(give)
		hand = null if oscar else person.hand
	for mi: MeshInstance3D in fencer.figure.find_children("Oscar*", "MeshInstance3D", true, false):
		var is_hand := String(mi.name).begins_with("Oscar hand")
		var kind := String(mi.name).trim_prefix("Oscar ").trim_suffix("_R").trim_suffix("_L")
		mi.visible = plain or is_hand or (oscar and kind in BARE)
		mi.material_override = hand if is_hand else null

static func put_on(skeleton: Skeleton3D, part: Dictionary, name: String, dye: Color) -> Array[ShaderMaterial]:
	var node := MeshInstance3D.new()
	node.name = "Worn " + name
	node.mesh = part.mesh
	var skin := Skin.new()
	for bone: String in part.bones:
		var at := skeleton.find_bone(bone)
		skin.add_bind(at, skeleton.get_bone_global_rest(at).affine_inverse())
	node.skin = skin
	skeleton.add_child(node, true)
	node.skeleton = NodePath("..")
	var out: Array[ShaderMaterial] = []
	for s in part.mesh.get_surface_count():
		var from: StandardMaterial3D = part.mesh.surface_get_material(s)
		var kind := from.resource_name.trim_prefix("sewn ")
		if kind == "wire":
			continue
		var m := ShaderMaterial.new()
		if name in HAIR:
			m.shader = preload("res://outfit/hair.gdshader")
			m.set_shader_parameter("strands", from.albedo_texture)
			m.set_shader_parameter("rough", from.roughness)
			node.set_surface_override_material(s, m)
			continue
		m.shader = preload("res://outfit/wear.gdshader")
		if kind in CLOTH:
			var cloth: Array = CLOTH[kind]
			m.set_shader_parameter("dye", dye if kind in DYED else Color(cloth[0]))
			m.set_shader_parameter("rough", cloth[2])
			m.set_shader_parameter("metal", 0.7 if kind == "stud" else 0.0)
			if cloth[1] != "":
				m.set_shader_parameter("weave", load("res://outfit/cloth/%s.jpg" % cloth[1]))
				m.set_shader_parameter("bumps", load("res://outfit/cloth/%s_n.jpg" % cloth[1]))
				m.set_shader_parameter("brighten", 1.4)
		else:
			m.set_shader_parameter("weave", from.albedo_texture)
			m.set_shader_parameter("bumps", from.normal_texture)
			m.set_shader_parameter("repeat", 1.0)
			m.set_shader_parameter("rough", 0.9 if name in PRESSED else from.roughness)
			if name in DYED:
				m.set_shader_parameter("dye", dye.lerp(Color.WHITE, 0.35))
		if name in PRESSED and kind not in ["rubber", "stud"]:
			m.set_shader_parameter("slack", PRESSED[name])
			m.set_shader_parameter("pressing", 8)
			out.append(m)
		node.set_surface_override_material(s, m)
	return out

static func open(id: String) -> Dictionary:
	var scene: Node = load("res://people/%s.glb" % id).instantiate()
	var out := {"parts": {}, "cage": AABB(), "hand": StandardMaterial3D.new(), "crown": 0.0, "middle": 0.0}
	out.hand.roughness = 0.55
	for mi: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		var bones := []
		for i in mi.skin.get_bind_count():
			bones.append(String(mi.skin.get_bind_name(i)))
		var name := String(mi.name).replace("_", " ")
		for s in mi.mesh.get_surface_count():
			var m := mi.mesh.surface_get_material(s) as StandardMaterial3D
			if m.resource_name == "sewn wire":
				m.albedo_texture = preload("res://outfit/cloth/wire.png")
				m.uv1_scale = Vector3(30, 30, 1)
				m.roughness = 0.4
				m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
				m.cull_mode = BaseMaterial3D.CULL_BACK
				m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
				out.cage = bounds(mi.mesh, s, -INF)
			if name == "body cut":
				out.hand.albedo_color = tone(mi, m)
				var skull := bounds(mi.mesh, s, 1.62)
				out.crown = skull.end.y + 0.008
				out.middle = skull.get_center().z
		out.parts[name] = {"mesh": firm(mi.mesh, bones) if name == "body" else mi.mesh, "bones": bones}
	scene.free()
	return out

static func firm(mesh: Mesh, bones: Array) -> ArrayMesh:
	var out := ArrayMesh.new()
	for s in mesh.get_surface_count():
		var a := mesh.surface_get_arrays(s)
		var by: PackedInt32Array = a[Mesh.ARRAY_BONES]
		var weights: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]
		var count: int = a[Mesh.ARRAY_VERTEX].size()
		var each := by.size() / count
		var hold: PackedVector2Array = a[Mesh.ARRAY_TEX_UV2]
		for i in by.size():
			if bones[by[i]] in FIRM:
				hold[i / each].x = minf(1.0, hold[i / each].x + weights[i])
		a[Mesh.ARRAY_TEX_UV2] = hold
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS if each == 8 else 0)
		out.surface_set_material(s, mesh.surface_get_material(s))
	return out

static func bounds(mesh: Mesh, surface: int, above: float) -> AABB:
	var points: PackedVector3Array = mesh.surface_get_arrays(surface)[Mesh.ARRAY_VERTEX]
	var box := AABB()
	for p in points:
		if p.y > above:
			box = AABB(p, Vector3.ZERO) if box == AABB() else box.expand(p)
	return box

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
		if absf(points[i].x) > 0.35 and points[i].y < 1.06:
			var c := image.get_pixelv(Vector2i((uvs[i].posmod(1.0) * Vector2(image.get_size() - Vector2i.ONE))))
			sum += Vector3(c.r, c.g, c.b)
			count += 1
	return Color(0.75, 0.6, 0.5) if count == 0 else Color(sum.x / count * 0.95, sum.y / count * 0.88, sum.z / count * 0.84)
