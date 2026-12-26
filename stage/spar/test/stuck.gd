extends SceneTree

func _init() -> void:
	run.call_deferred()

func run() -> void:
	var ring := SparRing.new()
	root.add_child(ring)
	ring.threads = false
	ring.setup()
	for man in ring.men:
		man.see = Spar.SKILL[1].see
		man.care = Spar.SKILL[1].care
	var first := int(OS.get_environment("SEED"))
	var still := 0.0
	var total := 0.0
	var longest := 0.0
	var where := ""
	var rounds := [0, 0, 0]
	ring.scored.connect(func(r: Dictionary) -> void: rounds[r.won] += 1)
	for s in range(first, first + int(OS.get_environment("N"))):
		ring.random.seed = s
		ring.reset()
		still = 0.0
		while ring.clock < 40.0:
			var before := [ring.men[0].time, ring.men[1].time]
			ring.tick(1.0 / 60.0)
			var moving := false
			for i in 2:
				if absf(ring.men[i].time - before[i]) > 0.002 or ring.men[i].time >= ring.men[i].line.length - 0.02 and ring.men[1 - i].time >= ring.men[1 - i].line.length - 0.02:
					moving = true
			if moving or ring.phase == "held":
				still = 0.0
			else:
				still += 1.0 / 60.0
				total += 1.0 / 60.0
				if still > longest:
					longest = still
					where = "seed %d %.2f %s %s | %s last %s" % [s, ring.clock, ring.phase, ring.men[0].acting().id, ring.men[1].acting().id, ring.last_broken]
	print("STUCK won %s, still %.1f s, longest %.2f s at %s, tries %s, kinds %s" % [rounds, total, longest, where, ring.tries, ring.kinds])
	quit()
