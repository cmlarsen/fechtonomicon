extends Node3D

const FACING := deg_to_rad(-45.0)
const GUARD_VIEW := {"yaw": 0.0, "left": 0.0, "pitch": 0.1, "far": 4.7, "fov": 40.0, "high": 0.66}
const CUT_VIEW := {"yaw": -0.64, "left": -0.3, "pitch": 0.11, "far": 4.55, "fov": 49.0, "high": 0.92}
const DUEL_VIEW := {"yaw": -0.98, "left": -0.98, "pitch": 0.14, "far": 5.2, "fov": 49.0, "high": 0.38}
const REST_AT_END := 0.8
const CHANGE_PACE := 1.2
const HURRY := 1.5
const TURNAROUND := 7.0
const APPLE_FONTS := ["/System/Library/Fonts/CoreUI/SFUI.ttf", "/System/Library/Fonts/Core/SFUI.ttf", "/System/Library/Fonts/SFUI.ttf", "/System/Library/Fonts/SFNS.ttf"]

var data: Dictionary
var cut_list: Array
var cut: Dictionary
var you: Fencer
var them: Fencer
var camera := Camera3D.new()
var sun := DirectionalLight3D.new()
var fill := DirectionalLight3D.new()
var ground: ShaderMaterial
var slab_node: MeshInstance3D
var air: Environment
var dial := Dial.new()
var timeline := Timeline.new()
var title := Label.new()
var subtitle := Label.new()
var tabs: Array[Button] = []
var slow := Button.new()
var sides := PanelContainer.new()
var side_tabs: Array[Button] = []
var hand := Button.new()
var cover := TextureRect.new()
var bout := Bout.new()

var mode := "guards"
var guard := 2
var tab := 1
var lefty := false
var move := {}
var along := 0.0
var heading := 1
var tempo := 0.0
var waiting := -1
var stood := Vector3.ZERO
var pan_from := Vector3.ZERO
var pan_to := Vector3.ZERO
var guard_dial := 2.0
var cut_dial := 2.0
var clock := 0.0
var playing := false
var scrubbing := false
var waited := 0.0
var rate := 1.0

var yaw := 0.0
var pitch := 0.1
var far := 4.7
var view := {}
var line := 0.0
var fit := 1.0
var focus := Vector3(0, 0.82, 0)
var touches := {}
var spin := Vector2.ZERO
var last_tap := 0.0

func _ready() -> void:
	data = load_file("res://data/stage.dat")
	cut_list = load_file("res://data/cuts.dat").cuts
	build_room()
	you = Fencer.new()
	add_child(you)
	you.setup(Color("e0a873"), Color("b9824f"), Color(1.0, 0.8, 0.36, 0.62))
	them = Fencer.new()
	add_child(them)
	them.setup(Color("6d8ba3"), Color("4d6a82"), Color(0.56, 0.78, 1.0, 0.4))
	build_controls()
	enter("guards")
	Input.vibrate_handheld(1, 0.0)
	if OS.get_environment("STAGE_BENCH") != "":
		add_child(load("res://bench.gd").new())

func load_file(path: String) -> Dictionary:
	var file := FileAccess.open_compressed(path, FileAccess.READ, FileAccess.COMPRESSION_ZSTD)
	return file.get_var()

func build_room() -> void:
	var wall := Color("22343b")
	var env := Environment.new()
	air = env
	env.background_mode = Environment.BG_COLOR
	env.background_color = wall
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("9fb6c4")
	env.ambient_light_energy = 0.24
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_light_color = wall
	env.fog_depth_begin = 5.0
	env.fog_depth_end = 12.5
	env.fog_density = 1.0
	env.fog_sky_affect = 1.0
	var world := WorldEnvironment.new()
	world.environment = env
	add_child(world)
	sun.light_energy = 1.12
	sun.light_color = Color("ffe9cf")
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 11.0
	sun.shadow_blur = 1.4
	add_child(sun)
	sun.look_at_from_position(Vector3.ZERO, Vector3(0.62, -0.78, -0.62))
	fill.light_color = Color("d3e2ec")
	fill.light_specular = 0.25
	fill.light_cull_mask = 1
	camera.add_child(fill)
	fill.basis = Basis.looking_at(Vector3(-0.62, -0.5, -0.6))
	var plane := PlaneMesh.new()
	plane.size = Vector2(60, 60)
	ground = ShaderMaterial.new()
	ground.shader = preload("res://floor.gdshader")
	var slab := MeshInstance3D.new()
	slab.mesh = plane
	slab.material_override = ground
	slab_node = slab
	add_child(slab)
	add_child(camera)

