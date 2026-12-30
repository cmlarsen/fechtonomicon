class_name Wheel
extends Control

signal called(act: String)
signal opened

const HOLD := 0.26
const SLIP := 16.0
const HUB := 62.0
const RIM := 184.0
const BEYOND := 44.0
const KNOB := 36.0
const LEVEL := 10
const INK := Color("14222a")
const GOLD := Color("ffd25e")

var ids: PackedStringArray = []
var names: PackedStringArray = []
var lines: PackedStringArray = []
var marked: PackedStringArray = []
var font: Font
var strong: Font
var near: Array = []
var running := ""
var coming: Array = []
var current := ""
var is_open := false
var known := false
var finger := -1
var start := Vector2.ZERO
var held_for := 0.0
var aimed := -1
var shown := 0.0
var veil := Control.new()
var knob := Control.new()

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	veil.set_anchors_preset(Control.PRESET_FULL_RECT)
	veil.visible = false
	veil.draw.connect(draw_wheel)
	veil.gui_input.connect(on_veil)
	add_child(veil)
	knob.anchor_left = 1.0
	knob.anchor_right = 1.0
	knob.anchor_top = 1.0
	knob.anchor_bottom = 1.0
	knob.offset_left = -108
	knob.offset_right = -12
	lift(0.0)
	knob.draw.connect(draw_knob)
	knob.gui_input.connect(on_knob)
	add_child(knob)

func lift(up: float) -> void:
	knob.offset_top = -290 - up
	knob.offset_bottom = -194 - up

func fill(to: Array, words: Array, below: Array, special: Array) -> void:
	ids = to
	names = words
	lines = below
	marked = special
	if not current in ids:
		current = "oberhau" if "oberhau" in ids else ids[0] if not ids.is_empty() else ""
	close()

func show_state(ready: Array, now: String, later: Array) -> void:
	if ready != near or now != running or later != coming:
		near = ready
		running = now
		coming = later
		redraw()

func redraw() -> void:
	knob.queue_redraw()
	veil.queue_redraw()

func centre() -> Vector2:
	return Vector2(size.x / 2, size.y * 0.45)

func eye() -> Vector2:
	return Vector2(knob.size.x / 2, KNOB + 3)

func spoke(i: int) -> float:
	return TAU * i / ids.size() - PI / 2

func spot(act: String) -> Vector2:
	return centre() + Vector2.from_angle(spoke(ids.find(act))) * (HUB + RIM) / 2

func under(at: Vector2) -> int:
	var out := at - centre()
	if out.length() < HUB or out.length() > RIM + BEYOND or knob.get_rect().has_point(at):
		return -1
	return posmod(roundi((out.angle() + PI / 2) / TAU * ids.size()), ids.size())

func open() -> void:
	is_open = true
	known = true
	aimed = -1
	shown = 0.0
	veil.visible = true
	Input.vibrate_handheld(18, 0.5)
	opened.emit()
	redraw()

func close() -> void:
	is_open = false
	finger = -1
	aimed = -1
	veil.visible = false
	redraw()

func aim(at: Vector2) -> void:
	var to := under(at)
	if to != aimed:
		aimed = to
		if to >= 0:
			Input.vibrate_handheld(8, 0.3)
		veil.queue_redraw()

func strike(act: String) -> void:
	current = act
	Input.vibrate_handheld(12, 0.35)
	called.emit(act)
	redraw()

func settle(at: Vector2, canceled: bool) -> void:
	aim(at)
	var to := aimed
	if canceled or to >= 0 or not knob.get_rect().has_point(at):
		close()
	if to >= 0 and not canceled:
		strike(ids[to])

