class_name Timeline
extends Control

signal scrubbed(to: float)
signal grabbed(on: bool)

var at := 0.0
var marks: PackedFloat32Array = []

func _gui_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch and event.index == 0:
		grabbed.emit(event.pressed)
		if event.pressed:
			scrubbed.emit(spot(event.position.x))
	elif event is InputEventScreenDrag and event.index == 0:
		scrubbed.emit(spot(event.position.x))
	accept_event()

func _notification(what: int) -> void:
	if what == NOTIFICATION_SCROLL_BEGIN:
		grabbed.emit(false)

func spot(x: float) -> float:
	return clampf((x - 28.0) / (size.x - 56.0), 0.0, 1.0)

func show_at(u: float) -> void:
	if not is_equal_approx(u, at):
		at = u
		queue_redraw()

func _draw() -> void:
	var y := size.y / 2
	var wide := size.x - 56.0
	draw_line(Vector2(28, y), Vector2(28 + wide, y), Color(1, 1, 1, 0.3), 3.0, true)
	draw_line(Vector2(28, y), Vector2(28 + wide * at, y), Color(1, 1, 1, 0.86), 3.0, true)
	for m in marks:
		draw_circle(Vector2(28 + wide * m, y), 4.5, Color.WHITE, true, -1, true)
	draw_circle(Vector2(28 + wide * at, y), 9.0, Color("ffd25e"), true, -1, true)
