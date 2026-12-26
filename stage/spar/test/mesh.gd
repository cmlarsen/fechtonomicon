extends SceneTree

var parts := []

func _init() -> void:
	run.call_deferred()

func run() -> void:
	var ring := SparRing.new()
	root.add_child(ring)
	ring.threads = false
	ring.setup()
	ring.random.seed = 1
	ring.reset()
	var man := ring.men[0]
	parts = TestFlesh.build(man)
	for m in ring.men:
		m.see = Spar.SKILL[1].see
		m.care = Spar.SKILL[1].care
	var first := int(OS.get_environment("SEED"))
	var frames := 0
	var over := {0.5: 0, 1.0: 0, 2.0: 0}
	var worst := 0.0
	var where := ""
	for s in range(first, first + int(OS.get_environment("N"))):
		ring.random.seed = s
		ring.reset()
		var last := []
		while ring.clock < 40.0:
			ring.tick(1.0 / 60.0)
			var here := []
			for m in ring.men:
				var at := []
				for p: Dictionary in parts:
					at.append(m.skeleton.global_transform * m.skeleton.get_bone_global_pose(p.bone))
				here.append({"steel": [m.now.pommel, m.now.tip], "guard": m.now.guard, "at": at})
			frames += 1
			if last.size() == 2:
				var deep := 0.0
				var what := ""
				for i in 2:
					for u in [0.34, 0.67, 1.0]:
						for bar in ["steel", "guard"]:
							var a: Vector3 = (last[i][bar][0] as Vector3).lerp(here[i][bar][0], u)
							var b: Vector3 = (last[i][bar][1] as Vector3).lerp(here[i][bar][1], u)
							for k in parts.size():
								var t: Transform3D = (last[1 - i].at[k] as Transform3D).interpolate_with(here[1 - i].at[k], u)
								var d := TestFlesh.depth(parts[k], t, a, b)
								if d > deep:
									deep = d
									what = "%s of %s in %s" % [bar, "AB"[i], parts[k].name]
				for limit: float in over:
					if deep * 100 > limit:
						over[limit] += 1
				if deep > worst:
					worst = deep
					where = "seed %d %.2f %s %s, %s | %s" % [s, ring.clock, ring.phase, what, ring.men[0].acting().id, ring.men[1].acting().id]
				if deep > 0.01 and OS.has_environment("TELL"):
					print("AT %.1f cm seed %d %.2f %s %s, %s | %s" % [deep * 100, s, ring.clock, ring.phase, what, ring.men[0].acting().id, ring.men[1].acting().id])
			last = here
	print("MESH %d frames, worst %.1f cm at %s, frames deeper than %s" % [frames, worst * 100, where, over])
	quit()