func system_font(weight: int) -> Font:
	for path in APPLE_FONTS:
		if FileAccess.file_exists(path):
			var file := FontFile.new()
			if file.load_dynamic_font(path) == OK:
				var cut_of := FontVariation.new()
				cut_of.base_font = file
				var tags := TextServerManager.get_primary_interface()
				cut_of.variation_opentype = {tags.name_to_tag("wght"): weight, tags.name_to_tag("opsz"): 28}
				return cut_of
	var f := SystemFont.new()
	f.font_names = PackedStringArray(["SF Pro Display", "SF Pro", "system-ui", "Helvetica Neue", "Roboto"])
	f.font_weight = weight
	return f

func build_controls() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	var screen := Control.new()
	screen.set_anchors_preset(Control.PRESET_FULL_RECT)
	screen.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(screen)
	var shade := TextureRect.new()
	var fade := GradientTexture2D.new()
	fade.fill_to = Vector2(0, 1)
	fade.gradient = Gradient.new()
	fade.gradient.colors = PackedColorArray([Color(0.063, 0.106, 0.125, 0), Color(0.063, 0.106, 0.125, 0.86)])
	fade.gradient.offsets = PackedFloat32Array([0.0, 0.6])
	shade.texture = fade
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	place_control(screen, shade, Rect2(0, -330, 0, 330), true)
	var strong := system_font(700)
	var medium := system_font(600)
	var plain := system_font(400)
	style(title, strong, 34, Color.WHITE)
	style(subtitle, plain, 17, Color(1, 1, 1, 0.82))
	var top := 58.0
	var safe := DisplayServer.get_display_safe_area()
	if OS.has_feature("mobile") and safe.position.y > 0:
		top = maxf(top, safe.position.y * 390.0 / DisplayServer.window_get_size().x + 4.0)
	place_control(screen, title, Rect2(20, top, -40, 44), false)
	place_control(screen, subtitle, Rect2(20, top + 42, -40, 24), false)
	sides.add_theme_stylebox_override("panel", rounded(Color(1, 1, 1, 0.13), 22, 3))
	var pair := HBoxContainer.new()
	pair.add_theme_constant_override("separation", 0)
	sides.add_child(pair)
	for i in 2:
		var tab := make_tab(medium, 14, Vector2(64, 38))
		tab.text = ["Left", "Right"][i]
		tab.pressed.connect(take_side.bind(i))
		pair.add_child(tab)
		side_tabs.append(tab)
	screen.add_child(sides)
	add_child(bout)
	bout.build(screen, plain, strong)
	bout.open(false)
	bout.said.connect(func(head: String, below: String) -> void: title.text = head; subtitle.text = below)
	sides.position = Vector2(20, top + 76)
	hand.text = "Left-handed"
	hand.focus_mode = Control.FOCUS_NONE
	hand.add_theme_font_override("font", medium)
	hand.add_theme_font_size_override("font_size", 14)
	hand.pressed.connect(change_hands)
	screen.add_child(hand)
	pin(hand, 1.0, Rect2(-126, top, 106, 44))
	hand.anchor_top = 0.0
	hand.anchor_bottom = 0.0
	skin_button(hand, false, 22, true)
	timeline.scrubbed.connect(scrub)
	timeline.grabbed.connect(func(on: bool) -> void: scrubbing = on)
	place_control(screen, timeline, Rect2(0, -246, 0, 44), true)
	dial.font = medium
	dial.chosen.connect(on_chosen)
	dial.pressed_current.connect(on_coin)
	place_control(screen, dial, Rect2(0, -196, 0, 100), true)
	var pill := PanelContainer.new()
	pill.add_theme_stylebox_override("panel", rounded(Color(1, 1, 1, 0.13), 26, 4))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 0)
	pill.add_child(row)
	for caption in ["Guards", "Cuts", "Duel"]:
		var tab := make_tab(medium, 15, Vector2(74, 44))
		tab.text = caption
		tab.pressed.connect(enter.bind(caption.to_lower()))
		row.add_child(tab)
		tabs.append(tab)
	screen.add_child(pill)
	pin(pill, 0.5, Rect2(-115, -80, 230, 52))
	slow.text = "½×"
	slow.focus_mode = Control.FOCUS_NONE
	slow.add_theme_font_override("font", medium)
	slow.add_theme_font_size_override("font_size", 17)
	slow.pressed.connect(toggle_slow)
	screen.add_child(slow)
	pin(slow, 1.0, Rect2(-72, -80, 52, 52))
	skin_button(slow, false, 26, true)
	cover.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cover.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	cover.visible = false
	screen.add_child(cover)
	cover.set_anchors_preset(Control.PRESET_FULL_RECT)

