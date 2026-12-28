extends Node3D

const FACING := deg_to_rad(-45.0)
const SCHOOLS := ["meyer", "danzig", "messer"]
const GUARD_VIEW := {"yaw": 0.0, "left": 0.0, "pitch": 0.1, "far": 5.3, "fov": 40.0, "high": 0.5}
const DANZIG_VIEW := {"yaw": 0.0, "left": 0.0, "pitch": 0.1, "far": 5.6, "fov": 40.0, "high": 0.66}
const MESSER_VIEW := {"yaw": 0.0, "left": 0.0, "pitch": 0.1, "far": 5.2, "fov": 40.0, "high": 0.56}
const TURN := {"OchsRDL": 0.42}
const CUT_VIEW := {"yaw": -0.64, "left": -0.3, "pitch": 0.11, "far": 4.55, "fov": 49.0, "high": 0.92}
const DUEL_VIEW := {"yaw": -0.98, "left": -0.98, "pitch": 0.14, "far": 5.2, "fov": 49.0, "high": 0.38}
const SPAR_VIEW := {"yaw": -0.3, "left": -0.3, "pitch": 0.13, "far": 5.0, "fov": 49.0, "high": 0.5}
const STEP_VIEW := {"yaw": -0.5, "left": 0.5, "pitch": 0.5, "far": 5.9, "fov": 40.0, "high": 0.5}
const REST_AT_END := 0.8
const STEP_PAUSE := 0.35
const CHANGE_PACE := 1.2
const HURRY := 1.5
const TURNAROUND := 7.0
const DRILLS := {"drill": ["oberhau", "thrust", "back"], "five": ["zornhau", "krumphau", "zwerchhau", "schielhau", "scheitelhau"], "openings": ["zwerch_low", "zwerchhau", "zwerchhau", "zwerch_low"], "messer_drill": ["zornhau", "thrust", "back"], "six": ["zornhau", "wecker", "entrusthau", "zwinger", "geferhau", "wincker"]}
const AHEAD := 6
const ACTS := {
	"drill": {"name": "Drill", "en": ""},
	"five": {"name": "Five cuts", "en": ""},
	"openings": {"name": "Four openings", "en": ""},
	"messer_drill": {"name": "Drill", "en": ""},
	"six": {"name": "Six cuts", "en": ""},
	"thrust": {"name": "Thrust", "en": "Into the long point"},
	"back": {"name": "Step back", "en": "The withdrawal, or Abzug"},
	"oberhau": {"name": "Oberhau", "en": "High cut"},
	"zornhau": {"name": "Zornhau", "en": "Wrath cut"},
	"mittelhau": {"name": "Mittelhau", "en": "Middle cut"},
	"unterhau": {"name": "Unterhau", "en": "Cut from below"},
	"zwerchhau": {"name": "Zwerchhau", "en": "Thwart cut"},
	"krumphau": {"name": "Krumphau", "en": "Crooked cut"},
	"schielhau": {"name": "Schielhau", "en": "Squinting cut"},
	"scheitelhau": {"name": "Scheitelhau", "en": "Parting cut"},
	"zwerch_low": {"name": "Low Zwerch", "en": "Thwart cut to the hip"},
	"fehler": {"name": "Fehler", "en": "The feint"},
	"verkehrer": {"name": "Verkehrer", "en": "Half cut, hand turned"},
	"krone": {"name": "Krone", "en": "The crown, a parry"},
	"slice_over": {"name": "Upper slice", "en": "Edge on the arms"},
	"slice_under": {"name": "Lower slice", "en": "Edge under the hands"},
	"press": {"name": "Händedrücken", "en": "Pressing the hands"},
	"wecker": {"name": "Wecker", "en": "Waker — offline leap right"},
	"entrusthau": {"name": "Entrüsthau", "en": "Disarming cut — offline leap left"},
	"zwinger": {"name": "Zwinger", "en": "Constrainer — short edge over blade"},
	"geferhau": {"name": "Geférhau", "en": "Endangering cut from Watchtower"},
	"wincker": {"name": "Wincker", "en": "Waver — winding cross-cut"},
	"umschlagen": {"name": "Umschlagen", "en": "Short-edge snap to the face"},
	"schnitt": {"name": "Vier Schnitte", "en": "Close-range slice across arms"},
	"fehlen": {"name": "Fehlen", "en": "Feint high and drop low"},
	"durchwechseln": {"name": "Durchwechseln", "en": "Change through under the blade"},
	"abnehmen": {"name": "Abnehmen", "en": "Take off from a hard bind"},
	"halbmesser": {"name": "Halbmesser", "en": "Armed-hand thrust (fol. 140r)"},
}
const ROWS := {
	"meyer": ["drill", "thrust", "back", "oberhau", "zornhau", "mittelhau", "unterhau", "zwerchhau", "krumphau", "schielhau"],
	"danzig": ["five", "openings", "thrust", "oberhau", "zornhau", "krumphau", "zwerchhau", "zwerch_low", "schielhau", "scheitelhau", "fehler", "verkehrer", "krone", "slice_over", "slice_under", "press"],
	"messer": ["messer_drill", "six", "thrust", "back", "oberhau", "unterhau", "mittelhau", "zornhau", "wecker", "entrusthau", "zwinger", "geferhau", "wincker", "umschlagen", "schnitt", "fehlen", "durchwechseln", "abnehmen", "halbmesser"],
}
const OURS := ["zornhau_other", "schielhau_other", "scheitelhau_other", "fehler_other", "verkehrer_other", "krone_other"]
const STRIDES := {"pass": "with a passing step", "gather": "with a gathering step"}
const STEPS := [
	{"id": "pass", "coin": "Passing", "name": "Passing step", "en": "The back foot goes past the front foot"},
	{"id": "pass_back", "coin": "Passing back", "name": "Passing back", "en": "The front foot goes behind the back foot"},
	{"id": "gather", "coin": "Gathering", "name": "Gathering step", "en": "The back foot closes up, then the front foot goes"},
	{"id": "gather_back", "coin": "Gathering back", "name": "Gathering back", "en": "The front foot closes up, then the back foot goes"},
	{"id": "advance", "coin": "Advance", "name": "Advance", "en": "The front foot goes first, the back foot follows"},
	{"id": "retreat", "coin": "Retreat", "name": "Retreat", "en": "The back foot goes first, the front foot follows"},
	{"id": "slope", "coin": "Slope", "name": "Slope step", "en": "A passing step off the line"},
	{"id": "triangle", "coin": "Triangle", "name": "Triangle step", "en": "The back foot goes behind the front foot"},
	{"id": "triangle2", "coin": "Double triangle", "name": "Double triangle", "en": "Three steps around the opponent"},
	{"id": "broken", "coin": "Broken", "name": "Broken step", "en": "Begin a passing step, then take it back"},
]
const APPLE_FONTS := ["/System/Library/Fonts/CoreUI/SFUI.ttf", "/System/Library/Fonts/Core/SFUI.ttf", "/System/Library/Fonts/SFUI.ttf", "/System/Library/Fonts/SFNS.ttf"]

