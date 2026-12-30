class_name Dial
extends Control

signal chosen(index: int)
signal pressed_current

const GAP := 84.0
const EDGE := 52.0
const LABEL := 13
const LABEL_WIDE := 78.0
const LABEL_LINE := 15.0
const TAP := 9.0
const COAST := 2.4
const RECENT := 0.1
const RESTED := 0.08
const FASTEST := 40.0

var coins: Array[Texture2D] = []
var labels: Array[PackedStringArray] = []
var font: Font
var value := 0.0
var goal := 0.0
var held := false
var gliding := false
var caught := false
var aimed := -1
var speed := 0.0
var travel := 0.0
var trace := PackedVector2Array()
var lit := PackedFloat32Array()
var show_play := false
var badge := ""
var before: Array[Texture2D] = []
var blend := 1.0
var flipped := false

func _ready() -> void:
	resized.connect(func() -> void: rest_at(int(goal)))

func _notification(what: int) -> void:
	if what == NOTIFICATION_SCROLL_BEGIN and held:
		held = false
		aimed = -1
		queue_redraw()

func fill(textures: Array[Texture2D], names: PackedStringArray, at: float) -> void:
	coins = textures
	labels.assign(Array(names).map(wrapped))
	blend = 1.0
	rest_at(roundi(at))

func wrapped(words: String) -> PackedStringArray:
	var lines := PackedStringArray([""])
	for word in words.split(" "):
		var longer := (lines[-1] + " " + word).strip_edges()
		if lines[-1] != "" and lines.size() < 2 and font.get_string_size(longer, HORIZONTAL_ALIGNMENT_LEFT, -1, LABEL).x > LABEL_WIDE:
			lines.append(word)
		else:
			lines[-1] = longer
	return lines

func rest_at(i: int) -> void:
	goal = i
	value = spot(i)
	speed = 0.0
	gliding = false
	aimed = -1
	lit.resize(coins.size())
	lit.fill(0.0)
	if i < lit.size():
		lit[i] = 1.0
	queue_redraw()

func swap(textures: Array[Texture2D]) -> void:
	before = coins
	coins = textures
	blend = 0.0
	queue_redraw()

func index() -> int:
	return clampi(int(goal), 0, coins.size() - 1)

func spot(at: float) -> float:
	var last := coins.size() - 1.0
	var low := maxf(0.0, (size.x / 2 - EDGE) / GAP)
	return last / 2 if low * 2 > last else clampf(at, low, last - low)

func place_of(i: int) -> float:
	return size.x / 2 + (i - value) * GAP

func go(to: int) -> void:
	goal = clampi(to, 0, coins.size() - 1)
	gliding = true
	speed = 0.0
	Input.vibrate_handheld(12, 0.35)
	chosen.emit(int(goal))

func slide_to(to: int) -> void:
	if to != int(goal):
		goal = to
		gliding = not held
		speed = 0.0

func note(x: float) -> void:
	var now := Time.get_ticks_usec() / 1e6
	while trace.size() > 1 and now - trace[1].x > RECENT:
		trace.remove_at(0)
	trace.append(Vector2(now, x))

func thrown() -> float:
	var first := trace[0]
	var last := trace[trace.size() - 1]
	if Time.get_ticks_usec() / 1e6 - last.x > RESTED:
		return 0.0
	return clampf((first.y - last.y) / GAP / maxf(last.x - first.x, 0.016), -FASTEST, FASTEST)

func _gui_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch and event.index == 0:
		if event.pressed:
			held = true
			caught = absf(speed) > 0.6
			gliding = false
			travel = 0.0
			speed = 0.0
			trace.clear()
			note(event.position.x)
			var under := roundi(value + (event.position.x - size.x / 2) / GAP)
			aimed = under if not caught and under >= 0 and under < coins.size() else -1
			queue_redraw()
		elif held:
			held = false
			var to := aimed
			aimed = -1
			queue_redraw()
			speed = thrown() if to < 0 and travel >= TAP else 0.0
			if to >= 0 and not event.canceled:
				if to == int(goal):
					gliding = true
					pressed_current.emit()
				else:
					go(to)
	elif event is InputEventScreenDrag and event.index == 0 and held:
		travel += absf(event.relative.x)
		if travel >= TAP:
			aimed = -1
		var step: float = -event.relative.x / GAP
		value += step * (0.4 if value != spot(value) else 1.0)
		note(event.position.x)
		queue_redraw()
	accept_event()

func _process(delta: float) -> void:
	var was := value
	if not held and (gliding or value != spot(value)):
		var to := spot(goal if gliding else value)
		speed = 0.0
		value = lerpf(value, to, 1.0 - exp(-11.0 * delta))
		if absf(value - to) < 0.002:
			value = to
			gliding = false
	elif not held and speed != 0.0:
		value += speed * (1.0 - exp(-COAST * delta)) / COAST
		speed *= exp(-COAST * delta)
		if absf(speed) < 0.05:
			speed = 0.0
	if value != was:
		queue_redraw()
	if blend < 1.0:
		blend = minf(1.0, blend + delta * 4.0)
		queue_redraw()
	for i in lit.size():
		var want := 1.0 if i == int(goal) else 0.0
		if lit[i] != want:
			lit[i] = move_toward(lit[i], want, delta * 6.0)
			queue_redraw()

func _draw() -> void:
	for i in coins.size():
		var x := place_of(i)
		if x < -50 or x > size.x + 50:
			continue
		var on := lit[i]
		var s := lerpf(62.0, 64.0, on) * (0.93 if i == aimed else 1.0)
		var box := Rect2(x - s / 2, 38 - s / 2, -s if flipped else s, s)
		var shown := lerpf(0.86, 1.0, on)
		if blend < 1.0:
			draw_texture_rect(before[i], box, false, Color(1, 1, 1, shown))
		draw_texture_rect(coins[i], box, false, Color(1, 1, 1, shown * blend))
		if font:
			for k in labels[i].size():
				draw_string(font, Vector2(x - 60, 94.0 + k * LABEL_LINE), labels[i][k], HORIZONTAL_ALIGNMENT_CENTER, 120, LABEL, Color(1, 1, 1, lerpf(0.8, 1.0, on)))
		if on > 0.0:
			draw_arc(Vector2(x, 38), 36.5, 0, TAU, 96, Color(1, 1, 1, on), 3.0, true)
		if badge != "" and font and on > 0.0:
			for letter: String in ["L", "R"]:
				var spot_at := Vector2(x + (-31 if letter == "L" else 31), 5)
				var active := letter == badge
				draw_circle(spot_at, 13, Color("1a2a31", on), true, -1, true)
				draw_circle(spot_at, 11.5, Color(Color.WHITE if active else Color("44545c"), on), true, -1, true)
				draw_string(font, spot_at + Vector2(-12, 5), letter, HORIZONTAL_ALIGNMENT_CENTER, 24, 14, Color(Color("14222a") if active else Color("b4c0c4"), on))
		if show_play and i == int(goal):
			draw_circle(Vector2(x, 38), 32, Color(0.078, 0.133, 0.165, 0.46), true, -1, true)
			draw_colored_polygon(PackedVector2Array([Vector2(x - 7, 26), Vector2(x - 7, 50), Vector2(x + 13, 38)]), Color.WHITE)
