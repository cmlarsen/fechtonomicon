extends SceneTree

func _init() -> void:
	run.call_deferred()

func run() -> void:
	var ring := SparRing.new()
	root.add_child(ring)
	ring.setup()
	ring.random.seed = 3
	ring.reset()
	var times := PackedFloat32Array()
	var slow := []
	for k in 1800:
		var from := Time.get_ticks_usec()
		ring.tick(SparRing.STEP)
		var ms := (Time.get_ticks_usec() - from) / 1000.0
		times.append(ms)
		if ms > 6.0:
			slow.append("%.1f ms at %.2f %s" % [ms, ring.clock, ring.log_lines.slice(-1)])
		await create_timer(0.008).timeout
	times.sort()
	print("TICK middle %.2f ms, 99%% %.2f ms, most %.2f ms, %d over 6 ms %s" % [times[times.size() / 2], times[int(times.size() * 0.99)], times[-1], slow.size(), slow.slice(0, 8)])
	quit()
