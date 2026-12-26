extends SceneTree

const STEP := 1.0 / 120.0

func _initialize() -> void:
	var play := Exchange.new()
	root.add_child(play)
	await process_frame
	play.setup()
	for action: String in play.rules.actions:
		for reply: String in play.rules.replies:
			var worst := {}
			play.open(reply)
			while play.phase == "open":
				play.tick(STEP)
				look(play, worst)
			for i in 36:
				play.tick(STEP)
				look(play, worst)
			play.act(action)
			while play.phase == "play":
				play.tick(STEP)
				look(play, worst)
			print("%s/%s %s" % [action, reply, play.result().won])
			for key: String in worst:
				print("   %-28s %5.1f cm  %s" % [key, worst[key][0] * 100, worst[key][1]])
	quit()

func look(play: Exchange, worst: Dictionary) -> void:
	var a := play.a
	var b := play.b
	var stamp := "%s at %.2f, A %s %.2f, B %s %.2f" % [play.phase, play.clock, a.clip, a.at, b.clip, b.at]
	blade(b, a, "B blade", worst, stamp)
	blade(a, b, "A blade", worst, stamp)
	for p in a.parts():
		for q in b.parts():
			var x := Steel.nearest(p[0], p[1], q[0], q[1])
			keep(worst, "bodies", x[0] - p[2] - q[2], "A %s, B %s, %s" % [p[3], q[3], stamp])
	if not a.was.is_empty() and not b.was.is_empty():
		var g := play.gap()
		if g[1] > 0.0 and g[1] < 1.0 and g[2] > 0.0 and g[2] < 1.0:
			var now := Steel.side(a.now.cross, a.now.tip, b.now.cross, b.now.tip)
			var before := Steel.side(a.was.cross, a.was.tip, b.was.cross, b.was.tip)
			keep(worst, "blades", -g[0] if now * before < 0.0 else g[0], "%s, %.0f and %.0f along" % [stamp, g[1] * 96, g[2] * 96])

func blade(man: Man, other: Man, name: String, worst: Dictionary, stamp: String) -> void:
	var steel: Dictionary = other.now
	var guard := [steel.cross - steel.edge * 0.11, steel.cross + steel.edge * 0.11, 0.008, "crossguard"]
	for part in other.parts() + [guard]:
		var x := Steel.nearest(man.now.cross, man.now.tip, part[0], part[1])
		if x[0] - part[2] < 0.05:
			keep(worst, "%s, %s" % [name, part[3]], x[0] - part[2], stamp)

func keep(worst: Dictionary, key: String, size: float, words: String) -> void:
	if not worst.has(key) or size < worst[key][0]:
		worst[key] = [size, words]
