class_name Dial
extends Control

signal passing(index: int)
signal chosen(index: int)
signal pressed_current

const GAP := 84.0
const TAP := 9.0

var coins: Array[Texture2D] = []
var labels: PackedStringArray = []
var font: Font
var value := 0.0
var goal := 0.0
var held := false
var speed := 0.0
var travel := 0.0
var notch := 0
var show_play := false
var before: Array[Texture2D] = []
var blend := 1.0
var flipped := false

func fill(textures: Array[Texture2D], names: PackedStringArray, at: float) -> void:
	coins = textures
	labels = names
	value = at
	goal = at
	notch = roundi(at)
	queue_redraw()

func swap(textures: Array[Texture2D]) -> void:
	before = coins
	coins = textures
	blend = 0.0
	queue_redraw()

func index() -> int:
	return clampi(roundi(value), 0, coins.size() - 1)

func go(to: float) -> void:
	goal = clampf(roundf(to), 0, coins.size() - 1)
	chosen.emit(int(goal))

func _gui_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch and event.index == 0:
		if event.pressed:
			held = true
			travel = 0.0
			speed = 0.0
		elif held:
			held = false
			if travel < TAP:
				var to := roundi(value + (event.position.x - size.x / 2) / GAP)
				if to == int(goal):
					pressed_current.emit()
				else:
					go(to)
			else:
				go(value + clampf(speed * 0.16, -2.4, 2.4))
	elif event is InputEventScreenDrag and event.index == 0 and held:
		travel += absf(event.relative.x)
		value = clampf(value - event.relative.x / GAP, -0.35, coins.size() - 0.65)
		if absf(event.relative.x) > 0.01:
			speed = lerpf(speed, -event.velocity.x / GAP, 0.5)
		queue_redraw()
	accept_event()

func _process(delta: float) -> void:
	if held:
		speed *= exp(-14.0 * delta)
	if not held and value != goal:
		value = lerpf(value, goal, 1.0 - exp(-11.0 * delta))
		if absf(value - goal) < 0.002:
			value = goal
		queue_redraw()
	if blend < 1.0:
		blend = minf(1.0, blend + delta * 4.0)
		queue_redraw()
	if index() != notch:
		notch = index()
		Input.vibrate_handheld(12, 0.35)
		passing.emit(notch)

func _draw() -> void:
	var middle := size.x / 2
	for i in coins.size():
		var x := middle + (i - value) * GAP
		if x < -50 or x > size.x + 50:
			continue
		var near := clampf(1.0 - absf(i - value), 0.0, 1.0)
		var s := lerpf(62.0, 64.0, near)
		var box := Rect2(x - s / 2, 38 - s / 2, -s if flipped else s, s)
		var shown := lerpf(0.86, 1.0, near)
		if blend < 1.0:
			draw_texture_rect(before[i], box, false, Color(1, 1, 1, shown))
		draw_texture_rect(coins[i], box, false, Color(1, 1, 1, shown * blend))
		if font:
			draw_string(font, Vector2(x - 48, lerpf(91.0, 95.0, near)), labels[i], HORIZONTAL_ALIGNMENT_CENTER, 96, 13, Color(1, 1, 1, lerpf(0.8, 1.0, near)))
	draw_arc(Vector2(middle, 38), 36.5, 0, TAU, 96, Color.WHITE, 3.0, true)
	if show_play:
		draw_circle(Vector2(middle, 38), 32, Color(0.078, 0.133, 0.165, 0.46), true, -1, true)
		draw_colored_polygon(PackedVector2Array([Vector2(middle - 7, 26), Vector2(middle - 7, 50), Vector2(middle + 13, 38)]), Color.WHITE)
