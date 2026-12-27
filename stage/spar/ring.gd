class_name SparRing
extends Node3D

signal touched(at: Vector3, kind: String)
signal called(who: int, words: Dictionary)
signal scored(result: Dictionary)
signal broke_off

const TOUCH := 0.012
const APART := 0.88
const BRAKE := 1.2
const GIVE_WAY := 1.4
const DRAW_BACK := 1.3
const FORCED := 0.04
const PART := 0.02
const UNTIE := 0.05
const FREE := 0.05
const LEAVE := 0.05
const STAGGER := 0.022
const HURT := 0.0
const AFTER := 0.2
const FEEL := 0.13
const THINK := 0.05
const HOLD := Vector2(0.05, 0.3)
const STAY := 0.45
const AFTERWARDS := 1.2
const PRESS := 0.15
const START := 3.35
const NEAR_HILT := 0.6
const NEAR_BLADE := 1.1
const NEAR_FEET := 0.5
const STEP := 1.0 / 60.0
const WOUND := {"point": 1.2, "long edge": 2.5, "short edge": 2.5, "flat": 4.0, "blade": 4.0}
const AT_WORK := 0.4
const TURNS := 5.0
const LOCKED := 0.5
const WAYS := 10
const ALONE := ["own", "limbs", "wrist"]
const JAMMED := 0.25
const HOPELESS := 0.4
const TRAIL := 240
const RETRACE := 24
const SMOOTH := 0.06
const FORWARD := 0.65
const IN_REACH := Vector2(1.95, 2.2)
const EDGE_OF_REACH := Vector2(2.35, 2.6)
const OUT_OF_REACH := Vector2(2.65, 3.2)
const PAUSE := Vector2(0.7, 4.2)
const OVER := 0.3
const STEALS_IN := 2.05
const THROWS_FROM := 2.65
const IMPATIENT := 0.2
const ENOUGH := Vector2(0.35, 1.3)
const LEAVES := 1.25
const TANGLED := 2.5
const UNTANGLES := 0.5
const CLEAR_OF := 0.12
const CLEARS := 0.5
const FARTHEST := 3.8
const WIDENS := 0.002
const BLOCKED := 0.1
const UNHURRIED := 1.7
const NEAR_REST := {"hilt": 0.75, "stride": 0.6, "spin": 1.2}
const ANY_REST := 1.8
const RESTS := {"Tag": 1.0, "Zornhut": 1.0, "Ochs": 0.7, "Alber": 0.7, "Langort": 0.5, "Einhorn": 0.3, "Schrankhut": 0.2, "Eisenport": 0.2, "Hangetort": 0.2, "Wechsel": 0.15, "Nebenhut": 0.1, "Schluessel": 0.1}
const FRESH := 0.65

var men: Array[SparMan] = []
var clock := 0.0
var phase := "fight"
var hits: Array = []
var settling := [false, false]
var ends_at := INF
var again_at := INF
var bind := {}
var last_clash := -1.0
var parting := 0.0
var random := RandomNumberGenerator.new()
var threads := true
var lefty := false
var jobs := {}
var log_lines: PackedStringArray = []
var tries := {}
var kinds := {}
var last_broken := {}
var locked := [0.0, 0.0]
var jam := 0.0
var tangle := 0.0
var widest := 0.0
var yields := 0
var lull := 0.0
var busy := -INF
var bold := 0
var enough := INF
var trail := []
var marked := []
var retracing := 0
var backs := 0
var tally := {}

func setup() -> SparRing:
	SparLine.load_library()
	for i in 2:
		var man := SparMan.new()
		add_child(man)
		if i == 0:
			man.setup(Color("e0a873"), Color("b9824f"), Color(1.0, 0.8, 0.36, 0.62))
		else:
			man.setup(Color("6d8ba3"), Color("4d6a82"), Color(0.56, 0.78, 1.0, 0.5))
		man.ready_up()
		men.append(man)
	return self

func reset() -> void:
	settle_jobs()
	clock = 0.0
	hits = []
	ends_at = INF
	again_at = INF
	bind = {}
	phase = "fight"
	locked = [0.0, 0.0]
	jam = 0.0
	tangle = 0.0
	last_broken = {}
	trail = []
	retracing = 0
	backs = 0
	yields = random.randi() % 2
	last_clash = -1.0
	log_lines = []
	rest_for(1.3)
	for i in 2:
		var at := Transform3D(Basis(Vector3.UP, PI * i), Vector3((i - 0.5) * START, 0, 0))
		if i == 0 and lefty:
			at.basis = at.basis * Basis.from_scale(Vector3(1, 1, -1))
		var guards: Array = SparLine.from_guard.keys()
		var guard: String = guards[random.randi() % guards.size()]
		while random.randf() < SparPlan.strange(guard) * 1.3:
			guard = guards[random.randi() % guards.size()]
		men[i].take_guard(guard, at)
		men[i].think_at = 0.5 + random.randf() * 0.6

func _exit_tree() -> void:
	settle_jobs()

func settle_jobs() -> void:
	for man in jobs:
		if jobs[man].task >= 0:
			WorkerThreadPool.wait_for_task_completion(jobs[man].task)
	jobs.clear()
	for man in men:
		man.thinking = false

