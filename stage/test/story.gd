extends "res://test/picker.gd"

var story: Story

func _ready() -> void:
	Engine.max_fps = 60
	stage = load("res://stage.tscn").instantiate()
	add_child(stage)
	await wait(0.4)
	story = stage.story
	await go("guards"); await wait(0.9)
	var high: float = stage.get_viewport().get_visible_rect().size.y
	check("title and coins stand below the fencer", stage.title.global_position.y > high * 0.6 and stage.dial.global_position.y > stage.subtitle.get_global_rect().end.y)
	check("the first card looks out below them", card(0).position.y > stage.dial.get_global_rect().end.y - 1 and card(0).position.y < high - 40 and not story.haze.visible)
	check("his feet are above the title", stage.camera.unproject_position(Vector3(stage.focus.x, 0, stage.focus.z)).y / scale() < stage.sides.global_position.y + 10)
	await shot("rest")
	var yaw: float = stage.yaw
	var pitch: float = stage.pitch
	await drag(0, Vector2(195, 400), Vector2(200, 250), 12)
	check("a swipe up brings the text and leaves the view alone", story.at > 120 and story.at < 160 and stage.yaw == yaw and stage.pitch == pitch)
	check("the picture blurs and the buttons at the top go", story.haze.visible and stage.back.modulate.a < 0.05 and stage.gear.modulate.a < 0.05)
	await shot("half")
	await tap(mid(stage.back)); await wait(0.3)
	check("a button that has gone cannot be pressed", stage.mode == "guards")
	await drag(0, Vector2(195, 200), Vector2(195, 420), 12); await wait(0.8)
	check("pulled past the top it springs back", story.at == 0.0 and not story.haze.visible and stage.back.modulate.a == 1.0)
	await drag(0, Vector2(195, 300), Vector2(95, 330), 10)
	check("a swipe across turns the fencer and scrolls nothing", stage.yaw > yaw + 0.5 and story.at == 0.0)
	var goal: float = stage.dial.goal
	await drag(0, coin(1), coin(1) - Vector2(0, 100), 8)
	check("a swipe up from a coin picks nothing", stage.dial.goal == goal and stage.move.is_empty() and story.at > 70 and not stage.dial.held)
	await drag(0, Vector2(195, 200), Vector2(195, 420), 12); await wait(0.8)
	var side: int = stage.tab
	var from: Vector2 = mid(stage.side_tabs[0])
	await drag(0, from, from - Vector2(0, 100), 8)
	check("a swipe up from Left changes no side", stage.tab == side and story.at > 70)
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
	touch(0, Vector2(4, 400), true); await get_tree().process_frame
	for k in 10: slide(0, Vector2(4 + k * 30, 400), Vector2(34 + k * 30, 400)); await get_tree().process_frame
	touch(0, Vector2(304, 400), false); await wait(0.9)
	check("a swipe from the left edge goes home from down there", stage.mode == "home")
	await go("guards"); await wait(0.9)
	check("and Guards begins at the top again", story.at == 0.0)
	await pick(8)
	check("another guard has its own text", story.entry.originalTerm == "Hengetort")
	stage.dial.go(1); await wait(3.6)
	await tap(mid(stage.slow)); check("half speed can still be pressed", stage.rate == 0.5); await tap(mid(stage.slow))
	await drag(0, Vector2(195, 500), Vector2(195, 300), 12)
	var scroll: float = story.at
	var link := find_link()
	check("the text has links", link != "")
	story.read(link)
	check("no link opens under a finger that scrolled", not stage.lexicon.visible)
	await tap(Vector2(195, 300)); await wait(0.1)
	story.read(link); await wait(0.9)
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
	stage.go_back(); await wait(0.9)
	check("and home", stage.mode == "home" and stage.kept.is_empty())
	await go("lexicon"); await wait(0.9)
	check("the Lexicon opens with its list", stage.lexicon.shelf.visible and stage.lexicon.rows.get_child_count() > 60)
	await tap(mid(stage.lexicon.back)); await wait(0.9)
	for t in 3:
		await choose(t); await go("guards"); await wait(0.9)
		var none := []
		for i in stage.data.guards.size():
			stage.dial.goal = i; stage.entitle(stage.data.guards[i])
			await get_tree().process_frame; await get_tree().process_frame; await get_tree().process_frame
			if story.entry.is_empty() or story.limit() < 100: none.append(stage.data.guards[i].name)
		check("every guard of %s has a text" % stage.school, none.is_empty())
		await shot(stage.school)
		await drag(0, Vector2(195, 400), Vector2(195, 60), 12); await shot(stage.school + "-text")
		await drag(0, Vector2(195, 200), Vector2(195, 700), 12); await wait(0.8)
		await tap(mid(stage.back)); await wait(0.8)
	print("TOUCH ", bad, " all passed" if bad == 0 else " failed")
	get_tree().quit()

func card(i: int) -> Rect2:
	return story.box.get_child(i).get_global_rect()

func find_link() -> String:
	for words in story.box.find_children("*", "RichTextLabel", true, false):
		var hit := RegEx.create_from_string("\\[url=([^\\]]+)\\]").search(words.text)
		if hit: return hit.get_string(1)
	return ""
