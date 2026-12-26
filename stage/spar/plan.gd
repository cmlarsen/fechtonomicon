class_name SparPlan

const DT := 1.0 / 60.0
const TOUCH := 0.012
const TOGETHER := 0.3
const NEAR := 0.95
const HORIZON := 1.9
const SHORT := -0.25
const LONG := 0.1
const FAR := 0.22
const CUT_IN := 0.4
const PASSIVE := 0.25
const SEEK := 0.25
const ALIKE := 0.12
const AT_ONCE := 0.35
const ACTS := ["oberhau", "zornhau", "mittelhau", "unterhau", "zwerchhau", "krumphau", "schielhau", "thrust"]
const TARGET := {"head": 1.0, "neck": 1.0, "chest": 0.95, "body": 0.95}

class Row:
	var shapes: Array[PackedVector3Array] = []
	var strikes := PackedByteArray()
	var last := 0

static func row(line: SparLine, t: float, slow := 0.0, seconds := HORIZON) -> Row:
	var out := Row.new()
	var n := int(seconds / DT)
	for k in n + 1:
		if t >= line.length and not out.shapes.is_empty() and k > 0 and out.last > 0:
			out.shapes.append(out.shapes[-1])
			out.strikes.append(0)
			continue
		out.shapes.append(line.sample(t))
		out.strikes.append(1 if line.striking(t) else 0)
		if t >= line.length:
			out.last = maxi(k, 1)
		t += line.pace(t) * DT * (0.15 if k * DT < slow else 1.0)
	if out.last == 0:
		out.last = n
	return out

static func firmness(striking: bool, along: float) -> float:
	return (0.42 if striking else 0.30) + 0.5 * (1.0 - along)

static func meet(a: Row, b: Row, held := 0.0) -> Dictionary:
	var out := {"a": INF, "b": INF, "part_a": "", "part_b": "", "bind": INF, "near": 9.0, "firm": ""}
	var live_a := true
	var live_b := true
	var sign := held
	var n := mini(a.shapes.size(), b.shapes.size())
	var chest: int = SparLine.lib.parts.find("chest") * 2 + 2
	for k in range(1, n):
		var t := k * DT
		if t > minf(out.a, out.b) + TOGETHER:
			break
		var p0 := a.shapes[k - 1]
		var p1 := a.shapes[k]
		var q0 := b.shapes[k - 1]
		var q1 := b.shapes[k]
		var between := p1[chest] - q1[chest]
		if minf(out.a, out.b) == INF:
			out.near = minf(out.near, Vector2(between.x, between.z).length())
		if out.bind == INF and (p1[0] + p1[1]).distance_squared_to(q1[0] + q1[1]) < 6.0:
			var steps := clampi(ceili(maxf(p0[1].distance_to(p1[1]), q0[1].distance_to(q1[1])) / 0.05), 1, 6)
			for i in range(1, steps + 1):
				var u := i / float(steps)
				var a0 := p0[0].lerp(p1[0], u)
				var a1 := p0[1].lerp(p1[1], u)
				var b0 := q0[0].lerp(q1[0], u)
				var b1 := q0[1].lerp(q1[1], u)
				var c := Geometry3D.get_closest_points_between_segments(a0, a1, b0, b1)
				var al := c[0].distance_to(a0) / Man.BLADE
				var bl := c[1].distance_to(b0) / Man.BLADE
				if al < 0.004 or al > 0.996 or bl < 0.004 or bl > 0.996:
					sign = 0.0
					continue
				var side := (a1 - a0).cross(b1 - b0).dot(a0 - b0)
				if held == 0.0 and c[0].distance_to(c[1]) < TOUCH or sign * side < 0.0:
					out.bind = t
					var fa := firmness(a.strikes[k] == 1, al)
					var fb := firmness(b.strikes[k] == 1, bl)
					out.firm = "a" if fa >= fb else "b"
					if fa >= fb:
						live_b = false
					else:
						live_a = false
					break
				sign = side
		if live_a and out.a == INF and a.strikes[k] == 1:
			var part := lands(p0, p1, q1)
			if part >= 0:
				out.a = t
				out.part_a = SparLine.lib.parts[part]
		if live_b and out.b == INF and b.strikes[k] == 1:
			var part := lands(q0, q1, p1)
			if part >= 0:
				out.b = t
				out.part_b = SparLine.lib.parts[part]
	return out

