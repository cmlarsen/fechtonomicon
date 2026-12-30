extends "res://test/touch.gd"

func _ready() -> void:
	Engine.max_fps = 60
	stage = load("res://stage.tscn").instantiate()
	add_child(stage)
	await wait(0.4)
	Input.emulate_touch_from_mouse = OS.get_environment("NOTOUCH") == ""
	print("SCROLL touchscreen ", DisplayServer.is_touchscreen_available())
	await go("lexicon"); await wait(0.5)
	var lex: Lexicon = stage.lexicon
	await drag(0, Vector2(200, 700), Vector2(200, 400), 12, 0.0); await wait(0.1)
	var at: int = lex.shelf.scroll_vertical
	check("a finger scrolls the list (%d) and opens nothing" % at, at > 200 and lex.entry.is_empty())
	await wait(1.0)
	check("and it coasts on (%d)" % lex.shelf.scroll_vertical, lex.shelf.scroll_vertical > at)
	await tap(Vector2(200, 500)); await wait(0.3)
	if lex.entry.is_empty(): await tap(Vector2(200, 500)); await wait(0.3)
	check("a tap opens an entry: %s" % lex.entry.get("originalTerm", ""), not lex.entry.is_empty())
	lex.show_list(); lex.read_entry(lex.books[0][2]); await wait(0.3)
	var label: RichTextLabel = lex.leaf.find_children("*", "RichTextLabel", true, false).filter(func(n: Node) -> bool: return "[url" in n.text and not "http" in n.text)[0]
	await drag(0, Vector2(200, 700), Vector2(200, 400), 12, 0.3); await wait(0.8)
	check("the page scrolls when the finger starts on the text (%d)" % lex.page.scroll_vertical, lex.page.scroll_vertical > 200 and lex.entry.originalTerm == "Ochs")
	lex.page.scroll_vertical = 0; await wait(0.5)
	var yaw: float = stage.yaw
	var on: Vector2 = mid(lex.pane)
	await drag(0, on + Vector2(90, 0), on + Vector2(-60, 20), 10); await wait(0.4)
	check("a finger across the picture turns him and leaves the page", absf(stage.yaw - yaw) > 0.6 and lex.page.scroll_vertical < 5)
	yaw = stage.yaw
	await drag(0, on + Vector2(0, 60), on + Vector2(5, -120), 10); await wait(0.6)
	check("a finger up the picture scrolls the page (%d) and does not turn him" % lex.page.scroll_vertical, lex.page.scroll_vertical > 80 and absf(stage.yaw - yaw) < 0.02)
	lex.page.ensure_control_visible(label); await wait(0.3)
	var was: Dictionary = lex.entry
	for y in range(int(label.global_position.y) + 6, int(label.get_global_rect().end.y), 12):
		for x in range(24, 366, 24):
			if y < 120 or y > 830 or lex.entry != was: continue
			await tap(Vector2(x, y))
	await wait(0.2)
	check("a tapped link opens: %s" % lex.entry.originalTerm, lex.entry != was)
	lex.show_list(); lex.read_entry(was); await wait(0.3)
	lex.page.ensure_control_visible(lex.leaf.get_child(-1)); await wait(0.2)
	await shot2("sources")
	print("TOUCH ", bad, " failed" if bad else " all passed")
	get_tree().quit(bad)

func shot2(what: String) -> void:
	if OS.get_environment("OUT") != "":
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [OS.get_environment("OUT"), what])
