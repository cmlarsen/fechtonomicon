extends SceneTree

const STEP := 1.0 / 60.0
const LONG := 90.0

func _init() -> void:
	run.call_deferred()

func run() -> void:
	var ring := SparRing.new()
	root.add_child(ring)
	ring.threads = false
	ring.setup()
	var parts := PackedFloat32Array()
	var binds := PackedFloat32Array()
	var bent := 0
	var bad: Array[String] = []
	var most := float(OS.get_environment("MOST")) if OS.has_environment("MOST") else 3.0
	for s in range(int(OS.get_environment("SEED")), int(OS.get_environment("SEED")) + int(OS.get_environment("N"))):
		for man in ring.men:
			man.see = Spar.SKILL[s % 3].see
			man.care = Spar.SKILL[s % 3].care
		ring.lefty = s % 4 == 3
		ring.random.seed = s
		ring.reset()
		var away := 0.0
		var on := 0.0
		while ring.clock < LONG:
			ring.tick(STEP)
			for man in ring.men:
				if maxf(SparClear.past_wrist(man.now.wrists[0]), SparClear.past_wrist(man.now.wrists[1])) > 0.14:
					bent += 1
			var gone := ring.phase != "fight" or ring.ends_at < INF
			if gone:
				away += STEP
			elif away > 0.0:
				parts.append(away)
				if away > most:
					bad.append("seed %d ends %.1f: apart took %.1f s" % [s, ring.clock, away])
				away = 0.0
			if ring.bind.has("on"):
				on += STEP
			elif on > 0.0:
				binds.append(on)
				if on > most:
					bad.append("seed %d ends %.1f: blades together %.1f s, phase %s" % [s, ring.clock, on, ring.phase])
				on = 0.0
		if maxf(away, on) > most:
			bad.append("seed %d STILL at the end: apart %.1f s, blades %.1f s, phase %s backs %d jam %.2f %s | %s | %s" % [s, away, on, ring.phase, ring.backs, ring.jam, ring.men[0].acting().id, ring.men[1].acting().id, ring.last_broken])
	parts.sort()
	binds.sort()
	print("LOOP %d breaks: median %.2f most %.2f | %d binds: median %.2f most %.2f | %d too long | %d frames with a wrist past its limit" % [parts.size(), parts[parts.size() / 2], parts[-1], binds.size(), binds[binds.size() / 2], binds[-1], bad.size(), bent])
	for b in bad:
		print("LOOP  ", b)
	print("LOOP tally ", ring.tally)
	quit()
