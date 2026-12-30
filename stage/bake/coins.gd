extends Node
const SIZE := 192
const BODY := ["head", "hips", "hand.L", "hand.R", "foot.L", "foot.R", "shin.L", "shin.R", "forearm.L", "forearm.R", "upper_arm.L", "upper_arm.R"]
var stage: Node3D
var camera: Camera3D

func _ready() -> void:
	stage = load("res://stage.tscn").instantiate()
	add_child(stage)
	stage.enter("guards")
	stage.set_process(false)
	stage.title.get_parent().visible = false
	stage.slab_node.visible = false
	stage.air.background_color = Color("dfe6e6"); stage.air.fog_enabled = false; stage.air.ambient_light_energy = 0.6
	camera = stage.camera
	camera.fov = 24.0
	var only := OS.get_environment("SCHOOL")
	for school in ["danzig", "messer", "fiore", "meyer"]:
		if not stage.data.has(school) or only not in ["", school]: continue
		stage.school = school; stage.learn()
		var seen := {}
		for i in stage.data.guards.size() * 2:
			var tag: String = stage.called(i)
			if seen.has(tag): continue
			seen[tag] = true
			stage.settle(i)
			await shoot(stage.oscar, stage.turn, "t-" + tag)
	stage.bart.visible = false
	for school in ["danzig", "messer", "meyer"]:
		if only not in ["", school] or not stage.exchanges.has(school) or stage.exchanges[school].is_empty(): continue
		stage.school = school; stage.enter("cuts"); stage.dial.coins.clear()
		stage.title.get_parent().visible = false
		stage.bart.visible = false
		for l in 2:
			for t in 2:
				stage.lefty = l == 1; stage.tab = t
				for i in stage.cut_list.size():
					stage.open_cut(i); stage.play(false)
					stage.seek(stage.cut_list[i].shown if stage.cut_list[i].has("shown") else stage.cut.hits[0][0] if not stage.cut.hits.is_empty() else stage.cut.length * 0.5)
					await shoot(stage.oscar, stage.yaw + stage.line, "c-%s%s" % [stage.take(stage.cut_list[i]), "_lefty" if l == 1 else ""])
		stage.lefty = false; stage.tab = 1
	get_tree().quit()

func shoot(man: Fencer, yaw: float, name: String) -> void:
	man.clear_trail()
	var at := man.centre()
	camera.look_at_from_position(at + Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, -0.1) * Vector3(0, 0, 7.6), at)
	var box := Rect2(camera.unproject_position(at), Vector2.ZERO)
	for b in BODY:
		var k := man.skeleton.find_bone(b)
		if k < 0: continue
		var pose := man.skeleton.global_transform * man.skeleton.get_bone_global_pose(k)
		box = box.expand(camera.unproject_position(pose.origin))
		if b == "head": box = box.expand(camera.unproject_position(pose.origin + Vector3(0, 0.2, 0)))
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image(); im.convert(Image.FORMAT_RGBA8)
	var scale := im.get_width() / get_viewport().get_visible_rect().size.x
	box = Rect2(box.position * scale, box.size * scale)
	var wide := maxf(box.size.y, box.size.x * 0.86) / 0.84
	var o := Image.create(int(wide), int(wide), false, Image.FORMAT_RGBA8); o.fill(Color("dfe6e6"))
	var corner := box.get_center() - Vector2(wide, wide) / 2.0
	o.blit_rect(im, Rect2i(Vector2i(corner), Vector2i(int(wide), int(wide))), Vector2i(maxi(0, -int(corner.x)), maxi(0, -int(corner.y))))
	o.resize(SIZE, SIZE, Image.INTERPOLATE_LANCZOS)
	for y in SIZE: for x in SIZE:
		var px := o.get_pixel(x, y); px.a = clampf(SIZE / 2.0 - Vector2(x + 0.5 - SIZE / 2.0, y + 0.5 - SIZE / 2.0).length(), 0.0, 1.0); o.set_pixel(x, y, px)
	o.save_png("%s/%s.png" % [ProjectSettings.globalize_path("res://tex"), name])
