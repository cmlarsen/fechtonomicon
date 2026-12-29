class_name Story
extends Control

signal moved

const PEEK := 100.0
const FOOT := 40.0
const SLOP := 9.0
const RECENT := 0.1
const SLOWING := 2.002
const STRETCH := 0.55
const SPRING := 10.9
const CATCH := 30.0
const HEADER := 324.0
const FADE := 26.0
const DARK := Color("14222a")
const SETTLE := 3

var stage: Node
var box := VBoxContainer.new()
var inside: VBoxContainer
var haze := Control.new()
var window := Control.new()
var entry := {}
var opening := ""
var at := 0.0
var speed := 0.0
var finger := -1
var state := ""
var start := Vector2.ZERO
var base := 0.0
var slid := false
var fresh := 0
var trace := PackedVector2Array()

func build(of: Node) -> Story:
	stage = of
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	haze.set_anchors_preset(Control.PRESET_FULL_RECT)
	haze.mouse_filter = Control.MOUSE_FILTER_IGNORE
	haze.draw.connect(func() -> void: veil(haze, Color(DARK, 0.0), Color(DARK, 0.94), 110.0))
	add_child(haze)
	window.set_anchors_preset(Control.PRESET_FULL_RECT)
	window.mouse_filter = Control.MOUSE_FILTER_IGNORE
	window.clip_contents = true
	window.clip_children = CanvasItem.CLIP_CHILDREN_ONLY
	window.draw.connect(func() -> void: veil(window, Color(1, 1, 1, 0), Color.WHITE, FADE))
	add_child(window)
	box.add_theme_constant_override("separation", 12)
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	window.add_child(box)
	box.anchor_right = 1.0
	box.anchor_top = 1.0
	box.anchor_bottom = 1.0
	box.offset_left = 16
	box.offset_right = -16
	var first := add_card()
	first.draw.connect(func() -> void: first.draw_style_box(stage.rounded(Color(1, 1, 1, 0.4 * (1.0 - smoothstep(0.0, 60.0, at))), 2, 0), Rect2(first.size.x / 2 - 18, 7, 36, 4)))
	inside = first.get_child(0)
	resized.connect(func() -> void: put(at))
	put(0.0)
	return self

func veil(on: Control, from: Color, to: Color, deep: float) -> void:
	var wide := on.size.x
	on.draw_polygon([Vector2.ZERO, Vector2(wide, 0), Vector2(wide, deep), Vector2(0, deep)], [from, from, to, to])
	on.draw_rect(Rect2(0, deep, wide, maxf(0.0, on.size.y - deep)), to)

func dock() -> float:
	return maxf(1.0, size.y - PEEK - HEADER - stage.back.offset_top)

func risen() -> float:
	return minf(at, dock())

func tell(about: Dictionary, first: String) -> void:
	if about == entry and first == opening:
		return
	entry = about
	opening = first
	fresh = SETTLE
	if at > dock():
		speed = 0.0
		put(dock())
	for old in inside.get_children() + box.get_children().slice(1):
		old.get_parent().remove_child(old)
		old.queue_free()
	if entry.is_empty():
		return
	var lexicon: Lexicon = stage.lexicon
	lexicon.add_text(opening, 19, inside, entry.id, read)
	lexicon.add_text(entry.get("fullDescription"), 17, inside, entry.id, read)
	if entry.get("original"):
		lexicon.add_original(entry.original, add_card().get_child(0), func() -> bool: return slid)
	if entry.get("briefApplication") or entry.get("fullApplication"):
		var use := add_card("How to use it").get_child(0)
		lexicon.add_text(entry.get("briefApplication"), 19, use, entry.id, read)
		lexicon.add_text(entry.get("fullApplication"), 17, use, entry.id, read)
	var sources: Array = entry.get("sources") if entry.get("sources") else []
	if entry.get("attribution") or not sources.is_empty():
		lexicon.add_sources(entry.get("attribution"), sources, add_card("Sources").get_child(0))

func add_card(head := "") -> PanelContainer:
	var card := PanelContainer.new()
	card.add_theme_stylebox_override("panel", stage.rounded(Color(1, 1, 1, 0.13), 24, 18))
	var column := VBoxContainer.new()
	column.mouse_filter = Control.MOUSE_FILTER_PASS
	column.add_theme_constant_override("separation", 12)
	card.add_child(column)
	box.add_child(card)
	if head != "":
		column.add_child(stage.lexicon.make_words(head, stage.lexicon.fonts[2], 20, Color.WHITE))
	return card

