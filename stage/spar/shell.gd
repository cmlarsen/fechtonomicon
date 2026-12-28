class_name SparShell

const FIT := {
	"head": ["tube", 3, "head"], "neck": ["tube", 1, "neck"],
	"chest": ["slab", 4, "chest"], "ribs": ["slab", 3, "body"], "waist": ["slab", 1, "body"], "pelvis": ["slab", 3, "body"],
	"yoke": ["tube", 1, "shoulder"], "shoulder": ["tube", 1, "shoulder"], "upper arm": ["tube", 2, "arm"], "elbow": ["tube", 1, "arm"], "forearm": ["tube", 3, "forearm"],
	"thigh": ["tube", 4, "leg"], "knee": ["tube", 1, "leg"], "shin": ["tube", 3, "leg"], "ankle": ["tube", 1, "leg"],
	"foot": ["tube", 2, "leg"], "toes": ["tube", 1, "leg"], "hand": ["tube", 2, "hand"], "fingers": ["tube", 2, "hand"], "knuckles": ["tube", 2, "hand"], "thumb": ["tube", 1, "hand"],
}
const GUARD := 0.122
const POMMEL := -0.322
const STEEL := 0.009

static func clouds(man: Node3D, skeleton: Skeleton3D) -> Dictionary:
	var out := {}
	for mi: MeshInstance3D in man.find_children("Oscar*", "MeshInstance3D", true, false):
		if mi.name.contains("pin") or mi.name.contains("core"):
			continue
		var side := mi.name.right(1) if mi.name.right(2) in ["_R", "_L"] else ""
		var kind := String(mi.name).trim_prefix("Oscar ").trim_suffix("_" + side) if side else String(mi.name).trim_prefix("Oscar ")
		var points := PackedVector3Array()
		if mi.skin == null:
			var bone: int = (mi.get_parent() as BoneAttachment3D).bone_idx
			var into := mi.transform
			for s in mi.mesh.get_surface_count():
				for v: Vector3 in mi.mesh.surface_get_arrays(s)[Mesh.ARRAY_VERTEX]:
					points.append(into * v)
			out[[kind, side]] = {"bone": skeleton.get_bone_name(bone), "points": points}
			continue
		for part: Array in skinned(mi, skeleton):
			var name: String = part[1]
			var group := kind
			var home := kind + "." + side
			if kind == "foot" and name.begins_with("toes"):
				group = "toes"
				home = name
			elif kind == "hand":
				if name.begins_with("thumb"):
					group = "thumb"
					home = "thumb.2." + side
				elif name.contains(".3.") or name.contains(".2."):
					group = "fingers"
					home = "middle.2." + side
				elif name.contains(".1."):
					group = "knuckles"
					home = "middle.1." + side
			var bone := skeleton.find_bone(home)
			var at := out.get_or_add([group, side], {"bone": home, "points": PackedVector3Array()}) as Dictionary
			at.points.append(skeleton.get_bone_global_pose(bone).affine_inverse() * (part[0] as Vector3))
	return out

static func skinned(mi: MeshInstance3D, skeleton: Skeleton3D) -> Array:
	var out := []
	for s in mi.mesh.get_surface_count():
		var a := mi.mesh.surface_get_arrays(s)
		var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var b: PackedInt32Array = a[Mesh.ARRAY_BONES]
		var w: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]
		var k := b.size() / v.size()
		for i in v.size():
			var p := Vector3.ZERO
			var top := 0
			for j in k:
				var share := w[i * k + j]
				if share > 0.0:
					p += share * (skeleton.get_bone_global_pose(bind_bone(mi, skeleton, b[i * k + j])) * mi.skin.get_bind_pose(b[i * k + j]) * v[i])
				if share > w[i * k + top]:
					top = j
			out.append([p, skeleton.get_bone_name(bind_bone(mi, skeleton, b[i * k + top]))])
	return out

static func bind_bone(mi: MeshInstance3D, skeleton: Skeleton3D, bind: int) -> int:
	var bone := mi.skin.get_bind_bone(bind)
	return bone if bone >= 0 else skeleton.find_bone(mi.skin.get_bind_name(bind))

static func fit(man: Node3D, skeleton: Skeleton3D) -> Array:
	var out := []
	var all := clouds(man, skeleton)
	for key: Array in all:
		var rule: Array = FIT[key[0]]
		var where: String = rule[2]
		if where in ["arm", "forearm", "hand", "leg", "shoulder"]:
			where = ("right " if key[1] == "R" else "left ") + ("arm" if where == "shoulder" else where)
		for c: Array in cover(capsules(all[key].points, rule[0], rule[1]), all[key].points):
			out.append({"bone": all[key].bone, "a": c[0], "b": c[1], "r": c[2], "part": where, "from": key[0] + key[1]})
	return out

