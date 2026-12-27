class_name Spar
extends Node3D

signal said(head: String, below: String)

const SKILL := [{"name": "Novice", "see": 0.36, "care": 0.6}, {"name": "Skilled", "see": 0.2, "care": 0.24}, {"name": "Master", "see": 0.12, "care": 0.04}]
const TARGETS := {"right arm": "arm", "left arm": "arm", "right forearm": "forearm", "left forearm": "forearm", "right hand": "hand", "left hand": "hand", "right leg": "leg", "left leg": "leg"}
const WORK := {"winden": ["Winden", "winds up to the face"], "ort": ["Ort", "stays on the sword and thrusts"], "duplieren": ["Duplieren", "strikes behind the blade"], "umschlagen": ["Umschlagen", "leaves the bind, strikes the other side"], "mutieren": ["Mutieren", "goes over the blade, thrusts low"]}
const SLOW := 0.35
const STEP := 1.0 / 60.0

var names := ["Beige", "Blue"]
var inks := [Color("e8b685"), Color("8fb1cc")]
var ring := SparRing.new()
var panel := VBoxContainer.new()
var told: Array[Label] = []
var skills: Array[Button] = []
var tally := Label.new()
var skill := [1, 1]
var score := [0, 0, 0]
var acts: Dictionary
var guards := {}
var spark := MeshInstance3D.new()
var spark_left := 0.0
var drag := 0.0
var left := 0.0

func build(screen: Control, plain: Font, strong: Font, act_names: Dictionary, guard_list: Array) -> Spar:
	acts = act_names
	for g: Dictionary in guard_list:
		guards[g.id] = g.name
	add_child(ring)
	ring.random.randomize()
	var ball := SphereMesh.new()
	ball.radius = 0.045
	ball.height = 0.09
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
	panel.offset_top = -330
	panel.offset_bottom = -96
	tally.add_theme_font_override("font", strong)
	tally.add_theme_font_size_override("font_size", 17)
	tally.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.add_child(tally)
	for i in 2:
		var row := HBoxContainer.new()
		row.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_theme_constant_override("separation", 12)
		var words := Label.new()
		words.add_theme_font_override("font", plain)
		words.add_theme_font_size_override("font_size", 15)
		words.add_theme_color_override("font_color", inks[i])
		words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		words.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		words.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		words.custom_minimum_size = Vector2(0, 44)
		words.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(words)
		told.append(words)
		var grade := Button.new()
		grade.focus_mode = Control.FOCUS_NONE
		grade.custom_minimum_size = Vector2(86, 44)
		grade.add_theme_font_override("font", strong)
		grade.add_theme_font_size_override("font_size", 14)
		grade.add_theme_color_override("font_color", inks[i])
		for state in ["normal", "hover", "pressed", "hover_pressed"]:
			var box := StyleBoxFlat.new()
			box.bg_color = Color(1, 1, 1, 0.13)
			box.set_corner_radius_all(22)
			grade.add_theme_stylebox_override(state, box)
		for state in ["font_hover_color", "font_pressed_color", "font_hover_pressed_color"]:
			grade.add_theme_color_override(state, inks[i])
		grade.pressed.connect(next_skill.bind(i))
		row.add_child(grade)
		skills.append(grade)
		panel.add_child(row)
	return self

func name_them(called: Array, coloured: Array) -> void:
	if called == names and coloured == inks:
		return
	for words in told:
		words.text = words.text.replace(names[0], "\u0001").replace(names[1], called[1]).replace("\u0001", called[0])
	names = called
	inks = coloured
	for i in 2:
		told[i].add_theme_color_override("font_color", inks[i])
		for state in ["font_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color"]:
			skills[i].add_theme_color_override(state, inks[i])
	show_score()

func wake() -> void:
	if ring.men.is_empty():
		ring.setup()
		for man in ring.men:
			man.only_cuts = true
		ring.touched.connect(on_touch)
		ring.called.connect(on_call)
		ring.scored.connect(on_score)

func men() -> Array[SparMan]:
	return ring.men

func lead(_lefty: bool) -> float:
	return 0.5

func across() -> float:
	var d := ring.men[1].centre() - ring.men[0].centre()
	return atan2(-d.z, d.x)

func open(on: bool) -> void:
	visible = on
	panel.visible = on
	spark.visible = false
	if on:
		wake()
		score = [0, 0, 0]
		restart()
	elif not ring.men.is_empty():
		ring.settle_jobs()

