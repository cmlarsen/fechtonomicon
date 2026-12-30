extends "res://test/touch.gd"

const PARTS := ["briefDescription", "fullDescription", "briefApplication", "fullApplication"]

func _ready() -> void:
	seed(int(OS.get_environment("SEED")) if OS.get_environment("SEED") != "" else 1)
	stage = load("res://stage.tscn").instantiate()
	add_child(stage)
	records()
	for t in Tradition.ALL.size():
		if "quiz" in Tradition.ALL[t].rooms:
			stage.show_tradition(t)
			stage.enter("home")
			sources(t)
			decks(t)
	print("TOUCH ", bad, " failed" if bad else " all passed")
	get_tree().quit(bad)

func records() -> void:
	Record.file = "user://quiz-facts.json"
	DirAccess.remove_absolute(Record.file)
	check("without a file there are no rounds", Record.read().is_empty())
	var rounds := []
	for r: Array in [[7, 5.0], [9, 6.0], [7, 4.0], [10, 9.0], [8, 3.0]]: rounds = Record.add("meyer", r[0], r[1])
	check("more right answers rank first, then the quicker round", Record.ranked(rounds) == [3, 1, 4, 2, 0])
	Record.add("danzig", 2, 9.0)
	rounds = Record.add("meyer", 1, 3.0)
	var rows := Record.rows(rounds)
	check("a weak round is shown last, with its own rank", rows.map(func(r: Dictionary) -> int: return r.rank) == [1, 2, 3, 4, 6] and rows[-1].latest and rows[-1].right == 1)
	check("the averages count all rounds of the tradition", is_equal_approx(Record.average(rounds, "right"), 7.0) and is_equal_approx(Record.average(rounds, "time"), 5.0) and Record.read().danzig.size() == 1)
	check("the day of a round is told", Record.day(Time.get_unix_time_from_system()) == "Today" and Record.day(Time.get_unix_time_from_datetime_string("2025-11-22T12:00:00")) in ["22 Nov 2025", "23 Nov 2025"])
	var f := FileAccess.open(Record.file, FileAccess.WRITE); f.store_string("{broken"); f.close()
	check("a broken file starts anew", Record.read().is_empty() and Record.add("meyer", 5, 5.0).size() == 1 and Record.read().meyer.size() == 1)
	DirAccess.remove_absolute(Record.file)

func words(e: Dictionary, parts: Array) -> String:
	return stage.plain_name(" ".join(parts.map(func(p: String) -> String: return str(e.get(p, "")))))

func sources(t: int) -> void:
	var name: String = Tradition.ALL[t].name
	var facts: Dictionary = stage.quiz.facts[stage.school]
	var poses: Dictionary = stage.quiz_poses()
	var known: Array = facts.guards.keys()
	check("%s: every guard has its facts, %d of them" % [name, known.size()], known.all(func(g: String) -> bool: return poses.has(g)) and poses.keys().all(func(g: String) -> bool: return g in known))
	for g: String in known:
		check("%s: %s has a card" % [name, g], not stage.lexicon.about(g, t).is_empty())
		if facts.guards[g].use == "": check("%s: %s has no use" % [name, g], false)
		if stage.plain_name(g) in stage.plain_name(facts.guards[g].use): check("%s: the answer names %s" % [name, g], false)
		for o: String in facts.guards[g].like:
			if not o in known: check("%s: %s is like %s, which nobody knows" % [name, g, o], false)
		if Deck.use_card(facts, g).choices.size() != 4 or Deck.name_card(facts, g).choices.size() != 4: check("%s: too few answers for %s" % [name, g], false)
	for pair: Array in facts.twins:
		if not pair.all(func(g: String) -> bool: return g in known): check("%s: twins %s" % [name, pair], false)
	for c: Dictionary in facts.counters:
		var cut: Dictionary = stage.lexicon.about(c.right, t)
		var guard: Dictionary = stage.lexicon.about(c.guard, t)
		var told: bool = not cut.is_empty() and (stage.plain_name(c.guard) in words(cut, PARTS) or stage.plain_name(c.right) in words(guard, PARTS))
		check("%s: the cards say %s against %s" % [name, c.right, c.guard], told)
		check("  and the question names it, with enough wrong answers", c.guard in c.ask and c.wrong.size() >= 3 and not c.right in c.wrong)
		for w: String in c.wrong:
			var other: Dictionary = stage.lexicon.about(w, t)
			if other.is_empty(): check("%s: no card for %s" % [name, w], false)
			elif stage.plain_name(c.guard) in words(other, ["briefDescription", "briefApplication"]): check("%s: the card of %s speaks of %s too" % [name, w, c.guard], false)

func decks(t: int) -> void:
	var name: String = Tradition.ALL[t].name
	var facts: Dictionary = stage.quiz.facts[stage.school]
	var poses: Dictionary = stage.quiz_poses()
	var faults := {}
	var seen := {}
	var rooms := []
	var note := func(what: String) -> void: faults[what] = faults.get(what, 0) + 1
	for k in 400:
		stage.quiz.start(stage.school, poses)
		var deck: Array = stage.quiz.deck
		if deck.size() != 10: note.call("%d cards" % deck.size())
		var tactics := []
		for i in deck.size():
			var q: Dictionary = deck[i]
			seen[q.kind + q.guard] = true
			seen["pose%d" % q.place] = true
			var own := {}
			for c: String in q.choices: own[c] = true
			if own.size() != 4 or q.right < 0: note.call("answers of %s" % q.ask)
			if i > 0 and deck[i - 1].guard == q.guard: note.call("%s twice running" % q.guard)
			if q.kind == "name" and q.guard in tactics: note.call("%s was named before" % q.guard)
			if q.kind == "name" and facts.twins.any(func(p: Array) -> bool: return q.guard in p and p.any(func(o: String) -> bool: return o != q.guard and o in q.choices)): note.call("lookalikes of %s" % q.guard)
			if q.kind != "name": tactics.append(q.guard)
			if stage.term(stage.data.guards[q.place % stage.data.guards.size()]) != q.guard: note.call("the pose of %s" % q.guard)
			stage.quiz.at = i
			stage.quiz.show_card()
			rooms.append(stage.quiz.room())
	check("%s: 400 rounds are in order %s" % [name, faults if faults else ""], faults.is_empty())
	var all: int = facts.guards.size() * 2 + facts.counters.size()
	var stands: int = poses.values().reduce(func(n: int, p: Array) -> int: return n + p.size(), 0)
	check("%s: all %d questions and %d stances come up" % [name, all, stands], seen.size() == all + stands)
	check("%s: the questions leave room for him (%d to %d)" % [name, rooms.min(), rooms.max()], rooms.max() < 480)
	var plain: Font = stage.quiz.fonts[1]
	for g: String in facts.guards:
		if plain.get_multiline_string_size(facts.guards[g].use, HORIZONTAL_ALIGNMENT_LEFT, 390 - 32 - 56, 16).y > 42: check("%s: the use of %s takes more than two lines" % [name, g], false)