static func coarse(shell: Array) -> Array:
	var out := []
	var i := 0
	while i < shell.size():
		var j := i
		while j < shell.size() and shell[j].from == shell[i].from:
			j += 1
		var kind: String = shell[i].from
		if kind.left(5) in ["finge", "knuck", "thumb"]:
			i = j
			continue
		if FIT[kind.trim_suffix("R").trim_suffix("L")][0] == "slab" or j - i == 1:
			out.append_array(shell.slice(i, j))
		else:
			var r := 0.0
			for k in range(i, j):
				r += shell[k].r / (j - i)
			out.append(shell[i].merged({"b": shell[j - 1].b, "r": r}, true))
		i = j
	return out

static func cover(shapes: Array, points: PackedVector3Array) -> Array:
	for k in 6:
		var most := PackedFloat32Array()
		most.resize(shapes.size())
		for p in points:
			var least := INF
			var who := 0
			for i in shapes.size():
				var off: float = p.distance_to(Geometry3D.get_closest_point_to_segment(p, shapes[i][0], shapes[i][1])) - shapes[i][2]
				if off < least:
					least = off
					who = i
			most[who] = maxf(most[who], least)
		for i in shapes.size():
			shapes[i][2] += maxf(0.0, most[i] - 0.003) * 0.6
	return shapes

static func axes(points: PackedVector3Array) -> Array:
	var mean := Vector3.ZERO
	for p in points:
		mean += p
	mean /= points.size()
	var m := [Vector3.ZERO, Vector3.ZERO, Vector3.ZERO]
	for p in points:
		var d := p - mean
		for k in 3:
			m[k] += d * d[k]
	var first := grow(m, Vector3(0.61, 0.53, 0.59))
	for k in 3:
		m[k] -= first[0] * first[0][k] * first[1]
	var second := grow(m, first[0].cross(Vector3(0.2, 0.9, 0.3)))
	return [mean, first[0], second[0], (first[0] as Vector3).cross(second[0]).normalized()]

static func grow(m: Array, v: Vector3) -> Array:
	var size := 0.0
	for k in 200:
		var next := Vector3(m[0].dot(v), m[1].dot(v), m[2].dot(v))
		size = next.length()
		if size < 1e-12:
			break
		v = next / size
	return [v, size]

static func capsules(points: PackedVector3Array, kind: String, n: int) -> Array:
	var out := []
	var ax := axes(points)
	var mean: Vector3 = ax[0]
	var long: Vector3 = ax[1]
	var wide: Vector3 = ax[2]
	var thin: Vector3 = ax[3]
	if kind == "slab":
		long = Vector3.UP
		var xx := 0.0
		var zz := 0.0
		var xz := 0.0
		for p in points:
			var d := p - mean
			xx += d.x * d.x
			zz += d.z * d.z
			xz += d.x * d.z
		var turn := 0.5 * atan2(2.0 * xz, xx - zz)
		wide = Vector3(cos(turn), 0, sin(turn))
		thin = wide.cross(long)
	var low := INF
	var high := -INF
	for p in points:
		low = minf(low, (p - mean).dot(long))
		high = maxf(high, (p - mean).dot(long))
	for i in n:
		var from := lerpf(low, high, i / float(n))
		var to := lerpf(low, high, (i + 1) / float(n))
		var box := [Vector2(INF, -INF), Vector2(INF, -INF)]
		var ring: Array[Vector2] = []
		for p in points:
			var d := p - mean
			var h := d.dot(long)
			if h < from - 0.004 or h > to + 0.004:
				continue
			var at := Vector2(d.dot(wide), d.dot(thin))
			ring.append(at)
			for k in 2:
				box[k] = Vector2(minf(box[k].x, at[k]), maxf(box[k].y, at[k]))
		if ring.is_empty():
			continue
		var middle := Vector2((box[0].x + box[0].y) / 2.0, (box[1].x + box[1].y) / 2.0)
		if kind == "slab":
			var r: float = minf(box[1].y - box[1].x, box[0].y - box[0].x) / 2.0
			var half := maxf(0.0, (box[0].y - box[0].x) / 2.0 - r)
			var centre := mean + long * (from + to) / 2.0 + wide * middle.x + thin * middle.y
			if i == 0:
				centre = mean + long * maxf((from + to) / 2.0, from + r * 0.9) + wide * middle.x + thin * middle.y
			if i == n - 1:
				centre = mean + long * minf((from + to) / 2.0, to - r * 0.9) + wide * middle.x + thin * middle.y
			out.append([centre - wide * half, centre + wide * half, r])
			continue
		var r := 0.0
		for at in ring:
			r = maxf(r, at.distance_to(middle))
		var a := from + (minf(r * 0.8, (high - low) / 2.0) if i == 0 else 0.0)
		var b := to - (minf(r * 0.8, (high - low) / 2.0) if i == n - 1 else 0.0)
		if b < a:
			a = (a + b) / 2.0
			b = a
		out.append([mean + long * a + wide * middle.x + thin * middle.y, mean + long * b + wide * middle.x + thin * middle.y, r])
	return out
