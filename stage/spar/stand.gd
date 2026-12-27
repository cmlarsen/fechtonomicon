class_name SparStand
extends RefCounted

const CLOSER := 0.55
const LOW := Vector2(0.5, 0.8)
const HIGH := Vector2(0.72, 0.905)
const LEG := 0.835
const STRAIGHT := 0.965
const SOFT := 0.02

static func upright(track: Dictionary, bones: PackedStringArray) -> Dictionary:
	var out := track.duplicate()
	var n := bones.size()
	var hips := bones.find("hips")
	var hilt := bones.find("feder")
	var legs := []
	for side in ["R", "L"]:
		legs.append(["thigh.", "shin.", "foot."].map(func(b: String) -> int: return bones.find(b + side)))
	var q: PackedFloat32Array = track.q
	var p: PackedFloat32Array = track.p
	for i: int in track.frames:
		var at := i * n
		var body := bone(q, p, at + hips)
		var tops: Array[Transform3D] = []
		var knees: Array[Transform3D] = []
		var feet: Array[Transform3D] = []
		var goals: Array[Transform3D] = []
		for leg: Array in legs:
			tops.append(body * bone(q, p, at + leg[0]))
			knees.append(tops[-1] * bone(q, p, at + leg[1]))
			feet.append(knees[-1] * bone(q, p, at + leg[2]))
			goals.append(Transform3D(feet[-1].basis, nearer(feet[-1].origin)))
		var next := body
		next.origin = nearer(body.origin)
		next.origin.z = lerpf(LOW.y, HIGH.y, (body.origin.z - LOW.x) / (HIGH.x - LOW.x))
		for f in 2:
			var hip := next.basis * body.basis.inverse() * (tops[f].origin - body.origin)
			var away := Vector2(next.origin.x + hip.x - goals[f].origin.x, next.origin.y + hip.y - goals[f].origin.y).length()
			var most := goals[f].origin.z - hip.z + sqrt(maxf(0.04, (LEG * STRAIGHT) ** 2 - away * away))
			next.origin.z = most - SOFT * log(1.0 + exp((most - next.origin.z) / SOFT))
		var up := next.origin - body.origin
		put_place(p, at + hips, next.origin)
		put_place(p, at + hilt, place(p, at + hilt) + up)
		for f in 2:
			var leg: Array = legs[f]
			var hip := Transform3D(tops[f].basis, tops[f].origin + up)
			var bent := two_bones(hip, Transform3D(knees[f].basis, knees[f].origin + up), Transform3D(feet[f].basis, feet[f].origin + up), goals[f])
			put_turn(q, at + leg[0], next.basis.inverse() * bent[0].basis, i, n)
			put_turn(q, at + leg[1], bent[0].basis.inverse() * bent[1].basis, i, n)
			put_turn(q, at + leg[2], bent[1].basis.inverse() * goals[f].basis, i, n)
	out.q = q
	out.p = p
	var ground := bone(track.q, track.p, bones.find("root")).basis
	var from := ground * place(track.p, hips)
	from.y = 0.0
	out.shift = nearer(track.turn * from + track.shift) - track.turn * nearer(from)
	out.stands = track.stands.map(func(s: Array) -> Array: return [s[0], s[1], s[2], nearer(s[3]), s[4], s[5]])
	return out

static func nearer(at: Vector3) -> Vector3:
	return Vector3(at.x * CLOSER, at.y, at.z)

static func bone(q: PackedFloat32Array, p: PackedFloat32Array, b: int) -> Transform3D:
	return Transform3D(Basis(Quaternion(q[b * 4], q[b * 4 + 1], q[b * 4 + 2], q[b * 4 + 3]).normalized()), place(p, b))

static func place(p: PackedFloat32Array, b: int) -> Vector3:
	return Vector3(p[b * 3], p[b * 3 + 1], p[b * 3 + 2])

static func put_place(p: PackedFloat32Array, b: int, at: Vector3) -> void:
	for k in 3:
		p[b * 3 + k] = at[k]

static func put_turn(q: PackedFloat32Array, b: int, turn: Basis, i: int, n: int) -> void:
	var r := turn.orthonormalized().get_rotation_quaternion()
	if i > 0:
		var o := (b - n) * 4
		if r.x * q[o] + r.y * q[o + 1] + r.z * q[o + 2] + r.w * q[o + 3] < 0.0:
			r = -r
	q[b * 4] = r.x
	q[b * 4 + 1] = r.y
	q[b * 4 + 2] = r.z
	q[b * 4 + 3] = r.w

static func two_bones(top: Transform3D, mid: Transform3D, end: Transform3D, goal: Transform3D, soft := 0.0) -> Array[Transform3D]:
	var upper := mid.origin - top.origin
	var lower := end.origin - mid.origin
	var a := upper.length()
	var b := lower.length()
	var old := (end.origin - top.origin).normalized()
	var along := (goal.origin - top.origin).normalized()
	var side := upper - old * upper.dot(old)
	if side.length() < 0.0005:
		side = mid.basis.z - old * mid.basis.z.dot(old)
	var swing := Quaternion(old, along)
	side = (swing * side).normalized()
	var far := clampf(goal.origin.distance_to(top.origin), absf(a - b) + 0.001, (a + b) * 0.9995)
	var part := far / (a + b)
	if part > 0.95:
		far = lerpf(far, (a + b) * (0.95 + 0.049 * tanh((part - 0.95) / 0.049)), soft)
	var c := clampf((a * a + far * far - b * b) / (2.0 * a * far), -1.0, 1.0)
	var joint := top.origin + (along * c + side * sqrt(1.0 - c * c)) * a
	var tip := top.origin + along * far
	top.basis = Basis(Quaternion((swing * upper) / a, (joint - top.origin) / a) * swing) * top.basis
	mid = Transform3D(Basis(Quaternion((swing * lower).normalized(), (tip - joint).normalized()) * swing) * mid.basis, joint)
	return [top, mid, Transform3D(goal.basis, tip)]