var data: Dictionary
var exchanges: Dictionary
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
var schools := PanelContainer.new()
var school_tabs: Array[Button] = []
var hand := Button.new()
var wardrobe := Button.new()
var looks := Looks.new()
var cover := TextureRect.new()
var bout := Bout.new()
var spar := Spar.new()
var acts := Acts.new()
var prints := Prints.new()
var shade := TextureRect.new()

var mode := "guards"
var guard := 2
var tab := 1
var lefty := false
var flipped := false
var school := "meyer"
var move := {}
var along := 0.0
var heading := 1
var tempo := 0.0
var waiting := -1
var stood := Transform3D.IDENTITY
var spots := {}
var pending: Array[String] = []
var pan_from := Vector3.ZERO
var guard_dial := {"meyer": 2.0, "danzig": 0.0, "messer": 0.0}
var cut_dial := {"meyer": 2.0, "danzig": 0.0, "messer": 0.0}
var step_dial := 0.0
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
var turn := 0.0
var turn_speed := 0.0
var fit := 1.0
var aside := 0.0
var focus := Vector3(0, 0.82, 0)
var touches := {}
var spin := Vector2.ZERO
var last_tap := 0.0

func _ready() -> void:
	data = load_file("res://data/stage.dat")
	exchanges = load_file("res://data/cuts.dat")
	cut_list = exchanges.meyer
	data.meyer = data.guards
	learn()
	build_room()
	add_child(prints)
	you = Fencer.new()
	add_child(you)
	you.setup(Color("e0a873"), Color("b9824f"), Color(1.0, 0.8, 0.36, 0.62))
	them = Fencer.new()
	add_child(them)
	them.setup(Color("6d8ba3"), Color("4d6a82"), Color(0.56, 0.78, 1.0, 0.4))
	build_controls()
	if get_tree().current_scene == self:
		looks.recall()
	dress()
	enter("guards")
	Input.vibrate_handheld(1, 0.0)
	if OS.get_environment("STAGE_BENCH") != "":
		add_child(load("res://bench.gd").new())

