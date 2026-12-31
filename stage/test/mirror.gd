extends Node

const ALIKE := 0.02

func _ready() -> void:
	OS.low_processor_usage_mode = false
	var out := OS.get_environment("OUT")
	var stage: Node3D = load("res://stage.tscn").instantiate()
	add_child(stage)
	stage.enter("guards")
	stage.set_process(false)
	stage.slab_node.visible = false
	stage.air.fog_enabled = false
	for layer in stage.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	stage.settle(stage.place(stage.data.guards.map(func(g: Dictionary) -> String: return g.id).find("Pflug")))
	var sk: Skeleton3D = stage.oscar.skeleton
	var plain := sk.global_transform
	var middle: Vector3 = stage.oscar.centre()
	var face := (plain * sk.get_bone_global_pose(sk.find_bone("head"))).basis.z
	var front := Vector3(face.x, 0, face.z).normalized().rotated(Vector3.UP, 0.5)
	stage.camera.fov = 34.0
	stage.camera.look_at_from_position(middle + front * 3.4 + Vector3(0, 0.3, 0), middle)
	var across := Transform3D(Basis.from_scale(Vector3(-1, 1, 1)), Vector3.ZERO)
	var bad := 0
	for person: Dictionary in Person.PEOPLE:
		for outfit: Dictionary in Person.OUTFITS:
			if person.id != "oscar" and outfit.id == "plain":
				continue
			Person.wear(stage.oscar, {"who": person.id, "outfit": outfit.id, "dye": 0})
			var pictures: Array[Image] = []
			for left in 2:
				pictures.append(await picture())
				sk.global_transform = across * plain if left == 0 else plain
				for lamp: Node3D in [stage.sun, stage.camera, stage.fill]:
					lamp.transform = across * lamp.transform * across
			pictures[1].flip_x()
			var off := apart(pictures[0], pictures[1])
			if off > ALIKE:
				bad += 1
			print("%s %s %s: %.1f %% of him is lit otherwise" % ["ok  " if off <= ALIKE else "BAD ", person.id, outfit.id, off * 100.0])
			if out != "":
				for left in 2:
					pictures[left].save_png("%s/%s-%s-%s.png" % [out, person.id, outfit.id, ["right", "left"][left]])
	print("MIRROR ", "all alike" if bad == 0 else "%d differ" % bad)
	get_tree().quit(mini(bad, 1))

func picture() -> Image:
	for k in 12: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	return get_viewport().get_texture().get_image()

func apart(a: Image, b: Image) -> float:
	var empty := a.get_pixel(2, a.get_height() / 2)
	var man := 0
	var off := 0
	for y in range(0, a.get_height(), 2):
		for x in range(0, a.get_width(), 2):
			var p := a.get_pixel(x, y)
			var q := b.get_pixel(x, y)
			if gap(p, empty) < 0.02 and gap(q, empty) < 0.02:
				continue
			man += 1
			if gap(p, q) > 0.08:
				off += 1
	return float(off) / maxi(man, 1)

func gap(p: Color, q: Color) -> float:
	return maxf(absf(p.r - q.r), maxf(absf(p.g - q.g), absf(p.b - q.b)))
