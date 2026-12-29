class_name Looks
extends Control

signal changed(side: int)
signal turned_to(side: int)
signal closed
signal handed

const SAVE := "user://looks.json"
const START := [{"who": "oscar", "outfit": "plain", "dye": 0}, {"who": "oscar", "outfit": "plain", "dye": 1}]
const HAND_SAVE := "user://hand.json"
const HANDS := ["Left", "Right"]
const SIDES := ["You", "Opponent"]
const PAPER := Color("1a2a31")

var looks := START.duplicate(true)
var side := 0
var lefty := false
var wheel_known := false
var tradition := ""
var kept := false
var is_open := false
var passing: Tween
var sheet := PanelContainer.new()
var sides: Array[Button] = []
var hands: Array[Button] = []
var done: Button
var people: Array[Button] = []
var outfits: Array[Button] = []
var dyes: Array[Button] = []
var stage: Node

func build(from: Node, medium: Font, strong: Font) -> Looks:
	stage = from
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	var box: StyleBoxFlat = stage.rounded(PAPER, 28, 0)
	box.content_margin_left = 16
	box.content_margin_right = 16
	box.content_margin_top = 14
	box.content_margin_bottom = 30
	box.corner_radius_bottom_left = 0
	box.corner_radius_bottom_right = 0
	sheet.add_theme_stylebox_override("panel", box)
	add_child(sheet)
	sheet.anchor_right = 1.0
	sheet.anchor_top = 1.0
	sheet.anchor_bottom = 1.0
	sheet.grow_vertical = Control.GROW_DIRECTION_BEGIN
	var rows := VBoxContainer.new()
	rows.add_theme_constant_override("separation", 12)
	sheet.add_child(rows)
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 4)
	rows.add_child(top)
	var heading := make_label(strong, "Settings", 20)
	top.add_child(heading)
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	gap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top.add_child(gap)
	done = stage.make_tab(strong, 15, Vector2(76, 44))
	done.text = "Done"
	done.pressed.connect(close)
	stage.skin_button(done, true, 22, true)
	top.add_child(done)
	var grip := HBoxContainer.new()
	rows.add_child(grip)
	var ask := make_label(medium, "Sword hand", 15)
	ask.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	grip.add_child(ask)
	var pair := PanelContainer.new()
	pair.add_theme_stylebox_override("panel", stage.rounded(Color(1, 1, 1, 0.1), 22, 0))
	grip.add_child(pair)
	var halves := HBoxContainer.new()
	halves.add_theme_constant_override("separation", 0)
	pair.add_child(halves)
	for i in 2:
		var half: Button = stage.make_tab(medium, 14, Vector2(76, 44))
		half.text = HANDS[i]
		half.pressed.connect(take_hand.bind(i == 0))
		halves.add_child(half)
		hands.append(half)
	var whose := HBoxContainer.new()
	whose.add_theme_constant_override("separation", 4)
	rows.add_child(whose)
	var outfit_label := make_label(medium, "Outfit", 15)
	outfit_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	whose.add_child(outfit_label)
	if Flags.opponent():
		for i in 2:
			var tab: Button = stage.make_tab(medium, 15, Vector2(96, 44))
			tab.text = SIDES[i]
			tab.pressed.connect(turn_to.bind(i))
			whose.add_child(tab)
			sides.append(tab)
	var faces := HBoxContainer.new()
	faces.add_theme_constant_override("separation", 6)
	rows.add_child(faces)
	for i in Person.PEOPLE.size():
		var face: Button = stage.make_tab(medium, 12, Vector2(66, 84))
		face.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		face.tooltip_text = Person.PEOPLE[i].name
		face.icon = load("res://outfit/faces/%s.png" % Person.PEOPLE[i].id)
		face.expand_icon = true
		face.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		face.pressed.connect(choose.bind("who", Person.PEOPLE[i].id))
		faces.add_child(face)
		people.append(face)
	var chips := HFlowContainer.new()
	chips.add_theme_constant_override("h_separation", 6)
	chips.add_theme_constant_override("v_separation", 6)
	rows.add_child(chips)
	for outfit: Dictionary in Person.OUTFITS:
		var chip: Button = stage.make_tab(medium, 14, Vector2(62, 44))
		chip.text = "  %s  " % outfit.name
		chip.pressed.connect(choose.bind("outfit", outfit.id))
		chips.add_child(chip)
		outfits.append(chip)
	var swatches := HBoxContainer.new()
	swatches.add_theme_constant_override("separation", 6)
	rows.add_child(swatches)
	for i in Person.DYES.size():
		var swatch: Button = stage.make_tab(medium, 14, Vector2(44, 44))
		swatch.pressed.connect(choose.bind("dye", i))
		swatches.add_child(swatch)
		dyes.append(swatch)
	show_choice()
	return self

