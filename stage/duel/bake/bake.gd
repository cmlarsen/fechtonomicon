extends SceneTree

var sk: Skeleton3D
var names: PackedStringArray
var fix := {}
var fingers: Dictionary

func _initialize() -> void:
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	doc.append_from_file("res://oscar.glb", state)
	var man := doc.generate_scene(state)
	root.add_child(man)
	await process_frame
	await process_frame
	sk = man.find_children("*", "Skeleton3D", true, false)[0]
	for player: AnimationPlayer in man.find_children("*", "AnimationPlayer", true, false):
		player.play(player.get_animation_list()[0])
		player.seek(0.0, true)
		player.stop(true)
	fingers = read("res://bake/in/fingers.json")
	for b in sk.get_bone_count():
		names.append(sk.get_bone_name(b))
	var guard: Dictionary = read("res://bake/in/guards.json")["Ochs"]
	var inverse := whole("root").affine_inverse()
	for n in guard:
		if sk.find_bone(n) >= 0:
			fix[n] = matrix(guard[n]).affine_inverse() * (inverse * whole(n))
	for n in fingers["Ochs"]:
		if sk.find_bone(n) >= 0:
			fix[n] = (matrix(guard["hand." + n.right(1)]) * finger(fingers["Ochs"][n])).affine_inverse() * (inverse * whole(n))
	var all: Dictionary = read("res://duel/bake/clips/clips.json")
	var out := {"fps": float(all.fps), "clips": {}}
	for c in all.clips:
		out.clips[c.name] = track(c)
	var file := FileAccess.open_compressed("res://data/duel.dat", FileAccess.WRITE, FileAccess.COMPRESSION_ZSTD)
	file.store_var(out)
	file.close()
	print("BAKED ", out.clips.keys())
	quit()

func read(path: String) -> Variant:
	return JSON.parse_string(FileAccess.get_file_as_string(path))

func whole(n: String) -> Transform3D:
	return sk.get_bone_global_pose(sk.find_bone(n))

func matrix(a: Array) -> Transform3D:
	return Transform3D(Basis(Vector3(a[0], a[3], a[6]), Vector3(a[1], a[4], a[7]), Vector3(a[2], a[5], a[8])), Vector3(a[9], a[10], a[11]))

func finger(m: Array) -> Transform3D:
	return Transform3D(Basis(Vector3(m[0][0], m[1][0], m[2][0]), Vector3(m[0][1], m[1][1], m[2][1]), Vector3(m[0][2], m[1][2], m[2][2])), Vector3(m[0][3], m[1][3], m[2][3]))

func track(c: Dictionary) -> Dictionary:
	var n: int = c.frames.size()
	var q := PackedFloat32Array()
	var p := PackedFloat32Array()
	var last: Array[Quaternion] = []
	last.resize(names.size())
	var base := whole("root")
	for i in n:
		var g: Dictionary = c.frames[i]
		var u := smoothstep(0.0, 1.0, i / float(n - 1))
		var got := {}
		for b in names.size():
			var name := names[b]
			var parent := sk.get_bone_parent(b)
			var up: Transform3D = got[parent] if parent >= 0 else Transform3D()
			var local := sk.get_bone_pose(b)
			if fix.has(name):
				var w: Transform3D
				if g.has(name):
					w = matrix(g[name])
				else:
					w = matrix(g["hand." + name.right(1)]) * finger(fingers[c.from][name]).orthonormalized().interpolate_with(finger(fingers[c.to][name]).orthonormalized(), u)
				local = up.affine_inverse() * (base * w * fix[name])
			got[b] = up * local
			var r := local.basis.orthonormalized().get_rotation_quaternion()
			if i > 0 and r.dot(last[b]) < 0.0:
				r = -r
			last[b] = r
			q.append_array([r.x, r.y, r.z, r.w])
			p.append_array([local.origin.x, local.origin.y, local.origin.z])
	return {"frames": n, "length": float(c.length), "q": q, "p": p}
