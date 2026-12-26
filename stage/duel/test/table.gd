extends SceneTree


func _initialize() -> void:
	var step := 1.0 / (float(OS.get_environment("RATE")) if OS.get_environment("RATE") != "" else 120.0)
	var play := Exchange.new()
	root.add_child(play)
	await process_frame
	play.setup()
	var wrong := 0
	var loud := OS.get_environment("LOUD") != ""
	for wait: float in [0.0, 0.3, 2.0]:
		for action: String in play.rules.actions:
			for reply: String in play.rules.replies:
				play.open(reply)
				while play.phase == "open":
					play.tick(step)
				for i in int(wait / step):
					play.tick(step)
				play.act(action)
				while play.phase == "play":
					play.tick(step)
				var r := play.result()
				var good: bool = r.won == r.expected
				wrong += 0 if good else 1
				print("%s wait %.1f %-13s %-7s expected %-7s %s" % ["ok   " if good else "WRONG", wait, r.key, r.won, r.expected, r.hits.map(func(h: Dictionary) -> String: return "%s %s %s %.2fs" % [h.by, h.part, h.with, h.time])])
				if loud:
					print("      " + "\n      ".join(play.log_lines))
	print("all as expected" if wrong == 0 else "%d wrong" % wrong)
	quit(1 if wrong else 0)