func mirror(lefty: bool) -> void:
	if ring.lefty != lefty and visible:
		ring.lefty = lefty
		restart()
	ring.lefty = lefty

func restart() -> void:
	ring.reset()
	drag = 0.0
	for i in 2:
		grade_man(i)
		told[i].text = "%s waits in %s" % [names[i], guard_name(ring.men[i].line.guard)]
	show_score()
	said.emit("Spar", "Two fencers who choose for themselves")

func next_skill(i: int) -> void:
	skill[i] = (skill[i] + 1) % SKILL.size()
	grade_man(i)

func grade_man(i: int) -> void:
	skills[i].text = SKILL[skill[i]].name
	ring.men[i].see = SKILL[skill[i]].see
	ring.men[i].care = SKILL[skill[i]].care

func show_score() -> void:
	tally.text = "%s %d    %s %d%s" % [names[0], score[0], names[1], score[1], "    Both %d" % score[2] if score[2] > 0 else ""]

func step(delta: float, rate := 1.0) -> void:
	var pace := rate * (SLOW if drag > 0.0 else 1.0)
	delta *= rate
	drag = maxf(0.0, drag - delta)
	left = minf(left + delta * (SLOW if drag > 0.0 else 1.0), STEP * 3.0)
	while left >= STEP:
		ring.tick(STEP)
		left -= STEP
	for man in ring.men:
		man.draw_trail(delta / rate, pace)
	if spark.visible:
		spark_left -= delta
		spark.scale = Vector3.ONE * (0.5 + 0.7 * clampf(spark_left * 4.0, 0.0, 1.0))
		spark.visible = spark_left > 0.0

func on_touch(at: Vector3, kind: String) -> void:
	var hit := kind == "hit"
	spark.global_position = at
	spark.material_override.albedo_color = Color(1, 0.36, 0.25, 0.95) if hit else Color(1, 0.95, 0.8, 0.9)
	spark.visible = true
	spark_left = 0.5 if hit else 0.16
	Input.vibrate_handheld(60 if hit else 18, 1.0 if hit else 0.6)
	if hit:
		drag = 0.7

func guard_name(id: String) -> String:
	return guards.get(id.trim_suffix("_other"), id)

func on_call(who: int, words: Dictionary) -> void:
	var share := roundi(words.chance * 100)
	var odds := "%d%%" % share if share > 0 else "under 1%"
	if words.kind == "wind":
		told[who].text = "%s in the bind: %s\n%s likely" % [names[who], WORK[words.act][0], odds]
		said.emit(WORK[words.act][0], "%s %s" % [names[who], WORK[words.act][1]])
		return
	if words.act == "void":
		told[who].text = "%s steps out of reach\n%s likely" % [names[who], odds]
		return
	var what: String = acts[words.act].name if words.act != "" else ""
	if words.ids and words.ids[-1].get_slice("_", 0) in SparPlan.FEINTS:
		what = "Feint, then " + what
	var line := ""
	if words.kind == "attack":
		line = "%s attacks: %s\n%s" % [names[who], what, "the only opening" if words.openings == 1 else "%d openings, this one %s" % [words.openings, odds]]
	elif words.kind == "answer":
		line = "%s answers: %s\n%s likely" % [names[who], "steps back" if words.act == "back" else what if what else "into " + guard_name(words.to), odds]
	elif words.act == "back":
		line = "%s steps back" % names[who]
	else:
		line = "%s goes into %s" % [names[who], guard_name(words.to)]
	told[who].text = line
	if words.kind != "guard":
		said.emit(what if what else guard_name(words.to), "%s %s from %s" % [names[who], "attacks" if words.kind == "attack" else "answers", guard_name(words.from)])

func on_score(result: Dictionary) -> void:
	score[result.won] += 1
	show_score()
	var h: Dictionary = result.hits[0]
	var how := "%s to the %s%s" % [acts[h.act].name if acts.has(h.act) else WORK[h.act][0] if WORK.has(h.act) else "Hit", TARGETS.get(h.part, h.part), ", after a bind" if h.bind else ""]
	if h.act == "point":
		how = "%s ran onto the point" % names[1 - h.by]
	said.emit("Both hit" if result.won == 2 else "%s hits" % names[result.won], how)
