class_name Home
extends Control

signal chosen(to: String)
signal turned_to(i: int)

const CARDS := {
	"guards": {"name": "Guards", "line": "Take a guard, change to the next", "face": ""},
	"steps": {"name": "Footwork", "line": "The steps and their footprints", "face": "s-pass"},
	"lexicon": {"name": "Lexicon", "line": "", "face": ""},
	"cuts": {"name": "Cuts", "line": "Plays for two", "face": "c-krumphau"},
	"duel": {"name": "Duel", "line": "One exchange, your choice", "face": ""},
	"spar": {"name": "Spar", "line": "Two fencers who choose for themselves", "face": ""},
}

var cards := {}
var faces := {}
var traditions := Chooser.new()
var terms := 0
var strong: Font
var plain: Font

func build(stage: Node, modes: Array[String], plain_font: Font, medium: Font, strong_font: Font, top: float) -> Home:
	plain = plain_font
	strong = strong_font
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var high := 92.0 if modes.size() < 4 else 66.0
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation", 10)
	add_child(list)
	list.anchor_right = 1.0
	list.anchor_top = 1.0
	list.anchor_bottom = 1.0
	list.offset_left = 16
	list.offset_right = -16
	list.offset_bottom = -40
	list.grow_vertical = Control.GROW_DIRECTION_BEGIN
	for id in modes:
		var card: Button = stage.make_tab(strong, 20, Vector2(0, high))
		stage.skin_button(card, false, 24, true)
		card.draw.connect(draw_card.bind(card, id))
		card.pressed.connect(func() -> void: chosen.emit(id))
		list.add_child(card)
		cards[id] = card
	add_child(traditions.build(stage, medium, plain, Tradition.ALL.map(func(t: Dictionary) -> String: return t.name), Tradition.ALL.map(func(t: Dictionary) -> String: return t.line), 300, 20, top))
	traditions.chosen.connect(func(i: int) -> void: turned_to.emit(i))
	return self

func show_tradition(i: int, rooms: Array, count: int) -> void:
	terms = count
	traditions.show_choice(i)
	for id: String in cards:
		var picture: String = Tradition.ALL[i].face if id == "guards" else CARDS[id].face
		faces[id] = load("res://tex/%s.png" % picture) if picture != "" else null
		cards[id].visible = id in rooms
		cards[id].queue_redraw()

func draw_card(card: Button, id: String) -> void:
	var words: String = CARDS[id].name
	var line: String = CARDS[id].line if id != "lexicon" else "%d terms explained" % terms
	var face: Texture2D = faces.get(id)
	var middle := card.size.y / 2
	var r := middle - 13.0
	var at := Vector2(r + 14, middle)
	if face:
		card.draw_texture_rect(face, Rect2(at - Vector2(r, r), Vector2(r, r) * 2), false)
	else:
		card.draw_circle(at, r, Color("ccd6d6"), true, -1, true)
		card.draw_string(strong, at + Vector2(-r, r * 0.3), "Aa" if words == "Lexicon" else words.left(1), HORIZONTAL_ALIGNMENT_CENTER, r * 2, int(r * 0.85), Color("22343b"))
	var x := at.x + r + 16
	card.draw_string(strong, Vector2(x, middle - 3), words, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, Color.WHITE)
	card.draw_string(plain, Vector2(x, middle + 18), line, HORIZONTAL_ALIGNMENT_LEFT, card.size.x - x - 30, 14, Color(1, 1, 1, 0.76))
	var tip := Vector2(card.size.x - 18, middle)
	card.draw_polyline(PackedVector2Array([tip + Vector2(-6, -6), tip, tip + Vector2(-6, 6)]), Color(1, 1, 1, 0.6), 2.0, true)
