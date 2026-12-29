class_name Chooser
extends Control

signal chosen(i: int)

const OPENING := 0.4
const CLOSING := 0.25

var button := Button.new()
var rows: Array[Button] = []
var sheet := PanelContainer.new()
var names: Array = []
var notes: Array = []
var stage: Node
var font: Font
var plain: Font
var at := 0
var is_open := false
var passing: Tween
var big := 17
var pad := 18
var gap := 6
var on_right := false

func build(from: Node, name_font: Font, note_font: Font, words: Array, lines: Array, menu_wide: float, left: float, top: float) -> Chooser:
	stage = from
	font = name_font
	plain = note_font
	names = words
	notes = lines
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	button = stage.make_tab(font, big, Vector2(0, 44))
	button.alignment = HORIZONTAL_ALIGNMENT_LEFT
	button.pressed.connect(func() -> void: open(not is_open))
	button.draw.connect(draw_mark)
	add_child(button)
	stage.pin_top(button, 1.0 if on_right else 0.0, Rect2(-left if on_right else left, top, 0, 44))
	stage.skin_button(button, false, 22, true)
	for state in ["normal", "hover", "pressed", "hover_pressed", "disabled"]:
		button.get_theme_stylebox(state).content_margin_left = pad
	sheet.add_theme_stylebox_override("panel", stage.rounded(Color("2b3f48"), 20, 6))
	sheet.visible = false
	add_child(sheet)
	stage.pin_top(sheet, 1.0 if on_right else 0.0, Rect2(-left - menu_wide if on_right else left, top + 44 + gap, menu_wide, 0))
	sheet.pivot_offset.x = menu_wide if on_right else 0.0
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation", 2)
	sheet.add_child(list)
	for i in names.size():
		var row: Button = stage.make_tab(font, 17, Vector2(0, 46))
		row.text = "   " + names[i]
		row.alignment = HORIZONTAL_ALIGNMENT_LEFT
		row.draw.connect(draw_note.bind(row, notes[i]))
		row.pressed.connect(func() -> void: open(false); chosen.emit(i))
		list.add_child(row)
		rows.append(row)
	show_choice(0)
	return self

func open(on: bool) -> void:
	if on == is_open:
		return
	is_open = on
	button.queue_redraw()
	if passing:
		passing.kill()
	if on:
		sheet.visible = true
		sheet.scale = Vector2(0.6, 0.6)
		sheet.modulate.a = 0.0
	passing = create_tween().set_parallel()
	passing.tween_method(func(t: float) -> void: grow(Passage.spring(t), on), 0.0, OPENING if on else CLOSING, OPENING if on else CLOSING)
	if not on:
		passing.chain().tween_callback(sheet.hide)

func grow(u: float, on: bool) -> void:
	sheet.modulate.a = u if on else 1.0 - u
	sheet.scale = Vector2.ONE * lerpf(0.6, 1.0, u if on else 1.0 - u * 0.4)

func show_choice(i: int) -> void:
	at = i
	button.text = names[i]
	var wide := font.get_string_size(names[i], HORIZONTAL_ALIGNMENT_LEFT, -1, big).x + pad * 2 + 24
	if on_right:
		button.offset_left = button.offset_right - wide
	else:
		button.offset_right = button.offset_left + wide
	button.queue_redraw()
	for k in rows.size():
		stage.skin_button(rows[k], k == at, 14, false)

func draw_note(row: Button, note: String) -> void:
	row.draw_string(plain, Vector2(0, 29), note, HORIZONTAL_ALIGNMENT_RIGHT, row.size.x - 14, 15, Color(1, 1, 1, 0.72))

func draw_mark() -> void:
	var tip := Vector2(button.size.x - pad - 4, 24.5)
	var up := -1.0 if is_open else 1.0
	button.draw_polyline(PackedVector2Array([tip + Vector2(-5, -5 * up), tip, tip + Vector2(5, -5 * up)]), Color.WHITE, 2.0, true)

func _input(event: InputEvent) -> void:
	if is_open and is_visible_in_tree() and event is InputEventScreenTouch and event.pressed:
		var here := make_input_local(event) as InputEventScreenTouch
		if not sheet.get_rect().has_point(here.position) and not button.get_rect().has_point(here.position):
			open(false)
			get_viewport().set_input_as_handled()
