class_name Gear
extends Button

const TEETH := 8
const INK := Color(1, 1, 1, 0.9)

func _draw() -> void:
	var rim := PackedVector2Array()
	for i in TEETH:
		for corner: Vector2 in [Vector2(-0.30, 7.6), Vector2(-0.19, 10.4), Vector2(0.19, 10.4), Vector2(0.30, 7.6)]:
			rim.append(size / 2 + Vector2.from_angle(TAU * i / TEETH + corner.x) * corner.y)
	rim.append(rim[0])
	rim.append(rim[1])
	draw_polyline(rim, INK, 1.8, true)
	draw_arc(size / 2, 3.4, 0, TAU, 32, INK, 1.8, true)
