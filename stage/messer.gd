class_name Messer
extends Node3D

const BLADE := [
	[0.0, 0.0230, -0.0230], [0.006, 0.0230, -0.0230], [0.12, 0.0230, -0.0225], [0.25, 0.0230, -0.0217], [0.36, 0.0230, -0.0205],
	[0.449, 0.0229, -0.0196], [0.475, 0.0229, -0.0190], [0.55, 0.0228, -0.0186], [0.62, 0.0226, -0.0184], [0.632, 0.0225, -0.0178],
	[0.638, 0.0224, -0.0152], [0.648, 0.0221, -0.0120], [0.662, 0.0215, -0.0084], [0.680, 0.0203, -0.0048], [0.700, 0.0182, -0.0018],
	[0.718, 0.0154, 0.0004], [0.734, 0.0121, 0.0024], [0.745, 0.0088, 0.0044], [0.750, 0.0064, 0.0060],
]
const FALSE_EDGE := 0.45
const FULLER_END := 0.60
const GRIP := [
	Vector2(-0.0150, -0.004), Vector2(0.0112, -0.004), Vector2(0.0112, -0.060), Vector2(0.0114, -0.110), Vector2(0.0116, -0.138), Vector2(0.0128, -0.1465),
	Vector2(0.0160, -0.1520), Vector2(0.0208, -0.1545), Vector2(0.0200, -0.1610), Vector2(0.0170, -0.1675), Vector2(0.0120, -0.1725), Vector2(0.0060, -0.1750),
	Vector2(-0.0010, -0.1755), Vector2(-0.0080, -0.1740), Vector2(-0.0130, -0.1700), Vector2(-0.0160, -0.1640), Vector2(-0.0172, -0.1560), Vector2(-0.0170, -0.1200), Vector2(-0.0160, -0.060),
]
const RIVETS := [-0.033, -0.074, -0.115, -0.156]

func build(steel: Material, wood: Material, dark: Material, long_edge: Material, short_edge: Material) -> Messer:
	name = "MesserMesh"
	blade(steel, long_edge, short_edge)
	grip(wood)
	for z in RIVETS:
		rivet(z, 0.0036, 0.0242, steel)
		rivet(z, 0.0022, 0.0248, dark)
	var guard := []
	for s: Array in [[-0.076, 0.0100, 0.0110], [-0.071, 0.0094, 0.0104], [-0.048, 0.0062, 0.0088], [-0.026, 0.0072, 0.0100], [-0.020, 0.0120, 0.0170], [0.020, 0.0120, 0.0170], [0.026, 0.0072, 0.0100], [0.048, 0.0062, 0.0088], [0.071, 0.0094, 0.0104], [0.076, 0.0100, 0.0110]]:
		guard.append(ring(Vector3(s[0], 0, 0), Vector3(0, 0, s[1] / 2), Vector3(0, s[2] / 2, 0)))
	loft(guard, steel)
	var nail := []
	for s: Array in [[-0.006, 0.0, 0.0100, 0.0032, 0.0], [-0.020, 0.0, 0.0085, 0.0028, 0.05], [-0.034, -0.002, 0.0080, 0.0025, 0.3], [-0.044, -0.007, 0.0078, 0.0022, 0.8], [-0.049, -0.014, 0.0070, 0.0016, 1.2]]:
		nail.append(ring(Vector3(0, s[0], s[1]), Vector3(0, -sin(s[4]), cos(s[4])) * s[3], Vector3(s[2], 0, 0)))
	loft(nail, dark)
	return self

func show_mesh(st: SurfaceTool, paint: Material) -> void:
	st.generate_normals()
	var node := MeshInstance3D.new()
	node.mesh = st.commit()
	node.material_override = paint
	add_child(node)

func begin() -> SurfaceTool:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(-1)
	return st

func quad(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, out: Vector3) -> void:
	for t: Array in [[a, b, c], [a, c, d]]:
		var n: Vector3 = (t[1] - t[0]).cross(t[2] - t[0])
		if n.length_squared() < 1e-16:
			continue
		if n.dot(out) > 0.0:
			t.reverse()
		for p: Vector3 in t:
			st.add_vertex(p)

