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
	var n := 0
	while ring.clock < 40.0 and n < 100:
		ring.tick(1.0 / 60.0)
		if ring.hits.size() > 0:
			n += 1
			if n % 6 == 1:
				var man := ring.men[int(OS.get_environment("WHO"))]
				var c := man.centre()
				print("T %.2f %s %s haste %.2f planted %.2f %.2f feet %s | body-relative R %s L %s | landing %s shuffle %s stag %.2f" % [ring.clock, ring.phase, man.acting().id, man.haste, man.planted(0, man.time), man.planted(1, man.time), man.feet, man.now.spots["foot.R"].origin - c, man.now.spots["foot.L"].origin - c, man.landing, man.shuffle, man.stagger.length()])
	quit()
