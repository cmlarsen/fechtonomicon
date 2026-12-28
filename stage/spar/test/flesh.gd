class_name TestFlesh

static func build(man: Fencer) -> Array:
	var parts := []
	for mi: MeshInstance3D in man.find_children("Oscar*", "MeshInstance3D", true, false):
		if mi.name.contains("pin") or mi.name.contains("core"):
			continue
		var bone := -1
		var faces := PackedVector3Array()
		if mi.skin == null:
			bone = (mi.get_parent() as BoneAttachment3D).bone_idx
			for v in mi.mesh.get_faces():
				faces.append(mi.transform * v)
		else:
			bone = man.skeleton.find_bone(String(mi.name).trim_prefix("Oscar ").replace("_", "."))
			var home := man.skeleton.get_bone_global_pose(bone).affine_inverse()
			var points := SparShell.skinned(mi, man.skeleton)
			var from := 0
			for s in mi.mesh.get_surface_count():
				var a := mi.mesh.surface_get_arrays(s)
				for k: int in a[Mesh.ARRAY_INDEX]:
					faces.append(home * (points[from + k][0] as Vector3))
				from += a[Mesh.ARRAY_VERTEX].size()
		var tri := TriangleMesh.new()
		tri.create_from_faces(faces)
		var middle := Vector3.ZERO
		for v in faces:
			middle += v / faces.size()
		var far := 0.0
		for v in faces:
			far = maxf(far, v.distance_to(middle))
		parts.append({"name": String(mi.name).trim_prefix("Oscar "), "bone": bone, "tri": tri, "middle": middle, "far": far})
	return parts

static func depth(part: Dictionary, t: Transform3D, a: Vector3, b: Vector3) -> float:
	if (t * part.middle as Vector3).distance_to(Geometry3D.get_closest_point_to_segment(t * part.middle, a, b)) > part.far:
		return 0.0
	var into := t.affine_inverse()
	var p := into * a
	var q := into * b
	var tri: TriangleMesh = part.tri
	var one := tri.intersect_segment(p, q)
	if one.is_empty():
		return 0.0
	var two := tri.intersect_segment(q, p)
	var from: Vector3 = one.position
	var to: Vector3 = two.position
	if from.distance_to(to) < 0.0005:
		to = q if from.distance_to(q) < from.distance_to(p) else p
	var middle := (from + to) / 2.0
	var along := (q - p).normalized()
	var side := along.cross(Vector3(0.3, 0.8, 0.5)).normalized()
	var least := from.distance_to(to) / 2.0
	for k in 12:
		var way := side.rotated(along, TAU * k / 12.0)
		var out := tri.intersect_segment(middle, middle + way * 0.3)
		if not out.is_empty():
			least = minf(least, middle.distance_to(out.position))
	return least
