class_name SparMan
extends Man

const GRIP := -0.10
const FLOOR := 0.078
const TOES := 0.028
const HIGH := 0.015
const TRIAL := 8
const ARCS := [0.0, 0.07, 0.14]
const YIELD := 0.7
const LOOSE := 0.06
const ANKLE := deg_to_rad(43.0)
const ANKLE_SIDE := deg_to_rad(31.0)
const ANKLE_REST := deg_to_rad(35.0)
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
const SHUFFLE := 0.18
const MOST := deg_to_rad(34.0)
const EASE := 3.2
const HURRIES := 5.0
const AHEAD := 0.1
const BESIDE := 0.15
const BEHIND := 0.05
const FOOT_WIDE := 0.145
const AROUND := 1.5
const HANGS := 0.01
const ANKLE_HANG := deg_to_rad(27.0)
const GATHERS := 0.6
const GATHER := 0.15
const BEAT := Vector2(0.25, 0.7)
const PLAY := Vector2(0.07, 0.08)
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
var tipped := [false, false]
var stuck := 0.0
var undo := 0.0
var felt := -1.0
var barred: Array[String] = []
var refused: Array[String] = []
var grips: Array[Transform3D] = []
var bound := -1.0
var slow_hand := 0.0
var past := {}
var own_feet := []
var rough_bones := PackedInt32Array()
var stagger := Vector3.ZERO
var drift := Vector3.ZERO
var measure := 2.7
var measure_till := 0.0
var gives_till := 0.0
var last_foot := -1
var gathered := -INF
var alive := 0.0
var beat := 0.0
var heads := Vector2.ZERO
var swung := Vector2.ZERO
var wander := Vector2.ZERO

static func fetch(id: String) -> Dictionary:
	return SparStand.upright(FileAccess.open_compressed("res://data/moves/%s.dat" % id, FileAccess.READ, FileAccess.COMPRESSION_ZSTD).get_var(), SparLine.lib.bones)

static func track(id: String) -> Dictionary:
	if not tracks.has(id):
		tracks[id] = fetch(id)
	return tracks[id]

func ready_up() -> void:
	for n in ["hand.R", "hand.L"]:
		bones[n] = skeleton.find_bone(n)
	for limb in LIMBS.values():
		for n in [limb[0], limb[1]]:
			bones[n] = skeleton.find_bone(n)
	for n in ["head", "toes.R", "toes.L"]:
		bones[n] = skeleton.find_bone(n)
	dress(SparLine.lib.shell)
	SparClear.allow(SparLine.lib.touch)
	for c: Dictionary in SparLine.lib.rough:
		rough_bones.append(skeleton.find_bone(c.bone))

func shape() -> Dictionary:
	var out := super.shape()
	out.middle = centre()
	return out

func keep() -> Dictionary:
	return {"time": time, "haste": haste, "give": give, "feet": feet.duplicate(), "shuffle": shuffle.duplicate(), "landing": landing.duplicate(true), "place": line.place, "stagger": stagger, "strain": strain.duplicate(), "now": now, "landed": landed, "line": line, "grips": grips.duplicate(), "past": past, "carry": carry}

func go_back(to: Dictionary) -> void:
	time = to.time
	haste = to.haste
	grips = to.grips.duplicate()
	past = to.past
	carry = to.carry
	give = to.give
	feet = to.feet.duplicate()
	shuffle = to.shuffle.duplicate()
	landing = to.landing.duplicate(true)
	line.place = to.place
	stagger = to.stagger
	strain = to.strain.duplicate()
	landed = landed or to.landed

func far_from(to: Dictionary) -> float:
	var moved: Vector3 = to.place.origin - line.place.origin
	return maxf(maxf(moved.length(), give.distance_to(to.give) * 0.6), maxf((to.feet[0] - feet[0] + moved).length(), (to.feet[1] - feet[1] + moved).length())) if to.line == line else 0.0

func toward(to: Dictionary, share: float) -> Dictionary:
	var out := to.duplicate()
	out.time = lerpf(time, to.time, share)
	out.give = give.lerp(to.give, share)
	out.feet = [(feet[0] as Vector3).lerp(to.feet[0], share), (feet[1] as Vector3).lerp(to.feet[1], share)]
	out.place = Transform3D(to.place.basis, line.place.origin.lerp(to.place.origin, share))
	return out

