extends Node

const STROKE := 3.0

func _ready() -> void:
	var stage: Node = load("res://stage.tscn").instantiate()
	add_child(stage)
	stage.enter("guards")
	stage.set_process(false)
	var man: Fencer = stage.oscar
	print("TIMING tradition | attack | whole s | hit s | stroke begins s | tip m/s | body done when stroke begins | hips fastest before hit s | last foot down before hit s")
	for s: String in stage.SCHOOLS:
		stage.change_school(s); stage.enter("guards")
		for act: String in stage.ROWS[s]:
			if stage.DRILLS.has(act): continue
			var ids := {}
			for here: String in stage.known()[act]:
				var way: Array = stage.known()[act][here]
				if way.size() == 1: ids[way[0]] = true
			for id: String in ids: measure(stage, man, s, act, id)
	get_tree().quit()

func measure(stage: Node, man: Fencer, s: String, act: String, id: String) -> void:
	var t: Dictionary = stage.load_file("res://data/moves/%s.dat" % id)
	var pace: float = stage.CHANGE_PACE
	var n: int = t.frames * 2
	var dt: float = t.length / pace / n
	var hit: float = (t.hit if t.hit > 0.0 else t.length) / pace
	var tips: Array[Vector3] = []
	var hips: Array[Vector3] = []
	var feet: Array = [[], []]
	stage.stood = Transform3D.IDENTITY
	stage.put_down(Transform3D.IDENTITY)
	man.carry = []
	for k in n + 1:
		man.pose(t, t.frames, float(k) / n * (t.frames - 1))
		tips.append(man.on_blade(0.72 if man.one_hand else 0.955))
		hips.append(stage.level(man.centre()))
		for f in 2: feet[f].append(spot(man, ["foot.L", "foot.R"][f]))
	var last := mini(int(round(hit / dt)), n)
	var top := 0.0
	var peak := 0
	for k in range(1, last + 1):
		var v := tips[k].distance_to(tips[k - 1]) / dt
		if v > top: top = v; peak = k
	var begin := peak
	while begin > 1 and tips[begin].distance_to(tips[begin - 1]) / dt > STROKE: begin -= 1
	var way := 0.0
	var early := 0.0
	var quick := 0.0
	var quick_at := 0
	for k in range(1, last + 1):
		var d := hips[k].distance_to(hips[k - 1])
		way += d
		if k <= begin: early += d
		if d > quick: quick = d; quick_at = k
	var down := -1
	for f in 2:
		for k in range(1, n + 1):
			if feet[f][k].distance_to(feet[f][k - 1]) / dt > 0.4: down = maxi(down, k)
	print("TIMING %s | %s | %.2f | %.2f | %.2f | %.1f | %d%% of %d cm | %.2f | %.2f" % [s, id, t.length / pace, hit if t.hit > 0.0 else -1.0, begin * dt, top, roundi(100.0 * early / maxf(way, 0.001)), roundi(way * 100), hit - quick_at * dt, hit - down * dt])

func spot(man: Fencer, bone: String) -> Vector3:
	return man.skeleton.global_transform * man.skeleton.get_bone_global_pose(man.skeleton.find_bone(bone)).origin
