class_name Record

const SHOWN := 5
const MONTHS := ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

static var file := "user://quiz.json"

static func read() -> Dictionary:
	if not FileAccess.file_exists(file):
		return {}
	var json := JSON.new()
	return json.data if json.parse(FileAccess.get_file_as_string(file)) == OK and json.data is Dictionary else {}

static func add(school: String, right: int, time: float) -> Array:
	var all := read()
	var rounds: Array = all.get_or_add(school, [])
	rounds.append({"right": right, "time": time, "at": Time.get_unix_time_from_system()})
	var out := FileAccess.open(file + ".new", FileAccess.WRITE)
	if out:
		out.store_string(JSON.stringify(all))
		out.close()
		DirAccess.rename_absolute(file + ".new", file)
	return rounds

static func ranked(rounds: Array) -> Array:
	var out := range(rounds.size())
	out.sort_custom(func(a: int, b: int) -> bool:
		if rounds[a].right != rounds[b].right:
			return rounds[a].right > rounds[b].right
		return rounds[a].time < rounds[b].time if rounds[a].time != rounds[b].time else a < b)
	return out

static func rows(rounds: Array) -> Array:
	var order := ranked(rounds)
	var latest := rounds.size() - 1
	var out := []
	for i in order.size():
		out.append({"rank": i + 1, "right": int(rounds[order[i]].right), "time": rounds[order[i]].time, "at": rounds[order[i]].at, "latest": order[i] == latest})
	var own := order.find(latest)
	return out.slice(0, SHOWN) if own < SHOWN else out.slice(0, SHOWN - 1) + [out[own]]

static func average(rounds: Array, what: String) -> float:
	return rounds.reduce(func(sum: float, r: Dictionary) -> float: return sum + r[what], 0.0) / rounds.size()

static func day(at: float) -> String:
	var bias: int = Time.get_time_zone_from_system().bias * 60
	var then := Time.get_datetime_dict_from_unix_time(int(at) + bias)
	var today := Time.get_datetime_dict_from_unix_time(int(Time.get_unix_time_from_system()) + bias)
	if then.year == today.year and then.month == today.month and then.day == today.day:
		return "Today"
	return "%d %s" % [then.day, MONTHS[then.month - 1]] + (" %d" % then.year if then.year != today.year else "")