func tick(delta: float) -> void:
	clock += delta
	collect()
	if back_out():
		return
	var clean := [men[0].keep(), men[1].keep()]
	remember(clean)
	var stuck := phase == "part" and clock < parting + 0.9 and draw_back(delta)
	for i in 2:
		var man := men[i]
		man.was = man.now
		man.was_at = man.time
		man.ease_back(delta, man.play(delta, phase == "fight" and not man.landed and not man.blow_on() and not bind.has("on"), random))
		var goal := 1.0
		if phase == "held" or stuck or phase == "fight" and man.landed:
			goal = 0.0
		elif phase == "fight" and struck(i):
			goal = HURT
		elif bind.has("on") and clock - bind.on < STAY and not man.line.winding():
			goal = PRESS
		man.haste = move_toward(man.haste, goal, delta / 0.16)
		if phase == "held" or not man.landing.is_empty():
			man.undo = 0.0
		if man.undo > 0.0:
			man.undo -= delta
			man.haste = 0.0
			man.time = maxf(man.line.links[0].start, man.time - delta)
		else:
			man.time = minf(man.time + delta * man.haste * man.line.pace(man.time), maxf(man.line.length, man.time))
		man.walk()
		man.reel(delta)
		man.drive(stroll(i), delta)
		man.tidy(delta)
		man.step_around(delta)
	keep_apart(delta)
	show_men()
	settle()
	keep_rhythm()
	guarantee(clean)
	match phase:
		"fight":
			for i: int in turns():
				if (men[i].landed or struck(i)) and men[i].haste == 0.0:
					men[i].come_down()
				consider(i)
			if clock >= ends_at:
				phase = "held"
				tangle = 0.0
				again_at = clock + random.randf_range(HOLD.x, HOLD.y)
				finish()
			elif ends_at == INF and (at_a_lock(delta) or tangled(delta)):
				phase = "part"
				parting = clock
				settling = [true, true]
				for man in men:
					man.refused.clear()
				note("they break off")
				for man in men:
					man.think_at = clock
				broke_off.emit()
		"held":
			for man in men:
				if man.haste == 0.0:
					man.come_down()
			if clock >= again_at:
				phase = "part"
				parting = clock
				settling = [true, true]
				for man in men:
					man.refused.clear()
				for i in 2:
					men[i].think_at = clock + (0.12 * random.randf() if struck(i) else 0.05)
		"part":
			var done := true
			for i: int in turns():
				if men[i].stuck > BLOCKED and men[i].time < men[i].line.length - 0.05:
					recover(i)
				if men[i].stuck > 0.0 and men[i].haste == 0.0 and men[i].undo <= 0.0:
					men[i].come_down()
			for i in 2:
				if settling[i] and men[i].open_to_act() and clock >= men[i].think_at and gap() < 3.0 and not men[i].line.links[-1].act == "back":
					var line := men[i].line.fork()
					line.call_up(SparLine.lib.acts["back"][line.guard][0], men[i].time, "back", false, clock)
					SparPlan.aim(line, men[i].time, SparPlan.row(men[1 - i].line, men[1 - i].time), false)
					men[i].follow(line)
				elif settling[i] and men[i].line.links[-1].act == "back" and men[i].open_to_act() and gap() > 2.2:
					settling[i] = false
					if random.randf() < FRESH:
						settle_in(i)
				if men[i].time < men[i].line.length - 0.3 or gap() < 2.2:
					done = false
			if done:
				phase = "fight"
				backs = 0
				hits = []
				ends_at = INF
				bind = {}
				yields = random.randi() % 2
				rest_for(1.6)
				for i in 2:
					men[i].landed = false
					men[i].think_at = clock + 0.1 + random.randf() * 0.3

func recover(i: int) -> bool:
	var man := men[i]
	var other := men[1 - i]
	var holds := []
	var wide := ANY_REST if man.stuck > 2.5 * BLOCKED else 1.0
	for guard: String in SparLine.lib.acts["back"]:
		var id: String = SparLine.lib.acts["back"][guard][0]
		if id in man.refused:
			continue
		var hold := man.grasp(id, other.centre())
		if hold.hilt < NEAR_REST.hilt * wide and hold.stride < NEAR_REST.stride * wide and hold.spin < NEAR_REST.spin * wide:
			hold.far = hold.hilt + 0.5 * hold.stride + 0.25 * hold.spin + 0.2 * hold.bent
			holds.append(hold)
	if holds.is_empty():
		count("cannot recover")
		if man.stuck > 5.0 * BLOCKED:
			man.refused.clear()
			man.give *= 0.8
		return false
	var best: Dictionary = holds.reduce(func(a: Dictionary, b: Dictionary) -> Dictionary: return a if a.far < b.far else b)
	man.refused.append(best.id)
	var line := SparLine.at_sword(best.id, best.at, best.off, clock, "back")
	SparPlan.aim(line, 0.0, SparPlan.row(other.line, other.time), false)
	line.links[0].melt = maxf(SparLine.MELT + 0.25 * best.hilt, best.spin / TURNS) * UNHURRIED
	if not man.can_take(line):
		count("no way to recover")
		return false
	man.take_up(line)
	man.now = man.shape()
	man.stuck = 0.0
	man.undo = 0.0
	man.landing = {}
	settling[i] = true
	count("recovers")
	note("%s recovers into %s" % ["AB"[i], best.id])
	return true

func rest_for(most: float) -> void:
	busy = -INF
	enough = INF
	bold = random.randi() % 2
	lull = clock + minf(most, PAUSE.x + (PAUSE.y - PAUSE.x) * random.randf() ** 1.6)

func keep_rhythm() -> void:
	if phase != "fight" or ends_at < INF:
		return
	for man in men:
		if man.blow_on():
			if enough == INF:
				enough = clock + random.randf_range(ENOUGH.x, ENOUGH.y)
			busy = clock
			man.measure_till = 0.0
	if busy > lull - PAUSE.y and busy > -INF and clock - busy > OVER:
		rest_for(PAUSE.y)

func resting() -> bool:
	return clock < lull and busy == -INF or clock > enough

func settle_in(i: int) -> void:
	var man := men[i]
	var ids: Array = SparLine.from_guard[man.line.guard]
	var shares := ids.map(func(id: String) -> float: return RESTS.get(String(SparLine.lib.moves[id].to).get_slice("_", 0), 0.0))
	var left: float = random.randf() * shares.reduce(func(a: float, b: float) -> float: return a + b, 0.0)
	for k in ids.size():
		left -= shares[k]
		if left <= 0.0 and shares[k] > 0.0:
			var line := man.line.fork()
			line.call_up(ids[k], man.time, "", false, clock)
			SparPlan.aim(line, man.time, SparPlan.row(men[1 - i].line, men[1 - i].time), false)
			man.follow(line)
			return

