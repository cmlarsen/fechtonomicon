extends SceneTree

func _init() -> void:
	run.call_deferred()

func run() -> void:
	SparLine.load_library()
	var rng := RandomNumberGenerator.new()
	rng.seed = 4
	var guards: Array = SparLine.from_guard.keys()
	var spent := [0, 0]
	var worst := [0, 0]
	var count := {}
	var n := int(OS.get_environment("N")) if OS.has_environment("N") else 40
	for i in n:
		var a := stand(guards[rng.randi() % guards.size()], Transform3D.IDENTITY)
		var b := stand(guards[rng.randi() % guards.size()], Transform3D(Basis(Vector3.UP, PI), Vector3(rng.randf_range(2.1, 2.9), 0, 0)))
		var t0 := Time.get_ticks_usec()
		var hit := SparPlan.attack(a, 0.0, b, 0.0, 0.25, 0.15, rng.randf(), 0.0, -9.0)
		var took := Time.get_ticks_usec() - t0
		spent[0] += took
		worst[0] = maxi(worst[0], took)
		if not hit.has("plan"):
			count["no opening"] = count.get("no opening", 0) + 1
			continue
		var line: SparLine = hit.line
		var t := line.after(0.0, 0.25)
		t0 = Time.get_ticks_usec()
		var reply := SparPlan.answer(b, 0.25, SparPlan.doubts(line, t, 0.25), 0.15, rng.randf(), 0.25)
		took = Time.get_ticks_usec() - t0
		spent[1] += took
		worst[1] = maxi(worst[1], took)
		var m: Dictionary = hit.see if reply.is_empty() else reply.see
		var end := "nothing" if m.a == INF and m.b == INF else "hits"
		var key := "stands" if reply.is_empty() else ("%s %s" % ["bind," if m.bind < INF else "free,", "answer lands" if m.a < m.b and not reply.is_empty() else "attack lands" if m.b < INF else "no hit"])
		count[key] = count.get(key, 0) + 1
		if OS.has_environment("TELL"):
			print("PLAN %s %s (%.0f%%, %d openings) against %s -> %s (%.0f%%) %s" % [a.guard, hit.plan.act, hit.chance * 100, hit.openings, b.guard, "stands" if reply.is_empty() else str(reply.plan.ids) + reply.plan.act, 0.0 if reply.is_empty() else reply.chance * 100, key])
	print("PLAN ", n, " attacks %.0f ms (most %.0f), answers %.0f ms (most %.0f) " % [spent[0] / 1000.0 / n, worst[0] / 1000.0, spent[1] / 1000.0 / n, worst[1] / 1000.0], count)
	quit()

func stand(guard: String, at: Transform3D) -> SparLine:
	var line := SparLine.new()
	line.place = at
	line.rest_in(SparLine.from_guard[guard][0])
	return line