func retrace(to: Dictionary) -> void:
	line = to.line
	go_back(to)
	haste = 0.0
	undo = 0.0
	stuck = 0.0
	show_up()

func show_up() -> void:
	put_at(time)
	bend()
	now = shape()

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
	drift = Vector3.ZERO
	measure_till = 0.0
	gives_till = 0.0
	last_foot = -1
	stuck = 0.0
	undo = 0.0
	felt = -1.0
	bound = -1.0
	barred.clear()
	refused.clear()
	grips.clear()
	slow_hand = 0.0
	gathered = -INF
	alive = 0.0
	beat = 0.0
	heads = Vector2.ZERO
	swung = Vector2.ZERO
	wander = Vector2.ZERO
	strain = [false, false]
	tipped = [false, false]
	past = {}
	put_at(0.0)
	bend()
	now = shape()
	was = now
	clear_trail()

func follow(plan: SparLine) -> void:
	plan.place = line.place
	line = plan
	for i in line.links.size():
		if not line.links[i].track.has("q"):
			line.links[i] = line.links[i].merged({"track": track(line.links[i].id)}, true)
	line.trim(time)

func sketch() -> PackedVector3Array:
	var out := PackedVector3Array([now.cross, now.tip])
	for i in rough_bones.size():
		var at := skeleton.global_transform * skeleton.get_bone_global_pose(rough_bones[i])
		out.append(at * (SparLine.lib.rough[i].a as Vector3))
		out.append(at * (SparLine.lib.rough[i].b as Vector3))
	return out

func grasp(id: String, toward: Vector3) -> Dictionary:
	var m: Dictionary = SparLine.lib.moves[id]
	var mirrored := line.place.basis.determinant() < 0.0
	var first: PackedVector3Array = m.frames[0]
	var hip: int = SparLine.lib.parts.find("body") * 2 + 2
	var facing := Basis(Vector3.UP, SparPlan.bearing(toward - centre()))
	if mirrored:
		facing = facing * Basis.from_scale(Vector3(1, 1, -1))
	var here := sketch()
	var at := Transform3D(facing, SparPlan.level((here[hip] + here[hip + 1]) / 2.0) - facing * SparPlan.level((first[hip] + first[hip + 1]) / 2.0))
	var off := PackedVector3Array()
	var there := at * first
	for k in here.size():
		off.append(here[k] - there[k])
	var hips := func(of: PackedVector3Array) -> Vector3: return SparPlan.level(of[thigh("L")] - of[thigh("R")])
	return {"id": id, "at": at, "off": off, "hilt": off[0].length(), "spin": hips.call(here).angle_to(hips.call(there)), "stride": stride(there), "bent": (here[1] - here[0]).angle_to(there[1] - there[0])}

func stride(there: PackedVector3Array) -> float:
	var out := 0.0
	for side in ["R", "L"]:
		var at := thigh(side, "foot.")
		out = maxf(out, SparPlan.level(now.spots["foot." + side].origin - there[at]).length())
	return out

static func thigh(side: String, bone := "thigh.") -> int:
	for i in SparLine.lib.rough.size():
		if SparLine.lib.rough[i].bone == bone + side:
			return 2 + 2 * i
	return 2

func can_take(plan: SparLine) -> bool:
	for arc: float in ARCS:
		plan.links[0].arc = arc
		if tried(plan):
			return true
	return false

func tried(plan: SparLine) -> bool:
	var before := keep()
	var rest := [past, grips, carry, was_at, undo, stuck]
	var last := now
	var good := true
	take_up(plan)
	var long: float = plan.links[0].melt * 1.15
	for k in TRIAL + 1:
		put_at(long * k / TRIAL)
		bend()
		var next := shape()
		if not SparClear.limbs(last, next).is_empty():
			good = false
			break
		last = next
	retrace(before)
	haste = before.haste
	past = rest[0]
	grips = rest[1]
	carry = rest[2]
	was_at = rest[3]
	undo = rest[4]
	stuck = rest[5]
	show_up()
	return good

