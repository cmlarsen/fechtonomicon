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
	var strides := PackedFloat32Array()
	var hips := PackedFloat32Array()
	var bent := PackedFloat32Array()
	var straighter := PackedFloat32Array()
	var lifts := 0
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
		var feet := [[], []]
		var going := [[false, false], [false, false]]
		while ring.clock < 40.0:
			ring.tick(STEP)
			seconds += STEP
			var d := apart(ring)
			for i in 2:
				var man := ring.men[i]
				var hands: Vector3 = (man.now.spots["hand.R"].origin + man.now.spots["hand.L"].origin) / 2.0 - man.now.spots["chest"].origin
				if ring.phase == "fight" and last[i] != Vector3.INF:
					speeds.append(hands.distance_to(last[i]) / STEP)
				var still: bool = ring.phase == "fight" and last[i] != Vector3.INF and hands.distance_to(last[i]) / STEP < 0.8
				last[i] = hands
				var legs := stand(man, ring.men[1 - i])
				if still:
					strides.append(legs.stride)
					hips.append(legs.hip)
					bent.append(maxf(legs.knees[0], legs.knees[1]))
					straighter.append(minf(legs.knees[0], legs.knees[1]))
				if feet[i].size() == 2 and ring.phase == "fight":
					for f in 2:
						var goes: bool = (legs.feet[f] as Vector3).distance_to(feet[i][f]) / STEP > 0.7
						if goes and not going[i][f]:
							lifts += 1
						going[i][f] = goes
				feet[i] = legs.feet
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
	print("FEEL feet along the line ", spread(strides), " hip above foot ", spread(hips), " knees more bent ", spread(bent, 0), " less ", spread(straighter, 0), " foot moves a second and man %.2f" % (lifts / 2.0 / maxf(fight, 0.1)))
	quit()

func stand(man: SparMan, other: SparMan) -> Dictionary:
	var to := SparPlan.level(other.now.spots["chest"].origin - man.now.spots["chest"].origin).normalized()
	var hip := Vector3.ZERO
	var at := []
	var knees := []
	var long := 0.0
	for f in 2:
		var bones := [man.limbs[2 + f][0], man.limbs[2 + f][1], man.limbs[2 + f][2]].map(func(b: int) -> Vector3: return man.skeleton.global_transform * man.skeleton.get_bone_global_pose(b).origin)
		hip += bones[0] / 2.0
		knees.append(rad_to_deg((bones[1] - bones[0]).angle_to(bones[2] - bones[1])))
		long += (bones[0].distance_to(bones[1]) + bones[1].distance_to(bones[2])) / 2.0
		at.append(bones[2])
	return {"stride": absf((at[0] - at[1]).dot(to)), "hip": (hip.y - minf(at[0].y, at[1].y)) / long * 0.84, "knees": knees, "feet": at.map(func(a: Vector3) -> Vector3: return a - SparPlan.level(hip))}

func apart(ring: SparRing) -> float:
	return SparPlan.level(ring.men[1].now.spots["chest"].origin - ring.men[0].now.spots["chest"].origin).length()

func spread(x: PackedFloat32Array, places := 2) -> String:
	var y := x.duplicate()
	y.sort()
	var out := []
	for q: float in [0.05, 0.25, 0.5, 0.75, 0.95]:
		out.append("%.*f" % [places, (y[int(q * (y.size() - 1))] if y.size() else NAN)])
	return "[" + " ".join(out) + "]"

func share(x: PackedFloat32Array, which: Callable) -> String:
	return "%.0f%%" % (100.0 * Array(x).filter(which).size() / maxf(1.0, x.size()))
