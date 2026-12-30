class_name Back
extends Button

func _draw() -> void:
	var tip := size / 2 + Vector2(-4.5, 0)
	draw_polyline(PackedVector2Array([tip + Vector2(7.5, -7.5), tip, tip + Vector2(7.5, 7.5)]), Color.WHITE, 2.4, true)
