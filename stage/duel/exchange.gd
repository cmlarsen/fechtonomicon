class_name Exchange
extends Node3D

signal touched(at: Vector3, kind: String)
signal struck(hit: Dictionary)
signal finished(result: Dictionary)

const GAP := 2.5
const TELL := 0.16
const TELL_PACE := 0.35
const TOGETHER := 0.30
const RECOVER := 0.22
const LET_GO := 0.06
const YIELD := 0.45
const PUSH := 0.12
const SUNK := 0.004

var rules: Dictionary
var a := Man.new()
var b := Man.new()
var phase := "ready"
var action := ""
var reply := ""
var clock := 0.0
var ends_at := INF
var hits: Array = []
var caught := {}
var last_clash := -1.0
var log_lines: PackedStringArray = []

func setup() -> Exchange:
	rules = JSON.parse_string(FileAccess.get_file_as_string("res://duel/rules.json"))
	var file := FileAccess.open_compressed("res://data/duel.dat", FileAccess.READ, FileAccess.COMPRESSION_ZSTD)
	var clips: Dictionary = file.get_var()
	add_child(a)
	a.setup(Color("e0a873"), Color("b9824f"), Color(1.0, 0.8, 0.36, 0.62))
	add_child(b)
	b.setup(Color("6d8ba3"), Color("4d6a82"), Color(0.56, 0.78, 1.0, 0.4))
	b.position.x = GAP
	a.arm(clips, false)
	b.arm(clips, true)
	SparLine.load_library()
	a.dress(SparLine.lib.shell)
	b.dress(SparLine.lib.shell)
	reset()
	return self

func reset() -> void:
	phase = "ready"
	action = ""
	reply = ""
	clock = 0.0
	ends_at = INF
	hits = []
	caught = {}
	last_clash = -1.0
	log_lines = []
	a.start(["Ready"])
	b.start(["Wait"])
	a.was = a.now
	b.was = b.now
	a.clear_trail()
	b.clear_trail()

func open(chosen_reply: String) -> void:
	reset()
	reply = chosen_reply
	phase = "open"
	a.start(rules.play.open.clips)

func act(chosen: String) -> void:
	action = chosen
	phase = "play"
	clock = 0.0
	for man: Man in caught:
		man.held = false
	caught.clear()
	last_clash = -1.0
	a.start(rules.actions[chosen].clips, true)
	a.turn_to(rules.actions[chosen].get("against", {}).get(reply, a.clip))
	b.turn_to(rules.replies[reply].get("against", {}).get(chosen, b.clip))

func resume(kept: Dictionary) -> void:
	reset()
	reply = kept.reply
	var open: Array = rules.play.open.clips
	a.start([open[-1]])
	a.put(a.length())
	b.start(rules.replies[reply].clips)
	b.put(kept.at)
	a.was = a.now
	b.was = b.now
	act(kept.action)

func tick(delta: float) -> void:
	match phase:
		"open":
			a.advance(delta)
			b.advance(0.0)
			if a.done():
				phase = "choice"
				var x := gap()
				touched.emit((x[3] + x[4]) / 2.0, "bind")
				b.start(rules.replies[reply].clips)
				b.was = b.now
		"choice":
			a.advance(0.0)
			if b.at < TELL:
				b.advance(delta * TELL_PACE)
				settle_blades()
			else:
				b.advance(0.0)
		"play":
			clock += delta
			a.advance(delta)
			b.advance(delta)
			settle_blades()
			settle_body(a, b, "A")
			settle_body(b, a, "B")
			rest_on(a, b)
			rest_on(b, a)
			keep_out()
			if clock >= ends_at or (a.done() or a.landed) and (b.done() or b.landed) or clock > 3.0:
				phase = "over"
				finished.emit(result())
		"over":
			if hits.is_empty():
				a.advance(delta)

func gap() -> Array:
	return Steel.nearest(a.now.cross, a.now.tip, b.now.cross, b.now.tip)

func firmness(man: Man, along: float) -> float:
	return rules.hold[man.clip] + 0.5 * (1.0 - along / Man.BLADE)

func settle_blades() -> void:
	var meet := Steel.blades(a.was, a.now, b.was, b.now)
	if meet.is_empty():
		for man: Man in caught.keys():
			if gap()[0] > LET_GO:
				man.held = false
				man.free_in = RECOVER
				man.pace = 0.0
				caught.erase(man)
				note("%s is free again" % who(man))
		return
	for man: Man in [a, b]:
		if man.clip in rules.thrown.values():
			pushed_on(man)
			return
	var weak := b if firmness(a, meet.a) >= firmness(b, meet.b) else a
	var firm := a if weak == b else b
	if not caught.has(weak) and clock - last_clash > 0.08:
		last_clash = clock
		touched.emit(meet.at, "steel")
		note("%s stopped %s: %.0f cm from the crossguard of A, %.0f cm from that of B" % [who(firm), who(weak), meet.a * 100, meet.b * 100])
	if rules.thrown.has(weak.clip):
		note("%s throws the sword of %s up" % [who(firm), who(weak)])
		weak.start([rules.thrown[weak.clip]], true)
		firm.put(firm.was_at)
		return
	if pushed_on(weak):
		return
	if give_way(weak, firm):
		weak.held = true
		caught[weak] = firm
	else:
		firm.put(firm.was_at)
		weak.put(weak.was_at)

