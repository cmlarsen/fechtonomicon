extends SceneTree

var most := {}
var where := {}
var over := {}
var frames := 0

func _init() -> void:
	run.call_deferred()

func note(k: String, v: float, limit: float, ring: SparRing) -> void:
	if v > limit:
		over[k] = over.get(k, 0) + 1
	if v > most.get(k, -INF):
		most[k] = v
		where[k] = "%.2f %s %s | %s" % [ring.clock, ring.phase, ring.men[0].acting().id, ring.men[1].acting().id]

func run() -> void:
	var ring := SparRing.new()
	root.add_child(ring)
	ring.threads = false
	ring.setup()
	if OS.has_environment("SKILL"):
		for i in 2:
			var skill: Dictionary = Spar.SKILL[int(OS.get_environment("SKILL")[i])]
			ring.men[i].see = skill.see
			ring.men[i].care = skill.care
	var seeds := int(OS.get_environment("N")) if OS.has_environment("N") else 4
	var first := int(OS.get_environment("SEED")) if OS.has_environment("SEED") else 1
	var score := [0, 0, 0]
	var kinds := {}
	var acts := {}
	var parts := {}
	var fore := [0, 0]
	var see := {}
	var last_call := [{}, {}]
	ring.called.connect(func(i: int, w: Dictionary) -> void:
		if w.kind != "guard":
			last_call[i] = {"kind": w.kind, "act": w.act, "clock": ring.clock, "see": w.see})
	ring.scored.connect(func(r: Dictionary) -> void:
		score[r.won] += 1
		var x: Dictionary = last_call[r.hits[0].by]
		var y: Dictionary = last_call[1 - r.hits[0].by]
		if not x.is_empty() and not y.is_empty():
			var fresh: bool = ring.clock - y.clock < 1.4
			if r.won == 2:
				print("DBL %.2f s ago %s a %.2f b %.2f bind %.2f | %.2f s ago %s a %.2f b %.2f bind %.2f" % [ring.clock - x.clock, x.kind, x.see.get("a", -1), x.see.get("b", -1), x.see.get("bind", -1), ring.clock - y.clock, y.kind, y.see.get("a", -1), y.see.get("b", -1), y.see.get("bind", -1)])
			var saw: String = "" if not y.see.has("a") else " foresaw " + ("own hit only" if y.see.a < y.see.b and y.see.b - y.see.a > 0.3 else "double" if y.see.a < INF and y.see.b < INF else "be hit" if y.see.b < INF else "nobody hit")
			print("WHY %s | first %s | other %s%s %s" % ["double" if r.won == 2 else "clean", x.kind, y.kind if fresh else "nothing", saw if fresh else "", ("" if not fresh else "called together" if absf(x.clock - y.clock) < 0.17 else "before" if y.clock < x.clock else "after")])
		for h in r.hits:
			acts[h.act] = acts.get(h.act, 0) + 1
			parts[h.part] = parts.get(h.part, 0) + 1
			kinds["hit after a bind" if h.bind else "hit without a bind"] = kinds.get("hit after a bind" if h.bind else "hit without a bind", 0) + 1)
	ring.touched.connect(func(_at: Vector3, kind: String) -> void: kinds["touch " + kind] = kinds.get("touch " + kind, 0) + 1)
	ring.called.connect(func(i: int, w: Dictionary) -> void:
		var name: String = w.kind + (" " + ("cut" if w.act in SparPlan.ACTS else "back" if w.act == "back" else "guard") if w.kind == "answer" else "")
		kinds[name] = kinds.get(name, 0) + 1)
	var on_since := -1.0
	for s in seeds:
		ring.random.seed = first + s
		ring.lefty = s % 4 == 3
		ring.reset()
		var last := []
		while ring.clock < 40.0:
			ring.tick(1.0 / 60.0)
			frames += 1
			var a := ring.men[0]
			var b := ring.men[1]
			var g := Steel.nearest(a.now.cross, a.now.tip, b.now.cross, b.now.tip)
			var d: Vector3 = a.now.spots["chest"].origin - b.now.spots["chest"].origin
			note("chests closer than 75 cm by cm", 75 - Vector2(d.x, d.z).length() * 100, 0, ring)
			note("give degrees", rad_to_deg(maxf(a.give.length(), b.give.length())), 40, ring)
			for i in 2:
				var man := ring.men[i]
				var other := ring.men[1 - i]
				var deep := 0.0
				for p in other.parts():
					var c := Geometry3D.get_closest_points_between_segments(man.now.cross, man.now.tip, p[0], p[1])
					deep = maxf(deep, p[2] - c[0].distance_to(c[1]))
				note("blade in the other man cm " + ring.phase, deep * 100, 2.0, ring)
				if last.size() == 2:
					var old := man.parts_of(last[1 - i])
					var new := man.parts_of(other.now)
					for k in new.size():
						for u in 8:
							var w := u / 8.0
							var c := Geometry3D.get_closest_points_between_segments((last[i].cross as Vector3).lerp(man.now.cross, w), (last[i].tip as Vector3).lerp(man.now.tip, w), (old[k][0] as Vector3).lerp(new[k][0], w), (old[k][1] as Vector3).lerp(new[k][1], w))
							if c[0].distance_to(c[1]) < new[k][2] * 0.35:
								note("blade through the middle of a limb " + ring.phase, 1.0, 0.0, ring)
								break
				for limb in Man.LIMBS.values():
					for l2 in Man.LIMBS.values():
						if i == 0:
							var c := Geometry3D.get_closest_points_between_segments(man.now.spots[limb[0]].origin, man.now.spots[limb[1]].origin, other.now.spots[l2[0]].origin, other.now.spots[l2[1]].origin)
							note("bodies in each other cm", (limb[2] + l2[2] - c[0].distance_to(c[1])) * 100, 1.0, ring)
				for p in man.parts():
					if p[3] in ["head", "right leg", "left leg", "body", "chest", "neck"]:
						var c := Geometry3D.get_closest_points_between_segments(man.now.cross, man.now.tip, p[0], p[1])
						note("own blade in own body cm", (p[2] - c[0].distance_to(c[1])) * 100, 1.0, ring)
				if last.size() == 2 and ring.clock > 0.1:
					for bone in ["hand.R", "hand.L", "head", "foot.L", "foot.R", "chest"]:
						note("frame move cm " + bone.left(4), man.now.spots[bone].origin.distance_to(last[i].spots[bone].origin) * 100, {"hand": 18.0, "foot": 14.0}.get(bone.left(4), 7.0), ring)
			if last.size() == 2 and last[2 - 2].has("side"):
				pass
			last = [a.now, b.now]
			if ring.bind.has("on") and ring.phase == "fight":
				if on_since < 0.0:
					on_since = ring.clock
			elif on_since >= 0.0:
				print("BIND %.2f" % (ring.clock - on_since))
				on_since = -1.0
			if g[0] < 0.006 and g[1] > 0.01 and g[1] < 0.99 and g[2] > 0.01 and g[2] < 0.99:
				note("blades nearer than 6 mm, mm", 6 - g[0] * 1000, 0.0, ring)
	print("AUDIT %d s, score %s, %s" % [frames / 60, score, kinds])
	print("AUDIT acts %s parts %s" % [acts, parts])
	for k in most:
		print("AUDIT %-36s most %6.1f  over the limit in %5.2f%% of frames   %s" % [k, most[k], 100.0 * over.get(k, 0) / frames, where[k]])
	quit()
