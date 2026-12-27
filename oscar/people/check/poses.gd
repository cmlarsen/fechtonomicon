extends SceneTree

var give: Give
var raised := []
var most := 0.0
var quick := 0.0
var before := Vector3.ZERO

func _init() -> void:
	run.call_deferred()

func run() -> void:
	var out := OS.get_environment("OUT")
	var man := Fencer.new()
	root.add_child(man)
	man.setup(Color.WHITE, Color.WHITE, Color.WHITE)
	var sk := man.skeleton
	if OS.get_environment("WEAR") != "":
		var bits := OS.get_environment("WEAR").split(":")
		Person.wear(man, {"who": bits[0], "outfit": bits[1], "dye": 0})
		give = sk.get_node("Worn give")
		raised = [give.neck, give.head]
	var names := []
	var rest := PackedFloat32Array()
	for b in sk.get_bone_count():
		names.append(sk.get_bone_name(b))
		put(rest, sk.get_bone_global_rest(b))
	var poses := PackedFloat32Array()
	var labels := []
	var files := Array(DirAccess.get_files_at("res://data/moves"))
	files.sort()
	for f: String in files:
		var track: Dictionary = read("res://data/moves/" + f)
		take(man, track, track.frames, f.trim_suffix(".dat"), poses, labels)
	for c: Dictionary in read("res://data/cuts.dat").cuts:
		var cut: Dictionary = read("res://data/%s.dat" % c.id)
		for i in 2:
			take(man, cut.men[i], cut.frames, "cut-%s-%s" % [c.id, "ab"[i]], poses, labels)
	var shell: Array = read("res://data/spar.dat").shell.map(func(c: Dictionary) -> Array: return [c.part, c.bone, c.a.x, c.a.y, c.a.z, c.b.x, c.b.y, c.b.z, c.r])
	FileAccess.open(out + "/poses.bin", FileAccess.WRITE).store_buffer(poses.to_byte_array())
	FileAccess.open(out + "/poses.json", FileAccess.WRITE).store_string(JSON.stringify({"names": names, "rest": rest, "labels": labels, "shell": shell}))
	print("POSES ", labels.size(), " from ", files.size(), " moves, head tilts at most %.0f degrees, %.1f a frame" % [rad_to_deg(most), rad_to_deg(quick)])
	quit()

func read(path: String) -> Dictionary:
	return FileAccess.open_compressed(path, FileAccess.READ, FileAccess.COMPRESSION_ZSTD).get_var()

func take(man: Fencer, track: Dictionary, frames: int, label: String, poses: PackedFloat32Array, labels: Array) -> void:
	if give:
		give.fresh = true
	for f in frames:
		man.pose(track, frames, f)
		var lean := Transform3D.IDENTITY
		if give:
			give.measure(man.skeleton)
			give.lean(man.skeleton, 1.0 / 30.0)
			var by := give.tilt
			var pivot := man.skeleton.get_bone_global_pose(give.neck).origin
			lean = Transform3D(Basis.IDENTITY, pivot) * Transform3D(give.turned(by), Vector3.ZERO) * Transform3D(Basis.IDENTITY, -pivot)
			most = maxf(most, by.length())
			if f > 0:
				quick = maxf(quick, (by - before).length())
			before = by
		if f % 3 != 0:
			continue
		for b in man.skeleton.get_bone_count():
			put(poses, lean * man.skeleton.get_bone_global_pose(b) if b in raised else man.skeleton.get_bone_global_pose(b))
		labels.append([label, f])

func put(to: PackedFloat32Array, t: Transform3D) -> void:
	for v: Vector3 in [t.basis.x, t.basis.y, t.basis.z, t.origin]:
		to.append_array([v.x, v.y, v.z])
