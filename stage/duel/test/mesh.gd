extends SceneTree

func _init() -> void:
	run.call_deferred()

func run() -> void:
	var play := Exchange.new()
	root.add_child(play)
	await process_frame
	play.setup()
	play.open(play.rules.replies.keys()[0] if play.rules.replies is Dictionary else play.rules.replies[0])
	SparLine.load_library()
	var plain := SparMan.new()
	root.add_child(plain)
	plain.setup(Color.WHITE, Color.WHITE, Color.WHITE)
	plain.ready_up()
	plain.take_guard("Pflug", Transform3D.IDENTITY)
	var parts := TestFlesh.build(plain)
	for action: String in play.rules.actions:
		for reply: String in play.rules.replies:
			var most := {}
			play.open(reply)
			while play.phase == "open":
				play.tick(1.0 / 60.0)
				look(play, parts, most)
			for i in 18:
				play.tick(1.0 / 60.0)
				look(play, parts, most)
			play.act(action)
			while play.phase == "play":
				play.tick(1.0 / 60.0)
				look(play, parts, most)
			for i in 120:
				play.tick(1.0 / 60.0)
				look(play, parts, most)
			print("DUEL %s/%s %s" % [action, reply, most])
	quit()

func look(play: Exchange, parts: Array, most: Dictionary) -> void:
	for who in 2:
		var man: Man = [play.a, play.b][who]
		var steel := man.skeleton.global_transform * man.skeleton.get_bone_global_pose(man.feder)
		for into in 2:
			var other: Man = [play.a, play.b][into]
			for bar in [[Vector3(0, 0, SparShell.POMMEL), Vector3(0, 0, Man.BLADE), "sword"], [Vector3(SparShell.GUARD, 0, 0), Vector3(-SparShell.GUARD, 0, 0), "guard"]]:
				for p: Dictionary in parts:
					if who == into and String(p.name).begins_with("hand"):
						continue
					var d := TestFlesh.depth(p, other.skeleton.global_transform * other.skeleton.get_bone_global_pose(p.bone), steel * (bar[0] as Vector3), steel * (bar[1] as Vector3))
					var key := "%s of %s in %s %s" % [bar[2], "AB"[who], "AB"[into], p.name]
					if d * 100 > most.get(key, [0.3])[0]:
						most[key] = [snappedf(d * 100, 0.1), play.phase, snappedf(play.clock, 0.01), man.clip, snappedf(man.at, 0.01)]