func learn() -> void:
	var key := school if mode == "guards" and data.has(school) else "meyer"
	data.guards = data[key]
	cut_list = exchanges.get(school, [])
	spots.clear()
	for i in data.guards.size() * 2:
		var id := called(i)
		if not spots.has(id):
			spots[id] = i
	var w := "messer" if school == "messer" and (mode == "guards" or mode == "cuts") else "feder"
	if you != null:
		you.set_weapon(w)
	if them != null:
		them.set_weapon(w)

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
	slab.layers = 2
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
	side_tabs = make_pair(screen, sides, medium, 64, ["Left", "Right"], take_side)
	school_tabs = make_pair(screen, schools, medium, 64, ["Meyer", "RDL", "Messer"], func(i: int) -> void: take_school(SCHOOLS[i]))
	add_child(bout)
	bout.build(screen, plain, strong)
	bout.open(false)
	bout.said.connect(func(head: String, below: String) -> void: title.text = head; subtitle.text = below)
	add_child(spar)
	spar.build(screen, plain, strong, ACTS, data.guards)
	spar.open(false)
	spar.said.connect(func(head: String, below: String) -> void: title.text = head; subtitle.text = below)
	sides.position = Vector2(20, top + 76)
	schools.position = Vector2(164, top + 76)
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
	wardrobe.text = "Outfit"
	wardrobe.focus_mode = Control.FOCUS_NONE
	wardrobe.add_theme_font_override("font", medium)
	wardrobe.add_theme_font_size_override("font_size", 14)
	wardrobe.pressed.connect(open_wardrobe)
	screen.add_child(wardrobe)
	pin(wardrobe, 1.0, Rect2(-126, top + 126, 106, 44))
	wardrobe.anchor_top = 0.0
	wardrobe.anchor_bottom = 0.0
	skin_button(wardrobe, false, 22, true)
	timeline.scrubbed.connect(scrub)
	timeline.grabbed.connect(func(on: bool) -> void: scrubbing = on)
	acts.font = medium
	fill_acts()
	acts.called.connect(perform)
	place_control(screen, acts, Rect2(0, -290, 0, 46), true)
	place_control(screen, timeline, Rect2(0, -244, 0, 40), true)
	dial.font = medium
	dial.chosen.connect(on_chosen)
	dial.pressed_current.connect(on_coin)
	place_control(screen, dial, Rect2(0, -196, 0, 100), true)
	var pill := PanelContainer.new()
	pill.add_theme_stylebox_override("panel", rounded(Color(1, 1, 1, 0.13), 26, 4))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 0)
	pill.add_child(row)
	for caption in ["Guards", "Cuts", "Steps", "Duel", "Spar"]:
		var tab := make_tab(medium, 14, Vector2(56, 44))
		tab.text = caption
		tab.pressed.connect(enter.bind(caption.to_lower()))
		row.add_child(tab)
		tabs.append(tab)
	screen.add_child(pill)
	pin(pill, 0.0, Rect2(16, -80, 288, 52))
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
	screen.add_child(looks.build(self, medium, strong))
	looks.changed.connect(func(_side: int) -> void: dress())
	looks.turned_to.connect(func(_side: int) -> void: dress())
	looks.closed.connect(close_wardrobe)
	screen.add_child(cover)
	cover.set_anchors_preset(Control.PRESET_FULL_RECT)

func open_wardrobe() -> void:
	looks.open()

func close_wardrobe() -> void:
	dress()

func dress() -> void:
	var shown: int = looks.side if looks.visible and alone() else 0
	put_on(you, looks.looks[shown])
	put_on(them, looks.looks[1])
	put_on(bout.play.a, looks.looks[0])
	put_on(bout.play.b, looks.looks[1])
	for i in spar.ring.men.size():
		put_on(spar.ring.men[i], looks.looks[i])
	spar.name_them(looks.names(), looks.inks())

func put_on(man: Fencer, look: Dictionary) -> void:
	if man.look != look:
		man.look = look.duplicate()
		Person.wear(man, look)

