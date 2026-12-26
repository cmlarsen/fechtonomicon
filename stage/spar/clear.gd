class_name SparClear

const DEEP := 0.004
const BODY := 0.004
const FINE := 0.012
const LIMB := 0.015
const REACH := 0.06
const WRIST_BEND := deg_to_rad(75.0)
const WRIST_IN := deg_to_rad(-28.0)
const WRIST_OUT := deg_to_rad(45.0)
const WRIST := deg_to_rad(4.0)
const KINDS := {"middle": "hand", "thumb": "hand", "toes": "foot", "hips": "waist", "ribs": "chest"}
const NEXT := ["chest clavicle", "clavicle neck", "clavicle upper_arm", "clavicle head", "clavicle clavicle", "chest neck", "chest upper_arm", "chest waist", "chest head", "head neck", "thigh waist", "forearm upper_arm", "forearm hand", "shin thigh", "foot shin", "hand hand"]

static var radii := PackedFloat32Array()
static var names: PackedStringArray = []
static var homes: PackedStringArray = []
static var ends := PackedVector3Array()
static var groups: Array[Vector2i] = []
static var spans := PackedFloat32Array()
static var own: Array[Vector2i] = []
static var allowed := PackedFloat32Array()

static func ready_up(shell: Array) -> void:
	if not radii.is_empty():
		return
	for i in shell.size():
		radii.append(shell[i].r)
		names.append(shell[i].part)
		homes.append(shell[i].bone)
		ends.append(shell[i].a)
		ends.append(shell[i].b)
		if i == 0 or shell[i].from != shell[i - 1].from:
			groups.append(Vector2i(i, i + 1))
		else:
			groups[-1].y = i + 1
	for g in groups:
		var middle := (ends[g.x * 2] + ends[g.y * 2 - 1]) / 2.0
		var far := 0.0
		for i in range(g.x, g.y):
			far = maxf(far, maxf(ends[i * 2].distance_to(middle), ends[i * 2 + 1].distance_to(middle)) + radii[i])
		spans.append(far)
	for x in groups.size():
		for y in range(x + 1, groups.size()):
			if not neighbours(homes[groups[x].x], homes[groups[y].x]):
				own.append(Vector2i(x, y))

static func neighbours(a: String, b: String) -> bool:
	var one := a.get_slice(".", 0)
	var two := b.get_slice(".", 0)
	one = KINDS.get(one, one)
	two = KINDS.get(two, two)
	var side := a.right(1) == b.right(1) or not "." in a or not "." in b
	if one == two:
		return side or one in ["hand", "clavicle"]
	return side and (one + " " + two if one < two else two + " " + one) in NEXT

static func limbs(s0: Dictionary, s1: Dictionary) -> Dictionary:
	for h in 2:
		var over := past_wrist(s1.wrists[h])
		if over > WRIST and over > past_wrist(s0.wrists[h]) + 0.002:
			return {"kind": "wrist", "deep": over, "hand": h}
	var now := middles_of(s1)
	for k in own.size():
		var deep := own_depth(s1, now, k)
		if deep > allowed[k] and deep > own_depth(s0, middles_of(s0), k) + 0.0003:
			return {"kind": "limbs", "deep": deep, "shape": groups[own[k].x].x, "other": groups[own[k].y].x}
	return {}

static func allow(touch: PackedFloat32Array) -> void:
	if not allowed.is_empty():
		return
	var kept: Array[Vector2i] = []
	for i in touch.size():
		if touch[i] > -REACH:
			kept.append(own[i])
			allowed.append(maxf(LIMB, touch[i] + 0.005))
	own = kept

static func middles_of(state: Dictionary) -> PackedVector3Array:
	var out := PackedVector3Array()
	for g in groups:
		out.append((state.shell[g.x * 2] + state.shell[g.y * 2 - 1]) / 2.0)
	return out

static func own_depth(state: Dictionary, middles: PackedVector3Array, k: int) -> float:
	var pair := own[k]
	var out := spans[pair.x] + spans[pair.y] - middles[pair.x].distance_to(middles[pair.y])
	if out < 0.0:
		return out
	out = 0.0
	for i in range(groups[pair.x].x, groups[pair.x].y):
		for j in range(groups[pair.y].x, groups[pair.y].y):
			out = maxf(out, radii[i] + radii[j] - gap(state.shell[i * 2], state.shell[i * 2 + 1], state.shell[j * 2], state.shell[j * 2 + 1]))
	return out

static func past_wrist(w: Vector2) -> float:
	return maxf(0.0, maxf(absf(w.x) - WRIST_BEND, maxf(WRIST_IN - w.y, w.y - WRIST_OUT)))

static func gap(a0: Vector3, a1: Vector3, b0: Vector3, b1: Vector3) -> float:
	var c := Geometry3D.get_closest_points_between_segments(a0, a1, b0, b1)
	return c[0].distance_to(c[1])

static func pierces(a0: Dictionary, a1: Dictionary, b0: Dictionary, b1: Dictionary, skip := -1) -> Dictionary:
	var out := sweep(a0.pommel, a0.tip, a1.pommel, a1.tip, b0.shell, b1.shell, skip)
	return out if not out.is_empty() else sweep(a0.guard[0], a0.guard[1], a1.guard[0], a1.guard[1], b0.shell, b1.shell, skip)

