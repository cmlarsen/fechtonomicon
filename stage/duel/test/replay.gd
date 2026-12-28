extends SceneTree

func _initialize() -> void:
	var play := Exchange.new()
	root.add_child(play)
	await process_frame
	play.setup()
	var wrong := 0
	for wait in [6, 40, 200]:
		for action: String in play.rules.actions:
			for reply: String in play.rules.replies:
				play.open(reply)
				while play.phase == "open":
					play.tick(1.0 / 120.0)
				for i in wait:
					play.tick(1.0 / 120.0)
				var kept := {"action": action, "reply": reply, "at": play.b.at}
				play.act(action)
				while play.phase == "play":
					play.tick(1.0 / 120.0)
				var live := told(play)
				play.resume(kept)
				while play.phase == "play":
					play.tick(0.22 / 120.0)
				if told(play) != live:
					wrong += 1
					print("DIFFERS %s/%s live %s, replay %s" % [action, reply, live, told(play)])
	print("replay shows what happened" if wrong == 0 else "%d differ" % wrong)
	quit(1 if wrong else 0)

func told(play: Exchange) -> String:
	return "%s %s" % [play.result().won, play.hits.map(func(h: Dictionary) -> String: return h.by + " " + h.part)]