func make_pair(screen: Control, box: PanelContainer, font: Font, wide: float, captions: Array, chosen: Callable) -> Array[Button]:
	var out: Array[Button] = []
	box.add_theme_stylebox_override("panel", rounded(Color(1, 1, 1, 0.13), 22, 3))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 0)
	box.add_child(row)
	for i in captions.size():
		var tab := make_tab(font, 14, Vector2(wide, 38))
		tab.text = captions[i]
		tab.pressed.connect(chosen.bind(i))
		row.add_child(tab)
		out.append(tab)
	screen.add_child(box)
	return out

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
	for state in ["normal", "hover", "pressed", "hover_pressed", "disabled"]:
		button.add_theme_stylebox_override(state, rounded(fill, radius, 0))
	var ink := Color("14222a") if on and glass else Color(1, 1, 1, 1.0 if on else 0.84)
	for state in ["font_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color", "font_disabled_color"]:
		button.add_theme_color_override(state, ink)

func alone() -> bool:
	return mode == "guards" or mode == "steps"

func shelf() -> Array:
	return {"guards": data.guards, "cuts": cut_list, "steps": STEPS}[mode]

func enter(to: String) -> void:
	if not dial.coins.is_empty():
		if mode == "guards":
			guard_dial[school] = dial.goal
		elif mode == "cuts":
			cut_dial[school] = dial.goal
		elif mode == "steps":
			step_dial = dial.goal
	mode = to
	learn()
	var guards := mode == "guards"
	var duel := mode == "duel" or mode == "spar"
	for i in tabs.size():
		skin_button(tabs[i], ["guards", "cuts", "steps", "duel", "spar"][i] == mode, 22, false)
	you.visible = not duel
	you.only_cuts = guards
	them.visible = mode == "cuts"
	you.clear_trail()
	them.clear_trail()
	prints.clear()
	if bout.visible or mode == "duel":
		bout.open(mode == "duel")
		bout.mirror(lefty)
	if spar.visible or mode == "spar":
		spar.mirror(lefty)
		spar.open(mode == "spar")
		dress()
	dial.visible = not duel
	timeline.visible = mode == "cuts" or mode == "steps"
	slow.visible = timeline.visible or mode == "spar"
	sides.visible = guards or mode == "cuts"
	schools.visible = guards or mode == "cuts"
	acts.visible = guards
	shade.offset_top = -390 if guards else -330
	if duel:
		halt()
		look(DUEL_VIEW if mode == "duel" else SPAR_VIEW)
		line = 0.0 if mode == "duel" else spar.across()
		focus = aim()
		fit = room_needed()
		return
	var names := PackedStringArray()
	for item in shelf():
		names.append(item.get("coin", item.name))
	dial.flipped = alone() and lefty
	dial.show_play = false
	dial.fill(faces(), names, {"guards": guard_dial[school], "cuts": cut_dial[school], "steps": step_dial}[mode])
	var gview := DANZIG_VIEW if school == "danzig" else (MESSER_VIEW if school == "messer" else GUARD_VIEW)
	look({"guards": gview, "cuts": CUT_VIEW, "steps": STEP_VIEW}[mode])
	if mode == "cuts":
		if cut_list.is_empty():
			halt()
			title.text = "No plays baked"
			subtitle.text = "Run bake/bake.sh with Messer plays"
			entitle({"name": title.text, "en": subtitle.text, "both": false})
		else:
			open_cut(dial.index())
	else:
		line = 0.0
		entitle(shelf()[dial.index()])
		if guards:
			settle(place(dial.index()))
		else:
			open_step(dial.index())
	focus = aim()
	fit = room_needed()

func faces() -> Array[Texture2D]:
	var out: Array[Texture2D] = []
	for item in shelf():
		var file := "s-%s" % item.id
		if mode == "guards":
			file = "t-%s" % called(place(out.size()))
		elif mode == "cuts":
			file = "c-%s%s" % [take(item), "_lefty" if lefty else ""]
		out.append(load("res://tex/%s.png" % file))
	return out

func place(i: int) -> int:
	return i + (data.guards.size() if on_left() else 0)

func on_left() -> bool:
	return (tab == 0) != lefty

func take(item: Dictionary) -> String:
	return item.id + ("_other" if item.both and on_left() != item.left else "")

func look(to: Dictionary) -> void:
	view = to
	fit = 1.0
	yaw = to.left if lefty and mode != "cuts" else to.yaw
	flipped = false
	pitch = to.pitch
	far = to.far
	camera.fov = to.fov
	spin = Vector2.ZERO

func entitle(item: Dictionary) -> void:
	title.text = item.name
	subtitle.text = words(item, on_left()) + (", " + item.get("turned", "the film mirrored") if mode == "cuts" and take(item) != item.id else "")
	for i in 2:
		skin_button(side_tabs[i], i == tab, 19, false)
		side_tabs[i].disabled = not item.get("both", true)
	for i in school_tabs.size():
		var s: String = SCHOOLS[i]
		skin_button(school_tabs[i], s == school, 19, false)
		school_tabs[i].disabled = not data.has(s) if mode == "guards" else not exchanges.has(s)
	sides.modulate.a = 1.0 if item.get("both", true) else 0.4

