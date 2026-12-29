extends "res://duel/test/touch.gd"

var tag := ""
var worst := {}

func _ready() -> void:
	Flags.all_on()
	stage = load("res://stage.tscn").instantiate()
	add_child(stage)
	await wait(0.3)
	await tap(stage.tabs[3])
	for hand: String in (OS.get_environment("HAND") if OS.has_environment("HAND") else "right,left").split(","):
		if hand == "left":
			stage.change_hands()
		for reply: String in stage.bout.play.rules.replies:
			for action in 3:
				if button("Fall on the sword"):
					tag = "%s ready" % hand
					await wait(0.3)
					await tap(button("Fall on the sword"))
				tag = "%s %s/%d fall" % [hand, reply, action]
				while stage.bout.play.phase != "choice":
					await get_tree().process_frame
				stage.bout.play.reply = reply
				await wait(0.3)
				tag = "%s %s/%d play" % [hand, reply, action]
				await tap(button(["Bar", "Longpoint", "Cut"][action]))
				while stage.bout.play.phase != "over":
					await get_tree().process_frame
				tag = "%s %s/%d over" % [hand, reply, action]
				await wait(0.6)
				tag = "%s back to the start" % hand
				await tap(button("Again"))
				await wait(0.25)
	var out := 0
	for key: String in worst:
		var w: Array = worst[key]
		if w[0] < 0.02 or w[2] > 0.98 or OS.has_environment("ALL"):
			out += 1
			print("FRAME  %-26s left %5.2f %-10s right %5.2f %s" % [key, w[0], w[1], w[2], w[3]])
	print("FRAME  %d of %d parts leave the picture" % [out, worst.size()])
	get_tree().quit()

func _process(_delta: float) -> void:
	if tag == "" or stage.mode != "duel":
		return
	var wide := get_viewport().get_visible_rect().size.x
	for i in 2:
		var man: Man = stage.pair()[i]
		var spots := {"tip": man.on_blade(1.0)}
		for side in ["L", "R"]:
			spots["foot." + side] = man.skeleton.global_transform * man.skeleton.get_bone_global_pose(man.skeleton.find_bone("foot." + side)).origin
		for n: String in spots:
			var x: float = stage.camera.unproject_position(spots[n]).x / wide
			var w: Array = worst.get_or_add(tag, [1.0, "", 0.0, ""])
			if x < w[0]:
				worst[tag] = [x, "AB"[i] + " " + n, w[2], w[3]]
			w = worst[tag]
			if x > w[2]:
				worst[tag] = [w[0], w[1], x, "AB"[i] + " " + n]
