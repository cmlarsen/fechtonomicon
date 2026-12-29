class_name Flags

static var quiz := true
static var cuts := false
static var duel := false
static var spar := false
static var drills := false
static var modern := false
static var attacks := false

static func all_on() -> void:
	quiz = true
	cuts = true
	duel = true
	spar = true
	drills = true
	modern = true
	attacks = true

static func modes() -> Array[String]:
	var out: Array[String] = ["guards", "steps", "lexicon"]
	if quiz:
		out.append("quiz")
	if cuts:
		out.append("cuts")
	if duel:
		out.append("duel")
	if spar:
		out.append("spar")
	return out

static func opponent() -> bool:
	return cuts or duel or spar