func words(item: Dictionary, on_left: bool) -> String:
	return item.ens[0 if on_left else 1] if item.has("ens") else item.en

func take_side(i: int) -> void:
	if i == tab:
		return
	if mode == "guards" and not data.guards[int(dial.goal)].get("both", true):
		return
	tab = i
	dial.swap(faces())
	if mode == "cuts":
		open_cut(int(dial.goal))
		return
	entitle(data.guards[int(dial.goal)])
	change_to(place(int(dial.goal)))

func take_school(to: String) -> void:
	if to == school:
		return
	if mode == "guards" and not data.has(to):
		return
	if mode == "cuts" and not exchanges.has(to):
		return
	dissolve()
	var here: String = shelf()[int(dial.goal)].name if not shelf().is_empty() else ""
	var kept: Dictionary = guard_dial if mode == "guards" else cut_dial
	var others: Array = data[to] if mode == "guards" else exchanges[to]
	kept[school] = dial.goal
	school = to
	for i in others.size():
		if others[i].name == here and (others.is_empty() or others[int(kept[to])].name != here):
			kept[to] = float(i)
	you.clear_trail()
	fill_acts()
	dial.coins.clear()
	enter(mode)

func fill_acts() -> void:
	acts.fill(ROWS[school], ROWS[school].map(func(act: String) -> String: return ACTS[act].name), DRILLS.keys())

func known() -> Dictionary:
	return data.messer_acts if school == "messer" else (data.danzig_acts if school == "danzig" else data.acts)

func dissolve() -> void:
	cover.texture = ImageTexture.create_from_image(get_viewport().get_texture().get_image())
	cover.modulate.a = 1.0
	cover.visible = true
	var fade := create_tween()
	fade.tween_property(cover, "modulate:a", 0.0, 0.3)
	fade.tween_callback(cover.hide)

func change_hands() -> void:
	dissolve()
	lefty = not lefty
	skin_button(hand, lefty, 22, true)
	if arena():
		arena().mirror(lefty)
		focus = aim()
		return
	you.clear_trail()
	them.clear_trail()
	dial.coins = faces()
	dial.flipped = alone() and lefty
	dial.queue_redraw()
	entitle(shelf()[dial.index()])
	if mode == "cuts":
		var at := clock
		load_cut(dial.index())
		seek(at)
	else:
		yaw = -yaw
		if mode == "steps":
			open_step(dial.index())
		else:
			settle(place(dial.index()))
			timeline.visible = false
			slow.visible = false
		fit = room_needed()
	focus = aim()

func level(v: Vector3) -> Vector3:
	return Vector3(v.x, 0, v.z)

func load_cut(i: int) -> void:
	cut = load_file("res://data/%s.dat" % take(cut_list[i]))
	var from_left: bool = cut_list[i].both and (tab == 0) != cut_list[i].left or not cut_list[i].both and lefty
	if from_left != flipped:
		flipped = from_left
		yaw += (view.left - view.yaw) * (1 if flipped else -1)
	stand_pair()

func open_cut(i: int) -> void:
	load_cut(i)
	entitle(cut_list[i])
	var ticks := PackedFloat32Array()
	for h in cut.hits:
		ticks.append(h[0] / cut.length)
	timeline.marks = ticks
	timeline.queue_redraw()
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
	seek(cut.hits[0][0] if not cut.hits.is_empty() else cut.length * 0.5)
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
		pending.clear()
		play(false)
		walk(u)

func on_chosen(i: int) -> void:
	if mode == "guards":
		entitle(data.guards[i])
		change_to(place(i))
	elif mode == "steps":
		entitle(STEPS[i])
		dissolve()
		open_step(i)
	else:
		entitle(cut_list[i])
		if i != cut_dial[school]:
			cut_dial[school] = i
			open_cut(i)

func on_coin() -> void:
	if mode == "cuts":
		if not playing and clock >= cut.length:
			seek(0.0)
		play(not playing)
	elif not move.is_empty() and waiting < 0:
		if along >= 1.0 and mode == "guards":
			you.clear_trail()
			walk(0.0)
			play(true)
		else:
			play(not playing)

func load_move(from: int, to: int) -> Dictionary:
	return load_file("res://data/moves/%s-%s.dat" % [called(from), called(to)])