func make_tab(font: Font, size: int, box: Vector2) -> Button:
	var tab := Button.new()
	tab.custom_minimum_size = box
	tab.add_theme_font_override("font", font)
	tab.add_theme_font_size_override("font_size", size)
	tab.focus_mode = Control.FOCUS_NONE
	return tab

func place_control(screen: Control, node: Control, box: Rect2, low: bool) -> void:
	screen.add_child(node)
	node.anchor_right = 1.0
	node.anchor_top = 1.0 if low else 0.0
	node.anchor_bottom = node.anchor_top
	node.offset_left = box.position.x
	node.offset_right = box.position.x + box.size.x if box.size.x < 0 else 0.0
	node.offset_top = box.position.y
	node.offset_bottom = box.position.y + box.size.y

func pin(node: Control, across: float, box: Rect2) -> void:
	node.anchor_left = across
	node.anchor_right = across
	node.anchor_top = 1.0
	node.anchor_bottom = 1.0
	node.offset_left = box.position.x
	node.offset_right = box.end.x
	node.offset_top = box.position.y
	node.offset_bottom = box.end.y

func style(label: Label, font: Font, size: int, color: Color) -> void:
	label.add_theme_font_override("font", font)
	label.add_theme_font_size_override("font_size", size)
	label.add_theme_color_override("font_color", color)
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE

func rounded(color: Color, radius: int, pad: int) -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.bg_color = color
	box.set_corner_radius_all(radius)
	box.set_content_margin_all(pad)
	box.corner_detail = 12
	return box

func skin_button(button: Button, on: bool, radius: int, glass: bool) -> void:
	var off := Color(1, 1, 1, 0.13 if glass else 0.0)
	var fill := (Color.WHITE if glass else Color(1, 1, 1, 0.24)) if on else off
	for state in ["normal", "hover", "pressed", "hover_pressed"]:
		button.add_theme_stylebox_override(state, rounded(fill, radius, 0))
	var ink := Color("14222a") if on and glass else Color(1, 1, 1, 1.0 if on else 0.84)
	for state in ["font_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color"]:
		button.add_theme_color_override(state, ink)

func enter(to: String) -> void:
	if not dial.coins.is_empty():
		if mode == "guards":
			guard_dial = dial.goal
		elif mode == "cuts":
			cut_dial = dial.goal
	mode = to
	var guards := mode == "guards"
	var duel := mode == "duel"
	for i in tabs.size():
		skin_button(tabs[i], ["guards", "cuts", "duel"][i] == mode, 22, false)
	you.visible = not duel
	them.visible = mode == "cuts"
	you.clear_trail()
	them.clear_trail()
	if bout.visible or duel:
		bout.open(duel)
		bout.mirror(lefty)
	dial.visible = not duel
	timeline.visible = mode == "cuts"
	slow.visible = mode == "cuts"
	sides.visible = guards
	if duel:
		halt()
		look(DUEL_VIEW)
		line = 0.0
		focus = aim()
		fit = room_needed()
		return
	var coins := faces()
	var names := PackedStringArray()
	for item in data.guards if guards else cut_list:
		names.append(item.name)
	dial.flipped = guards and lefty
	dial.show_play = false
	if guards:
		dial.fill(coins, names, guard_dial)
		look(GUARD_VIEW)
		line = 0.0
		settle(place(dial.index()))
		entitle(data.guards[dial.index()])
	else:
		dial.fill(coins, names, cut_dial)
		look(CUT_VIEW)
		open_cut(dial.index())
	focus = aim()
	fit = room_needed()

