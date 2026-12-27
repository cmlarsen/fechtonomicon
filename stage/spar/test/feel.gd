extends SceneTree

const STEP := 1.0 / 60.0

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
	var gaps := PackedFloat32Array()
	var speeds := PackedFloat32Array()
	var takes := PackedFloat32Array()
	var closing := PackedFloat32Array()
	var thrown := PackedFloat32Array()
	var from := PackedFloat32Array()
	var count := {}
	var ends := {}
	var rounds := [0, 0, 0]
	ring.scored.connect(func(r: Dictionary) -> void:
		rounds[r.won] += 1
		for h: Dictionary in r.hits:
			ends[h.act] = ends.get(h.act, 0) + 1)
	ring.called.connect(func(i: int, w: Dictionary) -> void:
		count[w.kind] = count.get(w.kind, 0) + 1
		if w.act in SparPlan.ACTS:
			var man := ring.men[i]
			var link := man.line.links[-1]
			takes.append(man.line.seconds_to(man.time, link.start + link.track.hit))
			from.append(apart(ring))
			thrown.append(ring.clock))
	var fight := 0.0
	var seconds := 0.0
	for s in range(int(OS.get_environment("SEED")), int(OS.get_environment("SEED")) + int(OS.get_environment("N"))):
		ring.random.seed = s
		ring.reset()
		thrown.append(-INF)
		var last := [Vector3.INF, Vector3.INF]
		var was := INF
		while ring.clock < 40.0:
			ring.tick(STEP)
			seconds += STEP
			var d := apart(ring)
			for i in 2:
				var man := ring.men[i]
				var hands: Vector3 = (man.now.spots["hand.R"].origin + man.now.spots["hand.L"].origin) / 2.0 - man.now.spots["chest"].origin
				if ring.phase == "fight" and last[i] != Vector3.INF:
					speeds.append(hands.distance_to(last[i]) / STEP)
				last[i] = hands
			if ring.phase == "fight":
				fight += STEP
				gaps.append(d)
				if was < INF:
					closing.append(absf(d - was) / STEP)
				was = d
			else:
				was = INF
	var wait := PackedFloat32Array()
	for k in range(1, thrown.size()):
		if thrown[k] > thrown[k - 1] and thrown[k - 1] > -INF:
			wait.append(thrown[k] - thrown[k - 1])
	print("FEEL %d s, %d s fighting, rounds %s, calls %s, hits %s" % [seconds, fight, rounds, count, ends])
	print("FEEL distance ", spread(gaps), " below 2.0 ", share(gaps, func(x: float) -> bool: return x < 2.0), " beyond 2.6 ", share(gaps, func(x: float) -> bool: return x > 2.6))
	print("FEEL hands ", spread(speeds), " still ", share(speeds, func(x: float) -> bool: return x < 0.6), " fast ", share(speeds, func(x: float) -> bool: return x > 2.0))
	print("FEEL closing ", spread(closing), " blow to hit ", spread(takes), " thrown from ", spread(from), " between blows ", spread(wait), " blows a minute %.0f" % (takes.size() / fight * 60.0))
	quit()

func apart(ring: SparRing) -> float:
	return SparPlan.level(ring.men[1].now.spots["chest"].origin - ring.men[0].now.spots["chest"].origin).length()

func spread(x: PackedFloat32Array) -> String:
	var y := x.duplicate()
	y.sort()
	var out := []
	for q: float in [0.05, 0.25, 0.5, 0.75, 0.95]:
		out.append("%.2f" % (y[int(q * (y.size() - 1))] if y.size() else NAN))
	return "[" + " ".join(out) + "]"

func share(x: PackedFloat32Array, which: Callable) -> String:
	return "%.0f%%" % (100.0 * Array(x).filter(which).size() / maxf(1.0, x.size()))