func called(at: int) -> String:
	var n: int = data.guards.size()
	var item: Dictionary = data.guards[at % n]
	if item.has("ids"):
		return item.ids[1 if at >= n else 0]
	return item.id + ("_other" if item.sides[0].begins_with("left") != (at >= n) else "")

func next_stop(from: int, to: int) -> int:
	var n: int = data.guards.size()
	if school != "meyer" or from / n == to / n or from % n == to % n:
		return to
	return from / n * n + to % n

func settle(at: int) -> void:
	guard = at
	waiting = -1
	pending.clear()
	stood = Transform3D.IDENTITY
	var n: int = data.guards.size()
	var other := at / n * n + (at + 1) % n
	if called(other) == called(at):
		other = (at + 1) % n
	var still := load_move(at, other)
	move = {}
	turn = turn_wanted()
	turn_speed = 0.0
	put_down(Transform3D.IDENTITY)
	you.carry = []
	you.pose(still, still.frames, 0.0)
	halt()

func put_down(base: Transform3D) -> void:
	you.skeleton.global_transform = Transform3D(facing(), Vector3.ZERO) * stood * base * data.rest

func facing() -> Basis:
	return Basis.from_scale(Vector3(-1 if lefty else 1, 1, 1)) * Basis(Vector3.UP, FACING)

func way(from: int, to: int) -> PackedStringArray:
	var by := next_stop(from, to)
	var out := PackedStringArray(["%s-%s" % [standing(), called(by)]])
	if by != to:
		out.append("%s-%s" % [called(by), called(to)])
	return out

func standing() -> String:
	if move.is_empty():
		return called(guard)
	return called(move.origin) if move.chain.links.is_empty() else move.chain.links[-1].track.to

func now() -> float:
	return along * move.length

func change_to(to: int) -> void:
	pending.clear()
	if move.is_empty():
		if called(to) != called(guard):
			begin(guard, to)
		else:
			guard = to
	elif move.chain.acting() and along > 0.0 and along < 1.0:
		divert(to)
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

func divert(to: int) -> void:
	var t := now()
	move.chain.keep(move.chain.link_at(t))
	measure(t)
	if to != move.target:
		for id in way(move.target, to):
			append(id)
	arrive()

func busy() -> bool:
	return not move.is_empty() and move.chain.links.size() - move.chain.link_at(now()) > AHEAD

func perform(act: String, sure := false) -> void:
	if DRILLS.has(act):
		if not busy():
			for one: String in DRILLS[act]:
				perform(one, true)
		return
	if not move.is_empty() and waiting >= 0:
		pending.append(act)
		return
	if move.is_empty() or along >= 1.0 or along <= 0.0 and not playing:
		open_chain(guard if move.is_empty() else (move.target if along >= 1.0 else move.origin))
		tempo = rate * CHANGE_PACE
	elif busy() and not sure:
		return
	var ids: Array = known()[act][standing()]
	for i in ids.size():
		append(ids[i], act, i < ids.size() - 1)
	arrive()

func arrive() -> void:
	guard = move.target
	var n: int = data.guards.size()
	var side := 0 if (guard >= n) != lefty else 1
	if side != tab:
		tab = side
		dial.swap(faces())
	dial.slide_to(guard % n)
	entitle(data.guards[guard % n])
	show_line()
	walk(along)
	play(true)

func open_chain(from: int) -> void:
	var stepped := Vector3.ZERO
	if not move.is_empty() and along >= 1.0:
		stepped = move.chain.links[-1].track.shift
		stood = stood * move.chain.whole
	waiting = -1
	heading = 1
	pan_from = focus
	move = {"chain": Chain.new(), "origin": from, "target": from, "length": 0.0, "stepped": stepped}
	along = 0.0

func append(id: String, act := "", lead := false, pause := 0.0) -> void:
	var chain: Chain = move.chain
	var track := load_file("res://data/moves/%s.dat" % id)
	var t := now()
	var over := -pause
	if chain.links.is_empty():
		you.carry_into(track, data.rest.basis.inverse() * move.stepped)
		move.merge({"from": track.from, "to": track.to, "via": track.via})
	elif pause == 0.0:
		over = clampf(data.tight.get("%s>%s" % [chain.links[-1].id, id], 0.0), 0.0, maxf(chain.length - t - 0.02, 0.0))
	var before := chain.pan(INF)
	chain.add(id, track, over, act, lead, t)
	measure(t)
	put_down(chain.pose(you, chain.length, data.rest))
	var link := chain.links[-1]
	link.pan = aim() - pan_from - before
	if act != "" and not lead:
		survey(link)

