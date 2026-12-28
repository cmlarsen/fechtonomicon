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
	var pairs := {}
	var wrists := {}
	for id: String in SparLine.lib.moves:
		var track := SparMan.fetch(id)
		var steps := int(track.length * 30.0)
		for f in steps + 1:
			man.pose(track, track.frames, f / float(steps) * (track.frames - 1))
			var s := man.shape()
			for h in 2:
				var over := rad_to_deg(SparClear.past_wrist(s.wrists[h]))
				if over > 1.0 and over > wrists.get("RL"[h], [0.0])[0]:
					wrists["RL"[h]] = [over, id, s.wrists[h] * 57.3]
			for p in SparClear.own:
				for i in range(SparClear.groups[p.x].x, SparClear.groups[p.x].y):
					for j in range(SparClear.groups[p.y].x, SparClear.groups[p.y].y):
						var deep := SparClear.radii[i] + SparClear.radii[j] - SparClear.gap(s.shell[i * 2], s.shell[i * 2 + 1], s.shell[j * 2], s.shell[j * 2 + 1])
						var name := "%s + %s" % [SparClear.homes[i], SparClear.homes[j]]
						if deep > 0.008 and deep > pairs.get(name, [0.0])[0]:
							pairs[name] = [snappedf(deep, 0.001), id, snappedf(f / 30.0, 0.01)]
	for name: String in pairs:
		print("LIMBS ", name, " ", pairs[name])
	print("LIMBS wrists ", wrists)
	quit()
