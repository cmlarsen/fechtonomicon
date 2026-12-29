class_name Quiz
extends Control

signal turned(place: int)
signal done

const EDGE := 16.0
const FOOT := 40.0
const GAP := 8.0
const HEAD := 20
const SPACE := 14.0
const SHORT := 54.0
const TALL := 58.0
const AIR := 16.0
const TIME := {"name": 15.0, "counter": 15.0, "use": 25.0}
const HURRY := 5
const LATE := 99
const RIGHT := Color("2a7d4f")
const WRONG := Color("a8433a")
const GOOD := Color("5fd08f")
const BAD := Color("f08a7c")

var stage: Node
var fonts: Array[Font] = []
var facts := Deck.read()
var deck: Array = []
var at := 0
var picked := -1
var left := 0.0
var digits: Font
var marks: Array[bool] = []
var dim := TextureRect.new()
var tally := Control.new()
var head := Label.new()
var below := Label.new()
var grid := GridContainer.new()
var choices: Array[Button] = []
var next: Button
var leave: Button
var passing: Tween

func build(of: Node, plain: Font, medium: Font, strong: Font, top: float) -> Quiz:
	stage = of
	fonts = [plain, medium, strong]
	digits = medium.duplicate()
	if digits is FontVariation:
		digits.opentype_features = {TextServerManager.get_primary_interface().name_to_tag("tnum"): 1}
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	dim.texture = stage.shade.texture
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	stage.place_control(self, dim, Rect2(0, 0, 0, 0), true)
	stage.place_control(self, tally, Rect2(76, top, -152, 44), false)
	tally.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tally.draw.connect(draw_tally)
	stage.style(head, strong, HEAD, Color.WHITE)
	stage.style(below, plain, 17, Color(1, 1, 1, 0.86))
	for line: Label in [head, below]:
		line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		line.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		line.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
		stage.place_control(self, line, Rect2(EDGE, 0, -EDGE * 2, 0), true)
	grid.add_theme_constant_override("h_separation", int(GAP))
	grid.add_theme_constant_override("v_separation", int(GAP))
	grid.mouse_filter = Control.MOUSE_FILTER_IGNORE
	stage.place_control(self, grid, Rect2(EDGE, 0, -EDGE * 2, 0), true)
	for i in Deck.CHOICES:
		var choice: Button = stage.make_tab(medium, 17, Vector2(0, SHORT))
		choice.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		choice.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		choice.pressed.connect(answer.bind(i))
		choice.draw.connect(draw_mark.bind(choice, i))
		grid.add_child(choice)
		choices.append(choice)
	next = stage.make_tab(strong, 17, Vector2(0, SHORT))
	next.pressed.connect(go_on)
	stage.place_control(self, next, Rect2(EDGE, -FOOT - SHORT, -EDGE * 2, SHORT), true)
	stage.skin_button(next, true, 27, true)
	leave = stage.make_tab(strong, 17, Vector2(0, SHORT))
	leave.text = "Done"
	leave.pressed.connect(done.emit)
	stage.place_control(self, leave, Rect2(EDGE, -FOOT - SHORT, -EDGE * 2, SHORT), true)
	stage.skin_button(leave, false, 27, true)
	return self

func start(school: String, poses: Dictionary) -> void:
	deck = Deck.deal(facts[school], poses)
	at = 0
	marks.clear()
	show_card()

func over() -> bool:
	return at >= deck.size()

func place() -> int:
	return deck[mini(at, deck.size() - 1)].place

func show_card() -> void:
	picked = -1
	var q: Dictionary = deck[at]
	grid.visible = true
	next.visible = false
	leave.visible = false
	below.text = ""
	head.text = q.ask
	left = TIME[q.kind]
	tally.queue_redraw()
	var long: bool = q.kind == "use"
	grid.columns = 1 if long else 2
	for i in choices.size():
		var choice := choices[i]
		choice.text = q.choices[i]
		choice.disabled = false
		choice.modulate.a = 1.0
		choice.custom_minimum_size.y = TALL if long else SHORT
		choice.alignment = HORIZONTAL_ALIGNMENT_LEFT if long else HORIZONTAL_ALIGNMENT_CENTER
		choice.add_theme_font_size_override("font_size", 16 if long else 17)
		paint(choice, Color(1, 1, 1, 0.13))
	lay_out()
	appear()

func _process(delta: float) -> void:
	if not visible or over() or picked >= 0 or stage.playing or stage.passage.running():
		return
	var before := ceili(left)
	left = maxf(0.0, left - delta)
	if left == 0.0:
		answer(LATE)
	elif ceili(left) != before:
		tally.queue_redraw()

func answer(i: int) -> void:
	if picked >= 0 or over():
		return
	picked = i
	var q: Dictionary = deck[at]
	var good: bool = i == q.right
	marks.append(good)
	Input.vibrate_handheld(12 if good else 35, 0.35 if good else 0.9)
	for k in choices.size():
		choices[k].disabled = true
		if k == q.right:
			paint(choices[k], RIGHT)
		elif k == i:
			paint(choices[k], WRONG)
		else:
			choices[k].modulate.a = 0.45
		choices[k].queue_redraw()
	head.text = "Right"
	if i == LATE:
		head.text = "Time's up"
	elif not good:
		head.text = "Wrong" if q.kind == "use" else "The answer is %s" % q.choices[q.right]
	below.text = q.why
	next.text = "Next" if at < deck.size() - 1 else "See the result"
	next.visible = true
	tally.queue_redraw()
	lay_out()
	appear([head, below, next])