func survey(link: Dictionary) -> void:
	var out := Vector3.ZERO
	link.seen = []
	for k in 12:
		var t: float = lerpf(link.start, link.end, (k + 1) / 12.0)
		put_down(move.chain.pose(you, t, data.rest))
		var from := level(you.centre())
		var tip := you.on_blade(0.72 if you.one_hand else 0.96)
		link.seen.append([t, tip, from])
		if level(tip - from).length() > out.length():
			out = level(tip - from)
	link.lean = out * 0.24

func measure(t: float) -> void:
	move.length = move.chain.length
	move.target = spots[move.chain.links[-1].track.to]
	along = t / move.length

func show_line() -> void:
	timeline.marks = move.chain.hits()
	timeline.visible = true
	timeline.queue_redraw()
	slow.visible = true

func begin(from: int, to: int) -> void:
	open_chain(from)
	guard = next_stop(from, to)
	append(way(from, to)[0])
	waiting = -1 if guard == to else to
	show_line()
	walk(0.0)
	play(true)
	tempo = rate * CHANGE_PACE

func open_step(i: int) -> void:
	step_dial = i
	move = {}
	stood = Transform3D.IDENTITY
	prints.clear()
	you.clear_trail()
	you.carry = []
	var first := load_file("res://data/moves/%s.dat" % data.steps[STEPS[i].id][0])
	put_down(Transform3D.IDENTITY)
	you.pose(first, first.frames, 0.0)
	focus = aim()
	lay_step()
	fit = room_needed()

func lay_step() -> void:
	if not move.is_empty():
		prints.shift(move.length)
	open_chain(guard)
	for id: String in data.steps[STEPS[int(step_dial)].id]:
		append(id, "", false, STEP_PAUSE)
	you.carry = []
	prints.lay(move.chain, Transform3D(facing(), Vector3.ZERO) * stood)
	show_line()
	walk(0.0)
	play(true)
	tempo = rate * CHANGE_PACE

func walk(u: float) -> void:
	along = clampf(u, 0.0, 1.0)
	var t := now()
	put_down(move.chain.pose(you, t, data.rest, 1.0 - smoothstep(0.0, 0.35 * move.chain.links[0].track.length, t)))
	timeline.show_at(along)
	if mode == "steps":
		prints.show_at(t, move.chain.link_at(t))
	elif move.chain.acting():
		announce(move.chain.links[move.chain.link_at(t)] if along < 1.0 else {})

func announce(link: Dictionary) -> void:
	if link.is_empty() or link.lead or link.act == "":
		var at: int = spots[link.track.to] if not link.is_empty() else move.target
		var item: Dictionary = data.guards[at % data.guards.size()]
		title.text = item.name
		subtitle.text = words(item, at >= data.guards.size())
	else:
		title.text = ACTS[link.act].name
		subtitle.text = ACTS[link.act].en + (", " + STRIDES[link.track.step] if STRIDES.has(link.track.step) and link.act != "back" else "") + (", ours from the left" if link.id in OURS else "")

func show_acts() -> void:
	var here := standing()
	var ready: Array = known().keys().filter(func(act: String) -> bool: return known()[act][here].size() == 1)
	var on := ""
	var later := pending.duplicate()
	if not move.is_empty() and move.chain.acting() and along < 1.0:
		var i: int = move.chain.link_at(now())
		on = move.chain.links[i].act
		for link in move.chain.links.slice(i + 1):
			if link.act != "" and not link.lead:
				later.append(link.act)
	acts.show_state(ready, on, later)

func step_change(delta: float) -> void:
	if move.is_empty() or not playing or scrubbing:
		return
	var pace := rate * CHANGE_PACE * (HURRY if waiting >= 0 else 1.0)
	tempo = move_toward(tempo, heading * pace, TURNAROUND * delta)
	var before := now()
	walk(along + tempo * delta / move.length)
	if mode == "guards" and move.chain.lands(before, now()):
		Input.vibrate_handheld(35, 0.9)
	if heading > 0 and along >= 1.0 or heading < 0 and along <= 0.0:
		if mode == "steps":
			lay_step()
			return
		var here: int = move.target if heading > 0 else move.origin
		if waiting == here:
			settle_here(here)
		elif waiting >= 0:
			begin(here, waiting)
		else:
			halt()
		if waiting < 0:
			var acts_now := pending.duplicate()
			pending.clear()
			for act: String in acts_now:
				perform(act)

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
	return arena().men() if arena() else [you, them]

func arena() -> Node3D:
	return {"duel": bout, "spar": spar}.get(mode)

