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
	var since := [0.0, 0.0]
	var worst := [0.0, 0.0]
	var slid := 0.0
	var swords := 0
	var tangled := 0
	var sunk := 0.0
	var deepest := 0.0
	var first := int(OS.get_environment("SEED"))
	for s in range(first, first + int(OS.get_environment("N"))):
		ring.random.seed = s
		ring.reset()
		var last := []
		var quiet := [-1.0, -1.0]
		while ring.clock < 40.0:
			ring.tick(1.0 / 60.0)
			for i in 2:
				var man := ring.men[i]
				var other := ring.men[1 - i]
				if last.size() == 2 and ring.clock > quiet[i]:
					var old := man.parts_of(last[1 - i])
					var new := other.parts()
					for k in new.size():
						if passes(last[i], man.now, old[k], new[k]):
							quiet[i] = ring.clock + 0.3
							print("CROSS seed %d %.2f %s %s of %s through %s, give %.0f, haste %.2f, landed %s, speed %.0f, centres %.0f cm | %s" % [s, ring.clock, ring.phase, man.acting().id, "AB"[i], new[k][3], rad_to_deg(man.give.length()), man.haste, man.landed, man.now.tip.distance_to(last[i].tip) * 60, ring.gap() * 100, other.acting().id])
							break
				if last.size() == 2:
					for f in 2:
						var to: Vector3 = man.now.spots[["toes.R", "toes.L"][f]].origin
						var by: Vector3 = last[i].spots[["toes.R", "toes.L"][f]].origin
						if man.planted(f, man.time) == 0.0 and man.shuffle.get("foot", -1) != f and man.landing.is_empty() and to.y < 0.09:
							slid += Vector2(to.x - by.x, to.z - by.z).length()
				for side in ["R", "L"]:
					sunk = minf(sunk, minf(man.now.spots["foot." + side].origin.y - 0.08, man.now.spots["toes." + side].origin.y - 0.03))
				if ring.phase == "held" and ring.again_at - ring.clock < 0.3 and ring.again_at - ring.clock > 0.28:
					for side in ["R", "L"]:
						var low := minf(man.now.spots["foot." + side].origin.y - 0.08, man.now.spots["toes." + side].origin.y - 0.03)
						if absf(low) > 0.02:
							print("HANGS seed %d %.2f %s of %s, foot %s %.1f cm" % [s, ring.clock, man.acting().id, "AB"[i], side, low * 100])
				var out := man.beyond()
				if out > 0.15:
					since[i] += 1.0 / 60.0
					worst[i] = maxf(worst[i], out)
				elif since[i] > 0.0:
					if since[i] > 0.25:
						print("LEANS seed %d %.2f %s %s of %s for %.2f s, up to %.0f cm, landed %s struck %s" % [s, ring.clock, ring.phase, man.acting().id, "AB"[i], since[i], worst[i] * 100, man.landed, ring.struck(i)])
					since[i] = 0.0
					worst[i] = 0.0
			if last.size() == 2:
				if not SparClear.crosses(last[0], ring.men[0].now, last[1], ring.men[1].now).is_empty():
					swords += 1
					print("SWORDS seed %d %.2f %s %s | %s" % [s, ring.clock, ring.phase, ring.men[0].acting().id, ring.men[1].acting().id])
				var apart := {"shell": last[0].shell.duplicate()}
				for k in apart.shell.size():
					apart.shell[k] += Vector3(-9, 0, 0)
				var b := SparClear.bodies(apart, ring.men[0].now, last[1], ring.men[1].now)
				if not b.is_empty():
					tangled += 1
					deepest = maxf(deepest, b.deep)
			last = [ring.men[0].now, ring.men[1].now]
	print("BODIES %d frames with bodies deeper than 1.2 cm in each other, most %.1f cm, swords through swords %d" % [tangled, deepest * 100, swords])
	print("SUNK lowest foot %.1f cm" % (sunk * 100))
	print("SLIPS %.1f cm per man and second" % (slid * 100 / 80.0 / int(OS.get_environment("N"))))
	quit()

func passes(a: Dictionary, b: Dictionary, p: Array, q: Array) -> bool:
	for u in 9:
		var w := u / 8.0
		var c := Geometry3D.get_closest_points_between_segments((a.cross as Vector3).lerp(b.cross, w), (a.tip as Vector3).lerp(b.tip, w), (p[0] as Vector3).lerp(q[0], w), (p[1] as Vector3).lerp(q[1], w))
		if c[0].distance_to(c[1]) < q[2] * 0.35:
			return true
	return false
