class_name Tradition

const GERMAN := "german-longsword-data"
const SHARED := "General"
const MODERN := ["Daniel Pope", "James Reilly", "AHF (modern)"]
const MODERN_AUTHORS := ["Daniel Pope", "Scholar Victoria", "James Reilly", "James Reilly, The Historical Fencing Channel", "The Historical Fencing Channel", "Academy of Historical Fencing"]
const NAMES := ["originalTerm", "englishTerm"]
const PARTS := ["briefDescription", "fullDescription", "briefApplication", "fullApplication", "attribution", "sources", "original"]
const ALL := [
	{"id": "meyer", "name": "Meyer", "line": "Longsword, 1570", "weapon": "longsword", "school": "meyer", "face": "t-Ochs", "rooms": ["guards", "steps", "lexicon", "quiz", "cuts", "duel", "spar"], "file": GERMAN, "voices": ["Meyer 1570", ""]},
	{"id": "danzig", "name": "RDL", "line": "Longsword, 1400s", "weapon": "longsword", "school": "danzig", "face": "t-OchsRDL", "rooms": ["guards", "steps", "lexicon", "quiz", "cuts"], "file": GERMAN, "voices": ["Danzig"]},
	{"id": "messer", "name": "Messer", "line": "Lecküchner, 1482", "weapon": "messer", "school": "messer", "face": "t-StierR", "rooms": ["guards", "steps", "lexicon", "quiz", "cuts"], "file": "messer-data"},
	{"id": "fiore", "name": "Fiore", "line": "Longsword, about 1410", "weapon": "longsword", "school": "fiore", "face": "t-F_Finestra", "rooms": ["guards", "lexicon"], "file": "italian-longsword-data", "master": "Fiore dei Liberi"},
	{"id": "vadi", "name": "Vadi", "line": "Longsword, 1480s", "weapon": "longsword", "school": "meyer", "face": "", "rooms": ["lexicon"], "file": "vadi-longsword-data"},
	{"id": "capoferro", "name": "Capo Ferro", "line": "Rapier, 1610", "weapon": "rapier", "school": "meyer", "face": "", "rooms": ["lexicon"], "file": "capoferro-rapier-data"},
]

static func find(id: String) -> int:
	return maxi(0, ALL.find_custom(func(t: Dictionary) -> bool: return t.id == id and Flags.tradition(id)))

static func shown() -> Array:
	return range(ALL.size()).filter(func(i: int) -> bool: return Flags.tradition(ALL[i].id))

static func peers(weapon: String, room: String) -> Array:
	return shown().filter(func(i: int) -> bool: return ALL[i].weapon == weapon and room in ALL[i].rooms)

static func read() -> Array:
	return ALL.map(func(t: Dictionary) -> Array: return entries(t) if Flags.tradition(t.id) else [])

static func entries(t: Dictionary) -> Array:
	var records: Array = JSON.parse_string(FileAccess.get_file_as_string("res://data/lexicon/%s.json" % t.file)).records
	if t.has("master"):
		return records.filter(func(e: Dictionary) -> bool: return t.master in e.master)
	if t.has("voices"):
		return records.map(reading.bind(t.voices)).filter(func(e: Dictionary) -> bool: return not e.is_empty())
	return records

static func reading(e: Dictionary, own: Array) -> Dictionary:
	var first := e.duplicate()
	var label: Variant = e.get("interpretationLabel")
	first["label"] = label if label else ""
	var all: Array = [first] + (e.get("interpretations") if e.get("interpretations") else [])
	var mine := all.filter(func(v: Dictionary) -> bool: return v.label in own)
	if mine.is_empty():
		mine = all.filter(func(v: Dictionary) -> bool: return v.label == SHARED)
	if mine.is_empty():
		return {}
	var out := e.duplicate()
	out["interpretationLabel"] = mine[0].label
	for part: String in PARTS:
		out[part] = mine[0].get(part)
	for part: String in NAMES:
		out[part] = mine[0].get(part, e[part])
	if Flags.modern:
		out["interpretations"] = all.filter(func(v: Dictionary) -> bool: return v.label in MODERN)
	else:
		out["interpretations"] = []
		out["sources"] = (out.sources if out.sources else []).filter(func(s: Dictionary) -> bool: return not s.get("author", "") in MODERN_AUTHORS)
	return out