func stroll(i: int) -> Vector3:
	var man := men[i]
	var other := men[1 - i]
	var toward := SparPlan.level(other.centre() - man.centre()).normalized()
	if phase == "part" and (settling[i] and clock >= man.think_at and gap() < OUT_OF_REACH.x or gap() < FARTHEST and blades_near()):
		return -toward * (LEAVES if gap() < OUT_OF_REACH.x else CLEARS) * steady(man)
	if phase != "fight" or ends_at < INF or man.landed or bind.has("on") or not man.resting():
		return Vector3.ZERO
	if clock < man.gives_till:
		return -toward * SparPlan.BACKWARD
	if clock > man.measure_till:
		var from := OUT_OF_REACH if resting() else IN_REACH if i == bold else EDGE_OF_REACH
		man.measure = random.randf_range(from.x, from.y)
		man.measure_till = clock + 0.5 + random.randf() * 1.1
	var far := gap() - man.measure
	return toward * clampf((far - signf(far) * 0.06) * 2.5, -1.0, FORWARD) if absf(far) > 0.06 else Vector3.ZERO

func back_out() -> bool:
	if retracing <= 0:
		if jam < HOPELESS or phase != "part" or trail.is_empty():
			return false
		backs += 1
		retracing = RETRACE * backs
		count("rewinds")
		jam = 0.0
	var clean := [men[0].keep(), men[1].keep()]
	for i in 2:
		men[i].was = men[i].now
		men[i].was_at = men[i].time
	var to: Array = trail[-1]
	var far := maxf(men[0].far_from(to[0]), men[1].far_from(to[1]))
	if far > SMOOTH:
		var part := [men[0].toward(to[0], SMOOTH / far), men[1].toward(to[1], SMOOTH / far)]
		for i in 2:
			men[i].retrace(part[i])
		if broken(clean).is_empty():
			return true
	trail.pop_back()
	retracing = mini(retracing - 1, trail.size())
	for i in 2:
		men[i].retrace(to[i])
	if retracing <= 0:
		parting = clock
		widest = 0.0
		for i in 2:
			men[i].refused.clear()
			if men[i].line.links[-1].act != "back" and men[i].time < men[i].line.length - 0.05:
				for k in 3:
					if recover(i):
						break
	return true

func remember(clean: Array) -> void:
	if not trail.is_empty() and absf(trail[-1][0].time - clean[0].time) + absf(trail[-1][1].time - clean[1].time) < 0.004 and maxf(men[0].far_from(marked[0]), men[1].far_from(marked[1])) < SMOOTH:
		trail[-1] = clean
		return
	marked = clean
	trail.append(clean)
	if trail.size() > TRAIL:
		trail.pop_front()

static func steady(man: SparMan) -> float:
	return clampf(1.5 - man.beyond() / 0.1, 0.0, 1.0)

func blades_near() -> bool:
	return SparClear.gap(men[0].now.cross, men[0].now.tip, men[1].now.cross, men[1].now.tip) < CLEAR_OF

func tangled(delta: float) -> bool:
	tangle = tangle + delta if bind.has("on") or jam > 0.0 else maxf(0.0, tangle - delta * UNTANGLES)
	if tangle < TANGLED:
		return false
	tangle = 0.0
	return true

func at_a_lock(delta: float) -> bool:
	for i in 2:
		var man := men[i]
		locked[i] = locked[i] + delta if absf(man.time - man.was_at) < 0.0008 and man.time < man.line.length - 0.02 else 0.0
	if maxf(locked[0], locked[1]) < LOCKED:
		return false
	locked = [0.0, 0.0]
	return true

func broken(clean: Array) -> Dictionary:
	var a0: Dictionary = clean[0].now
	var b0: Dictionary = clean[1].now
	var a := men[0].now
	var b := men[1].now
	var out := SparClear.crosses(a0, a, b0, b)
	for i: int in turns():
		if out.size() < 2:
			out = SparClear.pierces(clean[i].now, men[i].now, clean[1 - i].now, men[1 - i].now)
			out.by = i
	if out.size() < 2:
		out = SparClear.bodies(a0, a, b0, b)
	for i: int in turns():
		if out.is_empty() and men[i].give.length() > 0.02:
			out = SparClear.pierces(clean[i].now, men[i].now, clean[i].now, men[i].now, 0)
			if not out.is_empty() and as_solved(i, out.shape):
				out = {}
			if not out.is_empty():
				out.kind = "own"
				out.by = i
	for i: int in turns():
		if out.is_empty() and men[i].off_track():
			out = SparClear.limbs(clean[i].now, men[i].now)
			if not out.is_empty():
				out.by = i
	return out

static func on_leg(shape: int) -> bool:
	return SparClear.homes[shape].get_slice(".", 0) in ["foot", "toes", "shin"]

func as_solved(i: int, part: int) -> bool:
	var man := men[i]
	var give := man.give
	man.give = Vector3.ZERO
	man.show_up()
	var deep := SparClear.depth_in(man.now, part)
	man.give = give
	man.show_up()
	return deep > SparClear.DEEP

