extends SceneTree
func _init() -> void:
	run.call_deferred()
func run() -> void:
	var ring := SparRing.new()
	root.add_child(ring)
	ring.threads = false
	ring.setup()
	ring.random.seed = int(OS.get_environment("SEED"))
	ring.reset()
	var show := 0
	while ring.clock < 40.0:
		ring.tick(1.0 / 60.0)
		for i in 2:
			var man := ring.men[i]
			for p in ring.men[1 - i].parts():
				var c := Geometry3D.get_closest_points_between_segments(man.now.cross, man.now.tip, p[0], p[1])
				var deep: float = p[2] - c[0].distance_to(c[1])
				if deep > 0.015:
					print("DEEP %.2f %s %s %s in %s %.1f cm of %.1f, along %.2f, give %.0f, haste %.2f time %.2f/%.2f" % [ring.clock, ring.phase, "AB"[i], man.acting().id, p[3], deep * 100, p[2] * 100, c[0].distance_to(man.now.cross), rad_to_deg(man.give.length()), man.haste, man.time, man.line.length])
	quit()
