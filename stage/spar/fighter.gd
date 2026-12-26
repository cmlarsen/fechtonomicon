class_name SparMan
extends Man

const GRIP := -0.10
const YIELD := 0.7
const LOOSE := 0.06
const ANKLE := deg_to_rad(43.0)
const ANKLE_SIDE := deg_to_rad(35.0)
const SHIN_IN := Vector2(deg_to_rad(-32.0), deg_to_rad(42.0))
const HIP_WIDE := Vector2(sin(deg_to_rad(-29.0)), sin(deg_to_rad(57.0)))
const HIP_BACK := deg_to_rad(-28.0)
const DRAG := 1.4
const BEAR := 0.3
const LEAN := 0.08
const SLIP := 1.5
const COME_DOWN := 0.1
const REACH := 0.35
const STRAIGHT := 0.96
const CATCH := 0.16
const HURRY := 2.4
const HIP_IN := Vector2(deg_to_rad(-42.0), deg_to_rad(54.0))
const SHUFFLE := 0.28
const MOST := deg_to_rad(34.0)
const EASE := 3.2
static var tracks := {}

var line := SparLine.new()
var time := 0.0
var haste := 1.0
var give := Vector3.ZERO
var see := 0.25
var care := 0.15
var think_at := 0.0
var thinking := false
var weighed := -INF
var feet := [Vector3.ZERO, Vector3.ZERO]
var anchor := Vector3.ZERO
var shuffle := {}
var landing := {}
var strain := [false, false]
var stagger := Vector3.ZERO

static func fetch(id: String) -> Dictionary:
	return FileAccess.open_compressed("res://data/moves/%s.dat" % id, FileAccess.READ, FileAccess.COMPRESSION_ZSTD).get_var()

static func track(id: String) -> Dictionary:
	if not tracks.has(id):
		tracks[id] = fetch(id)
	return tracks[id]

func parts_of(shape_then: Dictionary) -> Array:
	var kept := now
	now = shape_then
	var out := parts()
	now = kept
	return out

func ready_up() -> void:
	for n in ["hand.R", "hand.L"]:
		bones[n] = skeleton.find_bone(n)
	for limb in LIMBS.values():
		for n in [limb[0], limb[1]]:
			bones[n] = skeleton.find_bone(n)
	for n in ["head", "toes.R", "toes.L"]:
		bones[n] = skeleton.find_bone(n)

func take_guard(guard: String, at: Transform3D) -> void:
	line = SparLine.new()
	line.place = at
	line.rest_in(SparLine.from_guard[guard][0])
	line.links[0] = line.links[0].merged({"track": track(line.links[0].id)}, true)
	time = 0.0
	haste = 1.0
	give = Vector3.ZERO
	landed = false
	thinking = false
	weighed = -INF
	feet = [Vector3.ZERO, Vector3.ZERO]
	shuffle = {}
	landing = {}
	stagger = Vector3.ZERO
	put_at(0.0)
	bend()
	now = shape()
	now.middle = centre()
	was = now
	clear_trail()

func follow(plan: SparLine) -> void:
	plan.place = line.place
	line = plan
	for i in line.links.size():
		if not line.links[i].track.has("q"):
			line.links[i] = line.links[i].merged({"track": track(line.links[i].id)}, true)
	line.trim(time)

func put_at(t: float) -> void:
	time = t
	for limb: Array in limbs:
		for bone: int in limb:
			skeleton.set_bone_pose_scale(bone, Vector3.ONE)
	skeleton.set_bone_pose_scale(feder, Vector3.ONE)
	var base := line.pose(self, t, Transform3D.IDENTITY)
	var i := line.link_at(t)
	skeleton.global_transform = line.world(i, t) * base

func planted(foot: int, t: float) -> float:
	var link := line.links[line.link_at(t)]
	if link.has("still") or t >= link.end:
		return 0.0
	var s: float = t - link.start
	var next := INF
	for stand: Array in link.track.stands:
		if stand[0] == "RL"[foot]:
			if s >= stand[1] and s <= stand[2]:
				return 0.0
			if stand[1] > s:
				next = minf(next, stand[1] - s)
	return next

func stepping() -> bool:
	return planted(0, time) > 0.0 or planted(1, time) > 0.0

