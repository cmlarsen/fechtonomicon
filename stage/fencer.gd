class_name Fencer
extends Node3D

const BODY := preload("res://oscar.glb")
const LONG_EDGE := Color("ee4630")
const SHORT_EDGE := Color("ffc52e")
const TRAIL_SECONDS := 0.32
const CUT_SPEED := Vector2(5.0, 10.0)
const IDLE_STEP := 1.0 / 60.0
const JOINTED := [["upper_arm.R", "forearm.R", "hand.R"], ["upper_arm.L", "forearm.L", "hand.L"], ["thigh.R", "shin.R", "foot.R"], ["thigh.L", "shin.L", "foot.L"]]

var skeleton: Skeleton3D
var tint := Color("e0a873")
var trail_tint := Color(1.0, 0.8, 0.36, 0.62)
var trail_mesh := ImmediateMesh.new()
var trail: Array = []
var feder := -1
var hips := -1
var frames_drawn := 0
var carry: Array = []
var only_cuts := false
var limbs: Array = []
var figure: Node3D
var look := {}
var clay: Array[StandardMaterial3D] = []
var one_hand := false
var feder_meshes: Array[MeshInstance3D] = []
var messer_node: Node3D
var rest: Array[Transform3D] = []
var rest_ends: Array[Transform3D] = []
var rested := 0.0
var unspent := 0.0

func setup(body: Color, joint: Color, ribbon: Color) -> Fencer:
	tint = body
	trail_tint = ribbon
	var man := BODY.instantiate()
	add_child(man)
	figure = man
	for player in man.find_children("*", "AnimationPlayer", true, false):
		player.queue_free()
	skeleton = man.find_children("*", "Skeleton3D", true, false)[0]
	feder = skeleton.find_bone("feder")
	hips = skeleton.find_bone("hips")
	limbs = JOINTED.map(func(limb: Array) -> Array: return limb.map(func(bone: String) -> int: return skeleton.find_bone(bone)))
	clay = [finish(body, 0.62, 0.0), finish(joint, 0.6, 0.0)]
	paint(man, clay[0], clay[1])
	build_messer()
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

func repaint(body: Color, joint: Color) -> void:
	tint = body
	clay[0].albedo_color = body
	clay[1].albedo_color = joint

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
				"Feder furniture", "Grip leather":
					mesh.mesh.surface_get_material(s).cull_mode = BaseMaterial3D.CULL_BACK
					if not feder_meshes.has(mesh): feder_meshes.append(mesh)
				"Feder steel":
					mesh.set_surface_override_material(s, steel)
					if not feder_meshes.has(mesh): feder_meshes.append(mesh)
				"True edge red":
					mesh.set_surface_override_material(s, flat(LONG_EDGE))
					if not feder_meshes.has(mesh): feder_meshes.append(mesh)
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
	feder_meshes.append(twin)

func build_messer() -> void:
	var attach := BoneAttachment3D.new()
	attach.name = "MesserAttachment"
	attach.bone_name = "feder"
	skeleton.add_child(attach)
	messer_node = Messer.new().build(finish(Color("dfe4ea"), 0.28, 0.75), finish(Color("9a6b43"), 0.7, 0.0), finish(Color("23282c"), 0.5, 0.3), flat(LONG_EDGE), flat(SHORT_EDGE))
	messer_node.visible = false
	attach.add_child(messer_node)

func set_weapon(kind: String) -> void:
	var is_messer := kind == "messer"
	one_hand = is_messer
	for m in feder_meshes:
		m.visible = not is_messer
	if messer_node != null:
		messer_node.visible = is_messer

func carry_into(track: Dictionary, stepped: Vector3) -> void:
	carry = []
	var base := skeleton.find_bone("root")
	var step := skeleton.get_bone_global_pose(base).basis.inverse() * stepped
	for n in skeleton.get_bone_count():
		var q := Quaternion(track.q[n * 4], track.q[n * 4 + 1], track.q[n * 4 + 2], track.q[n * 4 + 3]).normalized()
		var p := Vector3(track.p[n * 3], track.p[n * 3 + 1], track.p[n * 3 + 2])
		carry.append([(skeleton.get_bone_pose_rotation(n) * q.inverse()).normalized(), skeleton.get_bone_pose_position(n) - p - (step if skeleton.get_bone_parent(n) == base else Vector3.ZERO)])