func make_label(font: Font, text: String, size: int) -> Label:
	var label := Label.new()
	label.text = text
	stage.style(label, font, size, Color.WHITE)
	return label

func take_hand(left: bool) -> void:
	if lefty == left:
		return
	lefty = left
	show_choice()
	save_hand()
	handed.emit()

func learn_wheel() -> void:
	if not wheel_known:
		wheel_known = true
		save_hand()

func learn_tradition(id: String) -> void:
	tradition = id
	save_hand()

func save_hand() -> void:
	if kept:
		FileAccess.open(HAND_SAVE, FileAccess.WRITE).store_string(JSON.stringify({"left": lefty, "wheel": wheel_known, "tradition": tradition}))

func open() -> void:
	side = 0
	is_open = true
	visible = true
	show_choice()
	turned_to.emit(side)
	move_sheet(0.0 if position.y > 0.0 else sheet.get_combined_minimum_size().y)

func close() -> void:
	is_open = false
	closed.emit()
	move_sheet(0.0)

func move_sheet(start: float) -> void:
	if passing:
		passing.kill()
	if start > 0.0:
		position.y = start
	var from := position.y
	var to := 0.0 if is_open else sheet.get_combined_minimum_size().y
	passing = create_tween()
	passing.tween_method(func(t: float) -> void: position.y = lerpf(from, to, Passage.spring(t)), 0.0, Passage.LONG, Passage.LONG)
	if not is_open:
		passing.tween_callback(put_away)

func put_away() -> void:
	visible = false
	position.y = 0.0

func turn_to(i: int) -> void:
	if side == i:
		return
	side = i
	show_choice()
	turned_to.emit(side)

func choose(what: String, value: Variant) -> void:
	var look: Dictionary = looks[side]
	if look[what] == value:
		return
	look[what] = value
	if what == "who" and value != "oscar" and look.outfit == "plain":
		look.outfit = "jacket"
	elif what == "outfit" and value == "plain":
		look.who = "oscar"
	show_choice()
	save()
	changed.emit(side)

func show_choice() -> void:
	var look: Dictionary = looks[side]
	for i in sides.size():
		stage.skin_button(sides[i], i == side, 22, false)
	for i in 2:
		stage.skin_button(hands[i], lefty == (i == 0), 22, false)
	for i in people.size():
		stage.skin_button(people[i], Person.PEOPLE[i].id == look.who, 18, false)
	for i in outfits.size():
		stage.skin_button(outfits[i], Person.OUTFITS[i].id == look.outfit, 22, true)
	var shades := Person.shades(look)
	for i in dyes.size():
		dyes[i].tooltip_text = shades[i].name
		for state in ["normal", "hover", "pressed", "hover_pressed"]:
			var box: StyleBoxFlat = stage.rounded(shades[i].dye, 22, 0)
			box.set_border_width_all(3 if i == look.dye else 1)
			box.border_color = Color.WHITE if i == look.dye else Color(1, 1, 1, 0.22)
			dyes[i].add_theme_stylebox_override(state, box)

func names() -> Array:
	var out := looks.map(func(look: Dictionary) -> String: return Person.shades(look)[look.dye].name)
	return ["Left", "Right"] if out[0] == out[1] else out

func inks() -> Array:
	return looks.map(func(look: Dictionary) -> Color: return ink(Person.shades(look)[look.dye].dye))

func ink(dye: Color) -> Color:
	var out := dye
	while out.get_luminance() < 0.5:
		out = out.lerp(Color.WHITE, 0.15)
	return out

func save() -> void:
	if kept:
		FileAccess.open(SAVE, FileAccess.WRITE).store_string(JSON.stringify(looks))

func recall() -> void:
	kept = true
	if FileAccess.file_exists(HAND_SAVE):
		var hand: Variant = JSON.parse_string(FileAccess.get_file_as_string(HAND_SAVE))
		lefty = hand is Dictionary and hand.get("left") == true
		wheel_known = hand is Dictionary and hand.get("wheel") == true
		tradition = str(hand.get("tradition", "")) if hand is Dictionary else ""
	show_choice()
	if not FileAccess.file_exists(SAVE):
		return
	var was: Variant = JSON.parse_string(FileAccess.get_file_as_string(SAVE))
	if not was is Array or was.size() != 2:
		return
	for i in 2:
		if not was[i] is Dictionary:
			continue
		var who: String = str(was[i].get("who", ""))
		var outfit: String = str(was[i].get("outfit", ""))
		var known := func(list: Array, id: String) -> bool: return list.any(func(item: Dictionary) -> bool: return item.id == id)
		if known.call(Person.PEOPLE, who) and known.call(Person.OUTFITS, outfit) and (who == "oscar" or outfit != "plain"):
			looks[i] = {"who": who, "outfit": outfit, "dye": clampi(int(was[i].get("dye", 0)), 0, Person.DYES.size() - 1)}
	show_choice()
