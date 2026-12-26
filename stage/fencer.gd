class_name Fencer
extends Node3D

const BODY := preload("res://oscar.glb")
const LONG_EDGE := Color("ee4630")
const SHORT_EDGE := Color("ffc52e")
const TRAIL_SECONDS := 0.32

var skeleton: Skeleton3D
var tint := Color("e0a873")
var trail_tint := Color(1.0, 0.8, 0.36, 0.62)
var trail_mesh := ImmediateMesh.new()
var trail: Array = []
var feder := -1
var hips := -1
var frames_drawn := 0
var carry: Array = []

func setup(body: Color, joint: Color, ribbon: Color) -> Fencer:
	tint = body
	trail_tint = ribbon
	var man := BODY.instantiate()
	add_child(man)
	for player in man.find_children("*", "AnimationPlayer", true, false):
		player.queue_free()
	skeleton = man.find_children("*", "Skeleton3D", true, false)[0]
	feder = skeleton.find_bone("feder")
	hips = skeleton.find_bone("hips")
	paint(man, finish(body, 0.62, 0.0), finish(joint, 0.6, 0.0))
	var ribbon_node := MeshInstance3D.new()
	ribbon_node.mesh = trail_mesh
	ribbon_node.material_override = flat(Color.WHITE, true)
	ribbon_node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	ribbon_node.top_level = true
	add_child(ribbon_node)
	trail_mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for point in [Vector3.ZERO, Vector3(0.01, 0, 0), Vector3(0, 0, 0.01)]:
		trail_mesh.surface_set_color(Color(1, 1, 1, 0.004))
		trail_mesh.surface_add_vertex(point)
	trail_mesh.surface_end()
	return self

func finish(color: Color, roughness: float, metallic: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = roughness
	m.metallic = metallic
	return m

func flat(color: Color, vertex := false) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.albedo_color = color
	m.vertex_color_use_as_albedo = vertex
	if vertex:
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	return m

func paint(man: Node, body: Material, joint: Material) -> void:
	var steel := finish(Color("dfe4ea"), 0.28, 0.75)
	for mesh: MeshInstance3D in man.find_children("*", "MeshInstance3D", true, false):
		for s in mesh.mesh.get_surface_count():
			match mesh.mesh.surface_get_material(s).resource_name:
				"Oscar clay", "Oscar face": mesh.set_surface_override_material(s, body)
				"Oscar joint", "Left side blue", "Right side green": mesh.set_surface_override_material(s, joint)
				"Feder steel": mesh.set_surface_override_material(s, steel)
				"True edge red":
					mesh.set_surface_override_material(s, flat(LONG_EDGE))
					add_short_edge(mesh, s)

func add_short_edge(edge: MeshInstance3D, surface: int) -> void:
	var bind := Transform3D()
	for i in edge.skin.get_bind_count():
		var bone := edge.skin.get_bind_name(i)
		if bone == &"":
			bone = skeleton.get_bone_name(edge.skin.get_bind_bone(i))
		if bone == &"feder":
			bind = edge.skin.get_bind_pose(i)
	var flip := bind.affine_inverse() * Transform3D(Basis.from_scale(Vector3(-1, 1, 1)), Vector3.ZERO) * bind
	var arrays := edge.mesh.surface_get_arrays(surface)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	for i in points.size():
		points[i] = flip * points[i]
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_TANGENT] = null
	var mirrored := ArrayMesh.new()
	mirrored.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var twin := MeshInstance3D.new()
	twin.mesh = mirrored
	twin.skin = edge.skin
	twin.material_override = flat(SHORT_EDGE)
	edge.get_parent().add_child(twin)
	twin.skeleton = twin.get_path_to(skeleton)

func carry_into(track: Dictionary, stepped: Vector3) -> void:
	carry = []
	var base := skeleton.find_bone("root")
	var step := skeleton.get_bone_global_pose(base).basis.inverse() * stepped
	for n in skeleton.get_bone_count():
		var q := Quaternion(track.q[n * 4], track.q[n * 4 + 1], track.q[n * 4 + 2], track.q[n * 4 + 3]).normalized()
		var p := Vector3(track.p[n * 3], track.p[n * 3 + 1], track.p[n * 3 + 2])
		carry.append([(skeleton.get_bone_pose_rotation(n) * q.inverse()).normalized(), skeleton.get_bone_pose_position(n) - p - (step if skeleton.get_bone_parent(n) == base else Vector3.ZERO)])

func pose(track: Dictionary, frames: int, at: float, carried := 0.0) -> void:
	var f := clampf(at, 0.0, frames - 1.0)
	var i := mini(int(f), frames - 2)
	var u := f - i
	var count := skeleton.get_bone_count()
	var q: PackedFloat32Array = track.q
	var p: PackedFloat32Array = track.p
	var a := i * count * 4
	var b := a + count * 4
	var c := i * count * 3
	var d := c + count * 3
	for n in count:
		var qa := Quaternion(q[a], q[a + 1], q[a + 2], q[a + 3])
		var qb := Quaternion(q[b], q[b + 1], q[b + 2], q[b + 3])
		var turn := qa.normalized().slerp(qb.normalized(), u)
		var spot := Vector3(p[c], p[c + 1], p[c + 2]).lerp(Vector3(p[d], p[d + 1], p[d + 2]), u)
		if carried > 0.0 and not carry.is_empty():
			turn = Quaternion.IDENTITY.slerp(carry[n][0], carried) * turn
			spot += carry[n][1] * carried
		skeleton.set_bone_pose_rotation(n, turn)
		skeleton.set_bone_pose_position(n, spot)
		a += 4
		b += 4
		c += 3
		d += 3

func on_blade(along: float) -> Vector3:
	return skeleton.global_transform * (skeleton.get_bone_global_pose(feder) * Vector3(0, 0, along))

func centre() -> Vector3:
	return skeleton.global_transform * skeleton.get_bone_global_pose(hips).origin

func clear_trail() -> void:
	trail.clear()
	if frames_drawn > 3:
		trail_mesh.clear_surfaces()

func draw_trail(delta: float) -> void:
	if trail.is_empty() and delta == 0.0:
		return
	for t in trail:
		t[2] += delta
	while not trail.is_empty() and trail[0][2] > TRAIL_SECONDS:
		trail.pop_front()
	var tip := on_blade(0.955)
	if trail.is_empty() or tip.distance_to(trail[-1][1]) > 0.004:
		trail.append([on_blade(0.42), tip, 0.0])
	if trail.size() < 3:
		if frames_drawn > 3:
			trail_mesh.clear_surfaces()
		frames_drawn += 1
		return
	trail_mesh.clear_surfaces()
	trail_mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for t in trail:
		var fade: float = pow(1.0 - t[2] / TRAIL_SECONDS, 1.6)
		trail_mesh.surface_set_color(Color(trail_tint, trail_tint.a * fade * 0.12))
		trail_mesh.surface_add_vertex(t[0])
		trail_mesh.surface_set_color(Color(trail_tint, trail_tint.a * fade))
		trail_mesh.surface_add_vertex(t[1])
	trail_mesh.surface_end()