func guarantee(clean: Array) -> void:
	var out := broken(clean)
	if out.is_empty():
		for man in men:
			man.stuck = maxf(0.0, man.stuck - STEP)
		jam = maxf(0.0, jam - STEP)
		return
	var far := SparPlan.level(clean[1].now.middle - clean[0].now.middle).length()
	if phase != "part" or far < widest + WIDENS or out.kind in ["limbs", "own"]:
		jam += STEP
	widest = maxf(widest, far) if phase == "part" else 0.0
	var by: int = out.get("by", yields if is_equal_approx(men[0].haste, men[1].haste) else 0 if men[0].haste < men[1].haste else 1)
	var tried := [men[0].keep(), men[1].keep()]
	var axis := SparPlan.level(men[1].centre() - men[0].centre()).normalized()
	var normal := axis
	if out.has("way"):
		normal = SparPlan.level(out.way).normalized() * (-1.0 if out.kind == "steel" and by == 0 else 1.0)
		if SparPlan.level(out.way).length() < 0.3 * (out.way as Vector3).length():
			normal = axis
	var long := men[by].stuck > UNTIE
	var used := WAYS
	var order := range(WAYS if long or jam > JAMMED else 5)
	if jam > JAMMED:
		order = order.slice(2) + [0, 1]
	var legs: bool = out.kind == "limbs" and on_leg(out.shape) and on_leg(out.other)
	if legs:
		order = [2, 3] + order.filter(func(way: int) -> bool: return way != 2 and way != 3)
	for way: int in order:
		for i in 2:
			men[i].go_back(clean[i])
		match way:
			0, 1:
				var goes := 1 - by if way == 0 else by
				men[goes].go_back(tried[goes])
			2, 3 when legs:
				men[1 - by].go_back(tried[1 - by])
				var foot := men[by].moving_foot()
				men[by].feet_apart(PART, foot if way == 2 else 1 - foot)
			2, 3 when out.kind in ALONE:
				if way == 2:
					men[by].time = minf(men[by].line.length, men[by].time + STEP)
				men[by].give *= 0.9
				if way == 3 and phase == "part" and out.kind == "wrist":
					men[0].shove(-axis * PART * steady(men[0]))
					men[1].shove(axis * PART * steady(men[1]))
			2, 3:
				var off := (normal if way == 2 else (normal + axis).normalized()) * PART
				men[0].shove(-off)
				men[1].shove(off)
			4:
				for i in 2:
					if i == by or out.kind == "guards":
						men[i].shove(SparPlan.level(clean[i].now.cross - clean[i].now.tip).normalized() * PART)
			5, 6:
				var man := men[by if way == 5 else 1 - by]
				man.time = maxf(man.line.links[0].start, man.time - 1.2 * STEP)
				men[0].shove(-axis * PART * 0.5)
				men[1].shove(axis * PART * 0.5)
			_:
				var man := men[random.randi() % 2]
				man.shove(Vector3(random.randf_range(-1, 1), 0, random.randf_range(-1, 1)) * PART)
				man.lean_on(Vector3(random.randf_range(-1, 1), random.randf_range(-1, 1), random.randf_range(-1, 1)) * 0.06)
		for man in men:
			man.show_up()
		if broken(clean).is_empty():
			used = way
			break
	if used == WAYS:
		for i in 2:
			men[i].go_back(clean[i])
			men[i].show_up()
	tries[used] = tries.get(used, 0) + 1
	kinds[out.kind] = kinds.get(out.kind, 0) + 1
	last_broken = out
	men[by].haste = 0.0
	men[by].stuck += STEP
	if men[by].stuck > 0.15 and used != WAYS and out.kind not in ALONE and men[by].landing.is_empty() and phase != "held":
		men[by].undo = 0.25
		men[by].stuck = 0.0

func draw_back(delta: float) -> bool:
	var any := false
	for i in 2:
		var man := men[i]
		var other := men[1 - i]
		for part: Array in other.parts():
			var c := Geometry3D.get_closest_points_between_segments(man.now.cross, man.now.tip, part[0], part[1])
			if c[0].distance_to(c[1]) < part[2] + FREE:
				any = true
				var way := SparPlan.level(man.centre() - other.centre()).normalized() * DRAW_BACK * delta
				man.shove(way)
				other.shove(way * -0.4)
				break
	return any

func keep_apart(delta: float) -> void:
	var d := SparPlan.level(men[1].now.spots["chest"].origin - men[0].now.spots["chest"].origin)
	var short := APART - d.length()
	var way := d.normalized()
	if d.length() < 1.6:
		for a: Array in limbs_of(men[0]):
			for b: Array in limbs_of(men[1]):
				var c := Geometry3D.get_closest_points_between_segments(a[0], a[1], b[0], b[1])
				var deep: float = a[2] + b[2] - c[0].distance_to(c[1])
				if deep > maxf(short, 0.0):
					var out := SparPlan.level(c[1] - c[0]).normalized()
					short = deep
					way = (out + d.normalized() * 0.7).normalized() if out.dot(d) > 0.0 else d.normalized()
	var free := [men[0].stepping(), men[1].stepping()]
	if short <= 0.0 and d.length() < BRAKE and (free[0] or free[1]):
		way *= 3.0 * (BRAKE - d.length()) / (BRAKE - APART) * delta
	elif short > 0.0:
		way *= minf(short, 3.0 * delta)
	else:
		return
	var bears := [0.0, 0.0]
	for i in 2:
		bears[i] = (1.0 if free[i] or free[0] == free[1] else 0.0) * men[i].bears()
	if bears[0] + bears[1] < 1.0:
		for i in 2:
			if not free[i]:
				bears[i] += 1.0 - bears[0] - bears[1]
				break
	var all: float = bears[0] + bears[1]
	if all < 0.01:
		if short <= 0.0:
			return
		bears = [0.5, 0.5]
		all = 1.0
	for i in 2:
		men[i].shove(way * bears[i] / maxf(all, 1.0 if short <= 0.0 else all) * (-1.0 if i == 0 else 1.0))

func limbs_of(man: SparMan) -> Array:
	var out := Man.LIMBS.values().map(func(l: Array) -> Array: return [man.now.spots[l[0]].origin, man.now.spots[l[1]].origin, l[2]])
	for side in ["R", "L"]:
		var foot: Vector3 = man.now.spots["foot." + side].origin
		var ball: Vector3 = man.now.spots["toes." + side].origin
		out.append([foot, ball + (ball - foot) * 0.25, 0.05])
	return out