func room_needed() -> float:
	if alone():
		return maxf(1.0 + reach() * 0.42, stretch())
	var men := pair()
	var across: Vector3 = men[1].centre() - men[0].centre()
	across.y = 0
	var turned := Basis(Vector3.UP, yaw + line)
	var wide := absf(across.dot(turned.x)) / 2.0 + (0.56 if mode != "spar" else 0.7)
	var deep := absf(across.dot(turned.z)) / 2.0
	return maxf(1.0, (wide / (tan(deg_to_rad(view.fov / 2.0)) * 0.462) + deep) / view.far)

func stretch() -> float:
	if move.is_empty() or not move.chain.acting():
		return 1.0
	var turned := Basis(Vector3.UP, yaw)
	var out := 1.0
	var t := now()
	for link: Dictionary in move.chain.links:
		if not link.has("seen") or t > link.end - 0.35 or t < link.start - 0.6:
			continue
		for s: Array in link.seen:
			var at: Vector3 = pan_from + move.chain.pan(s[0]) + move.chain.lean(s[0])
			var tip: Vector3 = turned.inverse() * (s[1] - at)
			var body: Vector3 = turned.inverse() * (s[2] - at)
			var wide := maxf(absf(tip.x) + 0.06, absf(body.x) + 0.3)
			out = maxf(out, (wide / (tan(deg_to_rad(view.fov / 2.0)) * 0.462) + (tip.z if absf(tip.x) + 0.06 >= wide else body.z)) / view.far)
			out = maxf(out, (tip.y / (tan(deg_to_rad(view.fov / 2.0)) * 0.97) + tip.z) / view.far)
	return minf(out, 1.3)

func aim() -> Vector3:
	var at: Vector3
	if alone():
		at = you.centre()
		var tip := you.on_blade(0.72 if you.one_hand else 0.95) - at
		at += Vector3(tip.x, 0, tip.z) * 0.18
	else:
		at = pair()[1].centre().lerp(pair()[0].centre(), arena().lead(lefty) if arena() else 0.5)
	at.y = view.high + (reach() * 0.36 if alone() else 0.0)
	return at

func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	if alone():
		step_change(delta)
		if mode == "guards":
			if acts.visible:
				show_acts()
	elif mode == "duel":
		bout.step(delta)
	elif mode == "spar":
		spar.step(delta, rate)
		line = lerp_angle(line, spar.across(), 1.0 - exp(-2.5 * delta))
	else:
		advance(delta)
	you.draw_trail(delta, absf(tempo) / CHANGE_PACE if you.only_cuts and playing else 1.0)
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

func turn_wanted() -> float:
	if mode != "guards":
		return 0.0
	return TURN.get(move.get("to", called(guard)), 0.0) * (-1 if lefty else 1)

func move_camera(delta: float) -> void:
	var beat := minf(delta, 0.05)
	turn_speed += (12.0 * (turn_wanted() - turn) - 7.0 * turn_speed) * beat
	turn += turn_speed * beat
	if touches.is_empty() and spin.length() > 0.001:
		yaw -= spin.x * delta
		pitch = clampf(pitch + spin.y * delta, -0.08, 1.45)
		spin *= exp(-5.0 * delta)
	if not alone():
		focus = focus.lerp(aim(), 1.0 - exp(-7.0 * delta))
	elif not move.is_empty():
		focus = pan_from + move.chain.pan(now()) + move.chain.lean(now())
	fit = lerpf(fit, room_needed(), 1.0 - exp((-4.0 if mode == "guards" else -7.0) * delta))
	aside = lerpf(aside, 1.0 if looks.visible else 0.0, 1.0 - exp(-9.0 * delta))
	camera.v_offset = -0.1 * far * aside
	var back := far * fit * (1.0 + 0.28 * aside)
	var arm := Basis(Vector3.UP, yaw + line + turn) * Basis(Vector3.RIGHT, -pitch) * Vector3(0, 0, back)
	var eye := focus + arm
	eye.y = maxf(eye.y, 0.12)
	if not camera.global_position.is_equal_approx(eye):
		camera.look_at_from_position(eye, focus, Vector3.UP if pitch < 1.4 else -Vector3(arm.x, 0, arm.z).normalized())
		fill.light_energy = remap(camera.basis.z.dot(sun.basis.z), -0.75, 0.85, 0.85, 0.12)
		slab_node.position = Vector3(focus.x, 0, focus.z)
		ground.set_shader_parameter("pool", Vector2(focus.x, focus.z))
		air.fog_depth_begin = back + 0.3
		air.fog_depth_end = back + 7.8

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