func take_up(plan: SparLine) -> void:
	past = {"line": line, "time": time}
	grips = ends().slice(0, 2)
	var link := plan.links[0]
	link.track = track(link.id)
	var base := skeleton.find_bone("root")
	var old := skeleton.global_transform
	var stood := [foot_now(0), foot_now(1)]
	var next := plan.world(0, 0.0)
	var into := skeleton.get_bone_pose(base)
	var move := into.affine_inverse() * next.affine_inverse() * old * into
	for n in skeleton.get_bone_count():
		if skeleton.get_bone_parent(n) == base:
			var pose := move * skeleton.get_bone_pose(n)
			skeleton.set_bone_pose_rotation(n, pose.basis.orthonormalized().get_rotation_quaternion())
			skeleton.set_bone_pose_position(n, pose.origin)
	carry_into(link.track, Vector3.ZERO)
	line = plan
	time = 0.0
	was_at = 0.0
	give = Vector3.ZERO
	shuffle = {}
	landing = {}
	put_at(0.0, 0.0)
	for f in 2:
		feet[f] = stood[f] - foot_now(f)
	put_at(0.0)
	bend()

func foot_now(f: int) -> Vector3:
	return skeleton.global_transform * skeleton.get_bone_global_pose(limbs[2 + f][2]).origin

func put_at(t: float, melt_now := -1.0) -> void:
	time = t
	for limb: Array in limbs:
		for bone: int in limb:
			skeleton.set_bone_pose_scale(bone, Vector3.ONE)
	skeleton.set_bone_pose_scale(feder, Vector3.ONE)
	var i := line.link_at(t)
	var u := melt_now if melt_now >= 0.0 else line.melted(t) if i == 0 else 0.0
	own_feet = []
	var goes_to: Array[Transform3D] = []
	if u > 0.0:
		skeleton.global_transform = line.world(i, t) * line.pose(self, t, Transform3D.IDENTITY)
		own_feet = [foot_now(0), foot_now(1)]
		goes_to = ends().slice(0, 2)
	skeleton.global_transform = line.world(i, t) * line.pose(self, t, Transform3D.IDENTITY, u)
	if u > 0.0 and grips.size() == 2:
		var hilt := skeleton.get_bone_global_pose(feder)
		var out := hilt.origin + hilt.basis.z.normalized() * GRIP - skeleton.get_bone_global_pose(limbs[0][0]).origin.lerp(skeleton.get_bone_global_pose(limbs[1][0]).origin, 0.5)
		hilt.origin += out.normalized() * line.links[0].get("arc", 0.0) * 4.0 * u * (1.0 - u)
		skeleton.set_bone_global_pose(feder, hilt)
		for k in 2:
			stretch(limbs[k], hilt * along_handle(goes_to[k], grips[k], u))

static func along_handle(from: Transform3D, to: Transform3D, u: float) -> Transform3D:
	var a := Vector2(from.origin.x, from.origin.y)
	var b := Vector2(to.origin.x, to.origin.y)
	var turn := wrapf(b.angle() - a.angle(), -PI, PI)
	var spot := a.normalized().rotated(turn * u) * lerpf(a.length(), b.length(), u)
	var basis := Basis(Vector3.BACK, turn * u) * from.basis.orthonormalized().slerp((Basis(Vector3.BACK, -turn) * to.basis).orthonormalized(), u)
	return Transform3D(basis, Vector3(spot.x, spot.y, lerpf(from.origin.z, to.origin.z, u)))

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
	for k in range(mini(i, j), maxi(i, j)):
		moved += line.slid(k, INF) * signf(j - i)
	for f in 2:
		var left := planted(f, time)
		if left == 0.0:
			feet[f] -= moved
		else:
			feet[f] = feet[f].move_toward(feet[f] * clampf(1.0 - (time - was_at) / maxf(left + time - was_at, 0.001), 0.0, 1.0), HURRY / 60.0)

func bears() -> float:
	var most := 0.0
	for f in 2:
		if planted(f, time) == 0.0:
			most = maxf(most, feet[f].length())
	return 1.0 - smoothstep(0.5 * BEAR, BEAR, most)

