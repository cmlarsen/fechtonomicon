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
	var last := [{}, {}]
	while ring.clock < 40.0:
		ring.tick(1.0 / 60.0)
		for i in 2:
			var man := ring.men[i]
			var state := "t %.3f haste %.2f feet %s planted %.2f %.2f shuffle %s landing %s stag %.2f" % [man.time, man.haste, man.feet, man.planted(0, man.time), man.planted(1, man.time), man.shuffle, man.landing, man.stagger.length()]
			if not last[i].is_empty():
				for f in 2:
					var d: float = last[i].now.spots["foot." + "RL"[f]].origin.distance_to(man.now.spots["foot." + "RL"[f]].origin)
					if d > 0.17:
						print("FOOT %.2f %s %s %s %.0f cm\n   %s\n   %s" % [ring.clock, ring.phase, "AB"[i], man.acting().id, d * 100, last[i].state, state])
			last[i] = {"now": man.now, "state": state}
	quit()
