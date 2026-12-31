class_name Home
extends Control

const FACE := preload("res://font/Iceberg-Regular.ttf")
const COIN := Color("707373")
const ICONS := {"guards": preload("res://icon/shield.svg"), "steps": preload("res://icon/feet.svg"), "lexicon": preload("res://icon/book.svg"), "quiz": preload("res://icon/sword.svg")}

signal chosen(to: String)
signal turned_to(i: int)

const CARDS := {
	"guards": {"name": "Guards", "face": ""},
	"steps": {"name": "Footwork", "face": ""},
	"lexicon": {"name": "Lexicon", "face": ""},
	"quiz": {"name": "Quiz", "face": ""},
	"cuts": {"name": "Cuts", "face": "c-krumphau"},
	"duel": {"name": "Duel", "face": ""},
	"spar": {"name": "Spar", "face": ""},
}

var cards := {}
var faces := {}
var traditions := Chooser.new()
var shown := Tradition.shown()
var strong: Font

func build(stage: Node, modes: Array[String], plain: Font, medium: Font, strong_font: Font, top: float) -> Home:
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
	add_child(traditions.build(stage, medium, plain, shown.map(func(i: int) -> String: return Tradition.ALL[i].name), shown.map(func(i: int) -> String: return Tradition.ALL[i].line), 300, 20, top))
	traditions.chosen.connect(func(k: int) -> void: turned_to.emit(shown[k]))
	return self

func show_tradition(i: int, rooms: Array) -> void:
	traditions.show_choice(shown.find(i))
	for id: String in cards:
		var picture: String = CARDS[id].face
		faces[id] = load("res://tex/%s.png" % picture) if picture != "" else null
		cards[id].visible = id in rooms
		cards[id].queue_redraw()

func draw_card(card: Button, id: String) -> void:
	var words: String = CARDS[id].name
	var face: Texture2D = faces.get(id)
	var middle := card.size.y / 2
	var r := middle - 13.0
	var at := Vector2(r + 14, middle)
	if face:
		card.draw_texture_rect(face, Rect2(at - Vector2(r, r), Vector2(r, r) * 2), false)
	else:
		card.draw_circle(at, r, COIN, true, -1, true)
		if ICONS.has(id):
			var half := Vector2(r, r) * 0.74
			card.draw_texture_rect(ICONS[id], Rect2(at - half, half * 2), false)
		else:
			card.draw_string(strong, at + Vector2(-r, r * 0.3), words.left(1), HORIZONTAL_ALIGNMENT_CENTER, r * 2, int(r * 0.85), Color.WHITE)
	var x := at.x + r + 16
	card.draw_string(strong, Vector2(x, middle + 7), words, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, Color.WHITE)
	var tip := Vector2(card.size.x - 18, middle)
	card.draw_polyline(PackedVector2Array([tip + Vector2(-6, -6), tip, tip + Vector2(-6, 6)]), Color(1, 1, 1, 0.6), 2.0, true)
