class_name Chooser
extends Control

signal chosen(i: int)

const OPENING := 0.4
const CLOSING := 0.25

var button := Button.new()
var rows: Array[Button] = []
var sheet := PanelContainer.new()
var names: Array = []
var stage: Node
var at := 0
var is_open := false
var passing: Tween
var allowed: Array = []

func build(from: Node, font: Font, words: Array, wide: float, menu_wide: float, right: float, top: float) -> Chooser:
	stage = from
	names = words
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	button = stage.make_tab(font, 15, Vector2(wide, 44))
	button.alignment = HORIZONTAL_ALIGNMENT_LEFT
	button.pressed.connect(func() -> void: open(not is_open))
	button.draw.connect(draw_mark)
	add_child(button)
	stage.pin_top(button, 1.0, Rect2(-right - wide, top, wide, 44))
	stage.skin_button(button, false, 22, true)
	for state in ["normal", "hover", "pressed", "hover_pressed", "disabled"]:
		button.get_theme_stylebox(state).content_margin_left = 16
	sheet.add_theme_stylebox_override("panel", stage.rounded(Color("2b3f48"), 20, 6))
	sheet.visible = false
	add_child(sheet)
	stage.pin_top(sheet, 1.0, Rect2(-right - menu_wide, top + 50, menu_wide, 0))
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation", 2)
	sheet.add_child(list)
	for i in names.size():
		var row: Button = stage.make_tab(font, 16, Vector2(0, 46))
		row.text = "   " + names[i]
		row.alignment = HORIZONTAL_ALIGNMENT_LEFT
		row.pressed.connect(func() -> void: open(false); chosen.emit(i))
		list.add_child(row)
		rows.append(row)
	show_choice(0, names.map(func(_n: String) -> bool: return true))
	return self

func open(on: bool) -> void:
	if on == is_open:
		return
	is_open = on
	button.queue_redraw()
	if passing:
		passing.kill()
	sheet.pivot_offset = Vector2(sheet.size.x, 0)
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

func show_choice(i: int, can: Array) -> void:
	at = i
	allowed = can
	button.text = names[i]
	for k in rows.size():
		stage.skin_button(rows[k], k == at, 14, false)
		rows[k].disabled = not allowed[k]
		rows[k].modulate.a = 1.0 if allowed[k] else 0.4

func draw_mark() -> void:
	var tip := Vector2(button.size.x - 19, 24.5)
	var up := -1.0 if is_open else 1.0
	button.draw_polyline(PackedVector2Array([tip + Vector2(-5, -5 * up), tip, tip + Vector2(5, -5 * up)]), Color.WHITE, 2.0, true)

func _input(event: InputEvent) -> void:
	if is_open and is_visible_in_tree() and event is InputEventScreenTouch and event.pressed:
		var here := make_input_local(event) as InputEventScreenTouch
		if not sheet.get_rect().has_point(here.position) and not button.get_rect().has_point(here.position):
			open(false)
			get_viewport().set_input_as_handled()
