class_name Chain
extends RefCounted

var links: Array[Dictionary] = []
var length := 0.0
var whole := Transform3D.IDENTITY

func add(id: String, track: Dictionary, over: float, act := "", lead := false, from := -INF) -> void:
	var start := length - over
	links.append({"id": id, "track": track, "start": start, "end": start + track.length, "base": whole, "act": act, "lead": lead, "pan": Vector3.ZERO, "lean": Vector3.ZERO, "rise": maxf(start, from)})
	length = start + track.length
	whole = whole * Transform3D(track.turn, track.shift)

func keep(i: int) -> void:
	links.resize(i + 1)
	length = links[i].end
	whole = links[i].base * Transform3D(links[i].track.turn, links[i].track.shift)

func link_at(t: float) -> int:
	var i := links.size() - 1
	while i > 0 and t < links[i].start:
		i -= 1
	return i

func pose(man: Fencer, t: float, rest: Transform3D, carried := 0.0) -> Transform3D:
	var i := link_at(t)
	var now := links[i]
	if i == 0 or t >= links[i - 1].end:
		put(man, now, t, carried if i == 0 else 0.0)
		return now.base
	var last := links[i - 1]
	put(man, last, t)
	var before := man.ends()
	var tail := man.tail_of(last.track, t - last.start, now.track, rest.basis.inverse() * last.track.shift)
	put(man, now, now.start)
	var guard := man.ends()
	put(man, now, t)
	var after := man.ends()
	put(man, now, t, 0.0, tail)
	man.hold(before, guard, after, (now.base * rest).affine_inverse() * last.base * rest)
	return now.base

func put(man: Fencer, link: Dictionary, t: float, carried := 0.0, tail := []) -> void:
	man.pose(link.track, link.track.frames, (t - link.start) / link.track.length * (link.track.frames - 1), carried, tail)

func hits() -> PackedFloat32Array:
	var out := PackedFloat32Array()
	for link in links:
		if link.track.hit > 0.0 and link.act != "" and not link.lead:
			out.append((link.start + link.track.hit) / length)
	return out

func lands(from: float, to: float) -> bool:
	return links.any(func(link: Dictionary) -> bool: return link.act != "" and not link.lead and link.track.hit > 0.0 and from < link.start + link.track.hit and link.start + link.track.hit <= to)

func pan(t: float) -> Vector3:
	var out := Vector3.ZERO
	for link in links:
		out += link.pan * smoothstep(link.start, link.end, t)
	return out

func lean(t: float) -> Vector3:
	var out := Vector3.ZERO
	for link in links:
		out += link.lean * smoothstep(link.rise, link.rise + 0.7, t) * (1.0 - smoothstep(link.end - 0.6, link.end, t))
	return out

func acting() -> bool:
	return links.any(func(link: Dictionary) -> bool: return link.act != "")
