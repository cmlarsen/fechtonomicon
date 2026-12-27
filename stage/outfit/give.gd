class_name Give
extends SkeletonModifier3D

const ARM := [["forearm.%s", "hand.%s", 0.055], ["hand.%s", "middle.1.%s", 0.044], ["middle.1.%s", "middle.2.%s", 0.03]]
const POMMEL := -0.31
const BLADE := 0.96
const CROSS := 0.122
const POWER := 2.5
const ROOM := 0.006
const MOST := deg_to_rad(30.0)
const ROUNDS := 7
const FOLLOW := 26.0
const FASTEST := deg_to_rad(360.0)

var cloth: Array[ShaderMaterial] = []
var cage := AABB()
var limbs: Array = []
var feder := -1
var neck := -1
var head := -1
var ends := PackedVector4Array()
var tilt := Vector3.ZERO
var fresh := true

func fit(skeleton: Skeleton3D) -> Give:
	for side in ["R", "L"]:
		for part: Array in ARM:
			limbs.append([skeleton.find_bone(part[0] % side), skeleton.find_bone(part[1] % side), part[2]])
	feder = skeleton.find_bone("feder")
	neck = skeleton.find_bone("neck")
	head = skeleton.find_bone("head")
	ends.resize(16)
	return self

func _process_modification_with_delta(delta: float) -> void:
	var skeleton := get_skeleton()
	measure(skeleton)
	for m in cloth:
		m.set_shader_parameter("press", ends)
	if cage.size == Vector3.ZERO:
		return
	lean(skeleton, delta)
	if tilt.length() > 0.0005:
		var at := skeleton.get_bone_global_pose(neck)
		skeleton.set_bone_global_pose(neck, Transform3D(turned(tilt) * at.basis, at.origin))

func lean(skeleton: Skeleton3D, delta: float) -> void:
	var wish := make_room(skeleton)
	if fresh:
		tilt = wish
		fresh = false
	else:
		tilt += ((wish - tilt) * (1.0 - exp(-FOLLOW * delta))).limit_length(FASTEST * delta)

func measure(skeleton: Skeleton3D) -> void:
	var k := 0
	for limb: Array in limbs:
		put(k, skeleton.get_bone_global_pose(limb[0]).origin, skeleton.get_bone_global_pose(limb[1]).origin, limb[2])
		k += 2
	var steel := skeleton.get_bone_global_pose(feder)
	put(k, steel * Vector3(0, 0, POMMEL), steel * Vector3(0, 0, BLADE), 0.016)
	put(k + 2, steel * Vector3(CROSS, 0, 0), steel * Vector3(-CROSS, 0, 0), 0.012)

func put(k: int, a: Vector3, b: Vector3, r: float) -> void:
	ends[k] = Vector4(a.x, a.y, a.z, r)
	ends[k + 1] = Vector4(b.x, b.y, b.z, r)

func turned(by: Vector3) -> Basis:
	return Basis(by.normalized(), by.length()) if by.length() > 1e-6 else Basis.IDENTITY

func make_room(skeleton: Skeleton3D) -> Vector3:
	var pivot := skeleton.get_bone_global_pose(neck).origin
	var bone := skeleton.get_bone_global_pose(head) * skeleton.get_bone_global_rest(head).affine_inverse()
	var half := cage.size / 2.0
	var by := Vector3.ZERO
	for turn in ROUNDS:
		var at := Transform3D(turned(by), pivot) * Transform3D(Basis.IDENTITY, -pivot) * bone
		var home := at.affine_inverse()
		var middle := at * cage.get_center()
		var total := 0.0
		var sum := Vector3.ZERO
		for k in range(0, ends.size(), 2):
			var a := Vector3(ends[k].x, ends[k].y, ends[k].z)
			var b := Vector3(ends[k + 1].x, ends[k + 1].y, ends[k + 1].z)
			var along := b - a
			var near := (middle - a).dot(along) / along.length_squared()
			var step := 0.06 / along.length()
			for shift: float in [-step, 0.0, step]:
				var p := a + along * clampf(near + shift, 0.0, 1.0)
				var q := home * p - cage.get_center()
				var u := Vector3(absf(q.x) / half.x, absf(q.y) / half.y, absf(q.z) / half.z)
				var f := pow(pow(u.x, POWER) + pow(u.y, POWER) + pow(u.z, POWER), 1.0 / POWER)
				var deep := ends[k].w + ROOM - (f - 1.0) * q.length() / maxf(f, 0.001)
				if deep <= 0.0:
					continue
				var out := (at.basis * Vector3(signf(q.x) * pow(u.x, POWER - 1.0) / half.x, signf(q.y) * pow(u.y, POWER - 1.0) / half.y, signf(q.z) * pow(u.z, POWER - 1.0) / half.z)).normalized()
				var arm := p - pivot
				var swing := arm.cross(-out)
				sum += swing * deep * deep / maxf(swing.length_squared(), 0.012)
				total += deep
		if total == 0.0:
			break
		by += sum / total
		by = by.limit_length(MOST)
	return by
