extends SceneTree

const RATE := 60.0

func _init() -> void:
	run.call_deferred()

func run() -> void:
	var man := Man.new()
	root.add_child(man)
	man.setup(Color.WHITE, Color.WHITE, Color.WHITE)
	var stage: Dictionary = open("res://data/stage.dat")
	man.arm({"clips": {}, "fps": stage.fps}, false)
	var out := {"rate": RATE, "acts": stage.acts, "quick": stage.quick, "bones": stage.bones, "tight": stage.tight, "guards": stage.guards, "parts": [], "radii": PackedFloat32Array(), "moves": {}}
	var first := SparStand.upright(open("res://data/moves/Pflug-Tag_other.dat"), stage.bones)
	man.pose(first, first.frames, 0.0)
	out.shell = SparShell.fit(man, man.skeleton)
	var rough := SparShell.coarse(out.shell)
	var bones := rough.map(func(c: Dictionary) -> int: return man.skeleton.find_bone(c.bone))
	out.rough = rough
	man.dress(out.shell)
	var touch := PackedFloat32Array()
	touch.resize(SparClear.own.size())
	touch.fill(-9.0)
	for c: Dictionary in rough:
		out.parts.append(c.part)
		out.radii.append(c.r)
	var at_home: Array = stage.guards.map(func(g: Dictionary) -> String: return g.id)
	for path in DirAccess.get_files_at("res://data/moves"):
		var track := open("res://data/moves/" + path)
		if not (at_home.has(track.from.trim_suffix("_other")) and at_home.has(track.to.trim_suffix("_other"))):
			continue
		track = SparStand.upright(track, stage.bones)
		var frames: Array[PackedVector3Array] = []
		var n := int(round(track.length * RATE)) + 1
		for k in n:
			man.pose(track, track.frames, k / float(n - 1) * (track.frames - 1))
			man.now = man.shape()
			var row := PackedVector3Array([man.now.cross, man.now.tip])
			for i in rough.size():
				var at := man.skeleton.global_transform * man.skeleton.get_bone_global_pose(bones[i])
				row.append(at * rough[i].a)
				row.append(at * rough[i].b)
			frames.append(row)
			var middles := SparClear.middles_of(man.now)
			for i in touch.size():
				touch[i] = maxf(touch[i], SparClear.own_depth(man.now, middles, i))
		var hinge := swing(track)
		out.moves[path.get_basename()] = {"from": track.from, "to": track.to, "length": track.length, "hit": track.hit, "shift": track.shift, "turn": track.turn,
			"step": track.step if track.step else "none", "frames": frames, "pivot": hinge[0], "swing": hinge[1]}
	out.touch = touch
	var file := FileAccess.open_compressed("res://data/spar.dat", FileAccess.WRITE, FileAccess.COMPRESSION_ZSTD)
	file.store_var(out)
	file.close()
	print("SPAR ", out.shell.size(), " shapes, ", rough.size(), " rough, ", out.moves.size(), " moves, ", FileAccess.open("res://data/spar.dat", FileAccess.READ).get_length() / 1000, " kB")
	quit()

func swing(track: Dictionary) -> Array:
	var best := [Vector3.ZERO, Vector2.ZERO]
	for a: Array in track.stands:
		for b: Array in track.stands:
			if a[0] == b[0] or b[1] > a[1] + 0.05 and b[1] < 0.05:
				continue
			for c: Array in track.stands:
				if c[0] != b[0] or c[1] <= b[2]:
					continue
				var from := maxf(b[2], a[1])
				var to := minf(c[1], minf(a[2], track.length - 0.3))
				if to - from > best[1].y - best[1].x and to - from > 0.15:
					best = [Vector3(a[3].x, 0, a[3].z), Vector2(from, to)]
	return best

func open(path: String) -> Dictionary:
	return FileAccess.open_compressed(path, FileAccess.READ, FileAccess.COMPRESSION_ZSTD).get_var()
