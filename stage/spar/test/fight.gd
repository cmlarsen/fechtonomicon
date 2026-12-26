extends SceneTree

func _init() -> void:
	run.call_deferred()

func run() -> void:
	var ring := SparRing.new()
	root.add_child(ring)
	ring.threads = false
	ring.setup()
	ring.random.seed = int(OS.get_environment("SEED")) if OS.has_environment("SEED") else 1
	var score := [0, 0, 0]
	var parts := {}
	var counts := {}
	ring.scored.connect(func(r: Dictionary) -> void:
		score[r.won] += 1
		for h in r.hits:
			var key: String = "%s %s %s%s" % [h.act, h.part, h.with, " in the bind" if h.bind else ""]
			parts[key] = parts.get(key, 0) + 1)
	ring.called.connect(func(_i: int, w: Dictionary) -> void: counts[w.kind] = counts.get(w.kind, 0) + 1)
	ring.touched.connect(func(_at: Vector3, kind: String) -> void: counts["touch " + kind] = counts.get("touch " + kind, 0) + 1)
	ring.reset()
	var t0 := Time.get_ticks_msec()
	var seconds := float(OS.get_environment("SECONDS_") if OS.has_environment("SECONDS_") else "60")
	while ring.clock < seconds:
		ring.tick(1.0 / 60.0)
	if OS.has_environment("TELL"):
		for l in ring.log_lines:
			print("FIGHT ", l)
	print("FIGHT %.0f s in %.1f s, score %s, %s" % [seconds, (Time.get_ticks_msec() - t0) / 1000.0, score, counts])
	print("FIGHT hits ", parts)
	quit()
