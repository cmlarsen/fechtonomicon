extends Node

var stage: Node

func _ready() -> void:
	Flags.all_on()
	stage = load("res://stage.tscn").instantiate()
	add_child(stage)
	stage.set_process(false)
	await get_tree().process_frame
	stage.enter("spar")
	stage.spar.ring.threads = false
	for layer: CanvasLayer in stage.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	for k in 4:
		stage._process(1.0 / 60.0)
		await RenderingServer.frame_post_draw
	for job: Dictionary in JSON.parse_string(OS.get_environment("JOBS")):
		await strip(job)
	get_tree().quit()

func strip(job: Dictionary) -> void:
	var ring: SparRing = stage.spar.ring
	ring.random.seed = int(job.seed)
	stage.spar.restart()
	for man in ring.men:
		man.clear_trail()
	var from := 0.0
	var began := {}
	var want: String = job.want
	while ring.clock < 60.0:
		stage._process(1.0 / 60.0)
		stage.fit = stage.room_needed() * 0.62
		if ring.log_lines.size() > 0 and ring.log_lines[-1].contains(want) and ring.clock > 1.8:
			from = ring.clock - job.get("before", 0.9)
			break
	if from == 0.0:
		print("STRIP %s never came to '%s'" % [job.name, want])
	ring.random.seed = int(job.seed)
	stage.spar.restart()
	stage.spar.drag = 0.0
	var k := 0
	var shot := 0
	while shot < 12:
		stage.spar.drag = 0.0
		stage._process(1.0 / 60.0)
		stage.fit = stage.room_needed() * 0.62
		stage.spar.spark.visible = false
		if ring.clock < from:
			continue
		if job.fault != "":
			spoil(ring, job.fault, k)
		if k % int(job.get("every", 9)) == 0:
			for man in ring.men:
				man.trail_mesh.clear_surfaces()
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("%s/%s-%02d.png" % [OS.get_environment("OUT"), job.name, shot])
			shot += 1
		k += 1

func spoil(ring: SparRing, fault: String, k: int) -> void:
	var man := ring.men[0]
	var sk := man.skeleton
	match fault:
		"knee":
			if k > 30 and k < 75:
				flip(man, man.limbs[3], PI)
		"elbow":
			if k > 25 and k < 80:
				flip(man, man.limbs[0], PI * 0.85)
		"grip":
			if k > 20 and k < 60:
				var goal := sk.get_bone_global_pose(man.limbs[1][2])
				goal.origin += sk.get_bone_global_pose(man.feder).basis.x.normalized() * 0.16
				man.stretch(man.limbs[1], goal)
		"float":
			if k > 40:
				sk.global_position.y += 0.16
		"snap":
			if k > 45 and k < 70:
				sk.global_transform = sk.global_transform * Transform3D(Basis(Vector3.UP, 0.9), Vector3.ZERO)
		"through":
			if k > 30:
				var d := ring.men[1].centre() - man.centre()
				sk.global_position += Vector3(d.x, 0, d.z).normalized() * minf(0.45, (k - 30) * 0.03)

func flip(man: SparMan, limb: Array, angle: float) -> void:
	var sk := man.skeleton
	var top := sk.get_bone_global_pose(limb[0])
	var mid := sk.get_bone_global_pose(limb[1])
	var end := sk.get_bone_global_pose(limb[2])
	var turn := Basis((end.origin - top.origin).normalized(), angle)
	sk.set_bone_global_pose(limb[0], Transform3D(turn * top.basis, top.origin))
	sk.set_bone_global_pose(limb[1], Transform3D(turn * mid.basis, top.origin + turn * (mid.origin - top.origin)))
	sk.set_bone_global_pose(limb[2], end)
