class_name Acts
extends Control

signal called(act: String)

const HIGH := 36.0
const PAD := 16.0
const GAP := 8.0
const EDGE := 20.0
const TAP := 9.0
const COAST := 3.0
const RECENT := 0.1
const SIZE := 15

var ids: PackedStringArray = []
var labels: PackedStringArray = []
var marked: PackedStringArray = []
var font: Font
var near: Array = []
var running := ""
var coming: Array = []
var at := 0.0
var speed := 0.0
var held := false
var aimed := -1
var travel := 0.0
var trace := PackedVector2Array()
var wide := PackedFloat32Array()
var left := PackedFloat32Array()

func fill(names: Array, words: Array, special: Array) -> void:
	marked = special
	ids.clear()
	labels.clear()
	left.clear()
	wide.clear()
	at = 0.0
	speed = 0.0
	var x := EDGE
	for i in names.size():
		ids.append(names[i])
		labels.append(words[i])
		left.append(x)
		wide.append(font.get_string_size(words[i], HORIZONTAL_ALIGNMENT_LEFT, -1, SIZE).x + PAD * 2 + (15.0 if names[i] in special else 0.0))
		x += wide[-1] + GAP
	queue_redraw()

func show_state(ready: Array, now: String, later: Array) -> void:
	if ready != near or now != running or later != coming:
		near = ready
		running = now
		coming = later
		queue_redraw()

func reach() -> float:
	return maxf(0.0, left[-1] + wide[-1] + EDGE - size.x)

func box_of(i: int) -> Rect2:
	return Rect2(left[i] - at, (size.y - HIGH) / 2, wide[i], HIGH)

func under(x: float) -> int:
	for i in ids.size():
		if x >= left[i] - at - GAP / 2 and x < left[i] - at + wide[i] + GAP / 2:
			return i
	return -1

func _gui_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch and event.index == 0:
		if event.pressed:
			held = true
			aimed = under(event.position.x) if absf(speed) < 40.0 else -1
			travel = 0.0
			speed = 0.0
			trace = PackedVector2Array([Vector2(Time.get_ticks_usec() / 1e6, event.position.x)])
		elif held:
			held = false
			var to := aimed
			aimed = -1
			var last := trace[trace.size() - 1]
			var rested := Time.get_ticks_usec() / 1e6 - last.x > 0.08
			speed = 0.0 if rested or travel < TAP else (trace[0].y - last.y) / maxf(last.x - trace[0].x, 0.016)
			if to >= 0 and not event.canceled:
				Input.vibrate_handheld(12, 0.35)
				called.emit(ids[to])
		queue_redraw()
	elif event is InputEventScreenDrag and event.index == 0 and held:
		travel += absf(event.relative.x)
		if travel >= TAP:
			aimed = -1
		at -= event.relative.x * (0.4 if at < 0.0 or at > reach() else 1.0)
		var now := Time.get_ticks_usec() / 1e6
		while trace.size() > 1 and now - trace[1].x > RECENT:
			trace.remove_at(0)
		trace.append(Vector2(now, event.position.x))
		queue_redraw()
	accept_event()

func _process(delta: float) -> void:
	if held:
		return
	var was := at
	if at < 0.0 or at > reach():
		speed = 0.0
		at = lerpf(at, clampf(at, 0.0, reach()), 1.0 - exp(-14.0 * delta))
		if absf(at - clampf(at, 0.0, reach())) < 0.3:
			at = clampf(at, 0.0, reach())
	elif speed != 0.0:
		at += speed * (1.0 - exp(-COAST * delta)) / COAST
		speed *= exp(-COAST * delta)
		if absf(speed) < 4.0:
			speed = 0.0
	if at != was:
		queue_redraw()

func _draw() -> void:
	for i in ids.size():
		var box := box_of(i)
		if box.end.x < 0 or box.position.x > size.x:
			continue
		var on := ids[i] == running
		var fill := Color.WHITE if on else Color(1, 1, 1, 0.34 if ids[i] in coming else (0.2 if ids[i] in near else 0.11))
		var ink := Color("14222a") if on else Color(1, 1, 1, 1.0 if ids[i] in near or ids[i] in coming else 0.86)
		if ids[i] in marked:
			fill = Color("ffd25e")
			ink = Color("14222a")
		if i == aimed:
			box = box.grow(-1.5)
		var shape := StyleBoxFlat.new()
		shape.bg_color = fill
		shape.set_corner_radius_all(18)
		shape.corner_detail = 12
		draw_style_box(shape, box)
		var x := box.position.x + PAD
		if ids[i] in marked:
			var y := box.get_center().y
			draw_colored_polygon(PackedVector2Array([Vector2(x - 1, y - 5.5), Vector2(x - 1, y + 5.5), Vector2(x + 8.5, y)]), ink)
			x += 15.0
		draw_string(font, Vector2(x, box.get_center().y + 5.3), labels[i], HORIZONTAL_ALIGNMENT_LEFT, -1, SIZE, ink)
