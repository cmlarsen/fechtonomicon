extends SceneTree

var fix := {}
var names: PackedStringArray
var up: Transform3D

func _initialize() -> void:
	run.call_deferred()

func read(path: String) -> Variant:
	return JSON.parse_string(FileAccess.get_file_as_string(path))

func matrix(a: Array) -> Transform3D:
	return Transform3D(Basis(Vector3(a[0], a[3], a[6]), Vector3(a[1], a[4], a[7]), Vector3(a[2], a[5], a[8])), Vector3(a[9], a[10], a[11]))

func learn() -> void:
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	doc.append_from_file("res://oscar.glb", state)
	var man := doc.generate_scene(state)
	root.add_child(man)
	await process_frame
	await process_frame
	var sk: Skeleton3D = man.find_children("*", "Skeleton3D", true, false)[0]
	for player: AnimationPlayer in man.find_children("*", "AnimationPlayer", true, false):
		player.play(player.get_animation_list()[0])
		player.seek(0.0, true)
		player.stop(true)
	var base := sk.get_bone_global_pose(sk.find_bone("root"))
	var guard: Dictionary = read("res://bake/in/guards.json")["Ochs"]
	for n: String in guard:
		if sk.find_bone(n) >= 0:
			names.append(n)
			fix[n] = matrix(guard[n]).affine_inverse() * (base.affine_inverse() * sk.get_bone_global_pose(sk.find_bone(n)))
	up = (sk.global_transform * base).affine_inverse()
	man.queue_free()

func put(out: FileAccess, man: SparMan) -> void:
	for n in names:
		var w: Transform3D = up * man.skeleton.global_transform * man.skeleton.get_bone_global_pose(man.skeleton.find_bone(n)) * fix[n].affine_inverse()
		var b: Basis = w.basis.orthonormalized()
		for v: float in [b.x.x, b.y.x, b.z.x, b.x.y, b.y.y, b.z.y, b.x.z, b.y.z, b.z.z, w.origin.x, w.origin.y, w.origin.z]:
			out.store_float(v)

func run() -> void:
	await learn()
	var where := OS.get_environment("OUT")
	var ring := SparRing.new()
	root.add_child(ring)
	ring.threads = false
	ring.setup()
	ring.random.seed = int(OS.get_environment("SEED"))
	ring.reset()
	var out := FileAccess.open(where + ".bin", FileAccess.WRITE)
	var words := []
	var alone := OS.has_environment("ALONE")
	var clock := 0.0
	if alone:
		for man in ring.men:
			var line := man.line.fork()
			for k in 14:
				var from: String = line.guard
				var ways: Array = SparLine.lib.acts.keys().filter(func(a: String) -> bool: return SparLine.lib.acts[a].has(from))
				var act: String = ways[ring.random.randi() % ways.size()]
				line.call_up(SparLine.lib.acts[act][from][0], 0.0, act, false, 0.0)
			man.follow(line)
	while clock < float(OS.get_environment("SECONDS_")):
		clock += SparRing.STEP
		if alone:
			for man in ring.men:
				man.put_at(minf(man.time + SparRing.STEP * man.line.pace(man.time), man.line.length))
		else:
			ring.tick(SparRing.STEP)
		for man in ring.men:
			put(out, man)
		words.append([ring.phase, ring.men[0].acting().id, ring.men[1].acting().id, snappedf(ring.men[0].give.length(), 0.01), snappedf(ring.men[1].give.length(), 0.01)])
	out.close()
	var about := FileAccess.open(where + ".json", FileAccess.WRITE)
	about.store_string(JSON.stringify({"names": names, "words": words, "log": ring.log_lines}))
	about.close()
	quit()