static func depth_in(state: Dictionary, i: int) -> float:
	var a: Vector3 = state.shell[i * 2]
	var b: Vector3 = state.shell[i * 2 + 1]
	return radii[i] + SparShell.STEEL - minf(gap(state.pommel, state.tip, a, b), gap(state.guard[0], state.guard[1], a, b))

static func sweep(p0: Vector3, q0: Vector3, p1: Vector3, q1: Vector3, from: PackedVector3Array, to: PackedVector3Array, skip: int) -> Dictionary:
	var fast := maxf(p0.distance_to(p1), q0.distance_to(q1))
	for i in radii.size():
		var r := radii[i] + SparShell.STEEL
		var k := i * 2
		var move := fast + maxf(from[k].distance_to(to[k]), from[k + 1].distance_to(to[k + 1]))
		if gap(p1, q1, to[k], to[k + 1]) > r + move:
			continue
		if skip == 0 and homes[i].left(5) in ["hand.", "middl", "thumb", "forea"]:
			continue
		var most := maxf(DEEP, r - gap(p0, q0, from[k], from[k + 1]) + 0.0003)
		var n := clampi(ceili(move / FINE), 1, 24)
		for s in range(1, n + 1):
			var u := s / float(n)
			var c := Geometry3D.get_closest_points_between_segments(p0.lerp(p1, u), q0.lerp(q1, u), from[k].lerp(to[k], u), from[k + 1].lerp(to[k + 1], u))
			var deep := r - c[0].distance_to(c[1])
			if deep > most:
				return {"kind": "steel", "deep": deep, "shape": i, "u": u, "way": c[0] - c[1]}
	return {}

static func crosses(a0: Dictionary, a1: Dictionary, b0: Dictionary, b1: Dictionary) -> Dictionary:
	if flips(a0.cross, a0.tip, a1.cross, a1.tip, b0.cross, b0.tip, b1.cross, b1.tip):
		return {"kind": "blades", "deep": 0.0}
	if flips(a0.cross, a0.tip, a1.cross, a1.tip, b0.guard[0], b0.guard[1], b1.guard[0], b1.guard[1]) or flips(b0.cross, b0.tip, b1.cross, b1.tip, a0.guard[0], a0.guard[1], a1.guard[0], a1.guard[1]):
		return {"kind": "guards", "deep": 0.0}
	return {}

static func flips(a0: Vector3, b0: Vector3, a1: Vector3, b1: Vector3, c0: Vector3, d0: Vector3, c1: Vector3, d1: Vector3) -> bool:
	var move := maxf(a0.distance_to(a1), b0.distance_to(b1)) + maxf(c0.distance_to(c1), d0.distance_to(d1))
	if gap(a1, b1, c1, d1) > move + 0.01:
		return false
	var n := clampi(ceili(move / FINE), 1, 24)
	var last := 0.0
	for s in n + 1:
		var u := s / float(n)
		var a := a0.lerp(a1, u)
		var b := b0.lerp(b1, u)
		var c := c0.lerp(c1, u)
		var d := d0.lerp(d1, u)
		var at := Geometry3D.get_closest_points_between_segments(a, b, c, d)
		var x := at[0].distance_to(a) / a.distance_to(b)
		var y := at[1].distance_to(c) / c.distance_to(d)
		if x < 0.002 or x > 0.998 or y < 0.002 or y > 0.998:
			last = 0.0
			continue
		var side := signf((b - a).cross(d - c).dot(a - c))
		if last * side < 0.0:
			return true
		last = side
	return false

static func bodies(a0: Dictionary, a1: Dictionary, b0: Dictionary, b1: Dictionary) -> Dictionary:
	var worst := {}
	var one := middles_of(a1)
	var two := middles_of(b1)
	var low := two[0]
	var high := two[0]
	for y in groups.size():
		var wide := Vector3.ONE * spans[y]
		low = low.min(two[y] - wide)
		high = high.max(two[y] + wide)
	for x in groups.size():
		var wide := Vector3.ONE * spans[x]
		if not AABB(low, high - low).intersects(AABB(one[x] - wide, wide * 2.0)):
			continue
		for y in groups.size():
			if one[x].distance_squared_to(two[y]) > (spans[x] + spans[y]) ** 2:
				continue
			for i in range(groups[x].x, groups[x].y):
				for j in range(groups[y].x, groups[y].y):
					var r := radii[i] + radii[j]
					var c := Geometry3D.get_closest_points_between_segments(a1.shell[i * 2], a1.shell[i * 2 + 1], b1.shell[j * 2], b1.shell[j * 2 + 1])
					var deep := r - c[0].distance_to(c[1])
					if deep < BODY or deep < worst.get("deep", 0.0):
						continue
					if deep > r - gap(a0.shell[i * 2], a0.shell[i * 2 + 1], b0.shell[j * 2], b0.shell[j * 2 + 1]) + 0.0003:
						worst = {"kind": "bodies", "deep": deep, "shape": i, "other": j, "way": c[1] - c[0]}
	return worst