func turns() -> Array:
	return [yields, 1 - yields]

func struck(i: int) -> bool:
	return hits.any(func(h: Dictionary) -> bool: return h.by == 1 - i)

func show_men() -> void:
	for man in men:
		man.put_at(man.time)
		man.bend()
		man.now = man.shape()

func gap() -> float:
	var d := men[1].centre() - men[0].centre()
	return Vector2(d.x, d.z).length()

func consider(i: int) -> void:
	var man := men[i]
	var other := men[1 - i]
	if man.thinking or man.landed or ends_at < INF:
		return
	if feel(i):
		return
	var late := FEEL if bind.has("on") else man.see
	var again := man.may_rethink()
	if not again and (not man.open_to_act() or clock < man.think_at and not (bind.has("on") and clock - bind.on > FEEL)):
		return
	var seen := perceive(other, late)
	if again and (not seen.threat or seen.since <= man.weighed):
		return
	if seen.threat:
		man.weighed = seen.since
	man.thinking = true
	var mine := man.line.fork()
	if again:
		mine.drop_last()
	var ask := {"line": mine, "time": man.line.after(man.time, THINK), "other": seen.line, "at": seen.line.after(seen.time, THINK), "threat": seen.threat, "again": again, "elapsed": seen.elapsed + THINK, "late": other.see, "care": man.care, "clock": clock + THINK, "gap": gap(), "away": SparPlan.level(man.centre() - other.centre()).normalized(), "drift": other.drift, "quiet": resting() or clock > lull + 1.5, "hold": clock > enough or resting() and gap() > STEALS_IN or gap() > THROWS_FROM,
		"rolls": [random.randf(), random.randf(), random.randf()], "shy": -0.55 - IMPATIENT * maxf(0.0, clock - lull)}
	var job := {"task": -1, "ask": ask, "got": {}, "due": clock + THINK, "id": man.line.links[-1].id}
	jobs[man] = job
	if threads:
		job.task = WorkerThreadPool.add_task(decide.bind(job))
	else:
		decide(job)

func feel(i: int) -> bool:
	var man := men[i]
	var other := men[1 - i]
	if not bind.has("on"):
		return false
	if man.bound != bind.on:
		man.bound = bind.on
		man.barred.clear()
		count("bound")
		man.slow_hand = random.randf() * man.see * 0.6
	if clock - bind.on < FEEL + man.slow_hand or man.line.winding() and not man.line.wound(man.time):
		return false
	var seen := perceive(other, FEEL)
	var mark: float = maxf(maxf(bind.on, man.line.links[0].begun if man.line.winding() else -INF), seen.since if seen.line.winding() else -INF)
	if man.felt == mark:
		return false
	man.felt = mark
	var holds := []
	var side: float = bind.side * (-1.0 if man.line.place.basis.determinant() < 0.0 else 1.0)
	for id: String in SparLine.WINDS:
		if (side > 0.0) != id.ends_with("R") or id in man.barred:
			continue
		var hold := man.grasp(id, other.centre())
		if hold.hilt < NEAR_HILT and hold.bent < NEAR_BLADE and hold.stride < NEAR_FEET:
			holds.append(hold)
	count("felt")
	if holds.is_empty():
		count("no hold near")
		return false
	man.thinking = true
	var ask := {"line": man.line.fork(), "time": man.time, "other": seen.line, "at": seen.line.after(seen.time, THINK), "care": man.care, "clock": clock + THINK, "side": bind.side, "press": maxf(0.0, STAY - clock + bind.on), "holds": holds, "again": false, "rolls": [random.randf()]}
	var job := {"task": -1, "ask": ask, "got": {}, "due": clock + THINK, "id": man.line.links[-1].id}
	jobs[man] = job
	if threads:
		job.task = WorkerThreadPool.add_task(wind.bind(job))
	else:
		wind(job)
	return true

static func wind(job: Dictionary) -> void:
	var got := SparPlan.in_bind(job.ask)
	bring(got)
	job.got = got

func perceive(man: SparMan, late: float) -> Dictionary:
	var line := man.line.fork()
	if line.winding() and line.links[0].begun > clock - late and not man.past.is_empty():
		return {"line": man.past.line.fork(), "time": man.past.time, "threat": false, "elapsed": 99.0, "since": -INF}
	var elapsed := 99.0
	var since := -INF
	while line.links.size() > 1 and line.links[-1].begun > clock - late:
		line.drop_last()
	var threat := false
	for link in line.links:
		if link.act != "" and link.act != "back" and link.track.hit >= 0.0 and man.time < link.start + link.track.hit + 0.05:
			threat = not man.landed
			elapsed = minf(elapsed, clock - link.begun)
			since = maxf(since, link.begun)
	return {"line": line, "time": man.time, "threat": threat, "elapsed": elapsed, "since": since}

static func decide(job: Dictionary) -> void:
	var ask: Dictionary = job.ask
	var rolls: Array = ask.rolls
	var got := {"kind": "wait"}
	if ask.threat:
		var reply := SparPlan.answer(ask.line, ask.time, SparPlan.doubts(ask.other, ask.at, ask.elapsed), ask.care, rolls[0], ask.clock, ask.away)
		if not reply.is_empty():
			got = reply
			got.kind = "answer"
	if ask.again:
		bring(got)
		job.got = got
		return
	if got.kind == "wait" and not ask.hold and ask.gap > 0.9:
		var blow := SparPlan.attack(ask.line, ask.time, ask.other, ask.at, ask.late, ask.care, rolls[0], ask.clock, ask.shy + rolls[1] * 0.75, ask.threat, ask.drift)
		if blow.has("plan"):
			got = blow
			got.kind = "attack"
	if got.kind == "wait":
		got = shift(ask)
	bring(got)
	job.got = got

