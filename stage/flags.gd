class_name Flags

static var cuts := false
static var duel := false
static var spar := false
static var drills := false

static func all_on() -> void:
	cuts = true
	duel = true
	spar = true
	drills = true

static func modes() -> Array[String]:
	var out: Array[String] = ["guards"]
	if cuts:
		out.append("cuts")
	out.append("steps")
	if duel:
		out.append("duel")
	if spar:
		out.append("spar")
	return out

static func opponent() -> bool:
	return cuts or duel or spar
