extends "res://test/picker.gd"

func _ready() -> void:
	Engine.max_fps = 60
	var all := OS.get_environment("TRADITIONS") == "all"
	if all: Flags.all_traditions()
	quiet()
	stage = load("res://stage.tscn").instantiate()
	add_child(stage)
	await calm()
	await wait(0.4)
	var looks: Looks = stage.looks
	check("the cards are Guards, Footwork, Lexicon and Quiz", stage.home.cards.keys() == ["guards", "steps", "lexicon", "quiz"])
	if not all:
		check("only Meyer, RDL and Messer are offered", stage.home.traditions.names == ["Meyer", "RDL", "Messer"] and stage.peers.names == ["Meyer", "RDL"] and stage.lexicon.peers.names == ["Meyer", "RDL"])
		check("a phone that had Fiore chosen opens with Meyer", Tradition.find("fiore") == 0 and Tradition.find("messer") == 2)
		await tap(mid(stage.home.traditions.button)); await wait(0.6); await shot("menu")
		await tap(mid(stage.home.traditions.rows[0])); await wait(0.6)
	await shot("home")
	await go("guards"); await wait(0.4)
	check("no duel and no spar are built", stage.bout == null and stage.spar == null)
	await shot("guards")
	for i in 4 if all else 3:
		await choose(i); await wait(0.6)
		check("%s shows its guards and no attacks" % stage.school, not stage.acts.visible and stage.dial.visible and stage.dial.badge == ("R" if stage.school in ["meyer", "danzig"] else ""))
		await shot(stage.school)
	if all:
		check("Fiore opens in Donna with the longsword, twelve guards", stage.title.text == "Donna" and stage.dial.coins.size() == 12 and not stage.oscar.one_hand and stage.peers.visible)
		await pick(at("F_Longa"))
		check("and goes to Posta Longa", route() == "F_DonnaDestra-F_Longa" and stage.along == 1.0)
	for t in [2, 3] if all else [2]:
		await choose(t); await wait(0.4)
		var one_sided: String = {2: "Luginsland", 3: "F_Breve"}[t]
		await pick(at(one_sided))
		stage.tab = 0
		stage.enter("guards"); await wait(0.3)
		stage.dial.go((at(one_sided) + 1) % stage.data.guards.size()); await wait(0.35)
		stage.dial.go(at(one_sided)); await wait(3.0)
		check("%s, with Left chosen before, can be taken back halfway" % one_sided, stage.called(stage.guard) == one_sided and not stage.playing)
		stage.tab = 1
	await choose(0); await wait(0.6)
	var knob: Vector2 = mid(stage.acts.knob)
	touch(0, knob, true); await wait(0.6); touch(0, knob, false); await wait(0.2)
	check("a finger where the button was starts nothing", not stage.playing and not stage.acts.is_open and stage.move.is_empty())
	await pick(at("Pflug"))
	check("a change of guard plays", stage.title.text == "Pflug" and stage.along == 1.0)
	check("Guards has no half speed, line, sides or gear", not stage.slow.visible and not stage.timeline.visible and not stage.sides.visible and not stage.gear.visible)
	await tap(mid(stage.back)); await wait(0.7)
	await tap(mid(stage.gear)); await wait(0.6)
	check("the gear opens the settings", looks.is_open)
	check("nobody asks about an opponent", looks.sides.is_empty())
	check("the settings stay on the screen", looks.sheet.get_global_rect().end.y <= 845 and looks.sheet.size.x <= 391)
	await shot("settings")
	await tap(mid(looks.hands[0])); await wait(0.6)
	check("Left makes him left-handed", stage.lefty and looks.lefty and not stage.passage.running())
	await tap(mid(looks.outfits[1])); await wait(0.3)
	check("an outfit goes on", "Worn mask" in worn(stage.oscar))
	await shot("settings-left")
	await tap(mid(stage.gear)); await wait(0.6)
	check("the gear closes them too", not looks.is_open)
	await go("steps"); await wait(0.8)
	check("the second card is Footwork", Home.CARDS.steps.name == "Footwork" and stage.mode == "steps" and stage.playing and stage.lefty)
	check("and has no gear", not stage.gear.visible)
	await shot("steps")
	await tap(mid(stage.back)); await wait(0.7)
	await tap(mid(stage.gear)); await wait(0.6)
	await tap(mid(looks.hands[1])); await wait(0.5)
	await tap(mid(looks.done)); await wait(0.3)
	check("Right and Done", not stage.lefty and not looks.is_open and stage.mode == "home")
	await go("guards"); await wait(0.4)
	check("back to Guards", stage.mode == "guards" and stage.title.text == "Pflug")
	await tap(mid(stage.back)); await wait(0.7)
	await tap(mid(stage.gear)); await wait(0.6)
	for i in 4 if all else 3:
		stage.take_tradition(i); await wait(1.2)
		check("his head is clear of the title in %s" % stage.school, stage.camera.unproject_position(stage.oscar.centre() + Vector3.UP * 0.78).y / scale() > stage.title.get_global_rect().end.y - 4)
		await shot("settings-" + stage.school)
	stage.take_tradition(0); await wait(0.5)
	await tap(mid(looks.done)); await wait(0.6)
	await go("guards"); await wait(0.7)
	await drag_edge(); await wait(0.6)
	check("a swipe from the left edge goes home", stage.mode == "home")
	var was: String = stage.school + stage.called(stage.guard)
	var lex: Lexicon = stage.lexicon
	var sizes := []
	for i in Tradition.shown():
		await choose(i)
		sizes.append(lex.count())
		var t: Dictionary = Tradition.ALL[i]
		var cards: Array = stage.home.cards.keys().filter(func(id: String) -> bool: return stage.home.cards[id].visible)
		check("%s shows %s and %d terms" % [t.name, cards, lex.count()], cards == ["guards", "steps", "lexicon", "quiz"].filter(func(id: String) -> bool: return id in t.rooms) and stage.school == t.school and stage.mode == "home" and lex.count() > 30)
		await go("lexicon"); await wait(0.7)
		check("  and the list holds only those", lex.listed.filter(func(o: Dictionary) -> bool: return not o.head).size() == lex.count() and lex.shelf.scroll_vertical == 0)
		await tap(mid(lex.back)); await wait(0.7)
	check("the books are %s" % [sizes], sizes == [70, 37, 88, 36, 71, 46].slice(0, sizes.size()))
	var living := []
	for b in lex.books:
		for e: Dictionary in b:
			if e.get("interpretations"): living.append(e.id)
			for s: Dictionary in (e.get("sources") if e.get("sources") else []):
				if s.get("author", "") in Tradition.MODERN_AUTHORS: living.append(e.id)
			if not e.briefDescription or not e.fullDescription: living.append(e.id)
	check("no modern master is left, and no entry is empty", living.is_empty())
	await choose(0)
	stage.enter("home"); was = stage.school + stage.called(stage.guard)
	await go("lexicon"); await wait(0.7)
	lex.search.text = "schlussel"; lex.search.text_changed.emit("schlussel"); await wait(0.2)
	check("search finds Schlüssel without the dots", lex.listed.any(func(o: Dictionary) -> bool: return not o.head and o.row.visible and o.entry.originalTerm == "Schlüssel") and not lex.none.visible)
	lex.search.text = "qqq"; lex.search.text_changed.emit("qqq"); await wait(0.1)
	check("and says when there is nothing", lex.none.visible)
	lex.search.text = ""; lex.search.text_changed.emit(""); await wait(0.2)
	var row: Button = lex.listed.filter(func(o: Dictionary) -> bool: return not o.head and o.entry.originalTerm == "Ochs")[0].row
	await tap(mid(row)); await wait(0.4)
	check("a tap opens the entry", lex.page.visible and lex.entry.originalTerm == "Ochs" and not lex.shelf.visible)
	lex.follow("meyer1570.long.sturzhau"); await wait(0.3)
	check("a link opens another one", lex.entry.originalTerm == "Sturzhau")
	await tap(mid(lex.back)); await wait(0.3)
	check("and back returns to Ochs", lex.entry.originalTerm == "Ochs")
	check("Meyer's page shows Meyer's Ochs", stage.school == "meyer" and stage.called(stage.guard) == "Ochs" and lex.voices().size() == 1)
	await tap(mid(lex.back)); await wait(0.7); await tap(mid(lex.back)); await wait(0.7)
	await choose(1); was = stage.school + stage.called(stage.guard)
	await go("lexicon"); await wait(0.7)
	lex.read_entry(lex.books[1].filter(func(e: Dictionary) -> bool: return e.originalTerm == "Ochs")[0]); await wait(0.7)
	var place: Dictionary = stage.place_for(["Ochs"], 1)
	check("RDL leads to the RDL Ochs", place.school == "danzig" and stage.data.danzig[place.guard].name == "Ochs")
	check("the page shows the RDL Ochs on the right", stage.mode == "entry" and stage.school == "danzig" and stage.called(stage.guard) == "OchsRDL" and lex.pane.is_inside_tree() and lex.pane.sub.size.x > 300)
	await tap(mid(lex.faces[0])); await wait(3.0)
	check("Left turns it", lex.left_side and stage.called(stage.guard) == "OchsRDL_other" and stage.along == 1.0)
	stage.lexicon.wanted.emit(lex.place, lex.left_side); await wait(0.6)
	check("Open in Guards shows it on that side", stage.tab == 0 and stage.mode == "guards" and stage.school == "danzig" and stage.title.text == "Ochs" and not lex.visible)
	await tap(mid(stage.back)); await wait(0.5)
	check("back leads to the entry", lex.visible and lex.entry.originalTerm == "Ochs")
	check("and still on the left", lex.left_side and stage.mode == "entry" and stage.called(stage.guard) == "OchsRDL_other")
	if all:
		for want in [["Posta Longa", "F_Longa"], ["Dente di Cinghiaro", "F_Dente"], ["Posta di Fenestra", "F_Finestra"]]:
			var led: Dictionary = stage.place_for([want[0]], 3)
			check("%s has its own figure" % want[0], not led.is_empty() and led.school == "fiore" and stage.data.fiore[led.guard].id == want[1])
	check("a cut has its text and no picture", stage.place_for(["Krumphau"], 1).is_empty() and stage.place_for(["Wecker"], 2).is_empty())
	await tap(mid(lex.back)); await wait(0.3)
	check("then the list", lex.shelf.visible and not lex.page.visible)
	await tap(mid(lex.back)); await wait(0.5)
	check("then home, in the guard he had before", not lex.visible and stage.mode == "home" and stage.school + stage.called(stage.guard) == was and stage.kept.is_empty() and not get_viewport().disable_3d)
	var broken := 0
	var shown := 0
	for b in lex.books.size():
		lex.turn_to(b)
		for e: Dictionary in lex.books[b]:
			lex.entry = e
			for v: Dictionary in lex.voices():
				for key in ["briefDescription", "fullDescription", "briefApplication", "fullApplication"]:
					if v.get(key): lex.linked(v[key])
				if not stage.place_for(lex.names_of(e), b).is_empty(): shown += 1
			if not e.category in Lexicon.ORDER: broken += 1
	check("every entry has a place in the list, %d readings lead to 3D" % shown, broken == 0 and shown > 25)
	for s: String in stage.SCHOOLS.filter(func(id: String) -> bool: return all or id != "fiore"):
		for g: Dictionary in stage.data.get(s, []):
			var name: String = stage.plain_name(stage.term(g))
			if not lex.books[stage.SCHOOLS.find(s)].any(func(e: Dictionary) -> bool: return lex.names_of(e).any(func(n: String) -> bool: return stage.plain_name(n) == name)): print("no text for ", s, " ", g.name)
	print("TOUCH ", bad, " failed" if bad else " all passed")
	get_tree().quit(bad)

func drag_edge() -> void:
	touch(0, Vector2(6, 400), true); await get_tree().process_frame
	for k in 8: slide(0, Vector2(6 + k * 14, 400), Vector2(20 + k * 14, 400)); await get_tree().process_frame
	touch(0, Vector2(118, 400), false)