func read(id: Variant) -> void:
	if not slid:
		stage.read_about(str(id))

func limit() -> float:
	return maxf(dock(), box.get_combined_minimum_size().y + FOOT - PEEK)

func band(x: float) -> float:
	var end := limit()
	var over := maxf(-x, x - end)
	if over <= 0.0:
		return x
	var soft := (1.0 - 1.0 / (over * STRETCH / size.y + 1.0)) * size.y
	return -soft if x < 0.0 else end + soft

func unband(x: float) -> float:
	var end := limit()
	var soft := maxf(-x, x - end)
	if soft <= 0.0:
		return x
	var over := size.y * (1.0 / (1.0 - minf(soft / size.y, 0.95)) - 1.0) / STRETCH
	return -over if x < 0.0 else end + over

func put(to: float) -> void:
	at = to
	box.offset_top = -PEEK - at
	box.offset_bottom = box.offset_top
	window.offset_top = size.y - PEEK - dock() - FADE
	haze.offset_top = size.y - PEEK - risen() - 128.0
	haze.modulate.a = clampf(at / dock(), 0.0, 1.0)
	box.get_child(0).queue_redraw()
	moved.emit()

func reset() -> void:
	finger = -1
	state = ""
	speed = 0.0
	put(0.0)

func awake() -> bool:
	return visible and not stage.lexicon.visible and not stage.looks.is_open and not stage.acts.is_open and not stage.peers.is_open and not stage.passage.running()

func on_knob(at: Vector2) -> bool:
	return stage.acts.visible and stage.acts.knob.get_global_rect().has_point(at)

func deciding() -> bool:
	return finger >= 0 and state == "wait"

func note(y: float) -> void:
	var now := Time.get_ticks_usec() / 1e6
	while trace.size() > 1 and now - trace[1].x > RECENT:
		trace.remove_at(0)
	trace.append(Vector2(now, y))

func flung() -> float:
	if trace.size() < 2 or Time.get_ticks_usec() / 1e6 - trace[-1].x > RECENT:
		return 0.0
	return (trace[0].y - trace[-1].y) / maxf(trace[-1].x - trace[0].x, 0.016)

func grab(from: Vector2) -> void:
	state = "scroll"
	start = from
	base = unband(at)
	slid = true
	trace.clear()
	note(from.y)
	stage.let_go_of_view()

func _input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		if event.pressed:
			if finger >= 0:
				if state == "wait":
					state = "free"
			elif awake() and not on_knob(event.position):
				finger = event.index
				start = event.position
				state = "wait"
				slid = false
				if absf(speed) > CATCH:
					grab(event.position)
					stage.controls.propagate_notification.call_deferred(NOTIFICATION_SCROLL_BEGIN)
				speed = 0.0
		elif event.index == finger:
			if state == "scroll" and not event.canceled:
				speed = flung()
			finger = -1
			state = ""
	elif event is InputEventScreenDrag and event.index == finger:
		if stage.swiping or not awake():
			state = "free"
		var out: Vector2 = event.position - start
		if state == "wait" and out.length() > SLOP:
			if absf(out.y) > absf(out.x):
				grab(event.position)
				stage.controls.propagate_notification(NOTIFICATION_SCROLL_BEGIN)
			else:
				state = "free"
		if state == "scroll":
			note(event.position.y)
			put(band(base + start.y - event.position.y))
			get_viewport().set_input_as_handled()

func _process(delta: float) -> void:
	if fresh > 0:
		fresh -= 1
		return
	if not visible or state == "scroll":
		return
	var end := limit()
	var goal := clampf(at, 0.0, end)
	if at != goal:
		var out := at - goal
		var push := speed + SPRING * out
		var fade := exp(-SPRING * delta)
		var next := (out + push * delta) * fade
		speed = (speed - SPRING * push * delta) * fade
		if absf(next) < 0.3 and absf(speed) < 12.0 or next * out < 0.0:
			next = 0.0
			speed = 0.0
		put(goal + next)
	elif speed != 0.0:
		var slower := exp(-SLOWING * delta)
		var step := speed * (1.0 - slower) / SLOWING
		speed *= slower
		if absf(speed) < 8.0:
			speed = 0.0
		put(at + step)