func walk() -> void:
	var i := line.link_at(was_at)
	var j := line.link_at(time)
	var moved := line.slid(j, time) - line.slid(i, was_at)
	if i != j:
		moved += line.slid(i, INF)
	for f in 2:
		var left := planted(f, time)
		if left == 0.0:
			feet[f] -= moved
		else:
			feet[f] = feet[f].move_toward(feet[f] * maxf(0.0, 1.0 - (time - was_at) / (left + time - was_at)), HURRY / 60.0)

func bears() -> float:
	var most := 0.0
	for f in 2:
		if planted(f, time) == 0.0:
			most = maxf(most, feet[f].length())
	return 1.0 - smoothstep(0.5 * BEAR, BEAR, most)

func come_down() -> void:
	if not landing.is_empty() or not stepping() or stagger.length() > 0.02:
		return
	var here := time
	var goal := feet.duplicate()
	for f in 2:
		var left := planted(f, here)
		if left > 0.0:
			var on: Vector3 = foot_at(f, here + left)
			var other: Vector3 = foot_at(1 - f, here) + feet[1 - f]
			var from: Vector3 = foot_at(f, here)
			var middle := centre()
			var way := SparPlan.level(middle - other).normalized()
			var start: Vector3 = from + feet[f]
			start.y = on.y
			goal[f] = start - from
			var found := false
			for k in 11:
				var spot := start.lerp(on, k / 10.0)
				if way.dot(spot - middle) > 0.12:
					goal[f] = spot - from
					found = true
					break
			var need := way.dot(middle - start) + 0.12
			if not found and need < REACH and feet[1 - f].length() < 0.2:
				goal[f] += way * need
	put_at(here)
	bend()
	for f in 2:
		if planted(f, here) > 0.0:
			goal[f] = in_reach(f, foot_at(f, here), goal[f])
	put_at(here)
	bend()
	var far := maxf(feet[0].distance_to(goal[0]), feet[1].distance_to(goal[1]))
	landing = {"u": 0.0, "long": COME_DOWN + far * 0.25, "dragged": 0.0, "from": feet.duplicate(), "goal": goal}

func in_reach(f: int, from: Vector3, off: Vector3) -> Vector3:
	var limb: Array = limbs[2 + f]
	var hip := skeleton.global_transform * skeleton.get_bone_global_pose(limb[0]).origin
	var knee := skeleton.global_transform * skeleton.get_bone_global_pose(limb[1]).origin
	var foot := skeleton.global_transform * skeleton.get_bone_global_pose(limb[2]).origin
	var leg := (hip.distance_to(knee) + knee.distance_to(foot)) * STRAIGHT
	var spot := from + off
	var out := SparPlan.level(spot - hip)
	var most := sqrt(maxf(0.0, leg * leg - (hip.y - spot.y) ** 2))
	return off - out.normalized() * maxf(0.0, out.length() - most)

func foot_at(f: int, t: float) -> Vector3:
	put_at(t)
	return skeleton.global_transform * skeleton.get_bone_global_pose(limbs[2 + f][2]).origin

func beyond() -> float:
	var spots := PackedVector2Array()
	for side in ["R", "L"]:
		for bone in ["foot.", "toes."]:
			var at: Vector3 = now.spots[bone + side].origin
			spots.append(Vector2(at.x, at.z))
	var hull := Geometry2D.convex_hull(spots)
	var c: Vector3 = now.middle
	var p := Vector2(c.x, c.z)
	if Geometry2D.is_point_in_polygon(p, hull):
		return 0.0
	var out := INF
	for k in hull.size() - 1:
		out = minf(out, p.distance_to(Geometry2D.get_closest_point_to_segment(p, hull[k], hull[k + 1])))
	return out

func slip(delta: float) -> void:
	var out := beyond()
	if out < LEAN:
		return
	var far := SLIP * delta * clampf((out - LEAN) / 0.1, 0.2, 1.0)
	for f in 2:
		if shuffle.get("foot", -1) == f or planted(f, time) > 0.0 and landing.is_empty():
			continue
		feet[f] = home(feet[f], far)
		if not landing.is_empty():
			landing.from[f] = home(landing.from[f], far)
			landing.goal[f] = home(landing.goal[f], far)

static func home(off: Vector3, far: float) -> Vector3:
	return off.move_toward(Vector3(0, off.y, 0), far)

