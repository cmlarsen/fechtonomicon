class_name Home
extends Control

signal chosen(to: String)

const CARDS := {
	"guards": {"name": "Guards", "line": "Take a guard, then strike from it", "face": "t-Ochs"},
	"steps": {"name": "Steps", "line": "Footwork, with the prints on the floor", "face": "s-pass"},
	"lexicon": {"name": "Lexicon", "line": "", "face": ""},
	"cuts": {"name": "Cuts", "line": "Plays for two", "face": "c-krumphau"},
	"duel": {"name": "Duel", "line": "One exchange, your choice", "face": ""},
	"spar": {"name": "Spar", "line": "Two fencers who choose for themselves", "face": ""},
}

var cards := {}
var strong: Font
var plain: Font

func build(stage: Node, modes: Array[String], terms: int, plain_font: Font, strong_font: Font) -> Home:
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
		var line: String = CARDS[id].line if id != "lexicon" else "%d terms explained" % terms
		var face: Texture2D = load("res://tex/%s.png" % CARDS[id].face) if CARDS[id].face != "" else null
		card.draw.connect(draw_card.bind(card, CARDS[id].name, line, face))
		card.pressed.connect(func() -> void: chosen.emit(id))
		list.add_child(card)
		cards[id] = card
	return self

func draw_card(card: Button, words: String, line: String, face: Texture2D) -> void:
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