func pushed_on(weak: Man) -> bool:
	var before := Steel.side(a.was.cross, a.was.tip, b.was.cross, b.was.tip)
	var top := weak.at
	for i in range(1, 11):
		weak.put(top + PUSH * i / 10.0)
		if apart(before) and gap()[0] > Steel.TOUCH + 0.004:
			return true
	weak.put(top)
	return false

func give_way(weak: Man, firm: Man) -> bool:
	var before := Steel.side(a.was.cross, a.was.tip, b.was.cross, b.was.tip)
	var top := weak.at
	var low := top
	var clear := false
	while low > 0.0 and top - low < YIELD:
		low = maxf(0.0, low - 0.02)
		weak.put(low)
		if apart(before):
			clear = true
			break
	if not clear:
		weak.put(top)
		return false
	var high := minf(top, low + 0.02)
	for i in 5:
		var mid := (low + high) / 2.0
		weak.put(mid)
		if apart(before):
			low = mid
		else:
			high = mid
	weak.put(low)
	return true

func apart(before: float) -> bool:
	var x := gap()
	if x[0] < Steel.TOUCH:
		return false
	var inner: bool = x[1] > 0.0 and x[1] < 1.0 and x[2] > 0.0 and x[2] < 1.0
	return not inner or Steel.side(a.now.cross, a.now.tip, b.now.cross, b.now.tip) * before >= 0.0

func settle_body(man: Man, other: Man, name: String) -> void:
	if man.landed or man.was.is_empty() or not rules.strike.has(man.clip) or man.at < rules.strike[man.clip]:
		return
	var x := Steel.body(man.was, man.now, other.parts())
	if x.is_empty():
		return
	var hit := {"by": name, "part": x.part, "along": x.along, "at": x.at, "time": clock, "with": edge(man, x.along)}
	man.put(lerpf(man.was_at, man.at, x.u))
	man.landed = true
	hits.append(hit)
	note("%s hits the %s at %.2f s with the %s, %.0f cm from the crossguard" % [name, x.part, clock, hit.with, x.along * 100])
	struck.emit(hit)
	if "forearm" in hit.part or "hand" in hit.part:
		other.landed = true
	if ends_at == INF:
		ends_at = clock + TOGETHER

func keep_out() -> void:
	for pair: Array in [[a, b], [b, a]]:
		var man: Man = pair[0]
		var other: Man = pair[1]
		if SparClear.pierces(man.was, man.now, other.was, other.now).is_empty():
			continue
		man.put(man.was_at)
		if not SparClear.pierces(man.was, man.now, other.was, other.now).is_empty():
			other.put(other.was_at)
		man.pace = 0.0
		other.pace = 0.0

func rest_on(man: Man, other: Man) -> void:
	if not man.landed:
		return
	var from := man.at
	while depth(man, other) > SUNK and from - man.at < YIELD and man.at > 0.0:
		man.put(man.at - 0.004)

func depth(man: Man, other: Man) -> float:
	var most := -INF
	for part in other.parts():
		var x := Steel.nearest(man.now.cross, man.now.tip, part[0], part[1])
		most = maxf(most, part[2] + SparShell.STEEL - x[0])
	return most

func edge(man: Man, along: float) -> String:
	var z: Vector3 = (man.now.tip - man.now.cross).normalized()
	var z0: Vector3 = (man.was.tip - man.was.cross).normalized()
	var way: Vector3 = (man.now.cross + z * along) - (man.was.cross + z0 * along)
	if way.length() < 1e-6:
		return "blade"
	way = way.normalized()
	if along > 0.90 and way.dot(z) > 0.7:
		return "point"
	var lean: float = way.dot(man.now.edge)
	return "long edge" if lean > 0.5 else "short edge" if lean < -0.5 else "flat"

func result() -> Dictionary:
	var by := {}
	for hit in hits:
		by[hit.by] = true
	var won := "double" if by.size() == 2 else "none" if by.is_empty() else "A" if by.has("A") else "B"
	var key := "%s/%s" % [action, reply]
	var told: Dictionary = rules.results[key]
	return {"key": key, "won": won, "expected": told.won, "say": told.say, "source": told.source, "hits": hits}

func who(man: Man) -> String:
	return "A" if man == a else "B"

func note(line: String) -> void:
	log_lines.append("%.2f %s" % [clock, line])