func tidy(delta: float) -> void:
	slip(delta)
	for f in 2:
		if strain[f] and shuffle.get("foot", -1) != f:
			feet[f] = home(feet[f], DRAG * delta)
			if not landing.is_empty() and landing.u >= 1.0 and landing.dragged < 0.15:
				landing.goal[f] = home(landing.goal[f], DRAG * delta)
				landing.dragged += DRAG * delta
	if not landing.is_empty():
		if haste > 0.3:
			landing = {}
			return
		if landing.u < 1.0:
			shuffle = {}
			landing.u = minf(1.0, landing.u + delta / landing.long)
			for f in 2:
				feet[f] = landing.from[f].lerp(landing.goal[f], smoothstep(0.0, 1.0, landing.u))
			return
	if shuffle.is_empty():
		if haste > 0.0 and stepping():
			return
		var f := 0 if feet[0].length() > feet[1].length() else 1
		if stepping():
			f = 0 if planted(0, time) == 0.0 else 1
		if feet[f].length() > (LOOSE if time >= line.length - 0.1 or haste == 0.0 else 0.14):
			shuffle = {"foot": f, "u": 0.0, "long": (CATCH if landed and haste == 0.0 else SHUFFLE) + feet[f].length() * 0.3}
		return
	var foot: int = shuffle.foot
	if planted(foot, time) > 0.0:
		shuffle = {}
		return
	var u: float = shuffle.u
	var next := minf(1.0, u + delta / shuffle.long)
	feet[foot] = feet[foot].move_toward(feet[foot] * (1.0 - smoothstep(0.0, 1.0, next)) / maxf(1e-4, 1.0 - smoothstep(0.0, 1.0, u)), HURRY * delta)
	shuffle.u = next
	if next >= 1.0:
		shuffle = {}

func reel(delta: float) -> void:
	if stagger.length() < 0.001:
		return
	var part := stagger * minf(1.0, delta * 9.0)
	stagger -= part
	shove(part)

func shove(way: Vector3) -> void:
	line.place.origin += way
	for f in 2:
		if not landing.is_empty():
			landing.from[f] -= way
			landing.goal[f] -= way
		if planted(f, time) == 0.0:
			feet[f] -= way

func stand_firm() -> void:
	var into := skeleton.global_transform.basis.inverse()
	for f in 2:
		var lift := 0.05 * sin(PI * shuffle.u) if shuffle.get("foot", -1) == f else 0.0
		strain[f] = false
		if feet[f].length() > 0.002 or lift > 0.0:
			var foot := skeleton.get_bone_global_pose(limbs[2 + f][2])
			foot.origin += into * (feet[f] + Vector3.UP * lift)
			stretch(limbs[2 + f], foot, clampf(feet[f].length() / 0.08, 0.0, 1.0))
			mend(f)

func bend() -> void:
	stand_firm()
	var hilt := skeleton.get_bone_global_pose(feder)
	var shoulders := (skeleton.get_bone_global_pose(limbs[0][0]).origin + skeleton.get_bone_global_pose(limbs[1][0]).origin) / 2.0
	var grip := (hilt * Vector3(0, 0, GRIP)).lerp(shoulders, YIELD)
	anchor = skeleton.global_transform * grip
	var angle := give.length()
	if angle < 0.0005:
		return
	var s := skeleton.global_transform.basis
	var turn := s.inverse() * Basis(give / angle, angle) * s
	var next := Transform3D(turn * hilt.basis, grip + turn * (hilt.origin - grip))
	var ends_now: Array[Transform3D] = []
	for k in 2:
		ends_now.append(next * (hilt.affine_inverse() * skeleton.get_bone_global_pose(limbs[k][2])))
	skeleton.set_bone_global_pose(feder, next)
	for k in 2:
		stretch(limbs[k], ends_now[k])