func tail_of(track: Dictionary, seconds: float, next: Dictionary, stepped: Vector3) -> Array:
	var f := clampf(seconds / track.length * (track.frames - 1), 0.0, track.frames - 1.0)
	var i := mini(int(f), track.frames - 2)
	var u := f - i
	var count := skeleton.get_bone_count()
	var base := skeleton.find_bone("root")
	var step := skeleton.get_bone_global_pose(base).basis.inverse() * stepped
	var out := []
	for n in count:
		var turn := bone_turn(track.q, (i * count + n) * 4).slerp(bone_turn(track.q, ((i + 1) * count + n) * 4), u)
		var spot := bone_spot(track.p, (i * count + n) * 3).lerp(bone_spot(track.p, ((i + 1) * count + n) * 3), u)
		out.append([bone_turn(next.q, n * 4).inverse() * turn, spot - bone_spot(next.p, n * 3) - (step if skeleton.get_bone_parent(n) == base else Vector3.ZERO)])
	return out

func ends() -> Array[Transform3D]:
	var out: Array[Transform3D] = []
	var hilt := skeleton.get_bone_global_pose(feder).affine_inverse()
	var hands := 1 if one_hand else 2
	for i in limbs.size():
		var end := skeleton.get_bone_global_pose(limbs[i][2])
		out.append(hilt * end if i < hands else end)
	return out

func hold(before: Array[Transform3D], guard: Array[Transform3D], after: Array[Transform3D], stepped: Transform3D) -> void:
	var hilt := skeleton.get_bone_global_pose(feder)
	var hands := 1 if one_hand else 2
	for i in limbs.size():
		var from := before[i] if i < hands else stepped * before[i]
		var goal := Transform3D(after[i].basis * guard[i].basis.inverse() * from.basis, after[i].origin + from.origin - guard[i].origin)
		stretch(limbs[i], hilt * goal if i < hands else goal)

func stretch(limb: Array, goal: Transform3D) -> void:
	var top := skeleton.get_bone_global_pose(limb[0])
	var mid := skeleton.get_bone_global_pose(limb[1])
	var end := skeleton.get_bone_global_pose(limb[2])
	var upper := mid.origin - top.origin
	var lower := end.origin - mid.origin
	var a := upper.length()
	var b := lower.length()
	var along := (goal.origin - top.origin).normalized()
	var side := upper - along * upper.dot(along)
	if side.length() < 0.001:
		return
	var far := clampf(goal.origin.distance_to(top.origin), absf(a - b) + 0.001, (a + b) * 0.9999)
	var c := clampf((a * a + far * far - b * b) / (2.0 * a * far), -1.0, 1.0)
	var joint := top.origin + (along * c + side.normalized() * sqrt(1.0 - c * c)) * a
	var tip := top.origin + along * far
	top.basis = Basis(Quaternion(upper / a, (joint - top.origin).normalized())) * top.basis
	mid = Transform3D(Basis(Quaternion(lower / b, (tip - joint).normalized())) * mid.basis, joint)
	skeleton.set_bone_global_pose(limb[0], top)
	skeleton.set_bone_global_pose(limb[1], mid)
	skeleton.set_bone_global_pose(limb[2], Transform3D(goal.basis, tip))
	for bone: int in limb:
		skeleton.set_bone_pose_scale(bone, Vector3.ONE)

func bone_turn(q: PackedFloat32Array, k: int) -> Quaternion:
	return Quaternion(q[k], q[k + 1], q[k + 2], q[k + 3]).normalized()

func bone_spot(p: PackedFloat32Array, k: int) -> Vector3:
	return Vector3(p[k], p[k + 1], p[k + 2])

func pose(track: Dictionary, frames: int, at: float, carried := 0.0, tail := []) -> void:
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
		if not tail.is_empty():
			turn = (turn * tail[n][0]).normalized()
			spot += tail[n][1]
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