func faces() -> Array[Texture2D]:
	var out: Array[Texture2D] = []
	for item in data.guards if mode == "guards" else cut_list:
		out.append(load("res://tex/t-%s.png" % called(place(out.size())) if mode == "guards" else "res://tex/c-%s%s.png" % [item.id, "_lefty" if lefty else ""]))
	return out

func place(i: int) -> int:
	return i + (data.guards.size() if (tab == 0) != lefty else 0)

func look(to: Dictionary) -> void:
	view = to
	fit = 1.0
	yaw = to.left if lefty else to.yaw
	pitch = to.pitch
	far = to.far
	camera.fov = to.fov
	spin = Vector2.ZERO

func entitle(item: Dictionary) -> void:
	title.text = item.name
	subtitle.text = item.en
	if mode == "guards":
		for i in 2:
			skin_button(side_tabs[i], i == tab, 19, false)

func take_side(i: int) -> void:
	if i == tab:
		return
	tab = i
	dial.swap(faces())
	entitle(data.guards[int(dial.goal)])
	change_to(place(int(dial.goal)))

func turn_bout() -> void:
	cover.texture = ImageTexture.create_from_image(get_viewport().get_texture().get_image())
	cover.modulate.a = 1.0
	cover.visible = true
	var fade := create_tween()
	fade.tween_property(cover, "modulate:a", 0.0, 0.3)
	fade.tween_callback(cover.hide)
	lefty = not lefty
	skin_button(hand, lefty, 22, true)
	bout.mirror(lefty)
	focus = aim()

func change_hands() -> void:
	if mode == "duel":
		turn_bout()
		return
	cover.texture = ImageTexture.create_from_image(get_viewport().get_texture().get_image())
	cover.modulate.a = 1.0
	cover.visible = true
	var fade := create_tween()
	fade.tween_property(cover, "modulate:a", 0.0, 0.3)
	fade.tween_callback(cover.hide)
	lefty = not lefty
	skin_button(hand, lefty, 22, true)
	you.clear_trail()
	them.clear_trail()
	dial.coins = faces()
	dial.flipped = mode == "guards" and lefty
	dial.queue_redraw()
	if mode == "guards":
		yaw = -yaw
		entitle(data.guards[int(dial.goal)])
		settle(place(int(dial.goal)))
		timeline.visible = false
		slow.visible = false
		focus = aim()
		fit = room_needed()
	else:
		yaw += (view.left - view.yaw) * (1 if lefty else -1)
		entitle(cut_list[int(dial.goal)])
		stand_pair()
		focus = aim()

func level(v: Vector3) -> Vector3:
	return Vector3(v.x, 0, v.z)

func open_cut(i: int) -> void:
	cut = load_file("res://data/%s.dat" % cut_list[i].id)
	entitle(cut_list[i])
	var ticks := PackedFloat32Array()
	for h in cut.hits:
		ticks.append(h[0] / cut.length)
	timeline.marks = ticks
	timeline.queue_redraw()
	stand_pair()
	seek(0.0)
	fit = room_needed()
	focus = aim()
	you.clear_trail()
	them.clear_trail()
	play(true)

func stand_pair() -> void:
	var mirror := Transform3D(Basis.from_scale(Vector3(1, 1, -1 if lefty else 1)), Vector3.ZERO)
	you.skeleton.global_transform = mirror * cut.men[0].root
	them.skeleton.global_transform = mirror * cut.men[1].root
	var now := clock
	seek(cut.hits[0][0])
	var across := them.centre() - you.centre()
	line = atan2(-across.z, across.x)
	seek(now)

func play(on: bool) -> void:
	playing = on
	if not on:
		tempo = 0.0
	waited = 0.0
	dial.show_play = not on
	dial.queue_redraw()

func halt() -> void:
	playing = false
	tempo = 0.0
	dial.show_play = false
	dial.queue_redraw()

func toggle_slow() -> void:
	rate = 0.5 if rate == 1.0 else 1.0
	skin_button(slow, rate < 1.0, 26, true)

func seek(t: float) -> void:
	clock = clampf(t, 0.0, cut.length)
	you.pose(cut.men[0], cut.frames, clock * cut.fps)
	them.pose(cut.men[1], cut.frames, clock * cut.fps)
	timeline.show_at(clock / cut.length)