static func lands(from: PackedVector3Array, to: PackedVector3Array, body: PackedVector3Array) -> int:
	var middle := (to[0] + to[1]) / 2.0
	var steps := clampi(ceili(from[1].distance_to(to[1]) / 0.07), 1, 5)
	var close := PackedInt32Array()
	for i in SparLine.lib.parts.size():
		if middle.distance_squared_to(body[2 + i * 2]) < 1.1:
			close.append(i)
	if close.is_empty():
		return -1
	for s in range(1, steps + 1):
		var u := s / float(steps)
		var a0 := from[0].lerp(to[0], u)
		var a1 := from[1].lerp(to[1], u)
		for i in close:
			var c := Geometry3D.get_closest_points_between_segments(a0, a1, body[2 + i * 2], body[3 + i * 2])
			if c[0].distance_to(c[1]) < SparLine.lib.radii[i] + 0.006:
				return i
	return -1

static func moves(guard: String, all := true) -> Array:
	var out := [{"act": "", "ids": []}]
	for act: String in ACTS:
		out.append({"act": act, "ids": SparLine.lib.acts[act][guard]})
	out.append({"act": "back", "ids": SparLine.lib.acts["back"][guard]})
	if all:
		for id: String in SparLine.from_guard[guard]:
			out.append({"act": "", "ids": [id]})
	return out

static func carry_out(line: SparLine, t: float, plan: Dictionary, other: Row, begun: float) -> SparLine:
	var out := line.fork()
	for i in plan.ids.size():
		var lead: bool = i < plan.ids.size() - 1
		var link := out.call_up(plan.ids[i], t, plan.act, lead, begun)
		if link.track.swing.y > link.track.swing.x:
			aim(out, t, other, lead)
	return out

static func aim(line: SparLine, t: float, other: Row, lead: bool) -> void:
	var link := line.links[-1]
	var blow: bool = link.act != "" and not lead and link.track.hit > 0.0
	var goal: float = link.start + link.track.hit if blow else link.end
	var k := clampi(roundi(line.seconds_to(t, goal) / DT), 0, other.shapes.size() - 1)
	var home: Transform3D = (line.place * link.before).affine_inverse()
	var chest: int = SparLine.lib.parts.find("chest") * 2 + 2
	var at: Vector3 = home * other.shapes[k][chest]
	var frames: Array = SparLine.lib.moves[link.id].frames
	var shape: PackedVector3Array = frames[clampi(roundi((goal - link.start) * SparLine.lib.rate), 0, frames.size() - 1)]
	var stand: Vector3 = link.base * shape[chest]
	var swing: float = link.swing.y - link.swing.x
	var spin := minf(0.6, swing)
	var short := maxf(SHORT, -swing * 0.8)
	if blow:
		var spot: Vector3 = link.base * shape[0].lerp(shape[1], 0.97 if link.act in ["thrust", "winden", "ort", "mutieren"] else 0.86)
		var turn := clampf(wrapf(bearing(at - link.pivot) - bearing(spot - link.pivot), -PI, PI), -spin, spin)
		var far := level(at - link.pivot).length() - 0.09 - level(spot - link.pivot).length()
		line.turn_last(turn, level(at - link.pivot).normalized() * clampf(far, short, FAR if link.has("off") else LONG))
		return
	var front: Vector3 = link.base.basis * Vector3.RIGHT
	var turn := clampf(wrapf(bearing(at - stand) - bearing(front), -PI, PI), -spin, spin)
	stand = SparLine.about(link.pivot, turn) * stand
	var far := level(at - stand).length()
	var slide := Vector3.ZERO
	if link.track.shift.x > 0.4:
		slide = level(at - stand).normalized() * clampf(far - (1.75 if lead or link.act == "" else 1.2), short, 0.0)
	line.turn_last(turn, slide)

static func level(v: Vector3) -> Vector3:
	return Vector3(v.x, 0, v.z)

