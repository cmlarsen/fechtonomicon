class_name Deck

const SHARE := {"name": 4, "counter": 3, "use": 3}
const CHOICES := 4
const TRIES := 60

static func read() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://quiz/facts.json"))

static func deal(facts: Dictionary, poses: Dictionary) -> Array:
	var names := mixed(facts.guards.keys())
	var counters := mixed(facts.counters).slice(0, SHARE.counter)
	var asked := counters.map(func(c: Dictionary) -> String: return c.guard)
	var uses := mixed(facts.guards.keys())
	uses = uses.filter(func(g: String) -> bool: return not g in asked) + uses.filter(func(g: String) -> bool: return g in asked)
	var out := []
	for g: String in names.slice(0, SHARE.name):
		out.append(name_card(facts, g))
	for c: Dictionary in counters:
		out.append(card("counter", c.guard, c.ask, c.right, c.wrong, c.why))
	for g: String in uses.slice(0, SHARE.use):
		out.append(use_card(facts, g))
	out = in_order(out)
	for q: Dictionary in out:
		q["place"] = poses[q.guard].pick_random()
	return out

static func name_card(facts: Dictionary, g: String) -> Dictionary:
	var others: Array = facts.guards.keys().filter(func(o: String) -> bool: return o != g and not facts.twins.any(func(pair: Array) -> bool: return g in pair and o in pair))
	return card("name", g, "Which guard is this?", g, others, facts.guards[g].look)

static func use_card(facts: Dictionary, g: String) -> Dictionary:
	var own: Dictionary = facts.guards[g]
	var others: Array = facts.guards.keys().filter(func(o: String) -> bool: return o != g and not o in own.like and not g in facts.guards[o].like)
	return card("use", g, "What is %s good for?" % g, own.use, others.map(func(o: String) -> String: return facts.guards[o].use), own.why)

static func card(kind: String, g: String, ask: String, right: String, wrong: Array, why: String) -> Dictionary:
	var choices := mixed([right] + mixed(wrong).slice(0, CHOICES - 1))
	return {"kind": kind, "guard": g, "ask": ask, "choices": choices, "right": choices.find(right), "why": why}

static func in_order(cards: Array) -> Array:
	var out := []
	for k in TRIES:
		out = mixed(cards)
		if range(1, out.size()).all(func(i: int) -> bool: return out[i].guard != out[i - 1].guard):
			break
	for i in out.size():
		if out[i].kind != "name":
			for j in range(i + 1, out.size()):
				if out[j].kind == "name" and out[j].guard == out[i].guard:
					var late: Dictionary = out[j]
					out[j] = out[i]
					out[i] = late
	return out

static func mixed(cards: Array) -> Array:
	var out := cards.duplicate()
	out.shuffle()
	return out