static func bring(got: Dictionary) -> void:
	got.tracks = {}
	if got.has("line"):
		for link: Dictionary in got.line.links:
			if not link.track.has("q"):
				got.tracks[link.id] = SparMan.fetch(link.id)

static func shift(ask: Dictionary) -> Dictionary:
	var line: SparLine = ask.line
	if ask.time < line.length - 0.02 or ask.rolls[1] < 0.94 - SparPlan.strange(line.guard) or not ask.quiet:
		return {"kind": "wait"}
	var other := SparPlan.row(ask.other, ask.at)
	var plans := []
	for plan: Dictionary in SparPlan.moves(line.guard):
		if plan.ids.is_empty() or plan.act != "" and plan.act != "back":
			continue
		var next := SparPlan.carry_out(line, ask.time, plan, other, ask.clock)
		var row := SparPlan.row(next, ask.time)
		var see := SparPlan.meet(row, other)
		if see.b < INF or see.near < 0.6:
			continue
		var chest: int = SparLine.lib.parts.find("chest") * 2 + 2
		var d: Vector3 = row.shapes[-1][chest] - other.shapes[-1][chest]
		var off := maxf(0.0, absf(Vector2(d.x, d.z).length() - 2.8) - 0.3)
		plans.append([-off * 1.4 - (0.3 if plan.act == "back" else 0.0) - 2.5 * SparPlan.strange(next.guard), plan, next])
	if plans.is_empty():
		return {"kind": "wait"}
	var values := PackedFloat32Array()
	for p in plans:
		values.append(p[0])
	var got := SparPlan.pick(values, 0.3, ask.rolls[2])
	return {"kind": "guard", "plan": plans[got[0]][1], "line": plans[got[0]][2], "chance": got[1]}

func collect() -> void:
	for i: int in turns():
		var man := men[i]
		if not jobs.has(man):
			continue
		var job: Dictionary = jobs[man]
		if clock < job.due - 0.001:
			continue
		if job.task >= 0:
			if not WorkerThreadPool.is_task_completed(job.task):
				continue
			WorkerThreadPool.wait_for_task_completion(job.task)
		jobs.erase(man)
		man.thinking = false
		var got: Dictionary = job.got
		if phase != "fight" or ends_at < INF:
			continue
		if job.ask.has("holds") and got.kind == "wait":
			count("stays")
		if got.kind == "wind":
			if not bind.has("side"):
				continue
			var hold := man.grasp(got.plan.ids[0], men[1 - i].centre())
			var line: SparLine = got.line
			line.links[0].off = hold.off
			line.links[0].melt = maxf(SparLine.MELT + 0.25 * hold.hilt, hold.spin / TURNS)
			line.place = hold.at
			SparMan.tracks.merge(got.tracks)
			if not man.can_take(line):
				man.barred.append(got.plan.ids[0])
				man.felt = -1.0
				count("refused")
				continue
			man.take_up(line)
			man.think_at = clock + 0.1
			note("%s wind %s (%.0f%%)" % ["AB"[i], got.plan.ids[0], got.chance * 100])
			called.emit(i, {"kind": "wind", "act": got.plan.act, "ids": got.plan.ids, "chance": got.chance, "from": "", "to": line.guard, "openings": got.openings, "see": got.see})
			continue
		if got.kind != "wait" and not fits(man, job):
			got = {"kind": "wait"}
		if got.kind == "wait":
			man.think_at = clock + 0.08 + random.randf() * 0.25
			continue
		if got.plan.has("void"):
			man.gives_till = clock + SparPlan.RUN
			man.measure = OUT_OF_REACH.y
			man.measure_till = man.gives_till + 0.3
			if not job.ask.again:
				man.think_at = clock + 0.3
				count("gives way")
				called.emit(i, {"kind": "answer", "act": "void", "ids": [], "chance": got.chance, "from": man.line.guard, "to": man.line.guard, "openings": 0, "see": got.see})
				continue
		if got.plan.ids.is_empty() and not job.ask.again:
			man.think_at = clock + 0.08
			continue
		SparMan.tracks.merge(got.tracks)
		man.follow(got.line)
		man.think_at = clock + (0.1 if got.kind != "guard" else 0.3 + random.randf() * 0.6)
		note("%s %s %s (%.0f%%) from %s" % ["AB"[i], got.kind, got.plan.act if got.plan.act else str(got.plan.ids), got.chance * 100, job.ask.line.guard])
		called.emit(i, {"kind": got.kind, "act": got.plan.act, "ids": got.plan.ids, "chance": got.chance, "from": job.ask.line.guard, "to": got.line.guard, "openings": got.get("openings", 0), "see": got.get("see", {})})

func fits(man: SparMan, job: Dictionary) -> bool:
	var kept: Array = job.got.line.links
	var old := man.line.links
	if job.ask.again and man.time > old[-1].start - 0.02:
		return false
	var first: Dictionary = kept[kept.size() - job.got.plan.ids.size()] if not job.got.plan.ids.is_empty() else kept[-1]
	return job.got.plan.ids.is_empty() or first.start > man.time - 0.03

func settle() -> void:
	var a := men[0]
	var b := men[1]
	cross_blades(a, b)
	for i: int in turns():
		strike(i)
		run_on(i)
	for k in 3:
		var moved := false
		for i: int in turns():
			if clear_body(men[i], men[1 - i]):
				moved = true
		if not moved:
			break
		show_men()

func blade(man: SparMan) -> Dictionary:
	return {"grip": man.anchor, "cross": man.now.cross, "tip": man.now.tip}