func come_down() -> void:
	if not landing.is_empty() or stagger.length() > 0.02:
		return
	var here := time
	var goal := feet.duplicate()
	put_at(here)
	var high := [height(0), height(1)]
	if not stepping() and maxf(high[0], high[1]) < HIGH:
		put_at(here)
		bend()
		return
	for f in 2:
		var left := planted(f, here)
		if left > 0.0:
			var on: Vector3 = foot_at(f, here + left)
			var other: Vector3 = foot_at(1 - f, here) + feet[1 - f]
			var from: Vector3 = foot_at(f, here)
			var middle := centre()
			var way := SparPlan.level(middle - other).normalized()
			var start: Vector3 = from + feet[f]
			start.y = from.y - high[f]
			on.y = start.y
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
		else:
			goal[f].y = -high[f]
	put_at(here)
	bend()
	for f in 2:
		if planted(f, here) > 0.0:
			goal[f] = in_reach(f, foot_at(f, here), goal[f])
	put_at(here)
	bend()
	var far := maxf(feet[0].distance_to(goal[0]), feet[1].distance_to(goal[1]))
	landing = {"u": 0.0, "long": COME_DOWN + far * 0.25, "dragged": 0.0, "from": feet.duplicate(), "goal": goal}

func height(f: int) -> float:
	var foot := foot_now(f)
	var ball := skeleton.global_transform * skeleton.get_bone_global_pose(skeleton.find_bone("toes." + "RL"[f])).origin
	var from: Vector3 = own_feet[f] if not own_feet.is_empty() else foot
	return minf(from.y - 0.08, ball.y - foot.y + from.y - 0.028)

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
	return own_feet[f] if not own_feet.is_empty() else foot_now(f)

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
	if landing.is_empty() and shuffle.is_empty():
		for f in 2:
			feet[f].y = move_toward(feet[f].y, 0.0, delta)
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
	if not shuffle.has("gather"):
		var ahead := gathers()
		if not ahead.is_empty():
			shuffle = ahead
			last_foot = ahead.foot
	if shuffle.is_empty():
		if haste > 0.0 and stepping():
			return
		var f := 0 if feet[0].length() > feet[1].length() else 1
		if stepping():
			f = 0 if planted(0, time) == 0.0 else 1
		elif drift.length() > 0.15:
			f = 1 - last_foot if last_foot >= 0 else 0 if drift.dot(now.spots["foot.R"].origin - now.spots["foot.L"].origin) > 0.0 else 1
			if feet[1 - f].length() > feet[f].length() + BEHIND:
				f = 1 - f
		else:
			last_foot = -1
		if tipped[1 - f] and not tipped[f] and feet[f].length() < 0.12 and feet[1 - f].length() > 0.03 and planted(1 - f, time) == 0.0:
			f = 1 - f
		if feet[f].length() > (0.03 if tipped[f] else LOOSE if time >= line.length - 0.1 or haste == 0.0 else 0.14):
			shuffle = {"foot": f, "u": 0.0, "long": (CATCH if landed and haste == 0.0 else SHUFFLE) + feet[f].length() * 0.3, "to": drift * AHEAD}
			last_foot = f
		return
	var foot: int = shuffle.foot
	if planted(foot, time) > 0.0:
		shuffle = {}
		return
	var u: float = shuffle.u
	var next := minf(1.0, u + delta / shuffle.long)
	var to: Vector3 = shuffle.to
	var goes: Vector3 = feet[foot].move_toward(to + (feet[foot] - to) * (1.0 - smoothstep(0.0, 1.0, next)) / maxf(1e-4, 1.0 - smoothstep(0.0, 1.0, u)), HURRY * delta)
	if not collides(foot, goes - feet[foot]):
		feet[foot] = goes
	shuffle.u = next
	if next >= 1.0:
		shuffle = {}

func gathers() -> Dictionary:
	var i := line.link_at(time)
	var link := line.links[i]
	if i == 0 or not SparLine.short.has(link.id) or gathered == link.begun or time > link.swing.x or link.slide.length() < 0.08:
		return {}
	gathered = link.begun
	var middle: float = (link.swing.x + link.swing.y) / 2.0
	var foot := 1 if planted(0, middle) > 0.0 else 0
	return {"foot": foot, "u": 0.0, "long": GATHER, "gather": true, "to": line.place.basis * link.before.basis * link.slide * GATHERS}

