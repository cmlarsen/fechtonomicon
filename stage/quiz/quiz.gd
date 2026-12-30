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
const LINE := 4.0
const ROW := 34.0
const FIGURES := 62.0
const TIME := {"name": 15.0, "counter": 15.0, "use": 25.0}
const HURRY := 5
const LATE := 99
const REST := 0.8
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
var rest := 0.0
var digits: Font
var marks: Array[bool] = []
var taken := 0.0
var rounds: Array = []
var dim := TextureRect.new()
var tally := Control.new()
var clock := Control.new()
var board := Control.new()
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
	stage.place_control(self, clock, Rect2(0, 0, 0, 0), true)
	clock.mouse_filter = Control.MOUSE_FILTER_IGNORE
	clock.draw.connect(draw_clock)
	stage.place_control(self, board, Rect2(EDGE, 0, -EDGE * 2, 0), true)
	board.mouse_filter = Control.MOUSE_FILTER_IGNORE
	board.draw.connect(draw_board)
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
	taken = 0.0
	show_card()

func over() -> bool:
	return at >= deck.size()

func place() -> int:
	return deck[mini(at, deck.size() - 1)].place

func show_card() -> void:
	picked = -1
	var q: Dictionary = deck[at]
	grid.visible = true
	clock.visible = true
	board.visible = false
	next.visible = false
	leave.visible = false
	below.text = ""
	head.text = q.ask
	left = TIME[q.kind]
	tally.queue_redraw()
	clock.queue_redraw()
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
	if not visible or over() or stage.passage.running():
		return
	if picked >= 0:
		if picked == deck[at].right:
			rest -= delta
			if rest <= 0.0:
				go_on()
		return
	if stage.playing:
		return
	left = maxf(0.0, left - delta)
	clock.queue_redraw()
	if left == 0.0:
		answer(LATE)

func answer(i: int) -> void:
	if picked >= 0 or over():
		return
	picked = i
	var q: Dictionary = deck[at]
	var good: bool = i == q.right
	marks.append(good)
	taken += TIME[q.kind] - left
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
	tally.queue_redraw()
	if good:
		rest = REST
		return
	next.text = "Next" if at < deck.size() - 1 else "See the result"
	next.visible = true
	appear([next])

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
	rounds = Record.add(stage.school, good, taken / deck.size())
	grid.visible = false
	clock.visible = false
	board.visible = true
	board.queue_redraw()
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
	put(next, -FOOT, SHORT)
	next.anchor_left = 0.5 if over() else 0.0
	next.offset_left = GAP / 2.0 if over() else EDGE
	if over():
		put(leave, -FOOT, SHORT)
		leave.anchor_right = 0.5
		leave.offset_right = -GAP / 2.0
		var high := ROW * mini(rounds.size(), Record.SHOWN) + GAP * 2 + FIGURES
		put(board, low, high)
		low -= high + SPACE
	else:
		var one := TALL if grid.columns == 1 else SHORT
		var rows := Deck.CHOICES / grid.columns
		var high := one * rows + GAP * (rows - 1)
		put(grid, low, high)
		put(clock, low - high - SPACE, LINE)
		low -= high + LINE + SPACE * 2
	var small := tall_of(below.text, fonts[0], 17)
	put(below, low, small)
	put(head, low - small - (4.0 if small > 0.0 else 0.0), tall_of(head.text, fonts[2], HEAD))
	dim.offset_top = -room() - 90.0
	dim.offset_bottom = 0.0

func put(part: Control, bottom: float, high: float) -> void:
	part.offset_bottom = bottom
	part.offset_top = bottom - high

func room() -> float:
	return 0.0 if deck.is_empty() else -head.offset_top

func appear(parts: Array = [head, below, clock, grid, board, next, leave]) -> void:
	if passing:
		passing.kill()
	for part: Control in [head, below, clock, grid, board, next, leave]:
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
	var wide := (tally.size.x - 4.0 * (n - 1)) / n
	for i in n:
		var ink := Color(1, 1, 1, 0.2)
		if i < marks.size():
			ink = GOOD if marks[i] else BAD
		elif i == at:
			ink = Color(1, 1, 1, 0.75)
		tally.draw_style_box(stage.rounded(ink, 2, 0), Rect2(i * (wide + 4.0), 20, wide, 4))

func draw_clock() -> void:
	if over():
		return
	clock.draw_rect(Rect2(0, 0, clock.size.x * left / TIME[deck[at].kind], LINE), BAD if left <= HURRY else Color.WHITE)

func draw_board() -> void:
	var rows := Record.rows(rounds)
	var wide := board.size.x
	board.draw_style_box(stage.rounded(Color(1, 1, 1, 0.1), 18, 0), Rect2(0, 0, wide, ROW * rows.size() + GAP))
	for i in rows.size():
		var row: Dictionary = rows[i]
		var top := GAP / 2.0 + ROW * i
		var ink := Color.WHITE if row.latest else Color(1, 1, 1, 0.7)
		if row.latest:
			board.draw_style_box(stage.rounded(Color(1, 1, 1, 0.2), 14, 0), Rect2(GAP / 2.0, top, wide - GAP, ROW))
		var base := top + 23.0
		board.draw_string(digits, Vector2(16, base), str(row.rank), HORIZONTAL_ALIGNMENT_LEFT, 40, 16, ink)
		board.draw_string(digits, Vector2(60, base), "%d of %d" % [row.right, deck.size()], HORIZONTAL_ALIGNMENT_LEFT, 90, 16, ink)
		board.draw_string(digits, Vector2(150, base), "%.1f s" % row.time, HORIZONTAL_ALIGNMENT_RIGHT, 60, 16, ink)
		board.draw_string(digits, Vector2(wide - 136, base), "This round" if row.latest else Record.day(row.at), HORIZONTAL_ALIGNMENT_RIGHT, 120, 16, ink)
	var low := board.size.y - FIGURES
	var half := wide / 2.0
	for k in 2:
		var told: String = ["%.1f of %d" % [Record.average(rounds, "right"), deck.size()], "%.1f s" % Record.average(rounds, "time")][k]
		board.draw_string(digits, Vector2(half * k, low + 30), told, HORIZONTAL_ALIGNMENT_CENTER, half, 22, Color.WHITE)
		board.draw_string(fonts[0], Vector2(half * k, low + 52), ["Average score", "Average time per answer"][k], HORIZONTAL_ALIGNMENT_CENTER, half, 13, Color(1, 1, 1, 0.7))
