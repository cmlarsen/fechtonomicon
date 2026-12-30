extends Node
const STEP := 1.0 / 60.0
var stage: Node
var man: Fencer
var rest: Transform3D
var most := {}
var where := {}
var low := 1e9

func _ready() -> void:
	stage = load("res://stage.tscn").instantiate()
	add_child(stage)
	stage.enter("guards")
	stage.set_process(false); stage.dial.set_process(false); stage.acts.set_process(false)
	if OS.get_environment("SCHOOL") != "": stage.take_school(OS.get_environment("SCHOOL"))
	var n: int = stage.data.guards.size()
	man = stage.oscar; rest = stage.data.rest
	var rng := RandomNumberGenerator.new(); rng.seed = int(OS.get_environment("SEED"))
	var acts: Array = stage.ROWS[stage.school]
	for i in int(OS.get_environment("N")):
		stage.lefty = rng.randf() < 0.3
		stage.settle(rng.randi_range(0, 2 * n - 1)); stage.focus = stage.aim()
		var last := {}
		var calls := rng.randi_range(1, 5); var ends := 0
		if acts.is_empty(): pick(rng.randi_range(0, 2 * n - 1))
		else: stage.perform(acts[rng.randi_range(0, acts.size() - 1)])
		while (stage.playing or calls > 0) and ends < 4000:
			ends += 1
			if calls > 0 and (rng.randf() < 0.02 or not stage.playing):
				calls -= 1
				if acts.is_empty() or rng.randf() < 0.3: pick(rng.randi_range(0, 2 * n - 1))
				else: stage.perform(acts[rng.randi_range(0, acts.size() - 1)])
			stage.step_change(STEP); stage.move_camera(STEP)
			if stage.move.is_empty(): last = {}; continue
			look(last)
		if stage.playing: print("CHAIN STUCK ", i)
		if not stage.move.is_empty() and stage.guard != stage.move.target: print("CHAIN guard is not the end of the chain ", stage.guard, " ", stage.move.target)
		if stage.dial.index() != stage.guard % n or stage.called(stage.place(stage.dial.index())) != stage.called(stage.guard): print("CHAIN dial shows another guard ", stage.dial.index(), " ", stage.guard)
		if stage.title.text != stage.data.guards[stage.guard % n].name: print("CHAIN title ", stage.title.text, " in guard ", stage.guard)
	for k in most: print("CHAIN %-28s %7.2f   %s" % [k, most[k], where[k]])
	print("CHAIN lowest foot bone %.1f cm" % (low * 100))
	get_tree().quit()

func pick(at: int) -> void:
	stage.tab = 0 if (at >= stage.data.guards.size()) != stage.lefty else 1
	stage.dial.rest_at(at % stage.data.guards.size()); stage.entitle(stage.data.guards[at % stage.data.guards.size()]); stage.change_to(at)

func spot(b: String) -> Vector3:
	return man.skeleton.global_transform * man.skeleton.get_bone_global_pose(man.skeleton.find_bone(b)).origin

func grip(h: String) -> float:
	var s := (man.skeleton.get_bone_global_pose(man.feder).affine_inverse() * man.skeleton.get_bone_global_pose(man.skeleton.find_bone(h))).origin
	return Vector2(s.x, s.y).length()

func note(k: String, v: float, name: String) -> void:
	if v > most.get(k, -1e9): most[k] = v; where[k] = name

func look(last: Dictionary) -> void:
	var c: Chain = stage.move.chain; var t: float = stage.now(); var i := c.link_at(t); var name: String = "%s at %.2f of %.2f" % [c.links[i].id, t - c.links[i].start, c.links[i].track.length]
	if i > 0: name = c.links[i - 1].id + " > " + name
	for b in ["hips", "head", "hand.R", "foot.L", "foot.R"]:
		var p := spot(b)
		if last.has(b): note("frame move cm " + b, p.distance_to(last[b]) * 100, name)
		last[b] = p
	var tip := man.on_blade(0.95)
	if last.has("tip"): note("frame move cm tip", tip.distance_to(last.tip) * 100, name)
	last.tip = tip
	if last.has("focus"): note("frame move cm camera", stage.focus.distance_to(last.focus) * 100, name)
	last.focus = stage.focus
	low = minf(low, minf(spot("foot.L").y, spot("foot.R").y))
	if i == 0 or t >= c.links[i - 1].end: return
	var got := {}
	for b in ["foot.L", "foot.R", "hips"]: got[b] = spot(b)
	var g := [grip("hand.R"), grip("hand.L")]
	var a: Dictionary = c.links[i - 1]; var b_: Dictionary = c.links[i]
	var parts := [[a, a.track.frames - 1.0], [a, (t - a.start) / a.track.length * (a.track.frames - 1)], [b_, 0.0], [b_, (t - b_.start) / b_.track.length * (b_.track.frames - 1)]]
	var seen := []; var hold := []
	for part in parts:
		man.pose(part[0].track, part[0].track.frames, part[1]); stage.put_down(part[0].base)
		var s := {}
		for b in got: s[b] = spot(b)
		seen.append(s); hold.append([grip("hand.R"), grip("hand.L")])
	for b in got: note("overlap: off by cm " + b, (got[b] - (seen[1][b] + seen[3][b] - (seen[0][b] + seen[2][b]) / 2)).length() * 100, name)
	for h in (1 if man.one_hand else 2): note("overlap: grip slip mm " + "RL"[h], (g[h] - maxf(hold[1][h], hold[3][h])) * 1000, name)
	note("guards meet: cm hips", seen[0]["hips"].distance_to(seen[2]["hips"]) * 100, name)
	stage.walk(stage.along)
