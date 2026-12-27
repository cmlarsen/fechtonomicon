extends SceneTree

var palms: Array[Vector3] = []

func _init() -> void:
	run.call_deferred()

func held(man: SparMan) -> Array:
	var hilt := man.skeleton.get_bone_global_pose(man.feder).affine_inverse()
	return [hilt * man.skeleton.get_bone_global_pose(man.limbs[0][2]), hilt * man.skeleton.get_bone_global_pose(man.limbs[1][2])]

func run() -> void:
	var ring := SparRing.new()
	root.add_child(ring)
	ring.threads = false
	ring.setup()
	for m in ring.men:
		m.see = Spar.SKILL[1].see
		m.care = Spar.SKILL[1].care
	var man := ring.men[0]
	man.take_guard("Langort", Transform3D.IDENTITY)
	for h: Transform3D in held(man):
		palms.append(h.affine_inverse() * Vector3(0, 0, h.origin.z))
	var most := {"plain": [0.0, 0.0], "blending": [0.0, 0.0]}
	var at := {"plain": "", "blending": ""}
	var over := {"plain": 0, "blending": 0}
	var all := {"plain": 0, "blending": 0}
	var first := int(OS.get_environment("SEED"))
	for s in range(first, first + int(OS.get_environment("N"))):
		ring.random.seed = s
		ring.reset()
		while ring.clock < 40.0:
			ring.tick(1.0 / 60.0)
			for m in ring.men:
				var kind := "blending" if m.line.link_at(m.time) == 0 and m.line.melted(m.time) > 0.0 else "plain"
				all[kind] += 1
				var hands := held(m)
				var bad := false
				for k in 2:
					var palm: Vector3 = hands[k] * palms[k]
					var off := Vector2(palm.x, palm.y).length()
					if off > most[kind][k]:
						most[kind][k] = off
						at[kind] = "seed %d %.2f %s" % [s, ring.clock, m.acting().id]
					bad = bad or off > 0.03
				if bad:
					over[kind] += 1
	for kind: String in most:
		print("GRIP %s: right %.1f cm, left %.1f cm off the handle, %d of %d frames over 3 cm, %s" % [kind, most[kind][0] * 100, most[kind][1] * 100, over[kind], all[kind], at[kind]])
	quit()