func draw_trail(delta: float, pace := 1.0) -> void:
	if trail.is_empty() and delta == 0.0:
		return
	for t in trail:
		t[2] += delta
	while not trail.is_empty() and trail[0][2] > TRAIL_SECONDS:
		trail.pop_front()
	var tip := on_blade(0.745 if one_hand else 0.955)
	if trail.is_empty() or tip.distance_to(trail[-1][1]) > 0.004:
		var speed := tip.distance_to(trail[-1][1]) / maxf(trail[-1][2] * pace, 0.001) if not trail.is_empty() else 0.0
		trail.append([on_blade(0.30 if one_hand else 0.42), tip, 0.0, smoothstep(CUT_SPEED.x, CUT_SPEED.y, speed) if only_cuts else 1.0])
	if trail.size() < 3:
		if frames_drawn > 3:
			trail_mesh.clear_surfaces()
		frames_drawn += 1
		return
	trail_mesh.clear_surfaces()
	trail_mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for i in trail.size():
		var a: Array = trail[maxi(i - 1, 0)]
		var b: Array = trail[i]
		var c: Array = trail[mini(i + 1, trail.size() - 1)]
		var d: Array = trail[mini(i + 2, trail.size() - 1)]
		for k in (4 if i < trail.size() - 1 else 1):
			var u := k / 4.0
			var fade: float = pow(1.0 - lerpf(b[2], c[2], u) / TRAIL_SECONDS, 1.6) * lerpf(b[3], c[3], u)
			trail_mesh.surface_set_color(Color(trail_tint, trail_tint.a * fade * 0.12))
			trail_mesh.surface_add_vertex((b[0] as Vector3).cubic_interpolate(c[0], a[0], d[0], u))
			trail_mesh.surface_set_color(Color(trail_tint, trail_tint.a * fade))
			trail_mesh.surface_add_vertex((b[1] as Vector3).cubic_interpolate(c[1], a[1], d[1], u))
	trail_mesh.surface_end()

func come_to_rest() -> void:
	rest.clear()
	for n in skeleton.get_bone_count():
		rest.append(skeleton.get_bone_pose(n))
	rest_ends = ends()
	rested = 0.0
	unspent = IDLE_STEP

func breathe(delta: float) -> void:
	unspent += delta
	if rest.is_empty() or unspent < IDLE_STEP * 0.9:
		return
	rested += unspent
	unspent = 0.0
	for n in rest.size():
		skeleton.set_bone_pose(n, rest[n])
	var t := rested
	var ease_in := 0.75 * smoothstep(0.0, 1.5, t)
	var breath := ease_in * sin(t * TAU / 4.4)
	var shift := ease_in * sin(t * TAU / 7.3)
	var drift := ease_in * sin(t * TAU / 11.0)
	var late := ease_in * sin(t * TAU / 4.4 - 0.9)
	var up := (skeleton.global_basis.inverse() * Vector3.UP).normalized()
	var along := rest_ends[2].origin - rest_ends[3].origin
	along = (along - up * along.dot(up)).normalized()
	var across := up.cross(along)
	var chest := skeleton.find_bone("chest")
	var head := skeleton.find_bone("head")
	var body := skeleton.get_bone_global_pose(chest)
	var hilt := skeleton.get_bone_global_pose(feder)
	var gaze := skeleton.get_bone_global_pose(head).basis
	var seat := skeleton.get_bone_global_pose(hips)
	seat.origin += along * shift * 0.018 + across * drift * 0.007 + up * (breath * 0.006 - ease_in * 0.012)
	seat.basis = Basis(up, deg_to_rad(1.4) * drift) * seat.basis
	skeleton.set_bone_global_pose(hips, seat)
	for bone: String in ["waist", "ribs", "chest"]:
		turn_bone(skeleton.find_bone(bone), Basis(across, deg_to_rad(0.55) * breath) * Basis(along, deg_to_rad(-0.35) * drift))
	for bone: String in ["clavicle.R", "clavicle.L"]:
		var n := skeleton.find_bone(bone)
		var out := skeleton.get_bone_global_pose(skeleton.get_bone_children(n)[0]).origin - skeleton.get_bone_global_pose(n).origin
		turn_bone(n, Basis(out.cross(up).normalized(), deg_to_rad(2.2) * breath))
	var skull := skeleton.get_bone_global_pose(head)
	skull.basis = Basis(up, deg_to_rad(1.6) * drift) * gaze
	skeleton.set_bone_global_pose(head, skull)
	hilt = skeleton.get_bone_global_pose(chest) * body.affine_inverse() * hilt
	hilt.basis = Basis(across, deg_to_rad(1.1) * late) * Basis(along, deg_to_rad(0.7) * shift) * hilt.basis
	skeleton.set_bone_global_pose(feder, hilt)
	for i in limbs.size():
		if i < 2 and i >= (1 if one_hand else 2):
			continue
		stretch(limbs[i], hilt * rest_ends[i] if i < 2 else rest_ends[i])

func turn_bone(n: int, by: Basis) -> void:
	var at := skeleton.get_bone_global_pose(n)
	at.basis = by * at.basis
	skeleton.set_bone_global_pose(n, at)