func scrub(u: float) -> void:
	if mode == "cuts":
		seek(u * cut.length)
	elif not move.is_empty():
		waiting = -1
		heading = 1
		play(false)
		walk(u)

func on_chosen(i: int) -> void:
	if mode == "guards":
		entitle(data.guards[i])
		change_to(place(i))
	else:
		entitle(cut_list[i])
		if i != cut_dial:
			cut_dial = i
			open_cut(i)

func on_coin() -> void:
	if mode == "cuts":
		if not playing and clock >= cut.length:
			seek(0.0)
		play(not playing)
	elif not move.is_empty() and waiting < 0:
		if along >= 1.0:
			you.clear_trail()
			walk(0.0)
			play(true)
		else:
			play(not playing)

func load_move(from: int, to: int) -> Dictionary:
	return load_file("res://data/moves/%s-%s.dat" % [called(from), called(to)])

func called(at: int) -> String:
	var item: Dictionary = data.guards[at % data.guards.size()]
	return item.id + ("_other" if item.sides[0].begins_with("left") != (at >= data.guards.size()) else "")

func next_stop(from: int, to: int) -> int:
	var n: int = data.guards.size()
	if from / n == to / n or from % n == to % n:
		return to
	return from / n * n + to % n

func settle(at: int) -> void:
	guard = at
	waiting = -1
	stood = Vector3.ZERO
	var n: int = data.guards.size()
	var still := load_move(at, at / n * n + (at + 1) % n)
	move = {}
	put_down()
	you.carry = []
	you.pose(still, still.frames, 0.0)
	halt()

func put_down() -> void:
	you.skeleton.global_transform = Transform3D(facing(), stood) * data.rest

func facing() -> Basis:
	return Basis.from_scale(Vector3(-1 if lefty else 1, 1, 1)) * Basis(Vector3.UP, FACING)

func change_to(to: int) -> void:
	if move.is_empty():
		if to != guard:
			begin(guard, to)
	elif to == move.target:
		waiting = -1
		heading = 1
		if along < 1.0:
			play(true)
	elif along >= 1.0:
		begin(move.target, to)
	elif along <= 0.0 and to == move.origin:
		settle_here(to)
	elif along <= 0.0:
		begin(move.origin, to)
	else:
		waiting = to
		heading = -1 if to == move.origin or along < 0.5 and (next_stop(move.origin, to) == to or next_stop(move.target, to) != to) else 1
		play(true)

func begin(from: int, to: int) -> void:
	var stepped := Vector3.ZERO
	if not move.is_empty() and from == move.target:
		stepped = move.shift
		stood += facing() * stepped
	var last := to
	to = next_stop(from, last)
	guard = to
	waiting = -1 if to == last else last
	heading = 1
	move = load_move(from, to)
	move.origin = from
	move.target = to
	you.carry_into(move, data.rest.basis.inverse() * stepped)
	put_down()
	pan_from = focus
	you.pose(move, move.frames, move.frames - 1)
	pan_to = aim()
	timeline.marks = PackedFloat32Array()
	timeline.visible = true
	timeline.queue_redraw()
	slow.visible = true
	walk(0.0)
	play(true)
	tempo = rate * CHANGE_PACE

func frame_move() -> void:
	you.pose(move, move.frames, 0.0, 1.0)
	pan_from = aim()
	you.pose(move, move.frames, move.frames - 1)
	pan_to = aim()

func walk(u: float) -> void:
	along = clampf(u, 0.0, 1.0)
	you.pose(move, move.frames, along * (move.frames - 1), 1.0 - smoothstep(0.0, 0.35, along))
	timeline.show_at(along)

func step_change(delta: float) -> void:
	if move.is_empty() or not playing or scrubbing:
		return
	var pace := rate * CHANGE_PACE * (HURRY if waiting >= 0 else 1.0)
	tempo = move_toward(tempo, heading * pace, TURNAROUND * delta)
	walk(along + tempo * delta / move.length)
	if heading > 0 and along >= 1.0 or heading < 0 and along <= 0.0:
		var here: int = move.target if heading > 0 else move.origin
		if waiting == here:
			settle_here(here)
		elif waiting >= 0:
			begin(here, waiting)
		else:
			halt()

func settle_here(at: int) -> void:
	guard = at
	waiting = -1
	move = {}
	halt()
	timeline.visible = false
	slow.visible = false

