class_name Prints
extends Node3D

const LONG := 0.3
const FADE := 1.1
const BEHIND_BALL := 0.054
const OUTWARD := 0.0065
const SOLID := preload("res://tex/print.png")
const LINE := preload("res://tex/print_line.png")
const GOLD := Color("ffd25e")

var man: Fencer
var stands: Array[Dictionary] = []

func lay(chain: Chain, world: Transform3D, by: Fencer, rest: Transform3D) -> void:
	man = by
	for k in chain.links.size():
		var link := chain.links[k]
		for s: Array in link.track.stands:
			var from: float = 0.0 if k == 0 and s[1] <= 0.0 else link.start + s[1]
			var open: bool = s[2] >= 100.0
			var until: float = link.start + s[2] if not open else 1e3
			var left := sole_at(chain, minf(until, link.end), world, rest, s[0])
			var last: Array = stands.filter(func(o: Dictionary) -> bool: return o.foot == s[0] and o.open)
			if not last.is_empty():
				if s[1] <= 0.0:
					last[-1].until = until
					last[-1].open = open
					last[-1].left = left
					continue
				last[-1].until = link.start
				last[-1].open = false
			stands.append({"foot": s[0], "from": from, "until": until, "open": open, "link": k, "place": sole_at(chain, from, world, rest, s[0]), "left": left, "node": sole(s[0])})

func sole_at(chain: Chain, t: float, world: Transform3D, rest: Transform3D, foot: String) -> Transform3D:
	var base := chain.pose(man, t, rest)
	return under(world * base * rest, foot)

func under(body: Transform3D, foot: String) -> Transform3D:
	var bones := man.skeleton
	var ankle := body * bones.get_bone_global_pose(bones.find_bone("foot." + foot))
	var ball := (body * bones.get_bone_global_pose(bones.find_bone("toes." + foot))).origin
	var ahead := Vector3(ankle.basis.y.x, 0, ankle.basis.y.z).normalized()
	var across := Vector3(ankle.basis.x.x, 0, ankle.basis.x.z)
	across = (across - ahead * across.dot(ahead)).normalized()
	return Transform3D(Basis(ahead, Vector3.UP, across), Vector3(ball.x, 0, ball.z) - ahead * BEHIND_BALL + across * (OUTWARD if foot == "R" else -OUTWARD))

func shift(seconds: float) -> void:
	for s in stands:
		s.from -= seconds
		s.link = -1
		if not s.open:
			s.until -= seconds
			if s.until < -FADE:
				s.node.queue_free()
	stands = stands.filter(func(s: Dictionary) -> bool: return s.open or s.until >= -FADE)

func sole(foot: String) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(LONG, LONG)
	node.mesh = plane
	var paint := StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	paint.disable_fog = true
	paint.uv1_scale = Vector3(1, 1 if foot == "R" else -1, 1)
	node.material_override = paint
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.layers = 2
	add_child(node)
	return node

func show_at(t: float, link: int) -> void:
	for s in stands:
		var paint: StandardMaterial3D = s.node.material_override
		var ahead: bool = t < s.from
		var seen := 0.0
		if ahead:
			seen = 0.8 if s.link == link else 0.0
		elif t <= s.until:
			seen = 0.92
		else:
			seen = 0.6 * (1.0 - (t - s.until) / FADE)
		s.node.visible = seen > 0.01
		paint.albedo_texture = LINE if ahead else SOLID
		paint.albedo_color = Color(Color.WHITE if ahead else GOLD, seen)
		if s.node.visible:
			var way: Transform3D = s.place if ahead else (under(man.skeleton.global_transform, s.foot) if t <= s.until else s.left)
			s.node.global_transform = way.translated(Vector3(0, 0.004 if ahead else 0.003, 0))

func clear() -> void:
	for old in stands:
		old.node.queue_free()
	stands.clear()