static func bearing(v: Vector3) -> float:
	return atan2(-v.z, v.x)

static func worth(m: Dictionary, me := "a") -> float:
	var you := "b" if me == "a" else "a"
	var mine: float = m[me]
	var yours: float = m[you]
	var out := 0.0
	if mine < INF and yours < INF and absf(mine - yours) <= TOGETHER:
		out = -0.85
	elif mine < yours:
		out = TARGET.get(m["part_" + me], 0.7) * (1.0 if m.bind < mine else 0.7)
	elif yours < INF:
		out = -TARGET.get(m["part_" + you], 0.75)
	if m.near < NEAR:
		out -= 0.5 + (NEAR - m.near)
	return out

static func pick(values: PackedFloat32Array, care: float, roll: float) -> Array:
	var top := -INF
	for v in values:
		top = maxf(top, v)
	var shares := PackedFloat32Array()
	var sum := 0.0
	for v in values:
		shares.append(exp((v - top) / care))
		sum += shares[-1]
	var left := roll * sum
	for i in shares.size():
		left -= shares[i]
		if left <= 0.0:
			return [i, shares[i] / sum]
	return [shares.size() - 1, shares[-1] / sum]

static func answer(me: SparLine, t: float, threats: Array, care: float, roll: float, begun: float, stay := 0.45) -> Dictionary:
	var plans := moves(me.guard)
	var values := PackedFloat32Array()
	var lines: Array[SparLine] = []
	var looks: Array[Dictionary] = []
	var rows: Array[Row] = []
	for threat: Array in threats:
		rows.append(row(threat[0], threat[1]))
	var still := 0.0
	for i in plans.size():
		var line := carry_out(me, t, plans[i], rows[0], begun)
		var mine := row(line, t)
		var v := 0.0
		var first := {}
		for j in rows.size():
			var m := meet(mine, rows[j])
			if j == 0:
				first = m
			var w := worth(m)
			if m.a == INF and m.b == INF:
				w -= PASSIVE if plans[i].act == "" and not plans[i].ids.is_empty() else 0.0
				w += (stay + (CUT_IN if plans[i].act in ACTS else 0.0)) if m.bind < INF else 0.0
				w -= 0.12 if plans[i].act == "back" else 0.0
				w -= maxf(0.0, m.near - 2.6) * 0.2
			v += w * threats[j][2]
		if plans[i].ids.is_empty():
			still = v
		values.append(v)
		lines.append(line)
		looks.append(first)
	if still > -0.2:
		return {}
	var got := pick(values, care, roll)
	return {"plan": plans[got[0]], "line": lines[got[0]], "chance": got[1], "value": values[got[0]], "see": looks[got[0]]}

static func attack(me: SparLine, t: float, you: SparLine, s: float, late: float, care: float, roll: float, begun: float, shy := 0.0, covered := false) -> Dictionary:
	var other := row(you, s)
	var good: Array[Dictionary] = []
	var ties: Array[Dictionary] = []
	for plan: Dictionary in moves(me.guard, false):
		if plan.act == "" or plan.act == "back":
			continue
		var line := carry_out(me, t, plan, other, begun)
		var mine := row(line, t)
		var m := meet(mine, other)
		if m.a < m.b and m.near >= NEAR and (not covered or m.bind < m.a):
			good.append({"plan": plan, "line": line, "row": mine, "see": m, "raw": worth(m)})
		elif m.a == INF and m.b == INF and m.bind < INF and m.firm == "a" and m.near >= NEAR and not covered:
			ties.append({"plan": plan, "line": line, "see": m})
	var openings := good.size()
	if not ties.is_empty() and (good.is_empty() or roll < SEEK):
		var tie := ties[int(roll * 997.0) % ties.size()]
		return {"plan": tie.plan, "line": tie.line, "chance": 1.0 / ties.size(), "value": 0.0, "see": tie.see, "openings": 0}
	if good.is_empty():
		return {"openings": 0}
	good.sort_custom(func(x: Dictionary, y: Dictionary) -> bool: return x.raw - x.see.a * 0.35 > y.raw - y.see.a * 0.35)
	good = good.slice(0, 4)
	var values := PackedFloat32Array()
	var later := you.after(s, late)
	for g in good:
		values.append(-lerpf(gain(you, s, later, g.row, late, false), gain(you, s, s, g.row, 0.0, true), AT_ONCE))
	var got := pick(values, care, roll)
	var best := good[got[0]]
	if values[got[0]] < shy:
		return {"openings": openings}
	return {"plan": best.plan, "line": best.line, "chance": got[1], "value": values[got[0]], "see": best.see, "openings": openings}

