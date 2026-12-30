extends "res://test/picker.gd"

func _ready() -> void:
	Engine.time_scale = 4.0
	Flags.attacks = true
	Flags.all_traditions()
	stage = load("res://stage.tscn").instantiate()
	add_child(stage)
	await wait(0.4)
	stage.go("lexicon"); await wait(0.4)
	var lex: Lexicon = stage.lexicon
	var part := OS.get_environment("PART").to_int()
	var parts := maxi(1, OS.get_environment("PARTS").to_int())
	var seen := 0
	var n := 0
	for b in 4:
		lex.turn_to(b)
		for e: Dictionary in lex.books[b]:
			n += 1
			if n % parts != part or stage.place_for(lex.names_of(e), b).is_empty(): continue
			lex.show_list(); lex.read_entry(e)
			for left in [false, true]:
				if not stage.can_face(lex.place, left): print("PANE one side only: ", e.originalTerm); continue
				lex.face(left)
				var out := 0.0
				var frames := 0
				await get_tree().process_frame
				while stage.playing or frames < 12:
					await get_tree().process_frame
					frames += 1
					if frames < 10: continue
					for p in lex.pane.body():
						var at: Vector2 = lex.pane.on_screen(p) / lex.pane.size
						out = maxf(out, maxf(absf(at.x - 0.5), absf(at.y - 0.5)))
				seen += 1
				if out > 0.505: check("%s %s stays in the picture (%.2f)" % [e.originalTerm, "left" if left else "right", out], false)
				if OS.get_environment("OUT") != "" and e.originalTerm in ["Alber", "Vom Tag", "Zwerchhau", "Luginsland", "Scheitelhau", "Entrüsthau"]: 
					if e.originalTerm == "Zwerchhau":
						lex.pane.tapped.emit(); await wait(1.3)
					await shot("pane-%d-%s-%s" % [b, e.originalTerm.to_lower().replace(" ", ""), "l" if left else "r"])
	check("%d views, all in the picture" % seen, bad == 0 and seen > 10)
	print("TOUCH ", bad, " failed" if bad else " all passed")
	get_tree().quit(bad)
