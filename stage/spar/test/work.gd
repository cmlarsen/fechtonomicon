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
	var binds := 0
	var winds := {}
	var won := {}
	var rounds := [0, 0, 0]
	ring.scored.connect(func(r: Dictionary) -> void:
		rounds[r.won] += 1
		if r.won == 2:
			print("DOUBLE %.2f %s" % [ring.clock, r.hits.map(func(h: Dictionary) -> String: return "%s %s %s %.2f" % ["AB"[h.by], h.act, h.part, h.time])])
		for h: Dictionary in r.hits:
			won[h.act] = won.get(h.act, 0) + 1)
	ring.called.connect(func(_i: int, w: Dictionary) -> void:
		if w.kind == "wind":
			winds[w.ids[0]] = winds.get(w.ids[0], 0) + 1)
	for s in range(first, first + int(OS.get_environment("N"))):
		ring.random.seed = s
		ring.reset()
		while ring.clock < 40.0:
			ring.tick(1.0 / 60.0)
		for l in ring.log_lines:
			if "blades meet" in l:
				binds += 1
			if OS.has_environment("TELL"):
				print("WORK %d %s" % [s, l])
	print("WORK rounds %s, blades meet %d, winds %s, hits by %s" % [rounds, binds, winds, won])
	print("TALLY %s" % ring.tally)
	quit()
