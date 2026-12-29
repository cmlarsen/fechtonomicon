class_name Pane
extends Panel

signal tapped

const HIGH := 320.0
const EDGE := 0.9
const LENS := 26.0
const STEP := 0.08
const BEHIND := 0.15
const AHEAD := 0.55
const TOES := 0.17
const SLIP := 9.0
const PARTS := ["head", "foot.R", "foot.L", "hand.R", "hand.L"]

var stage: Node
var sub := SubViewport.new()
var eye := Camera3D.new()
var picture := TextureRect.new()
var over := Control.new()
var font: Font
var caption := ""
var can_play := false
var showing := {}
var takes: Array[PackedVector3Array] = []
var step := 0.0
var spot := Vector3.ZERO
var away := 0.0
var from := Vector2.ZERO
var held := false
var turning := false
var slid := false

func build(of: Node, words_font: Font) -> Pane:
	stage = of
	font = words_font
	custom_minimum_size.y = HIGH
	mouse_filter = Control.MOUSE_FILTER_PASS
	clip_children = CanvasItem.CLIP_CHILDREN_AND_DRAW
	add_theme_stylebox_override("panel", stage.rounded(Color("22343b"), 24, 0))
	sub.world_3d = stage.get_world_3d()
	sub.msaa_3d = stage.get_viewport().msaa_3d
	sub.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(sub)
	eye.near = 0.05
	eye.fov = LENS
	sub.add_child(eye)
	picture.texture = sub.get_texture()
	for part: Control in [picture, over]:
		part.set_anchors_preset(Control.PRESET_FULL_RECT)
		part.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(part)
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	over.draw.connect(draw_over)
	resized.connect(fit)
	return self

func fit() -> void:
	var scale: float = get_viewport().get_screen_transform().get_scale().x if is_inside_tree() else 1.0
	sub.size = Vector2i((size * scale).round()).max(Vector2i(2, 2))

func wake(on: bool) -> void:
	sub.render_target_update_mode = SubViewport.UPDATE_ALWAYS if on else SubViewport.UPDATE_DISABLED
	eye.current = on
	if on:
		fit()
		away = 0.0
		showing = {}

func body() -> PackedVector3Array:
	var man: Fencer = stage.oscar
	var out := PackedVector3Array([man.on_blade(0.74 if man.one_hand else 0.98), man.on_blade(-0.25)])
	for part: String in PARTS:
		var at := man.skeleton.global_transform * man.skeleton.get_bone_global_pose(man.skeleton.find_bone(part)).origin
		out.append(at + (Vector3.UP * 0.24 if part == "head" else Vector3.ZERO))
		if part.begins_with("foot"):
			for way in [Vector3.LEFT, Vector3.RIGHT, Vector3.FORWARD, Vector3.BACK]:
				out.append(Vector3(at.x, 0, at.z) + way * TOES)
	return out

func gather() -> void:
	var move: Dictionary = stage.move
	var now := {"guard": stage.guard, "chain": move.get("chain"), "long": move.get("length", 0.0), "left": stage.lefty}
	if now == showing:
		return
	showing = now
	takes.clear()
	if move.is_empty():
		takes.append(body())
		return
	var along: float = stage.along
	var count := ceili(move.length / STEP)
	step = move.length / count
	for k in count + 1:
		stage.put_down(move.chain.pose(stage.oscar, step * k, stage.data.rest))
		takes.append(body())
	stage.walk(along)

func in_view() -> PackedVector3Array:
	if takes.size() < 2:
		return takes[0]
	var t: float = stage.now()
	var out := PackedVector3Array()
	for k in range(clampi(floori((t - BEHIND) / step), 0, takes.size() - 1), clampi(ceili((t + AHEAD) / step), 0, takes.size() - 1) + 1):
		out.append_array(takes[k])
	return out

func frame(delta: float) -> void:
	gather()
	var points := in_view()
	var turned: Basis = stage.camera.global_basis.orthonormalized()
	var up := tan(deg_to_rad(eye.fov / 2.0)) * EDGE
	var side := up * size.x / maxf(size.y, 1.0)
	var low := Vector3.INF
	var high := -Vector3.INF
	for p in points:
		var at := p * turned
		low = low.min(at)
		high = high.max(at)
	var middle := (low + high) / 2.0
	var need := 0.0
	for p in points:
		var at := p * turned - middle
		need = maxf(need, maxf(absf(at.x) / side, absf(at.y) / up) + at.z)
	var goal := turned * middle
	var pace := 1.0 if away == 0.0 else 1.0 - exp(-6.0 * delta)
	spot = spot.lerp(goal, pace)
	away = lerpf(away, need, pace)
	eye.global_transform = Transform3D(turned, spot + turned.z * away)
	eye.position.y = maxf(eye.position.y, 0.12)
	stage.air.fog_depth_begin = away + 0.3
	stage.air.fog_depth_end = away + 7.8
	over.queue_redraw()

func on_screen(p: Vector3) -> Vector2:
	return eye.unproject_position(p) / Vector2(sub.size) * size

func _gui_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		if event.pressed:
			held = true
			from = event.position
			turning = false
			slid = false
			stage.spin = Vector2.ZERO
		elif held:
			held = false
			if not slid and not event.canceled:
				tapped.emit()
	elif event is InputEventScreenDrag and held:
		var out: Vector2 = event.position - from
		if not slid and out.length() > SLIP:
			slid = true
			turning = absf(out.x) > absf(out.y)
		if turning:
			stage.yaw -= event.relative.x * 0.009
			stage.spin = Vector2(event.velocity.x * 0.004, 0)
	if turning and (event is InputEventScreenDrag or event is InputEventMouseMotion):
		accept_event()

func draw_over() -> void:
	if caption != "":
		over.draw_string(font, Vector2(16, 28), caption, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color(1, 1, 1, 0.8))
	if can_play and not stage.playing:
		var at := Vector2(size.x - 34, size.y - 34)
		over.draw_circle(at, 22, Color(1, 1, 1, 0.92), true, -1, true)
		over.draw_colored_polygon(PackedVector2Array([at + Vector2(-6, -9), at + Vector2(-6, 9), at + Vector2(10, 0)]), Color("14222a"))
