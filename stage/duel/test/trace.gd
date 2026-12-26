extends SceneTree

func _initialize() -> void:
	var play := Exchange.new()
	root.add_child(play)
	await process_frame
	play.setup()
	for key: String in OS.get_environment("CASES").split(","):
		var x := key.split("/")
		play.open(x[1])
		while play.phase == "open":
			play.tick(1.0 / 120.0)
		for i in 36:
			play.tick(1.0 / 120.0)
		play.act(x[0])
		print(key)
		var n := 0
		while play.phase == "play":
			play.tick(1.0 / 120.0)
			n += 1
			if n % 6 == 0:
				var g := play.gap()
				var s := signf(Steel.side(play.a.now.cross, play.a.now.tip, play.b.now.cross, play.b.now.tip))
				print("  %.2f  A %s %.2f%s  B %s %.2f%s  steel %+5.1f (A %.0f B %.0f)  A near %s  B near %s" % [play.clock, play.a.clip, play.a.at, "*" if play.a.held else "", play.b.clip, play.b.at, "*" if play.b.held else "", g[0] * 100 * s, g[1] * 96, g[2] * 96, near(play.a, play.b), near(play.b, play.a)])
		print("  ", play.result().won, "  ", play.log_lines)
	quit()

func near(man: Man, other: Man) -> String:
	var best := [INF, ""]
	for part in other.parts():
		var x := Steel.nearest(man.now.cross, man.now.tip, part[0], part[1])
		if x[0] - part[2] < best[0]:
			best = [x[0] - part[2], part[3]]
	return "%.1f %s" % [best[0] * 100, best[1]]