func cross_blades(a: SparMan, b: SparMan) -> void:
	var sign: float = side_of(a.was, b.was, bind.get("side", 0.0))
	var steps := clampi(ceili(maxf(a.was.tip.distance_to(a.now.tip), b.was.tip.distance_to(b.now.tip)) / 0.03), 1, 12)
	var close := false
	var apart := INF
	for s in range(1, steps + 1):
		var u := s / float(steps)
		var a0: Vector3 = a.was.cross.lerp(a.now.cross, u)
		var a1: Vector3 = a.was.tip.lerp(a.now.tip, u)
		var b0: Vector3 = b.was.cross.lerp(b.now.cross, u)
		var b1: Vector3 = b.was.tip.lerp(b.now.tip, u)
		var c := Geometry3D.get_closest_points_between_segments(a0, a1, b0, b1)
		var al := c[0].distance_to(a0) / Man.BLADE
		var bl := c[1].distance_to(b0) / Man.BLADE
		if al < 0.004 or al > 0.996 or bl < 0.004 or bl > 0.996:
			apart = INF
			if not close:
				sign = 0.0
			continue
		apart = c[0].distance_to(c[1])
		var side := Steel.side(a0, a1, b0, b1)
		if sign == 0.0:
			sign = signf(side)
		if side * sign < 0.0 or c[0].distance_to(c[1]) < TOUCH:
			close = true
	if not close:
		if apart > LEAVE:
			bind.erase("on")
		if sign == 0.0:
			bind.erase("side")
		else:
			bind.side = sign
		return
	bind.side = sign
	if bind.has("on") and (a.line.winding() or b.line.winding()):
		var c := Geometry3D.get_closest_points_between_segments(a.now.cross, a.now.tip, b.now.cross, b.now.tip)
		bind.fa = SparPlan.firmness(a.striking() or a.line.winding(), c[0].distance_to(a.now.cross) / Man.BLADE)
		bind.fb = SparPlan.firmness(b.striking() or b.line.winding(), c[1].distance_to(b.now.cross) / Man.BLADE)
	var x := blade(a)
	var y := blade(b)
	var met := false
	var turn_a := Vector3.ZERO
	var turn_b := Vector3.ZERO
	for k in 6:
		var c := Geometry3D.get_closest_points_between_segments(x.cross, x.tip, y.cross, y.tip)
		var al: float = c[0].distance_to(x.cross) / Man.BLADE
		var bl: float = c[1].distance_to(y.cross) / Man.BLADE
		if al < 0.004 or al > 0.996 or bl < 0.004 or bl > 0.996:
			break
		var n: Vector3 = (x.tip - x.cross).cross(y.tip - y.cross)
		if n.length() < 1e-5:
			break
		n = n.normalized() * sign
		var deep := TOUCH + 0.002 - n.dot(x.cross - y.cross)
		if deep <= 0.0:
			break
		if not met:
			met = true
			if not bind.has("on"):
				bind.on = clock
				if clock - last_clash > 0.12:
					touched.emit((c[0] + c[1]) / 2.0, "bind")
					note("blades meet, %.0f and %.0f cm from the crossguards" % [al * 96, bl * 96])
				last_clash = clock
				bind.fa = SparPlan.firmness(a.striking(), al)
				bind.fb = SparPlan.firmness(b.striking(), bl)
		var fa: float = bind.fa ** 2
		var fb: float = bind.fb ** 2
		var wa := fb / (fa + fb)
		turn_a = push(a, x, c[0], n * deep * wa)
		turn_b = push(b, y, c[1], -n * deep * (1.0 - wa))
	if met:
		var full := not a.lean_on(around(a, x))
		full = not b.lean_on(around(b, y)) or full
		if full:
			for man: SparMan in [a, b]:
				man.haste = maxf(man.haste - 0.25, 0.25)
		show_men()

static func side_of(a: Dictionary, b: Dictionary, or_else: float) -> float:
	var c := Geometry3D.get_closest_points_between_segments(a.cross, a.tip, b.cross, b.tip)
	var al := c[0].distance_to(a.cross) / Man.BLADE
	var bl := c[1].distance_to(b.cross) / Man.BLADE
	if minf(al, bl) < 0.004 or maxf(al, bl) > 0.996:
		return or_else
	return signf(Steel.side(a.cross, a.tip, b.cross, b.tip))

func push(man: SparMan, it: Dictionary, at: Vector3, way: Vector3) -> Vector3:
	var arm: Vector3 = at - it.grip
	var turn := arm.cross(way) / maxf(arm.length_squared(), 0.01)
	var q := Quaternion(turn.normalized(), turn.length()) if turn.length() > 1e-7 else Quaternion.IDENTITY
	it.cross = it.grip + q * (it.cross - it.grip)
	it.tip = it.grip + q * (it.tip - it.grip)
	it.q = (q * it.get("q", Quaternion.IDENTITY)).normalized()
	return turn

func around(_man: SparMan, it: Dictionary) -> Vector3:
	var q: Quaternion = it.get("q", Quaternion.IDENTITY)
	if q.w < 0:
		q = -q
	return q.get_axis() * q.get_angle() if q.get_angle() > 1e-6 else Vector3.ZERO

func strike(i: int) -> void:
	var man := men[i]
	var other := men[1 - i]
	if phase != "fight" or not man.striking():
		return
	var x := Steel.body(man.was, man.now, other.parts())
	if x.is_empty() or x.u <= 0.0:
		return
	var speed: float = (man.now.cross.lerp(man.now.tip, x.along / Man.BLADE)).distance_to(man.was.cross.lerp(man.was.tip, x.along / Man.BLADE)) / STEP
	var with := edge(man, x.along)
	if speed < (WOUND[with] * (AT_WORK if man.line.winding() and with not in ["flat", "blade"] else 1.0)):
		return
	man.landed = true
	man.haste = 0.0
	man.time = lerpf(man.was_at, man.time, x.u)
	var hit := {"by": i, "part": x.part, "at": x.at, "time": clock, "act": man.acting().act, "with": with, "speed": speed, "bind": bind.has("on") or clock - last_clash < AFTERWARDS}
	hits.append(hit)
	var blow: Vector3 = SparPlan.level(man.now.cross.lerp(man.now.tip, x.along / Man.BLADE) - man.was.cross.lerp(man.was.tip, x.along / Man.BLADE)).normalized()
	other.stagger = (blow + SparPlan.level(other.centre() - man.centre()).normalized()).normalized() * minf(speed, 10.0) * STAGGER
	note("%s hits the %s with the %s at %.0f m/s" % ["AB"[i], x.part, hit.with, speed])
	touched.emit(x.at, "hit")
	if ends_at == INF:
		ends_at = clock + AFTER
	show_men()