func mend(f: int) -> void:
	var limb: Array = limbs[2 + f]
	var toes := skeleton.find_bone("toes." + "RL"[f])
	var outward := -1.0 if f == 0 else 1.0
	var up := (skeleton.global_transform.basis.inverse() * Vector3.UP).normalized()
	for k in 2:
		var hip := skeleton.get_bone_global_pose(hips)
		var top := skeleton.get_bone_global_pose(limb[0])
		var knee := skeleton.get_bone_global_pose(limb[1]).origin
		var foot := skeleton.get_bone_global_pose(limb[2])
		var ball := skeleton.get_bone_global_pose(toes)
		var thigh := (knee - top.origin).normalized()
		var shin := (foot.origin - knee).normalized()
		var fore := (thigh * thigh.dot(shin) - shin)
		var way := (foot.origin - top.origin).normalized()
		if fore.length() > 0.12:
			var q := hip.basis.inverse() * thigh
			var ahead := Quaternion(Vector3.DOWN, q) * Vector3.BACK
			var turned := ahead.signed_angle_to(hip.basis.inverse() * fore.normalized(), q) * -outward
			var over := maxf(0.0, turned - HIP_IN.y) + minf(0.0, turned - HIP_IN.x)
			if over != 0.0:
				var roll := Basis(way, over * outward)
				for n: int in [limb[0], limb[1]]:
					var bone := skeleton.get_bone_global_pose(n)
					skeleton.set_bone_global_pose(n, Transform3D(roll * bone.basis, top.origin + roll * (bone.origin - top.origin)))
				var spin := Basis(up, over * outward * signf(way.dot(up)))
				foot.basis = spin * foot.basis
				ball = Transform3D(spin * ball.basis, foot.origin + spin * (ball.origin - foot.origin))
				knee = skeleton.get_bone_global_pose(limb[1]).origin
				shin = (foot.origin - knee).normalized()
		var ahead_of_shin := (thigh - shin * thigh.dot(shin))
		if ahead_of_shin.length() > 0.12:
			var twist := ahead_of_shin.normalized().signed_angle_to(foot.basis.y.slide(shin).normalized(), shin) * -outward
			var over := maxf(0.0, twist - SHIN_IN.y) + minf(0.0, twist - SHIN_IN.x)
			if over != 0.0:
				var spin := Basis(up, over * outward * signf(shin.dot(up)))
				foot.basis = spin * foot.basis
				ball = Transform3D(spin * ball.basis, foot.origin + spin * (ball.origin - foot.origin))
		var side := asin(clampf(-shin.dot(foot.basis.x.normalized()), -1.0, 1.0))
		if absf(side) > ANKLE_SIDE:
			var spin := Basis(up, -(side - signf(side) * ANKLE_SIDE) * 1.2)
			foot.basis = spin * foot.basis
			ball = Transform3D(spin * ball.basis, foot.origin + spin * (ball.origin - foot.origin))
		var toe := foot.basis.y.normalized()
		var bent := atan2(-shin.dot(toe), -shin.dot(foot.basis.z.normalized()))
		if bent > ANKLE:
			var turn := Basis(foot.basis.x.normalized(), -minf(bent - ANKLE, 0.5))
			foot = Transform3D(turn * foot.basis, ball.origin + turn * (foot.origin - ball.origin))
			stretch(limb, foot)
		else:
			skeleton.set_bone_global_pose(limb[2], foot)
		skeleton.set_bone_global_pose(toes, ball)
		if k == 1:
			var q := hip.basis.inverse() * (knee - top.origin).normalized()
			var wide := q.x * outward
			strain[f] = wide > HIP_WIDE.y or wide < HIP_WIDE.x or atan2(q.z, -q.y) < HIP_BACK

func stretch(limb: Array, goal: Transform3D, soft := 0.0) -> void:
	var top := skeleton.get_bone_global_pose(limb[0])
	var mid := skeleton.get_bone_global_pose(limb[1])
	var end := skeleton.get_bone_global_pose(limb[2])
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
	skeleton.set_bone_global_pose(limb[0], top)
	skeleton.set_bone_global_pose(limb[1], mid)
	skeleton.set_bone_global_pose(limb[2], Transform3D(goal.basis, tip))

func ease_back(delta: float) -> void:
	var angle := give.length()
	if angle > 0.0:
		give *= maxf(0.0, angle - EASE * delta * clampf(angle / 0.15, 0.25, 1.0)) / angle

func lean_on(turn: Vector3) -> bool:
	var a := Quaternion(turn.normalized(), turn.length()) if turn.length() > 1e-6 else Quaternion.IDENTITY
	var b := Quaternion(give.normalized(), give.length()) if give.length() > 1e-6 else Quaternion.IDENTITY
	var c := (a * b).normalized()
	if c.w < 0:
		c = -c
	give = c.get_axis() * c.get_angle() if c.get_angle() > 1e-5 else Vector3.ZERO
	if give.length() > MOST:
		give = give.normalized() * MOST
		return false
	return true

func open_to_act() -> bool:
	return time >= line.length - 0.3

func may_rethink() -> bool:
	return line.links.size() > 1 and line.links[-1].act != "" and line.links[-1].act != "back" and time < line.links[-1].start - 0.12

func acting() -> Dictionary:
	return line.links[line.link_at(time)]

func striking() -> bool:
	return line.striking(time) and not landed