func on_knob(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		var at: Vector2 = event.position + knob.position
		if event.pressed and finger < 0:
			if is_open:
				close()
			else:
				finger = event.index
				start = at
				held_for = 0.0
				knob.queue_redraw()
		elif not event.pressed and event.index == finger:
			finger = -1
			if is_open:
				settle(at, event.canceled)
			elif not event.canceled:
				strike(current)
			knob.queue_redraw()
	elif event is InputEventScreenDrag and event.index == finger:
		var at: Vector2 = event.position + knob.position
		if not is_open and at.distance_to(start) > SLIP:
			open()
		if is_open:
			aim(at)
	knob.accept_event()

func on_veil(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		if event.pressed and finger < 0:
			finger = event.index
			aim(event.position)
		elif not event.pressed and event.index == finger:
			finger = -1
			settle(event.position, event.canceled)
	elif event is InputEventScreenDrag and event.index == finger:
		aim(event.position)
	veil.accept_event()

func _process(delta: float) -> void:
	if finger >= 0 and not is_open:
		held_for += delta
		if held_for >= HOLD:
			open()
	if is_open and shown < 1.0:
		shown = minf(1.0, shown + delta * 7.0)
		veil.queue_redraw()

func fitted(words: String, size_wanted: int, room: float) -> int:
	var out := size_wanted
	while out > 9 and font.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, out).x > room:
		out -= 1
	return out

func wedge(at: Vector2, i: int, inner: float, outer: float) -> PackedVector2Array:
	var half := PI / ids.size()
	var out := PackedVector2Array()
	var gap := 1.5
	for k in 13:
		var a := spoke(i) + lerpf(-half + gap / outer, half - gap / outer, k / 12.0)
		out.append(at + Vector2.from_angle(a) * outer)
	for k in 13:
		var a := spoke(i) + lerpf(half - gap / inner, -half + gap / inner, k / 12.0)
		out.append(at + Vector2.from_angle(a) * inner)
	return out

func draw_wheel() -> void:
	var grown := ease(shown, 0.4)
	veil.draw_rect(Rect2(Vector2.ZERO, size), Color(0.04, 0.07, 0.085, 0.62 * grown))
	var at := centre()
	var inner := HUB * lerpf(0.8, 1.0, grown)
	var outer := RIM * lerpf(0.8, 1.0, grown)
	for i in ids.size():
		var on := i == aimed
		var fill := Color(0.27, 0.36, 0.41, 0.94) if ids[i] in near else Color(0.15, 0.22, 0.26, 0.94)
		var ink := Color(1, 1, 1, 1.0 if ids[i] in near else 0.82)
		if ids[i] in marked:
			fill = GOLD
			ink = INK
		if on:
			fill = Color.WHITE
			ink = INK
		fill.a *= grown
		ink.a *= grown
		var edge := outer + (8.0 if on else 0.0)
		var shape := wedge(at, i, inner, edge)
		veil.draw_colored_polygon(shape, fill)
		var line := shape.duplicate()
		line.append(shape[0])
		veil.draw_polyline(line, fill, 1.0, true)
		if ids.size() <= LEVEL:
			var middle := at + Vector2.from_angle(spoke(i)) * (inner + edge) / 2
			var big := fitted(names[i], 15, 84)
			veil.draw_string(font, middle + Vector2(-46, big * 0.36), names[i], HORIZONTAL_ALIGNMENT_CENTER, 92, big, ink)
		else:
			var big := fitted(names[i], 14, edge - inner - 20)
			var back := cos(spoke(i)) < -0.01
			veil.draw_set_transform(at, spoke(i) + (PI if back else 0.0))
			var from := Vector2(-edge + 10 if back else inner + 10, big * 0.36)
			veil.draw_string(font, from, names[i], HORIZONTAL_ALIGNMENT_CENTER, edge - inner - 20, big, ink)
			veil.draw_set_transform(Vector2.ZERO)
	var white := Color(1, 1, 1, grown)
	veil.draw_circle(at, inner - 1.5, Color(0.07, 0.115, 0.135, 0.94 * grown), true, -1, true)
	if aimed >= 0:
		var words := names[aimed]
		var below := lines[aimed]
		veil.draw_string(strong, at + Vector2(-56, -4 if below != "" else 6), words, HORIZONTAL_ALIGNMENT_CENTER, 112, fitted(words, 17, 104), white)
		veil.draw_multiline_string(font, at + Vector2(-48, 13), below, HORIZONTAL_ALIGNMENT_CENTER, 96, 11, 3, Color(1, 1, 1, 0.78 * grown))
	else:
		veil.draw_multiline_string(font, at + Vector2(-46, -3), "Slide to a cut and let go", HORIZONTAL_ALIGNMENT_CENTER, 92, 13, 3, Color(1, 1, 1, 0.78 * grown))

func draw_knob() -> void:
	var at := eye()
	var down := finger >= 0 or is_open
	var busy := running != ""
	knob.draw_circle(at, KNOB * (0.94 if down else 1.0), Color(1, 1, 1, 0.92 if down else (0.34 if busy else 0.2)), true, -1, true)
	knob.draw_arc(at, KNOB, 0, TAU, 64, Color(1, 1, 1, 0.5), 1.5, true)
	var ink := INK if down else Color.WHITE
	var along := Vector2(1, -1).normalized()
	var across := Vector2(1, 1).normalized()
	var guard := at - along * 7.0
	knob.draw_line(guard, at + along * 23.0, ink, 3.2, true)
	knob.draw_line(guard - across * 8.5, guard + across * 8.5, ink, 3.0, true)
	knob.draw_line(guard, at - along * 18.0, ink, 3.2, true)
	knob.draw_circle(at - along * 19.0, 3.2, ink, true, -1, true)
	for i in mini(coming.size(), 6):
		knob.draw_circle(at + Vector2.from_angle(-PI / 2 + (i - (mini(coming.size(), 6) - 1) / 2.0) * 0.24) * (KNOB - 6.0), 2.6, ink, true, -1, true)
	var words: String = names[ids.find(current)] if known and current in ids else "Hold for all"
	knob.draw_string(font, Vector2(0, KNOB * 2 + 19), words, HORIZONTAL_ALIGNMENT_CENTER, knob.size.x, fitted(words, 13, knob.size.x - 2), Color(1, 1, 1, 0.9))