func run_on(i: int) -> void:
	var man := men[i]
	var other := men[1 - i]
	if phase != "fight" or man.landed or hits.any(func(h: Dictionary) -> bool: return h.by == i):
		return
	if man.now.tip.distance_to(other.centre()) > 1.2:
		return
	var way: Vector3 = (man.now.tip - man.now.cross).normalized()
	var before := other.parts_of(other.was)
	var after := other.parts()
	for k in after.size():
		var at := Geometry3D.get_closest_point_to_segment(man.now.tip, after[k][0], after[k][1])
		if man.now.tip.distance_to(at) > after[k][2] + 0.006:
			continue
		var along: float = clampf(at.distance_to(after[k][0]) / maxf(after[k][0].distance_to(after[k][1]), 0.001), 0.0, 1.0)
		var came: Vector3 = at - (before[k][0] as Vector3).lerp(before[k][1], along)
		var speed: float = (man.now.tip - man.was.tip - came).dot(way) / STEP
		if speed < WOUND.point or (at - man.now.tip).normalized().dot(way) < 0.5:
			continue
		hits.append({"by": i, "part": after[k][3], "at": man.now.tip, "time": clock, "act": "point", "with": "point", "speed": speed, "bind": bind.has("on") or clock - last_clash < AFTERWARDS})
		other.haste = 0.0
		note("%s runs onto the point with the %s at %.1f m/s" % ["AB"[1 - i], after[k][3], speed])
		touched.emit(man.now.tip, "hit")
		if ends_at == INF:
			ends_at = clock + AFTER
		return

func edge(man: SparMan, along: float) -> String:
	var z: Vector3 = (man.now.tip - man.now.cross).normalized()
	var way: Vector3 = man.now.cross.lerp(man.now.tip, along / Man.BLADE) - man.was.cross.lerp(man.was.tip, along / Man.BLADE)
	if way.length() < 1e-6:
		return "blade"
	way = way.normalized()
	if along > 0.88 and way.dot(z) > 0.7:
		return "point"
	var lean: float = way.dot(man.now.edge)
	return "long edge" if lean > 0.4 else "short edge" if lean < -0.4 else "flat"

func clear_body(man: SparMan, other: SparMan) -> bool:
	var it := blade(man)
	var before := other.parts_of(other.was)
	var after := other.parts()
	var any := false
	var first := Vector3.ZERO
	var poked := Vector3.ZERO
	for k in 4:
		var most := 0.0015
		var spot := []
		for i in after.size():
			var out := out_of(man, it, before[i], after[i])
			if not out.is_empty() and out[1].length() > most:
				most = out[1].length()
				spot = out
		if spot.is_empty():
			break
		if not any:
			first = spot[1]
		any = true
		if absf(spot[1].normalized().dot((it.tip - it.cross).normalized())) > 0.7:
			poked = spot[1]
			break
		push(man, it, spot[0], spot[1])
	if not any:
		return false
	var free := man.lean_on(around(man, it))
	if poked != Vector3.ZERO:
		man.time = man.was_at
		man.haste = 0.0
	if not free or poked != Vector3.ZERO:
		man.haste = 0.0
		if phase == "held":
			return true
		man.time = man.was_at
		other.time = other.was_at
		other.haste = minf(other.haste, 0.3)
		var off := SparPlan.level(other.centre() - man.centre()).normalized()
		if first.length() > 0.004:
			var out := SparPlan.level(-first).normalized()
			off = (out + off * 0.5).normalized() if out.dot(off) > -0.3 else off
		var far := clampf(first.length(), GIVE_WAY * STEP, FORCED)
		other.shove(off * far * 0.6)
		man.shove(off * far * -0.4)
	return true

func out_of(man: SparMan, it: Dictionary, before: Array, after: Array) -> Array:
	var c := Geometry3D.get_closest_points_between_segments(it.cross, it.tip, after[0], after[1])
	var away := c[0] - c[1]
	var wide: float = after[2] + SparShell.STEEL + 0.001
	if away.length() > wide + 0.7:
		return []
	var old := Geometry3D.get_closest_points_between_segments(man.was.cross, man.was.tip, before[0], before[1])
	var side := old[0] - old[1]
	var inside := away.length() < wide
	if not inside and side.dot(away) < 0.0:
		for s in range(1, 8):
			var u := s / 8.0
			var at := Geometry3D.get_closest_points_between_segments((man.was.cross as Vector3).lerp(it.cross, u), (man.was.tip as Vector3).lerp(it.tip, u), (before[0] as Vector3).lerp(after[0], u), (before[1] as Vector3).lerp(after[1], u))
			if at[0].distance_to(at[1]) < wide * 0.7:
				inside = true
				break
	if not inside or away.length() < 1e-5:
		return []
	var way := away.normalized()
	if side.dot(way) < 0.0:
		way = -way
	return [c[0], way * (wide - away.dot(way))]

func finish() -> void:
	var by := {}
	for h in hits:
		by[h.by] = true
	scored.emit({"won": 2 if by.size() == 2 else by.keys()[0], "hits": hits.duplicate()})

func count(what: String) -> void:
	tally[what] = tally.get(what, 0) + 1

func note(words: String) -> void:
	log_lines.append("%.2f %s" % [clock, words])
