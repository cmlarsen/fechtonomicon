extends Node
const STEP := 1.0 / 60.0
var stage: Node
var last := {}
var tops := {}
var where := {}
var old_focus := Vector3.ZERO
var old_pan := Vector3.ZERO
var old_turn := 0.0

func _ready() -> void:
	stage = load("res://stage.tscn").instantiate()
	add_child(stage)
	stage.enter("guards")
	stage.set_process(false); stage.dial.set_process(false)
	if OS.get_environment("SCHOOL") != "": stage.take_school(OS.get_environment("SCHOOL"))
	var n: int = stage.data.guards.size()
	for lefty in [false, true]:
		for half in 2:
			tops.clear()
			var path := tour(n).map(func(i: int) -> int: return i + half * n)
			run(path, lefty)
			report("all %d changes in a row, %s side, %s" % [path.size() - 1, ["right", "left"][half], "left-handed" if lefty else "right-handed"])
	tops.clear()
	var turns := []
	for i in n:
		if stage.called(i) != stage.called(i + n):
			turns.append_array([i, i + n, i])
	if turns.size() >= 3:
		run(turns.slice(0, 3), false)
		for i in range(1, turns.size() / 3): run(turns.slice(i * 3, i * 3 + 3), false)
	report("every guard to its other side and back")
	var rng := RandomNumberGenerator.new(); rng.seed = 4; tops.clear()
	for i in 250:
		stage.change_to(rng.randi_range(0, 2 * n - 1))
		for k in rng.randi_range(1, 50):
			if stage.playing: tick("%s-%s changing mind" % [stage.move.get("from"), stage.move.get("to")])
	report("250 changes of mind, both sides")
	get_tree().quit()

func run(path: Array, lefty: bool) -> void:
	stage.lefty = lefty
	stage.settle(path[0]); stage.focus = stage.aim(); old_focus = stage.focus; old_pan = Vector3.ZERO
	watch("start", false)
	for i in range(1, path.size()):
		stage.change_to(path[i])
		var guard := 0
		while stage.playing and guard < 900:
			tick("%s-%s" % [stage.move.from, stage.move.to]); guard += 1
		if stage.called(stage.guard) != stage.called(path[i]): print("FLOW LOST on the way to ", path[i])

func tour(n: int) -> Array:
	var left := []
	for a in n:
		var row := range(n); row.erase(a); left.append(row)
	var stack := [2]; var out := []
	while not stack.is_empty():
		if left[stack[-1]].is_empty(): out.append(stack.pop_back())
		else: stack.append(left[stack[-1]].pop_back())
	out.reverse(); return out

func tick(name: String) -> void:
	stage.step_change(STEP); stage.move_camera(STEP); watch(name, true)

func watch(name: String, on: bool) -> void:
	var sk: Skeleton3D = stage.oscar.skeleton
	for b in ["hips", "foot.L", "foot.R", "head", "hand.R"]:
		var p: Vector3 = sk.global_transform * sk.get_bone_global_pose(sk.find_bone(b)).origin
		if on: top(b, p.distance_to(last[b]) * 100.0, name)
		last[b] = p
	var pan: Vector3 = stage.focus - old_focus
	if on: top("camera", pan.length() * 100.0, name); top("camera jerk", (pan - old_pan).length() * 100.0, name)
	if on: top("camera turn", absf(stage.turn - old_turn) * stage.far * 100.0, name)
	old_focus = stage.focus; old_pan = pan; old_turn = stage.turn

func top(k: String, v: float, name: String) -> void:
	if v > tops.get(k, -1.0): tops[k] = v; where[k] = name

func report(what: String) -> void:
	print("FLOW ", what, ", most moved in one frame:")
	for k in tops: print("FLOW   %-12s %6.1f cm   %s" % [k, tops[k], where[k]])
	print("FLOW   ", "JUMPS" if tops["hips"] > 6.0 or tops["camera"] > 6.0 or tops["camera turn"] > 6.0 else "smooth")
