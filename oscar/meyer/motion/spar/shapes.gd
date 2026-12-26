extends SceneTree

func _init() -> void:
	run.call_deferred()

func run() -> void:
	var out := OS.get_environment("OUT")
	var man := Man.new()
	root.add_child(man)
	man.setup(Color.WHITE, Color.WHITE, Color.WHITE)
	var stage: Dictionary = open("res://data/stage.dat")
	var index := {"fps": stage.fps, "acts": stage.acts, "guards": stage.guards, "steps": stage.steps, "tight": stage.tight, "moves": {}, "parts": [], "radii": []}
	var file := FileAccess.open(out + "/shapes.bin", FileAccess.WRITE)
	man.arm({"clips": {}, "fps": stage.fps}, false)
	for path in DirAccess.get_files_at("res://data/moves"):
		var track := open("res://data/moves/" + path)
		var rows := PackedFloat32Array()
		for f in track.frames:
			man.pose(track, track.frames, f)
			man.now = man.shape()
			for v: Vector3 in [man.now.cross, man.now.tip, man.now.edge]:
				rows.append_array([v.x, v.y, v.z])
			var parts := man.parts()
			for part in parts:
				rows.append_array([part[0].x, part[0].y, part[0].z, part[1].x, part[1].y, part[1].z])
			if index.parts.is_empty():
				for part in parts:
					index.parts.append(part[3])
					index.radii.append(part[2])
		index.moves[path.get_basename()] = {"from": track.from, "to": track.to, "frames": track.frames, "length": track.length, "hit": track.hit, "step": track.step,
			"shift": [track.shift.x, track.shift.y, track.shift.z], "turn": track.turn.get_euler().y, "at": file.get_position() / 4}
		file.store_buffer(rows.to_byte_array())
	FileAccess.open(out + "/shapes.json", FileAccess.WRITE).store_string(JSON.stringify(index))
	print("SHAPES ", index.moves.size(), " moves, ", index.parts.size(), " parts")
	quit()

func open(path: String) -> Dictionary:
	return FileAccess.open_compressed(path, FileAccess.READ, FileAccess.COMPRESSION_ZSTD).get_var()
