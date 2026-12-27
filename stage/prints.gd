class_name Prints
extends Node3D

const LONG := 0.3
const FADE := 1.1
const SOLID := preload("res://tex/print.png")
const LINE := preload("res://tex/print_line.png")
const GOLD := Color("ffd25e")

var stands: Array[Dictionary] = []

func lay(chain: Chain, world: Transform3D) -> void:
	for k in chain.links.size():
		var link := chain.links[k]
		for s: Array in link.track.stands:
			var place: Transform3D = world * link.base * Transform3D(Basis(Vector3.UP, s[4]), s[3])
			var last: Array = stands.filter(func(o: Dictionary) -> bool: return o.foot == s[0] and o.open)
			if s[1] <= 0.0 and not last.is_empty() and last[-1].place.origin.distance_to(place.origin) < 0.03:
				last[-1].until = link.start + s[2] if s[2] < 100.0 else 1e3
				last[-1].open = s[2] >= 100.0
				last[-1].turned = world * link.base * Transform3D(Basis(Vector3.UP, s[5]), s[3])
				continue
			stands.append({"foot": s[0], "from": link.start + s[1], "until": link.start + s[2] if s[2] < 100.0 else 1e3, "open": s[2] >= 100.0, "link": k, "place": place, "turned": world * link.base * Transform3D(Basis(Vector3.UP, s[5]), s[3]), "node": sole(s[0])})
	for s in stands:
		if s.open:
			s.until = 1e3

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
		var spun: float = 0.0 if ahead or s.until > 100.0 else smoothstep(s.from, s.until, t)
		var way: Transform3D = s.place
		if spun > 0.0:
			way.basis = Basis(s.place.basis.x.lerp(s.turned.basis.x, spun).normalized(), s.place.basis.y, s.place.basis.z.lerp(s.turned.basis.z, spun).normalized())
		s.node.global_transform = way.translated_local(Vector3(0.028, 0.004 if ahead else 0.003, 0))

func clear() -> void:
	for old in stands:
		old.node.queue_free()
	stands.clear()