func collides(foot: int, by: Vector3) -> bool:
	var side := "RL"[foot]
	var other := "RL"[1 - foot]
	var here := toe_line(side)
	var there := toe_line(other)
	var next := Geometry3D.get_closest_points_between_segments(here[0] + by, here[1] + by, there[0], there[1])
	var before := Geometry3D.get_closest_points_between_segments(here[0], here[1], there[0], there[1])
	var far := next[0].distance_to(next[1])
	return far < BESIDE and far < before[0].distance_to(before[1])

func step_around(delta: float) -> void:
	if feet[0].length() + feet[1].length() < 0.02 or not landing.is_empty():
		return
	var off := between_feet()
	if off.length() < FOOT_WIDE:
		feet_apart(minf(FOOT_WIDE - off.length(), AROUND * delta), moving_foot())

func between_feet() -> Vector3:
	var right := toe_line("R")
	var left := toe_line("L")
	var c := Geometry3D.get_closest_points_between_segments(right[0], right[1], left[0], left[1])
	return SparPlan.level(c[0] - c[1])

func moving_foot() -> int:
	return 0 if planted(0, time) > 0.0 else 1 if planted(1, time) > 0.0 else int(shuffle.get("foot", 0 if feet[0].length() > feet[1].length() else 1))

func feet_apart(far: float, foot: int) -> void:
	var off := between_feet()
	if off.length() > 0.001:
		feet[foot] += off.normalized() * far * (1.0 if foot == 0 else -1.0)

func toe_line(side: String) -> Array[Vector3]:
	var foot := SparPlan.level(now.spots["foot." + side].origin)
	var ball := SparPlan.level(now.spots["toes." + side].origin)
	return [foot, ball + (ball - foot) * 0.25]

func reel(delta: float) -> void:
	if stagger.length() < 0.001:
		return
	var part := stagger * minf(1.0, delta * 9.0)
	stagger -= part
	shove(part)

func drive(goal: Vector3, delta: float) -> void:
	var held := 0.5 if tipped[0] or tipped[1] else 1.0
	drift = drift.move_toward(goal * held, HURRIES * delta)
	if drift.length() > 0.001:
		shove(drift * delta)

func resting() -> bool:
	return time >= line.length - 0.02 or line.links[line.link_at(time)].act == "" and not stepping()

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
		tipped[f] = false
		if feet[f].length() > 0.002 or lift > 0.0 or not own_feet.is_empty():
			var foot := skeleton.get_bone_global_pose(limbs[2 + f][2])
			if not own_feet.is_empty():
				foot.origin = skeleton.global_transform.affine_inverse() * (own_feet[f] as Vector3)
			foot.origin += into * (feet[f] + Vector3.UP * lift)
			var low := FLOOR - (skeleton.global_transform * foot.origin).y
			if low > 0.0:
				foot.origin += into * Vector3.UP * low
			stretch(limbs[2 + f], foot, clampf(feet[f].length() / 0.08, 0.0, 1.0))
			mend(f, lift)
			level_toes(f)

func level_toes(f: int) -> void:
	var foot := skeleton.get_bone_global_pose(limbs[2 + f][2])
	var ball := skeleton.get_bone_global_pose(skeleton.find_bone("toes." + "RL"[f])).origin
	var low := TOES - (skeleton.global_transform * ball).y
	if low < 0.002:
		return
	var up := (skeleton.global_transform.basis.inverse() * Vector3.UP).normalized()
	var way := ball - foot.origin
	var long := way.length()
	var axis := way.cross(up).normalized()
	var now_at := asin(clampf(way.dot(up) / long, -1.0, 1.0))
	var turn := Basis(axis, asin(clampf((way.dot(up) + low) / long, -1.0, 1.0)) - now_at)
	skeleton.set_bone_global_pose(limbs[2 + f][2], Transform3D(turn * foot.basis, foot.origin))

