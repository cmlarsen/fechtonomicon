class_name SparLine
extends Chain

const STRIKE_PACE := 1.2
const MOVE_PACE := 1.5
const WINDOW := Vector2(0.3, 0.25)
const MELT := 0.16
const WINDS := {"WindR": "winden", "WindL": "winden", "OrtR": "ort", "OrtL": "ort", "DuplR": "duplieren", "UmschlagR": "umschlagen", "UmschlagL": "umschlagen", "MutR": "mutieren", "MutL": "mutieren",
	"nOrtR": "ort", "nOrtL": "ort", "nDuplR": "duplieren", "nUmschlagR": "umschlagen", "nUmschlagL": "umschlagen", "nMutL": "mutieren"}

static var lib: Dictionary
static var from_guard := {}
static var short := {}

var place := Transform3D.IDENTITY
var before := Transform3D.IDENTITY
var guard := ""

static func load_library() -> void:
	if not lib.is_empty():
		return
	lib = FileAccess.open_compressed("res://data/spar.dat", FileAccess.READ, FileAccess.COMPRESSION_ZSTD).get_var()
	for g: String in lib.get("quick", {}):
		for pair: Array in lib.quick[g]:
			short[pair[1]] = true
	for id: String in lib.moves:
		var m: Dictionary = lib.moves[id]
		if id == "%s-%s" % [m.from, m.to] or id == "%s-%s-back" % [m.from, m.to]:
			from_guard.get_or_add(m.from, []).append(id)

func fork() -> SparLine:
	var out := SparLine.new()
	out.links = links.duplicate()
	out.length = length
	out.whole = whole
	out.place = place
	out.before = before
	out.guard = guard
	return out

func rest_in(id: String) -> void:
	guard = lib.moves[id].from
	add(id, lib.moves[id], 0.0)
	links[0].merge({"pivot": Vector3.ZERO, "turning": 0.0, "slide": Vector3.ZERO, "swing": Vector2(0, 1), "before": before, "begun": -INF, "still": true})
	links[0].end = links[0].start
	length = 0.0
	whole = Transform3D.IDENTITY

static func at_sword(id: String, at: Transform3D, off: PackedVector3Array, begun: float, act := "") -> SparLine:
	var out := SparLine.new()
	var m: Dictionary = lib.moves[id]
	out.place = at
	out.add(id, m, 0.0, act if act else WINDS[id])
	out.links[0].merge({"pivot": m.pivot, "turning": 0.0, "slide": Vector3.ZERO, "swing": m.swing, "before": Transform3D.IDENTITY, "begun": begun, "off": off, "melt": MELT + 0.25 * off[0].length()})
	out.guard = m.to
	return out

func winding() -> bool:
	return links[0].has("off")

func wound(t: float) -> bool:
	return winding() and t > links[0].track.hit + 0.08

func melted(t: float) -> float:
	return 1.0 - smoothstep(0.0, links[0].melt, t - links[0].start) if links[0].has("off") else 0.0

func call_up(id: String, t: float, act: String, lead: bool, begun: float) -> Dictionary:
	var m: Dictionary = lib.moves[id]
	var over := clampf(lib.tight.get("%s>%s" % [links[-1].id, id], 0.0), 0.0, maxf(length - t, 0.0)) if length > t and not links[-1].has("still") else length - t
	add(id, m, over, act, lead)
	var link := links[-1]
	link.merge({"pivot": link.base * m.pivot, "turning": 0.0, "slide": Vector3.ZERO, "swing": Vector2(link.start + m.swing.x, link.start + m.swing.y), "before": before, "begun": begun})
	guard = m.to
	return link

func drop_last() -> void:
	var gone_link: Dictionary = links.pop_back()
	length = links[-1].end
	before = gone_link.before
	whole = gone_link.base
	guard = gone_link.track.from

func turn_last(angle: float, slide := Vector3.ZERO) -> void:
	var link := links[-1]
	link.turning = angle
	link.slide = slide
	before = link.before * gone(link)

static func gone(link: Dictionary, share := 1.0) -> Transform3D:
	return about(link.pivot, link.turning * share).translated(link.slide * share)

func slid(i: int, t: float) -> Vector3:
	var link := links[i]
	return (place.basis * link.before.basis) * (link.slide * smoothstep(link.swing.x, link.swing.y, t))

static func about(pivot: Vector3, angle: float) -> Transform3D:
	var b := Basis(Vector3.UP, angle)
	return Transform3D(b, pivot - b * pivot)

func world(i: int, t: float) -> Transform3D:
	var link := links[i]
	if link.turning == 0.0 and link.slide == Vector3.ZERO:
		return place * link.before
	return place * link.before * gone(link, smoothstep(link.swing.x, link.swing.y, t))

func link_at(t: float) -> int:
	var i := links.size() - 1
	while i > 0 and t < links[i].start:
		i -= 1
	return i

func baked(i: int, t: float) -> PackedVector3Array:
	var link := links[i]
	var frames: Array = lib.moves[link.id].frames
	var k := 0 if link.has("still") else clampi(roundi((t - link.start) * lib.rate), 0, frames.size() - 1)
	var out: PackedVector3Array = world(i, t) * (link.base * (frames[k] as PackedVector3Array))
	if link.has("off") and t - link.start < link.melt:
		var u := melted(t)
		for n in out.size():
			out[n] += link.off[n] * u
	return out

func sample(t: float) -> PackedVector3Array:
	var i := link_at(t)
	if i == 0 or t >= links[i - 1].end or links[i].start >= links[i - 1].end:
		return baked(i, t)
	var u := smoothstep(links[i].start, links[i - 1].end, t)
	var a := baked(i - 1, t)
	var b := baked(i, t)
	for k in a.size():
		b[k] = a[k].lerp(b[k], u)
	return b

func striking(t: float) -> bool:
	var link := links[link_at(t)]
	if link.act == "" or link.lead or link.track.hit < 0.0:
		return false
	var s: float = t - link.start - link.track.hit
	return s > -WINDOW.x and s < WINDOW.y

func pace(t: float) -> float:
	var i := link_at(t)
	var now := pace_of(links[i])
	return now if i == 0 else lerpf(pace_of(links[i - 1]), now, smoothstep(0.0, 0.2, t - links[i].start))

static func pace_of(link: Dictionary) -> float:
	return STRIKE_PACE if link.act != "" and link.act != "back" and not link.lead else MOVE_PACE

func after(t: float, seconds: float) -> float:
	var n := maxi(1, roundi(seconds * 60.0))
	for k in n:
		t += pace(t) * seconds / n
	return t

func seconds_to(t: float, goal: float) -> float:
	var s := 0.0
	while t < goal and s < 4.0:
		t += pace(t) / 60.0
		s += 1.0 / 60.0
	return s

func trim(t: float) -> void:
	while links.size() > 2 and links[1].end < t:
		links.pop_front()