func blade(steel: Material, long_edge: Material, short_edge: Material) -> void:
	var st := begin()
	var red := begin()
	var gold := begin()
	var rows := []
	for s: Array in BLADE:
		var z: float = s[0]
		var e: float = s[1]
		var b: float = s[2]
		var wide := e - b
		var t := lerpf(0.0031, 0.0016, z / 0.75) * smoothstep(0.0, 0.012, wide)
		var deep := t * lerpf(0.35, 1.0, smoothstep(FULLER_END - 0.08, FULLER_END, z))
		var sharp := z > FALSE_EDGE
		rows.append([Vector3(e, 0, z), Vector3(e - wide * 0.24, t, z), Vector3(e - wide * 0.36, t, z), Vector3(e - wide * 0.42, deep, z), Vector3(e - wide * 0.60, deep, z), Vector3(e - wide * 0.66, t, z), Vector3(b + wide * (0.16 if sharp else 0.0), t, z), Vector3(b, 0.0 if sharp else t, z), Vector3(b, 0, z)])
	for i in rows.size() - 1:
		var low: Array = rows[i]
		var high: Array = rows[i + 1]
		for side in [1.0, -1.0]:
			var turned := Vector3(1, side, 1)
			for k in low.size() - 1:
				quad(st, low[k] * turned, low[k + 1] * turned, high[k + 1] * turned, high[k] * turned, Vector3(-1.0 if k == low.size() - 2 else 0.0, side, 0))
			strip(red, low, high, 1.0, side, turned)
			if low[0].z > FALSE_EDGE:
				strip(gold, low, high, -1.0, side, turned)
	show_mesh(st, steel)
	show_mesh(red, long_edge)
	show_mesh(gold, short_edge)

func strip(st: SurfaceTool, low: Array, high: Array, edge: float, side: float, turned: Vector3) -> void:
	var points := []
	for row: Array in [low, high]:
		var tip: Vector3 = row[0] if edge > 0.0 else row[-1]
		var wide: float = minf(0.0042, (row[0].x - row[-1].x) * (0.2 if edge > 0.0 else 0.14))
		points.append([tip + Vector3(edge * 0.0004, 0, 0), tip + Vector3(-edge * wide, 0.0022, 0)])
	quad(st, points[0][0] * turned, points[0][1] * turned, points[1][1] * turned, points[1][0] * turned, Vector3(0, side, 0))

func grip(wood: Material) -> void:
	var st := begin()
	var edge := PackedVector2Array(GRIP)
	var inner := Geometry2D.offset_polygon(edge, -0.0035, Geometry2D.JOIN_MITER)[0]
	var layers := [[edge, 0.0072], [inner, 0.0116]]
	for side in [1.0, -1.0]:
		var cap: PackedVector2Array = layers[1][0]
		var tris := Geometry2D.triangulate_polygon(cap)
		for k in range(0, tris.size(), 3):
			var p := [tris[k], tris[k + 1], tris[k + 2]].map(func(i: int) -> Vector3: return Vector3(cap[i].x, side * layers[1][1], cap[i].y))
			quad(st, p[0], p[1], p[2], p[2], Vector3(0, side, 0))
		for i in edge.size():
			var a := edge[i]
			var b := edge[(i + 1) % edge.size()]
			var c := nearest(cap, a)
			var d := nearest(cap, b)
			var way := (b - a).orthogonal().normalized()
			if not Geometry2D.is_point_in_polygon((a + b) / 2 - way * 0.0002, edge):
				way = -way
			quad(st, Vector3(a.x, 0, a.y), Vector3(b.x, 0, b.y), Vector3(b.x, side * layers[0][1], b.y), Vector3(a.x, side * layers[0][1], a.y), Vector3(way.x, 0, way.y))
			quad(st, Vector3(a.x, side * layers[0][1], a.y), Vector3(b.x, side * layers[0][1], b.y), Vector3(d.x, side * layers[1][1], d.y), Vector3(c.x, side * layers[1][1], c.y), Vector3(way.x, side, way.y))
	show_mesh(st, wood)

func nearest(points: PackedVector2Array, to: Vector2) -> Vector2:
	var best := points[0]
	for p in points:
		if p.distance_squared_to(to) < best.distance_squared_to(to):
			best = p
	return best

func rivet(z: float, wide: float, high: float, paint: Material) -> void:
	var node := MeshInstance3D.new()
	var tube := CylinderMesh.new()
	tube.top_radius = wide
	tube.bottom_radius = wide
	tube.height = high
	tube.radial_segments = 16
	tube.rings = 1
	node.mesh = tube
	node.material_override = paint
	node.position = Vector3(-0.0025, 0, z)
	add_child(node)

func ring(at: Vector3, u: Vector3, v: Vector3) -> Array:
	return [at + u + v * 0.7, at + u * 0.7 + v, at - u * 0.7 + v, at - u + v * 0.7, at - u - v * 0.7, at - u * 0.7 - v, at + u * 0.7 - v, at + u - v * 0.7]

func loft(rings: Array, paint: Material) -> void:
	var st := begin()
	for i in rings.size() - 1:
		var low: Array = rings[i]
		var high: Array = rings[i + 1]
		var middle := Vector3.ZERO
		for p: Vector3 in low + high:
			middle += p / (low.size() * 2.0)
		for k in low.size():
			var n := (k + 1) % low.size()
			quad(st, low[k], low[n], high[n], high[k], (low[k] + low[n] + high[n] + high[k]) / 4 - middle)
	for i in [0, rings.size() - 1]:
		var end: Array = rings[i]
		var out: Vector3 = end[0] - rings[1 if i == 0 else i - 1][0]
		for k in range(1, end.size() - 1):
			quad(st, end[0], end[k], end[k + 1], end[k + 1], out)
	show_mesh(st, paint)
