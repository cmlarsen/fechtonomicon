extends "res://test/picker.gd"

func _ready() -> void:
	Engine.max_fps = 60
	Flags.all_traditions()
	stage = load("res://stage.tscn").instantiate()
	add_child(stage)
	await wait(0.5)
	var man: Fencer = stage.oscar
	for left in 2:
		if left == 1:
			stage.change_hands(); await wait(0.4)
		for i in 6 if stage.data.has("fiore") else 3:
			await choose(i); await wait(0.4)
			var want: String = stage.HEROES[stage.school]
			check("%s stands in %s%s" % [Tradition.ALL[i].name, want, ", left-handed" if left else ""], stage.called(stage.guard).begins_with(want) and not man.rest.is_empty())
			var tips := AABB(man.on_blade(0.9), Vector3.ZERO)
			var heads := AABB(place_of("head"), Vector3.ZERO)
			var foot := 0.0
			var hand := 0.0
			var jump := 0.0
			var was := man.on_blade(0.9)
			var near := clear(man)
			var nearest := near
			var eye: Vector3 = stage.camera.global_position
			var swayed := 0.0
			for k in 900:
				man.breathe(1.0 / 60.0)
				var now := man.ends()
				for e in now.size():
					if e == 1 and man.one_hand: continue
					var off := now[e].origin.distance_to(man.rest_ends[e].origin)
					if e < 2: hand = maxf(hand, off)
					else: foot = maxf(foot, off)
				var tip := man.on_blade(0.9)
				nearest = minf(nearest, clear(man))
				jump = maxf(jump, tip.distance_to(was)); was = tip
				tips = tips.expand(tip); heads = heads.expand(place_of("head"))
				if k in [70, 330]: await get_tree().process_frame; await shot("idle-%s-%d-%d" % [Tradition.ALL[i].id, left, k])
			swayed = eye.distance_to(stage.camera.global_position)
			print("IDLE tip %.1f cm, head %.1f cm, feet %.2f mm, hands %.2f mm, most in a frame %.2f mm, camera %.2f mm" % [tips.size.length() * 100, heads.size.length() * 100, foot * 1000, hand * 1000, jump * 1000, swayed * 1000])
			check("  sword and hands come no nearer to the head: %.1f cm, %.1f at rest" % [nearest * 100, near * 100], nearest > near - 0.015)
			check("  he moves a little, feet and hands stay", tips.size.length() > 0.02 and tips.size.length() < 0.18 and heads.size.length() > 0.01 and heads.size.length() < 0.08 and foot < 0.001 and hand < 0.001 and jump < 0.004)
	stage.change_hands()
	await go("guards"); await wait(0.6)
	check("in Guards he stands still", man.on_blade(0.9).is_equal_approx(await later(man)))
	print("TOUCH ", bad, " failed" if bad else " all passed")
	get_tree().quit(bad)

func clear(man: Fencer) -> float:
	var skull := place_of("head") + Vector3.UP * 0.09
	var out := minf(place_of("hand.R").distance_to(skull), 9.0 if man.one_hand else place_of("hand.L").distance_to(skull))
	return minf(out, Geometry3D.get_closest_point_to_segment(skull, man.on_blade(0.0), man.on_blade(0.7 if man.one_hand else 0.95)).distance_to(skull))

func later(man: Fencer) -> Vector3:
	await wait(0.5)
	return man.on_blade(0.9)

func place_of(bone: String) -> Vector3:
	return stage.oscar.skeleton.global_transform * stage.oscar.skeleton.get_bone_global_pose(stage.oscar.skeleton.find_bone(bone)).origin