func go_on() -> void:
	if over():
		again()
		return
	at += 1
	if over():
		show_result()
		return
	show_card()
	turned.emit(place())

func again() -> void:
	start(stage.school, stage.quiz_poses())
	turned.emit(place())

func show_result() -> void:
	var good := marks.count(true)
	grid.visible = false
	next.text = "Play again"
	next.visible = true
	leave.visible = true
	head.text = "%d of %d" % [good, deck.size()]
	below.text = "Every answer was right." if good == deck.size() else "Look again at %s." % listed(missed())
	tally.queue_redraw()
	lay_out()
	appear()

func missed() -> Array:
	var out := []
	for i in deck.size():
		if not marks[i] and not deck[i].guard in out:
			out.append(deck[i].guard)
	return out

func listed(names: Array) -> String:
	return names[0] if names.size() == 1 else "%s and %s" % [", ".join(names.slice(0, -1)), names[-1]]

func tall_of(words: String, font: Font, big: int) -> float:
	return ceilf(font.get_multiline_string_size(words, HORIZONTAL_ALIGNMENT_CENTER, get_viewport_rect().size.x - EDGE * 2 - 2, big).y) + 2.0 if words != "" else 0.0

func lay_out() -> void:
	var low := -FOOT - SHORT - SPACE
	if over():
		put(leave, -FOOT, SHORT)
		put(next, -FOOT - SHORT - GAP, SHORT)
		low = -FOOT - SHORT * 2 - GAP - SPACE * 2
	else:
		put(next, -FOOT, SHORT)
		var one := TALL if grid.columns == 1 else SHORT
		var rows := Deck.CHOICES / grid.columns
		var high := one * rows + GAP * (rows - 1)
		put(grid, low, high)
		low -= high + SPACE
	var small := tall_of(below.text, fonts[0], 17)
	put(below, low, small)
	put(head, low - small - (4.0 if small > 0.0 else 0.0), tall_of(head.text, fonts[2], HEAD))
	dim.offset_top = -room() - 90.0
	dim.offset_bottom = 0.0

func put(part: Control, bottom: float, high: float) -> void:
	part.offset_bottom = bottom
	part.offset_top = bottom - high

func room() -> float:
	if deck.is_empty():
		return 0.0
	if over():
		return -head.offset_top
	var q: Dictionary = deck[at]
	var told := tall_of("Right", fonts[2], HEAD) + tall_of(q.why, fonts[0], 17) + 4.0
	return -grid.offset_top + SPACE + maxf(told, tall_of(q.ask, fonts[2], HEAD))

func appear(parts: Array = [head, below, grid, next, leave]) -> void:
	if passing:
		passing.kill()
	for part: Control in [head, below, grid, next, leave]:
		part.modulate.a = 1.0
	passing = create_tween().set_parallel()
	for part: Control in parts:
		part.modulate.a = 0.0
		passing.tween_property(part, "modulate:a", 1.0, Passage.FADE)

func paint(choice: Button, fill: Color) -> void:
	for state in ["normal", "hover", "pressed", "hover_pressed", "disabled"]:
		var box: StyleBoxFlat = stage.rounded(fill, 18, 0)
		box.content_margin_left = 16
		box.content_margin_right = 40 if grid.columns == 1 else 16
		choice.add_theme_stylebox_override(state, box)
	for state in ["font_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color", "font_disabled_color"]:
		choice.add_theme_color_override(state, Color.WHITE)

func draw_mark(choice: Button, i: int) -> void:
	if picked < 0 or over() or i != deck[at].right and i != picked:
		return
	var c := Vector2(choice.size.x - 22, choice.size.y / 2)
	if i == deck[at].right:
		choice.draw_polyline(PackedVector2Array([c + Vector2(-6, 0), c + Vector2(-2, 5), c + Vector2(6, -5)]), Color.WHITE, 2.5, true)
	else:
		choice.draw_line(c - Vector2(5, 5), c + Vector2(5, 5), Color.WHITE, 2.5, true)
		choice.draw_line(c + Vector2(-5, 5), c + Vector2(5, -5), Color.WHITE, 2.5, true)

func draw_tally() -> void:
	var n := deck.size()
	if n == 0:
		return
	if not over():
		var seconds := ceili(left)
		tally.draw_string(digits, Vector2(0, 20), "0:%02d" % seconds, HORIZONTAL_ALIGNMENT_CENTER, tally.size.x, 17, BAD if seconds <= HURRY else Color.WHITE)
	var wide := (tally.size.x - 4.0 * (n - 1)) / n
	for i in n:
		var ink := Color(1, 1, 1, 0.2)
		if i < marks.size():
			ink = GOOD if marks[i] else BAD
		elif i == at:
			ink = Color(1, 1, 1, 0.75)
		tally.draw_style_box(stage.rounded(ink, 2, 0), Rect2(i * (wide + 4.0), 34, wide, 4))
