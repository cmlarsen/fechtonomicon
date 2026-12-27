extends SceneTree

const STEP := 1.0 / 60.0
const LONG := 60.0

var ring: SparRing
var all: Array[Dictionary] = []
var it := {}
var gaps := PackedFloat32Array()
var idle := PackedFloat32Array()
var leaving := PackedFloat32Array()
var hit_at := {}
var waits := []

func _init() -> void:
	run.call_deferred()

func run() -> void:
	ring = SparRing.new()
	root.add_child(ring)
	ring.threads = false
	ring.setup()
	for man in ring.men:
		man.see = Spar.SKILL[1].see
		man.care = Spar.SKILL[1].care
	ring.called.connect(called)
	ring.touched.connect(func(_at: Vector3, kind: String) -> void:
		if not it.is_empty() and kind == "bind":
			it.binds += 1
			if it.bound == INF: it.bound = ring.clock)
	for s in range(int(OS.get_environment("SEED")), int(OS.get_environment("SEED")) + int(OS.get_environment("N"))):
		ring.random.seed = s
		ring.reset()
		it = {}
		hit_at = {}
		waits = []
		var ended := -1.0
		while ring.clock < LONG:
			ring.tick(STEP)
			var on := ring.men[0].blow_on() or ring.men[1].blow_on()
			for w: Array in waits:
				if absf(ring.clock - w[1]) < STEP * 0.6:
					var e: Dictionary = w[0]
					e.steps.append(step(w[2], feet(w[3]), w[3]))
			if not ring.hits.is_empty() and not it.is_empty() and it.hits == 0:
				it.hits = ring.hits.size()
				hit_at = {"t": ring.clock, "by": ring.hits[0].by, "at": gap(), "last": gap()}
			if not hit_at.is_empty():
				if ring.men[hit_at.by].drift.length() > 0.3 or ring.men[hit_at.by].line.links[-1].act == "back" or ring.clock - hit_at.t > 3.0:
					leaving.append(ring.clock - hit_at.t)
					hit_at = {}
			if on or not ring.hits.is_empty() and ring.phase != "part":
				if not it.is_empty():
					it.end = ring.clock
			elif not it.is_empty() and ring.clock - it.end > 0.35:
				ended = it.end
				it.hits = maxi(it.hits, ring.hits.size())
				all.append(it)
				it = {}
			if it.is_empty() and ended >= 0.0 and ring.clock > ended + 0.5:
				idle.append(gap())
			if not it.is_empty() and it.t == ring.clock and ended >= 0.0:
				gaps.append(it.t - ended)
				ended = -1.0
	report()
	quit()

func called(i: int, w: Dictionary) -> void:
	var stroke: bool = w.act in SparPlan.ACTS or w.kind == "wind" or w.act in SparPlan.FEINTS
	if it.is_empty():
		if not stroke:
			return
		it = {"t": ring.clock, "end": ring.clock, "by": i, "strokes": 0, "feint": false, "from": gap(), "binds": 0, "bound": INF, "hits": 0, "first": "", "answer": INF, "steps": []}
		it.feint = feints(w)
	elif i != it.by and it.first == "":
		it.first = "step back" if w.act in ["void", "back"] else "stroke" if stroke else "guard only"
		it.answer = ring.clock - it.t
	if stroke:
		it.strokes += 1
		var link := ring.men[i].line.links[-1]
		waits.append([it, ring.clock + ring.men[i].line.seconds_to(ring.men[i].time, link.start + maxf(link.track.hit, 0.3)), feet(i), i])

func feints(w: Dictionary) -> bool:
	return w.act in SparPlan.FEINTS or w.ids.any(func(id: String) -> bool: return id.get_slice("_", 0) in SparPlan.FEINTS)

func feet(i: int) -> Array:
	return ["foot.R", "foot.L"].map(func(n: String) -> Vector3: return SparPlan.level(ring.men[i].now.spots[n].origin))

func step(a: Array, b: Array, i: int) -> String:
	var to := SparPlan.level(ring.men[1 - i].centre() - ring.men[i].centre()).normalized()
	var was: float = (a[0] - a[1]).dot(to)
	var now: float = (b[0] - b[1]).dot(to)
	if was * now < 0.0 and absf(now) > 0.12:
		return "passing" if (b[0 if now > 0.0 else 1] - a[0 if now > 0.0 else 1]).dot(to) > 0.0 else "back"
	var front := 0 if now > 0.0 else 1
	var went: float = (b[front] - a[front]).dot(to)
	return "lead foot" if went > 0.1 else "back" if went < -0.1 else "none"

func gap() -> float:
	return SparPlan.level(ring.men[1].now.spots["chest"].origin - ring.men[0].now.spots["chest"].origin).length()

func report() -> void:
	var with_hit := all.filter(func(e: Dictionary) -> bool: return e.hits > 0)
	var steps := {}
	var firsts := {}
	var sizes := {}
	var n := 0
	for e in all:
		n += e.strokes
		sizes[e.strokes] = sizes.get(e.strokes, 0) + 1
		var first: String = e.first if e.first else "nothing"
		if first == "stroke":
			first = "stroke, blades met" if e.bound < INF else "stroke, no blade"
		firsts[first] = firsts.get(first, 0) + 1
		for k: String in e.steps:
			steps[k] = steps.get(k, 0) + 1
	print("BOUTS %d exchanges, %d strokes, %d with a hit, %d of them double" % [all.size(), n, with_hit.size(), with_hit.filter(func(e: Dictionary) -> bool: return e.hits > 1).size()])
	print("BOUTS length ", mid(all.map(func(e: Dictionary) -> float: return e.end - e.t)), " gap ", mid(gaps), " strokes in one ", sizes)
	print("BOUTS opens with feint %.0f%%  step: %s" % [100.0 * all.filter(func(e: Dictionary) -> bool: return e.feint).size() / maxf(1, all.size()), shares(steps)])
	print("BOUTS first answer: %s  after %s" % [shares(firsts), mid(all.map(func(e: Dictionary) -> float: return e.answer).filter(func(x: float) -> bool: return x < INF))])
	print("BOUTS binds in %.0f%%, first stroke from %s, between exchanges %s, leaves after hit %s" % [100.0 * all.filter(func(e: Dictionary) -> bool: return e.binds > 0).size() / maxf(1, all.size()), mid(all.map(func(e: Dictionary) -> float: return e.from)), mid(idle), mid(leaving)])

func mid(x: Variant) -> String:
	var y := Array(x)
	y.sort()
	return "[" + " ".join([0.25, 0.5, 0.75].map(func(q: float) -> String: return "%.2f" % y[int(q * (y.size() - 1))] if y.size() else "-")) + "]"

func shares(c: Dictionary) -> String:
	var sum := 0.0
	for k in c:
		sum += c[k]
	var keys := c.keys()
	keys.sort_custom(func(a: String, b: String) -> bool: return c[a] > c[b])
	return ", ".join(keys.map(func(k: String) -> String: return "%s %.0f%%" % [k, 100.0 * c[k] / sum]))
