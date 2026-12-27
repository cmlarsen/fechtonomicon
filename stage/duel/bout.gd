class_name Bout
extends Node3D

signal said(head: String, below: String)

const INK := Color("14222a")
const VERDICT := {"A": "You hit", "B": "You were hit", "double": "You both hit", "none": "No hit"}
const SLOW := 0.22
const AFTER_HIT := 0.4
const STEP := 1.0 / 120.0

var play := Exchange.new()
var panel := VBoxContainer.new()
var fonts: Array[Font] = []
var spark := MeshInstance3D.new()
var spark_left := 0.0
var speed := 1.0
var replaying := false
var kept := {}
var habits := {}
var random := RandomNumberGenerator.new()

func build(screen: Control, plain: Font, strong: Font) -> Bout:
	random.randomize()
	fonts = [plain, strong]
	add_child(play)
	play.setup()
	play.touched.connect(on_touch)
	play.struck.connect(on_hit)
	play.finished.connect(on_finish)
	var ball := SphereMesh.new()
	ball.radius = 0.05
	ball.height = 0.1
	spark.mesh = ball
	var glow := StandardMaterial3D.new()
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	glow.no_depth_test = true
	spark.material_override = glow
	spark.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	spark.visible = false
	add_child(spark)
	panel.add_theme_constant_override("separation", 8)
	panel.alignment = BoxContainer.ALIGNMENT_END
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	screen.add_child(panel)
	panel.anchor_right = 1.0
	panel.anchor_top = 1.0
	panel.anchor_bottom = 1.0
	panel.offset_left = 20
	panel.offset_right = -20
	panel.offset_top = -400
	panel.offset_bottom = -96
	return self

func men() -> Array[Man]:
	return [play.a, play.b]

func lead(lefty: bool) -> float:
	var early: bool = play.phase in ["ready", "open"]
	return (0.67 if early else 0.5) if lefty else (0.74 if early else 0.6)

func open(on: bool) -> void:
	visible = on
	panel.visible = on
	spark.visible = false
	play.reset()
	if on:
		show_ready()

func mirror(lefty: bool) -> void:
	play.transform.basis = Basis.from_scale(Vector3(1, 1, -1 if lefty else 1))
	for man in men():
		man.now = man.shape()
		man.was = man.now
		man.clear_trail()

func step(delta: float) -> void:
	var left := delta * speed
	while left > 0.0:
		play.tick(minf(left, STEP))
		left -= STEP
	for man in men():
		man.draw_trail(delta * speed)
	if spark.visible:
		spark_left -= delta
		spark.scale = Vector3.ONE * (0.6 + 0.6 * clampf(spark_left * 4.0, 0.0, 1.0))
		spark.visible = spark_left > 0.0

func clean() -> void:
	for child in panel.get_children():
		panel.remove_child(child)
		child.queue_free()

func text(words: String, bold: bool, size: int, color: Color) -> Label:
	var label := Label.new()
	label.text = words
	label.add_theme_font_override("font", fonts[1 if bold else 0])
	label.add_theme_font_size_override("font_size", size)
	label.add_theme_color_override("font_color", color)
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return label

func skin(color: Color) -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.bg_color = color
	box.set_corner_radius_all(18)
	box.corner_detail = 12
	return box

func card(name: String, hint: String, bright: bool, does: Callable) -> Button:
	var button := Button.new()
	button.focus_mode = Control.FOCUS_NONE
	button.custom_minimum_size = Vector2(0, 62 if hint != "" else 52)
	var fill := Color.WHITE if bright else Color(1, 1, 1, 0.15)
	for state in ["normal", "hover"]:
		button.add_theme_stylebox_override(state, skin(fill))
	for state in ["pressed", "hover_pressed"]:
		button.add_theme_stylebox_override(state, skin(fill.darkened(0.12) if bright else Color(1, 1, 1, 0.28)))
	var lines := VBoxContainer.new()
	lines.mouse_filter = Control.MOUSE_FILTER_IGNORE
	lines.alignment = BoxContainer.ALIGNMENT_CENTER
	lines.add_theme_constant_override("separation", 0)
	button.add_child(lines)
	lines.set_anchors_preset(Control.PRESET_FULL_RECT)
	lines.offset_left = 16
	lines.offset_right = -16
	var ink := INK if bright else Color.WHITE
	var head := text(name, true, 17, ink)
	lines.add_child(head)
	if hint == "":
		head.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	else:
		lines.add_child(text(hint, false, 14, Color(ink, 0.8)))
	button.pressed.connect(does)
	return button

func show_ready() -> void:
	said.emit(play.rules.play.name, "They wait in Alber, point on the ground.")
	clean()
	var first: Dictionary = play.rules.play.open
	panel.add_child(card(first.name, first.german, true, begin))

func begin() -> void:
	replaying = false
	speed = 1.0
	clean()
	said.emit(play.rules.play.name, "")
	play.open(choose_reply())

func choose_reply() -> String:
	var weights := {}
	var total := 0.0
	for reply: String in play.rules.replies:
		var w: float = play.rules.replies[reply].weight
		for action: String in habits:
			if play.rules.results["%s/%s" % [action, reply]].won != "A":
				w += habits[action]
		weights[reply] = w
		total += w
	var pick := random.randf() * total
	for reply: String in weights:
		pick -= weights[reply]
		if pick <= 0.0:
			return reply
	return "stay"

func show_choice() -> void:
	said.emit(play.rules.play.name, play.rules.replies[play.reply].feel)
	clean()
	for id: String in play.rules.actions:
		var action: Dictionary = play.rules.actions[id]
		panel.add_child(card(action.name, action.hint, false, answer.bind(id)))

func answer(id: String) -> void:
	if play.phase != "choice":
		return
	for other: String in habits:
		habits[other] *= 0.7
	habits[id] = habits.get(id, 0.0) + 1.0
	kept = {"action": id, "reply": play.reply, "at": play.b.at}
	clean()
	said.emit(play.rules.play.name, play.rules.actions[id].name)
	play.act(id)

func replay() -> void:
	replaying = true
	clean()
	said.emit(play.rules.play.name, "Slow replay")
	speed = SLOW
	play.resume(kept)

func on_touch(at: Vector3, kind: String) -> void:
	flash(at, Color(1, 0.95, 0.8, 0.9), 0.16)
	Input.vibrate_handheld(18 if kind == "bind" else 30, 0.6)
	if kind == "bind" and not replaying:
		show_choice()

func on_hit(hit: Dictionary) -> void:
	flash(hit.at, Color(1, 0.36, 0.25, 0.95), 0.5)
	Input.vibrate_handheld(60, 1.0)
	speed = minf(speed, AFTER_HIT)

func flash(at: Vector3, color: Color, seconds: float) -> void:
	spark.global_position = at
	spark.material_override.albedo_color = color
	spark.visible = true
	spark_left = seconds

func on_finish(result: Dictionary) -> void:
	said.emit(VERDICT[result.won], "They " + play.rules.replies[play.reply].name + ".")
	clean()
	panel.add_child(text(result.say, false, 17, Color.WHITE))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	for button: Button in [card("Slow replay", "", false, replay), card("Again", "", true, again)]:
		button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(button)
	panel.add_child(row)

func again() -> void:
	play.reset()
	begin()
