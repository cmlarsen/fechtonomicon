class_name Passage
extends Control

const STIFF := 1000.0
const MASS := 3.0
const LONG := 0.5
const FADE := 0.3
const PARALLAX := 0.3
const DIM := 0.1
const SHADE := 14.0
const SLOWEST := 0.025
const READY := 2
const FLING := 500.0

signal ended

var stage: Node
var frame := Control.new()
var picture := TextureRect.new()
var veil := Control.new()
var kind := ""
var onward := true
var clock := 0.0
var fresh := 0
var from := 0.0
var to := 1.0
var at := 0.0
var held := false
var undo := Callable()

static func spring(t: float) -> float:
	var w := sqrt(STIFF / MASS)
	return 1.0 if t >= LONG else 1.0 - exp(-w * t) * (1.0 + w * t)

func build(of: Node) -> Passage:
	stage = of
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	for part: Control in [frame, picture, veil]:
		part.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.clip_contents = true
	frame.visible = false
	veil.visible = false
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	frame.add_child(picture)
	add_child(frame)
	add_child(veil)
	veil.draw.connect(draw_veil)
	return self

func running() -> bool:
	return kind != ""

func take_picture() -> void:
	rest()
	picture.texture = ImageTexture.create_from_image(get_viewport().get_texture().get_image())
	size = get_viewport_rect().size
	veil.size = size
	picture.size = size
	frame.visible = true
	clock = 0.0
	fresh = READY

func dissolve() -> void:
	take_picture()
	kind = "fade"
	put(0.0)

func slide(forward: bool) -> void:
	take_picture()
	kind = "slide"
	onward = forward
	from = 0.0
	to = 1.0
	veil.visible = true
	put(0.0)

func put(u: float) -> void:
	at = u
	if kind == "fade":
		frame.position = Vector2.ZERO
		frame.size = size
		picture.position = Vector2.ZERO
		picture.modulate.a = 1.0 - u
		return
	var wide := size.x
	var back := u if onward else 1.0 - u
	var over := wide * (1.0 - back)
	var under := -wide * PARALLAX * back
	frame.position = Vector2.ZERO if onward else Vector2(over, 0)
	frame.size = Vector2(over if onward else wide, size.y)
	picture.position = Vector2(under if onward else 0.0, 0)
	stage.shift(over if onward else under)
	veil.queue_redraw()

func draw_veil() -> void:
	var back := at if onward else 1.0 - at
	var over := size.x * (1.0 - back)
	veil.draw_rect(Rect2(0, 0, over, size.y), Color(0, 0, 0, DIM * back))
	for i in int(SHADE):
		veil.draw_rect(Rect2(over - i - 1, 0, 1, size.y), Color(0, 0, 0, 0.16 * pow(1.0 - i / SHADE, 2.0)))

func rest() -> void:
	kind = ""
	held = false
	undo = Callable()
	frame.visible = false
	veil.visible = false
	picture.modulate = Color.WHITE
	picture.texture = null
	stage.shift(0.0)

func grab(way_back: Callable) -> void:
	held = true
	undo = way_back

func pull(out: float) -> void:
	if held:
		put(clampf(out / size.x, 0.0, 1.0))

func let_go(speed: float) -> void:
	if not held:
		return
	held = false
	from = at
	to = 1.0 if speed > FLING or (speed > -FLING and at > 0.5) else 0.0
	clock = 0.0

func _process(delta: float) -> void:
	if kind == "" or held:
		return
	if fresh > 0:
		fresh -= 1
		return
	clock += minf(delta, SLOWEST * Engine.time_scale)
	if kind == "fade":
		put(minf(clock / FADE, 1.0))
		if clock >= FADE:
			rest()
			ended.emit()
		return
	put(lerpf(from, to, spring(clock)))
	if clock >= LONG:
		if to == 0.0 and undo.is_valid():
			undo.call()
		rest()
		ended.emit()