func reach() -> float:
	return clampf(maxf(you.on_blade(0.0).y, you.on_blade(-0.25).y) - 1.55, 0.0, 0.6)

func pair() -> Array:
	return bout.men() if mode == "duel" else [you, them]

func room_needed() -> float:
	if mode == "guards":
		return 1.0 + reach() * 0.42
	var men := pair()
	var across: Vector3 = men[1].centre() - men[0].centre()
	across.y = 0
	var turned := Basis(Vector3.UP, yaw + line)
	var wide := absf(across.dot(turned.x)) / 2.0 + 0.56
	var deep := absf(across.dot(turned.z)) / 2.0
	return maxf(1.0, (wide / (tan(deg_to_rad(view.fov / 2.0)) * 0.462) + deep) / view.far)

func aim() -> Vector3:
	var at: Vector3
	if mode == "guards":
		at = you.centre()
		var tip := you.on_blade(0.95) - at
		at += Vector3(tip.x, 0, tip.z) * 0.18
	else:
		at = pair()[1].centre().lerp(pair()[0].centre(), bout.lead(lefty) if mode == "duel" else 0.5)
	at.y = view.high + (reach() * 0.36 if mode == "guards" else 0.0)
	return at

func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	if mode == "guards":
		step_change(delta)
	elif mode == "duel":
		bout.step(delta)
	else:
		advance(delta)
	you.draw_trail(delta)
	if them.visible:
		them.draw_trail(delta)
	move_camera(delta)

func advance(delta: float) -> void:
	if not playing or scrubbing:
		return
	if clock >= cut.length:
		waited += delta
		if waited > REST_AT_END:
			waited = 0.0
			you.clear_trail()
			them.clear_trail()
			seek(0.0)
			fit = room_needed()
			focus = aim()
		return
	var near := 1.0
	for h in cut.hits:
		near = minf(near, smoothstep(0.03, 0.2, absf(clock - h[0])))
	seek(clock + delta * rate * lerpf(0.3, 1.0, near))

func move_camera(delta: float) -> void:
	if touches.is_empty() and spin.length() > 0.001:
		yaw -= spin.x * delta
		pitch = clampf(pitch + spin.y * delta, -0.08, 1.45)
		spin *= exp(-5.0 * delta)
	if mode != "guards":
		focus = focus.lerp(aim(), 1.0 - exp(-7.0 * delta))
	elif not move.is_empty():
		focus = pan_from.lerp(pan_to, smoothstep(0.0, 1.0, along))
	fit = lerpf(fit, room_needed(), 1.0 - exp(-7.0 * delta))
	var arm := Basis(Vector3.UP, yaw + line) * Basis(Vector3.RIGHT, -pitch) * Vector3(0, 0, far * fit)
	var eye := focus + arm
	eye.y = maxf(eye.y, 0.12)
	if not camera.global_position.is_equal_approx(eye):
		camera.look_at_from_position(eye, focus, Vector3.UP if pitch < 1.4 else -Vector3(arm.x, 0, arm.z).normalized())
		fill.light_energy = remap(camera.basis.z.dot(sun.basis.z), -0.75, 0.85, 0.85, 0.12)
		slab_node.position = Vector3(focus.x, 0, focus.z)
		ground.set_shader_parameter("pool", Vector2(focus.x, focus.z))
		air.fog_depth_begin = far * fit + 0.3
		air.fog_depth_end = far * fit + 7.8

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		if event.pressed:
			touches[event.index] = event.position
			spin = Vector2.ZERO
			if event.double_tap:
				look(view)
		else:
			touches.erase(event.index)
	elif event is InputEventScreenDrag and touches.has(event.index):
		if touches.size() == 1:
			yaw -= event.relative.x * 0.009
			pitch = clampf(pitch + event.relative.y * 0.007, -0.08, 1.45)
			spin = event.velocity * Vector2(0.004, 0.003)
		elif touches.size() == 2:
			var other: Vector2 = touches[touches.keys().filter(func(k: int) -> bool: return k != event.index)[0]]
			var before: float = touches[event.index].distance_to(other)
			var after: float = event.position.distance_to(other)
			far = clampf(far * before / maxf(after, 1.0), 1.6, 8.5)
			spin = Vector2.ZERO
		touches[event.index] = event.position
