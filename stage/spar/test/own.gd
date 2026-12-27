extends SceneTree

func _init() -> void:
	run.call_deferred()

func run() -> void:
	SparLine.load_library()
	var man := SparMan.new()
	root.add_child(man)
	man.setup(Color.WHITE, Color.WHITE, Color.WHITE)
	man.ready_up()
	man.take_guard("Pflug", Transform3D.IDENTITY)
	var parts := TestFlesh.build(man)
	var share := OS.get_environment("SHARE").split("/")
	var ids: Array = SparLine.lib.moves.keys()
	var bad := 0
	var n := 0
	for k in ids.size():
		if k % int(share[1]) != int(share[0]):
			continue
		n += 1
		var track := SparMan.fetch(ids[k])
		var most := {}
		var steps := int(track.length * 40.0)
		for f in steps + 1:
			man.pose(track, track.frames, f / float(steps) * (track.frames - 1))
			var steel := man.skeleton.global_transform * man.skeleton.get_bone_global_pose(man.feder)
			for bar in [[Vector3(0, 0, SparShell.POMMEL), Vector3(0, 0, Man.BLADE), "sword"], [Vector3(SparShell.GUARD, 0, 0), Vector3(-SparShell.GUARD, 0, 0), "guard"]]:
				for p: Dictionary in parts:
					if String(p.name).begins_with("hand"):
						continue
					var d := TestFlesh.depth(p, man.skeleton.global_transform * man.skeleton.get_bone_global_pose(p.bone), steel * (bar[0] as Vector3), steel * (bar[1] as Vector3))
					if d * 100 > most.get("%s in %s" % [bar[2], p.name], 0.3):
						most["%s in %s" % [bar[2], p.name]] = snappedf(d * 100, 0.1)
		if not most.is_empty():
			bad += 1
			print("OWN ", ids[k], " ", most)
	print("OWN %d moves, %d with the sword in his own body" % [n, bad])
	quit()
