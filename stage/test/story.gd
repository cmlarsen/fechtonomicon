extends "res://test/picker.gd"

var story: Story

func _ready() -> void:
	Engine.max_fps = 60
	Flags.all_traditions()
	stage = load("res://stage.tscn").instantiate()
	add_child(stage)
	await wait(0.4)
	story = stage.story
	await go("guards"); await wait(0.9)
	var high: float = stage.get_viewport().get_visible_rect().size.y
	check("title and English name stand at the top, level with Back", stage.title.visible and stage.title.text == "Ochs" and stage.subtitle.text == "Ox" and absf(mid(stage.title).y - stage.TITLE_DROP - mid(stage.back).y) < 1.0 and absf(mid(stage.title).x - 195) < 1.0 and stage.subtitle.global_position.y >= mid(stage.title).y + 14)
	check("nothing but Back and the coins is left", stage.back.visible and stage.dial.visible and not [stage.gear, stage.slow, stage.sides, stage.timeline].any(func(c: Control) -> bool: return c.visible))
	check("the first card looks out below them", card(0).position.y > stage.dial.get_global_rect().end.y + 20 and card(0).position.y < high - 40)
	check("his feet are above the coins", stage.camera.unproject_position(Vector3(stage.focus.x, 0, stage.focus.z)).y / scale() < stage.dial.global_position.y + 4)
	await shot("rest")
	var yaw: float = stage.yaw
	var pitch: float = stage.pitch
	await drag(0, Vector2(195, 400), Vector2(200, 250), 12)
	check("a swipe up brings the text and leaves the view alone", story.at > 120 and story.at < 160 and stage.yaw == yaw and stage.pitch == pitch)
	check("the title goes and Back stays", stage.title.modulate.a < 0.05 and stage.back.modulate.a == 1.0)
	await shot("half")
	story.put(story.dock()); await wait(0.1)
	var docked: float = stage.dial.global_position.y
	check("the coins stop under him", absf(card(0).position.y - docked - 128) < 1.0)
	await shot("docked")
	story.put(story.dock() + 150); await wait(0.1)
	check("and stay there while the text runs on", stage.dial.global_position.y == docked and card(0).position.y < docked)
	check("the text ends under the coins", story.window.get_global_rect().position.y >= stage.dial.get_global_rect().end.y)
	await shot("running")
	await tap(coin(at("Pflug"))); await wait(0.3)
	check("another guard starts its text from the beginning, with him still there", stage.title.text == "Pflug" and absf(story.at - story.dock()) < 1.0)
	await wait(3.0); await shot("docked-pflug")
	await tap(coin(at("Ochs"))); await wait(3.6)
	await drag(0, Vector2(195, 200), Vector2(195, 820), 12); await wait(0.8)
	check("pulled past the top it springs back", story.at == 0.0 and stage.title.modulate.a == 1.0 and stage.camera.projection == Camera3D.PROJECTION_PERSPECTIVE)
	await drag(0, Vector2(195, 300), Vector2(95, 330), 10)
	check("a swipe across turns the fencer and scrolls nothing", stage.yaw > yaw + 0.5 and story.at == 0.0)
	var goal: float = stage.dial.goal
	await drag(0, coin(at("Ochs") - 1), coin(at("Ochs") - 1) - Vector2(0, 100), 8)
	check("a swipe up from a coin picks nothing", stage.dial.goal == goal and not stage.playing and story.at > 70 and not stage.dial.held)
	await drag(0, Vector2(195, 200), Vector2(195, 420), 12); await wait(0.8)
	check("the coin says R", stage.tab == 1 and stage.dial.badge == "R")
	await drag(0, coin(at("Ochs")), coin(at("Ochs")) - Vector2(0, 100), 8)
	check("a swipe up from the picked coin changes no side", stage.tab == 1 and story.at > 70)
	await drag(0, Vector2(195, 200), Vector2(195, 420), 12); await wait(0.8)
	await drag(0, Vector2(195, 600), Vector2(195, 400), 8, 0.0)
	var let: float = story.at
	await wait(0.4)
	check("a flick runs on (%d, then %d)" % [let, story.at], story.at > let + 40)
	touch(0, Vector2(195, 90), true); await get_tree().process_frame; await get_tree().process_frame
	var caught: float = story.at
	await wait(0.2)
	check("a finger stops it", story.at == caught)
	touch(0, Vector2(195, 90), false); await wait(0.2)
	for k in 4: await drag(0, Vector2(195, 700), Vector2(195, 200), 5, 0.0)
	await wait(2.5)
	check("it ends at the last card", absf(story.at - story.limit()) < 0.5 and absf(story.box.get_global_rect().end.y - (high - Story.FOOT)) < 1.0)
	await shot("end")
	await drag(0, Vector2(195, 200), Vector2(195, 800), 12); await drag(0, Vector2(195, 200), Vector2(195, 800), 12); await drag(0, Vector2(195, 200), Vector2(195, 800), 12); await wait(0.8)
	await tap(coin(at("Ochs"))); await wait(0.6)
	await shot("moving")
	check("a tap on the picked coin takes the other side", stage.tab == 0 and stage.dial.badge == "L" and route() == "Ochs-Ochs_other" and not stage.timeline.visible and not stage.slow.visible)
	await wait(3.0); await shot("left")
	await tap(coin(at("Ochs"))); await wait(3.6)
	check("and another one brings him back", stage.tab == 1 and stage.dial.badge == "R" and stage.called(stage.guard) == "Ochs")
	await drag(0, Vector2(195, 500), Vector2(195, 300), 12)
	touch(0, Vector2(4, 400), true); await get_tree().process_frame
	for k in 10: slide(0, Vector2(4 + k * 30, 400), Vector2(34 + k * 30, 400)); await get_tree().process_frame
	touch(0, Vector2(304, 400), false); await wait(0.9)
	check("a swipe from the left edge goes home from down there", stage.mode == "home")
	await go("guards"); await wait(0.9)
	check("and Guards begins at the top again", story.at == 0.0)
	await pick(at("Hangetort"))
	check("another guard has its own text", story.entry.originalTerm == "Hengetort")
	stage.dial.go(at("Tag")); await wait(3.6)
	await drag(0, Vector2(195, 500), Vector2(195, 300), 12)
	var scroll: float = story.at
	var link := find_link(false)
	check("the text has links", link != "")
	story.read(link)
	check("no link opens under a finger that scrolled", not stage.lexicon.visible)
	await tap(Vector2(195, 300)); await wait(0.1)
	story.read(link); await wait(0.9)
	check("a page opened from a guard keeps its tradition", not stage.lexicon.peers.visible)
	check("a link opens the Lexicon", stage.lexicon.visible and stage.lexicon.entry.id == link)
	await tap(mid(stage.lexicon.back)); await wait(0.9)
	check("and Back returns to the same guard and place", not stage.lexicon.visible and stage.mode == "guards" and stage.title.text == "Vom Tag" and absf(story.at - scroll) < 1.0)
	await shot("back")
	story.slid = false
	story.read(link); await wait(0.9)
	if not stage.lexicon.place.is_empty():
		stage.show_in_3d(stage.lexicon.place); await wait(0.9)
		check("Open in Guards works from there", stage.mode == "guards" and not stage.lexicon.visible and story.at == 0.0)
		stage.go_back(); await wait(0.9)
		check("back to the entry", stage.lexicon.visible and stage.lexicon.entry.id == link)
	stage.go_back(); await wait(0.9)
	check("back to the guard", not stage.lexicon.visible and stage.mode == "guards" and stage.title.text == "Vom Tag")
	var way := ""
	for i in stage.data.guards.size():
		stage.dial.go(i); await wait(0.1)
		way = find_link(true)
		if way != "": break
	check("some text has a link to a guard", way != "")
	await wait(4.0)
	story.put(story.dock() + 120)
	var there: int = stage.guard_of(way)
	var left: int = stage.guard
	story.slid = false
	story.read(way); await wait(0.2)
	check("a link to a guard stays in Guards and brings its text from the beginning", stage.mode == "guards" and not stage.lexicon.visible and story.entry.id == way and absf(story.at - story.dock()) < 1.0)
	await wait(4.0)
	check("he goes into that guard and its coin is picked", stage.guard != left and stage.guard % stage.data.guards.size() == there and stage.dial.goal == there and stage.along == 1.0 and coin(there).x > 20 and coin(there).x < 370)
	await shot("linked")
	stage.go_back(); await wait(0.9)
	check("and home", stage.mode == "home" and stage.kept.is_empty())
	await go("guards"); await wait(0.9)
	var peers: Chooser = stage.peers
	check("the longsword traditions stand opposite Back, level with the name", peers.is_visible_in_tree() and peers.names == ["Meyer", "RDL", "Fiore"] and peers.button.text == "Meyer" and absf(mid(peers.button).y + stage.TITLE_DROP - mid(stage.title).y) < 1.0 and absf(390 - peers.button.get_global_rect().end.x - stage.back.global_position.x) < 1.0)
	stage.dial.go(at("Pflug")); await wait(3.6)
	await tap(coin(at("Pflug"))); await wait(3.6)
	var on: int = stage.tab
	await tap(mid(peers.button)); await wait(0.6); await shot("peers")
	var before: float = stage.yaw
	await drag(0, Vector2(200, 400), Vector2(100, 200), 10); await wait(0.4)
	check("a finger elsewhere only closes the list", not peers.is_open and stage.yaw == before and story.at == 0.0)
	await tap(mid(peers.button)); await wait(0.6); await tap(mid(peers.rows[1])); await wait(0.6)
	check("RDL shows the same guard on the same side, still in Guards", stage.mode == "guards" and stage.school == "danzig" and stage.title.text == "Pflug" and stage.tab == on and peers.button.text == "RDL" and "Danzig" in story.entry.original.place)
	await shot("peers-rdl")
	await drag(0, Vector2(195, 400), Vector2(195, 200), 12)
	check("it goes with the name when the text comes up", peers.modulate.a < 0.05 and peers.button.disabled)
	await drag(0, Vector2(195, 200), Vector2(195, 500), 12); await wait(0.8)
	await tap(mid(stage.back)); await wait(0.9)
	check("and Home has it too", stage.mode == "home" and stage.home.traditions.button.text == "RDL")
	await choose(0); await wait(0.6)
	await go("guards"); await wait(0.9)
	stage.dial.go(at("Ochs")); await wait(3.6)
	story.put(story.dock()); await wait(0.1)
	check("the original text has its own card, in English at first", tongues().size() == 2 and "Ox" in said())
	story.put(story.at + tongues()[0].global_position.y - 560); await wait(0.1)
	check("English names the translator only", "Garber" in credit().text and not "Chidester" in credit().text)
	await shot("english")
	await drag(0, mid(tongues()[0]), mid(tongues()[0]) - Vector2(0, 60), 8); await wait(0.6)
	check("a swipe that begins on the switch changes nothing", stage.lexicon.tongue == 1)
	var kept: float = story.at
	await tap(mid(tongues()[0])); await wait(0.3)
	check("German brings the words of 1570 and moves nothing", "Ochsen" in said() and absf(story.at - kept) < 1.0 and story.at <= story.limit())
	check("German names no translator", "Chidester" in credit().text and not "ranslation" in credit().text)
	await shot("german")
	story.put(story.at + story.box.get_child(1).get_global_rect().end.y - 800); await wait(0.1)
	await shot("credit")
	story.put(story.dock()); await wait(0.1)
	await tap(coin(at("Pflug"))); await wait(3.6)
	check("the next guard is in German too", "Pflug" in said())
	stage.lexicon.tongue = 1
	stage.go_back(); await wait(0.9)
	await go("lexicon"); await wait(0.9)
	var books: Chooser = stage.lexicon.peers
	check("the Lexicon has the longsword traditions, opposite Back", books.is_visible_in_tree() and books.names == ["Meyer", "RDL", "Fiore", "Vadi"] and books.button.text == "Meyer" and absf(mid(books.button).y - mid(stage.lexicon.back).y) < 1.0 and absf(390 - books.button.get_global_rect().end.x - stage.lexicon.back.global_position.x) < 1.0)
	await tap(mid(books.button)); await wait(0.6); await shot("books")
	await tap(mid(books.rows[1])); await wait(0.6)
	check("RDL turns the list over", stage.lexicon.visible and stage.lexicon.shelf.visible and stage.lexicon.book == 1 and books.button.text == "RDL" and stage.school == "danzig")
	for e: Dictionary in stage.lexicon.books[1]:
		if e.originalTerm == "Ochs": stage.lexicon.read_entry(e)
	await wait(0.9); await shot("books-ochs")
	check("RDL has its Ochs", stage.lexicon.place.school == "danzig" and stage.called(stage.guard).begins_with("OchsRDL"))
	await tap(mid(books.button)); await wait(0.6); await tap(mid(books.rows[0])); await wait(0.6)
	check("on a page the other tradition brings the same term and its own figure", stage.lexicon.entry.originalTerm == "Ochs" and stage.lexicon.place.school == "meyer" and "1570" in stage.lexicon.entry.original.place and not "RDL" in stage.called(stage.guard) and stage.lexicon.trail.is_empty())
	await shot("books-page")
	await tap(mid(books.button)); await wait(0.6); await tap(mid(books.rows[2])); await wait(0.6)
	check("a term Fiore does not have leads to his list", stage.lexicon.book == 3 and stage.lexicon.shelf.visible and stage.lexicon.entry.is_empty() and books.button.text == "Fiore")
	await tap(mid(stage.lexicon.back)); await wait(0.9)
	check("Back goes home, to the same tradition", stage.mode == "home" and not stage.lexicon.visible and stage.home.traditions.button.text == "Fiore" and stage.kept.is_empty())
	await go("lexicon"); await wait(0.9)
	await tap(mid(books.button)); await wait(0.6); await tap(mid(books.rows[0])); await wait(0.6)
	check("the Lexicon opens with its list", stage.lexicon.shelf.visible and stage.lexicon.rows.get_child_count() > 60)
	await tap(mid(stage.lexicon.back)); await wait(0.9)
	for t in 4:
		await choose(t); await go("guards"); await wait(0.9)
		var none := []
		var long := []
		var unnamed := []
		var bare := []
		var tight := []
		check("only the longsword has the choice", stage.peers.visible == (stage.school != "messer"))
		for i in stage.data.guards.size():
			stage.dial.goal = i; stage.entitle(stage.data.guards[i])
			await get_tree().process_frame; await get_tree().process_frame; await get_tree().process_frame
			var words: String = stage.data.guards[i].en
			print("TEXT ", story.opening)
			if stage.school != "meyer" and story.entry.get("original") != null:
				stage.lexicon.tongue = 0; story.entry = {}; stage.entitle(stage.data.guards[i])
				if credit().visible: unnamed.append("credit of " + stage.data.guards[i].name)
				stage.lexicon.tongue = 1; story.entry = {}; stage.entitle(stage.data.guards[i])
				if credit().text != "Machine translation": unnamed.append("credit of " + stage.data.guards[i].name)
			if story.entry.get("original") == null: bare.append(stage.data.guards[i].name)
			if not story.opening.begins_with(stage.data.guards[i].name + " "): unnamed.append(stage.data.guards[i].name)
			for line: Label in [stage.title, stage.subtitle]:
				var half := wide(line, line.text) / 2
				if mid(line).x + half > 372 or line == stage.title and stage.peers.visible and mid(line).x + half > stage.peers.button.global_position.x - 6: tight.append(line.text)
			if wide(stage.subtitle, words) > 350 or wide(stage.title, stage.data.guards[i].name) > 246: long.append(words)
			if ["—", ",", "("].any(func(c: String) -> bool: return c in words): long.append(words)
			if story.entry.is_empty() or story.limit() < 100: none.append(stage.data.guards[i].name)
		check("every guard of %s has a text" % stage.school, none.is_empty())
		check("and it begins with the name %s" % [unnamed], unnamed.is_empty())
		check("and the original text, but for Wacht and Fiore, which have none %s" % [bare], bare == (["Wacht"] if stage.school == "messer" else []) or stage.school == "fiore" and bare.size() == 12)
		check("and every name is clear of the choice %s" % [tight], tight.is_empty())
		check("and every name fits %s" % [long], long.is_empty())
		var hits := []
		var small := {}
		for i in stage.data.guards.size() * 2:
			stage.settle(i); stage.oscar.clear_trail(); stage.entitle(stage.data.guards[i % stage.data.guards.size()]); stage.focus = stage.aim(); stage.fit = stage.room_needed(); stage.drop = stage.drop_wanted(); stage.turn = stage.turn_wanted()
			await wait(0.05)
			var top := INF
			var low := -INF
			for p: Vector3 in stage.lexicon.pane.body():
				var y: float = stage.camera.unproject_position(p).y / scale()
				top = minf(top, y); low = maxf(low, y)
			if top < stage.subtitle.get_global_rect().end.y - 2 or low > stage.dial.global_position.y + 6: hits.append("%s %d %d" % [stage.called(i), top, low])
			if i in [0, 1, 2]: await shot("%s-%d" % [stage.school, i])
			story.put(story.dock()); await wait(0.02)
			for p: Vector3 in stage.lexicon.pane.body():
				var at: Vector2 = stage.camera.unproject_position(p) / scale()
				if at.y < stage.back.offset_top - 3 or at.y > stage.dial.global_position.y + 6 or at.x < 0 or at.x > 390 or Rect2(20, stage.back.offset_top, 44, 44).has_point(at): small[stage.called(i)] = at.round()
			if i in [0, 1, 2]: await shot("%s-%d-docked" % [stage.school, i])
			story.put(0.0)
		check("no guard of %s touches its name or the coins %s" % [stage.school, hits], hits.is_empty())
		check("nor leaves its place above the coins when it is small %s" % [small], small.is_empty())
		await shot(stage.school)
		await drag(0, Vector2(195, 400), Vector2(195, 60), 12); await shot(stage.school + "-text")
		await drag(0, Vector2(195, 200), Vector2(195, 700), 12); await wait(0.8)
		await tap(mid(stage.back)); await wait(0.8)
	print("TOUCH ", bad, " all passed" if bad == 0 else " failed")
	get_tree().quit()

func wide(line: Label, words: String) -> float:
	return line.get_theme_font("font").get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, line.get_theme_font_size("font_size")).x

func tongues() -> Array:
	return story.box.find_children("*", "Button", true, false).filter(func(b: Button) -> bool: return b.text in ["German", "English"])

func credit() -> RichTextLabel:
	return tongues()[0].get_parent().get_parent().get_parent().get_parent().get_child(3)

func said() -> String:
	return tongues()[0].get_parent().get_parent().get_parent().get_parent().get_child(1).text

func card(i: int) -> Rect2:
	return story.box.get_child(i).get_global_rect()

func find_link(guard: bool) -> String:
	for words in story.box.find_children("*", "RichTextLabel", true, false):
		for hit in RegEx.create_from_string("\\[url=([^\\]]+)\\]").search_all(words.text):
			if not hit.get_string(1).begins_with("http") and (stage.guard_of(hit.get_string(1)) >= 0) == guard: return hit.get_string(1)
	return ""