func bend() -> void:
	stand_firm()
	var hilt := skeleton.get_bone_global_pose(feder)
	var shoulders := (skeleton.get_bone_global_pose(limbs[0][0]).origin + skeleton.get_bone_global_pose(limbs[1][0]).origin) / 2.0
	var grip := (hilt * Vector3(0, 0, GRIP)).lerp(shoulders, YIELD * (1.0 - 0.5 * alive))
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

func mend(f: int, lift := 0.0) -> void:
	var limb: Array = limbs[2 + f]
	var toes := skeleton.find_bone("toes." + "RL"[f])
	var outward := -1.0 if f == 0 else 1.0
	var up := (skeleton.global_transform.basis.inverse() * Vector3.UP).normalized()
	var off: float = feet[f].length() + (0.05 * sin(PI * shuffle.u) if shuffle.get("foot", -1) == f else 0.0)
	var most := lerpf(ANKLE_REST, ANKLE_SIDE, smoothstep(0.0, 0.03, off))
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
		if absf(side) > most:
			var spin := Basis(up, -(side - signf(side) * most) * 1.3)
			foot.basis = spin * foot.basis
			ball = Transform3D(spin * ball.basis, foot.origin + spin * (ball.origin - foot.origin))
		if lift > 0.0:
			side = asin(clampf(-shin.dot(foot.basis.x.normalized()), -1.0, 1.0))
			if absf(side) > ANKLE_HANG:
				var hang := Basis(foot.basis.y.normalized(), (absf(side) - ANKLE_HANG) * signf(side) * minf(1.0, lift / HANGS))
				if absf(shin.dot(hang * foot.basis.x.normalized())) > absf(shin.dot(foot.basis.x.normalized())):
					hang = hang.inverse()
				foot.basis = hang * foot.basis
				ball = Transform3D(hang * ball.basis, foot.origin + hang * (ball.origin - foot.origin))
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
			tipped[f] = absf(asin(clampf(-(foot.origin - knee).normalized().dot(foot.basis.x.normalized()), -1.0, 1.0))) > ANKLE_SIDE
			strain[f] = wide > HIP_WIDE.y or wide < HIP_WIDE.x or atan2(q.z, -q.y) < HIP_BACK

func stretch(limb: Array, goal: Transform3D, soft := 0.0) -> void:
	var top := skeleton.get_bone_global_pose(limb[0])
	var mid := skeleton.get_bone_global_pose(limb[1])
	var end := skeleton.get_bone_global_pose(limb[2])
	var bent := SparStand.two_bones(top, mid, end, goal, soft)
	for k in 3:
		skeleton.set_bone_global_pose(limb[k], bent[k])

func ease_back(delta: float, to := Vector3.ZERO) -> void:
	var off := give - to
	var angle := off.length()
	if angle > 0.0:
		give = to + off * maxf(0.0, angle - EASE * delta * clampf(angle / 0.15, 0.02, 1.0)) / angle

func play(delta: float, at_rest: bool, random: RandomNumberGenerator) -> Vector3:
	alive = move_toward(alive, 1.0 if at_rest else 0.0, delta / (0.5 if at_rest else 0.12))
	beat -= delta
	if beat <= 0.0:
		beat = lerpf(BEAT.x, BEAT.y, random.randf())
		heads = Vector2(random.randfn(0.0, PLAY.x), random.randfn(0.0, PLAY.y)).limit_length(PLAY.y * 1.8)
	swung += (heads - swung) * minf(1.0, delta * 9.0)
	wander += (swung - wander) * minf(1.0, delta * 9.0)
	var blade := SparPlan.level(now.tip - now.cross)
	var across := Vector3.UP.cross(blade.normalized() if blade.length() > 0.1 else line.place.basis.x)
	return (Vector3.UP * wander.x + across.normalized() * wander.y) * alive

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

func blow_on() -> bool:
	var link := acting()
	return link.act != "" and link.act != "back" and time < line.length - 0.1

func off_track() -> bool:
	return give.length() > 0.02 or maxf(feet[0].length(), feet[1].length()) > 0.02 or line.link_at(time) == 0 and line.melted(time) > 0.0

func striking() -> bool:
	return line.striking(time) and not landed
