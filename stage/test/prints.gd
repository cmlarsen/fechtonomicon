extends "res://test/touch.gd"

const CLOSE := 0.02

func _ready() -> void:
	stage = load("res://stage.tscn").instantiate()
	add_child(stage)
	await wait(0.4)
	var sk: Skeleton3D = stage.oscar.skeleton
	for left in [false, true]:
		if left: stage.change_hands()
		for tradition in [0, 2]:
			stage.enter("home"); stage.show_tradition(tradition); stage.enter("steps")
			for i in stage.steps().size():
				var off := 0.0
				var late := 0.0
				var jump := 0.0
				var many := 0
				var bare := 0
				var feet := {}
				stage.open_step(i); stage.play(false)
				for loop in 3:
					if loop: stage.lay_step(); stage.play(false)
					for k in 101:
						stage.walk(k / 100.0)
						var now: float = stage.now()
						for foot in ["R", "L"]:
							var sole := middle(sk, foot)
							if k == 0 and loop: jump = maxf(jump, flat(sole - feet[foot]))
							feet[foot] = sole
							var on: Array = stage.prints.stands.filter(func(s: Dictionary) -> bool: return s.foot == foot and s.from <= now and now <= s.until)
							many = maxi(many, on.size())
							for s: Dictionary in on:
								off = maxf(off, flat(s.node.global_position - sole))
								if now - s.from < 0.04 and s.from > 0.0: late = maxf(late, flat(s.place.origin - sole))
							if on.is_empty() and sk.global_transform.origin.y < 9 and lowest(sk, foot) < 0.02 and k in [0, 100]: bare += 1
				var name: String = stage.steps()[i].id + (" left-handed" if left else "")
				check("%s: gold under the foot (%.1f cm), outline where it lands (%.1f cm), one for each foot (%d, bare %d)" % [name, off * 100, late * 100, many, bare], off < CLOSE and late < CLOSE and many == 1 and bare == 0)
				check("%s: the feet do not jump when it begins again (%.1f cm)" % [name, jump * 100], jump < CLOSE)
				if OS.get_environment("OUT") != "" and not left:
					stage.walk(0.95); await wait(0.1)
					await RenderingServer.frame_post_draw
					get_viewport().get_texture().get_image().save_png("%s/%s.png" % [OS.get_environment("OUT"), stage.steps()[i].id])
	print("TOUCH ", bad, " all passed" if bad == 0 else " failed")
	get_tree().quit()

func flat(v: Vector3) -> float: return Vector2(v.x, v.z).length()

func lowest(sk: Skeleton3D, foot: String) -> float:
	return (sk.global_transform * sk.get_bone_global_pose(sk.find_bone("foot." + foot))).origin.y - 0.08

func middle(sk: Skeleton3D, foot: String) -> Vector3:
	var ankle := sk.global_transform * sk.get_bone_global_pose(sk.find_bone("foot." + foot))
	return ankle * Vector3(0, 0.063, 0)