static func in_bind(ask: Dictionary) -> Dictionary:
	var other := row(ask.other, ask.at, 0.0 if ask.other.winding() else ask.press)
	var plans := [{"act": "", "ids": [], "line": ask.line}]
	for hold: Dictionary in ask.holds:
		var line := SparLine.at_sword(hold.id, hold.at, hold.off, ask.clock)
		aim(line, 0.0, other, false)
		plans.append({"act": SparLine.WINDS[hold.id], "ids": [hold.id], "line": line})
	var values := PackedFloat32Array()
	var looks: Array[Dictionary] = []
	for plan: Dictionary in plans:
		var still: bool = plan.ids.is_empty()
		var m := meet(row(plan.line, ask.time if still else 0.0, ask.press if still else 0.0), other, ask.side)
		var v := worth(m)
		if m.a == INF and m.b == INF and not still:
			v -= 0.1
		if m.a < INF and not still:
			v += 0.25
		values.append(v)
		looks.append(m)
	var got := pick(values, ask.care, ask.rolls[0])
	return {"kind": "wait" if got[0] == 0 else "wind", "plan": plans[got[0]], "line": plans[got[0]].line, "chance": got[1], "value": values[got[0]], "see": looks[got[0]], "openings": plans.size() - 1, "all": values}

static func gain(you: SparLine, s: float, later: float, mine: Row, late: float, blows: bool) -> float:
	var got := PackedFloat32Array()
	for reply: Dictionary in moves(you.guard, false):
		if blows and (reply.act == "" or reply.act == "back"):
			continue
		got.append(worth(meet(delayed(you, s, later, reply, mine, late), mine)))
	var top := -INF
	for v in got:
		top = maxf(top, v)
	var sum := 0.0
	var total := 0.0
	for v in got:
		var share := exp((v - top) / 0.25)
		sum += share
		total += share * v
	return total / sum

static func delayed(line: SparLine, s: float, later: float, plan: Dictionary, other: Row, late: float) -> Row:
	var turned := Row.new()
	var skip := roundi(late / DT)
	turned.shapes = other.shapes.slice(mini(skip, other.shapes.size() - 1))
	var out := carry_out(line, later, plan, turned, 0.0)
	return row(out, s)

static func doubts(line: SparLine, t: float, elapsed: float) -> Array:
	var act := ""
	var at := -1
	for i in line.links.size():
		if line.links[i].act != "" and line.links[i].act != "back" and line.links[i].end > t:
			at = i
			act = line.links[i].act
			break
	if at < 1:
		return [[line, t, 1.0]]
	var out := [[line, t, 1.0]]
	var from: String = line.links[at].track.from
	var tip := line.sample(t)[1]
	for other: String in ACTS:
		if other == act or out.size() > 2:
			continue
		var twin := line.fork()
		twin.links = twin.links.slice(0, at)
		var last := twin.links[-1]
		twin.length = last.end
		twin.whole = last.base * Transform3D(last.track.turn, last.track.shift) if not last.has("still") else last.base
		twin.before = last.before * about_end(last)
		twin.guard = from
		var ids: Array = SparLine.lib.acts[other][from]
		for i in ids.size():
			var link := twin.call_up(ids[i], line.links[at].start, other, i < ids.size() - 1, line.links[at].begun)
			if i == 0:
				twin.turn_last(line.links[at].turning, line.links[at].slide)
		if twin.sample(t)[1].distance_to(tip) < ALIKE:
			out.append([twin, t, 0.6])
	var sum := 0.0
	for o in out:
		sum += o[2]
	for o in out:
		o[2] /= sum
	return out

static func about_end(link: Dictionary) -> Transform3D:
	return SparLine.gone(link)
