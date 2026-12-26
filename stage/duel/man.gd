class_name Man
extends Fencer

const BLADE := 0.96
const LIMBS := {
	"upper_arm.R": ["upper_arm.R", "forearm.R", 0.047, "right arm"], "upper_arm.L": ["upper_arm.L", "forearm.L", 0.047, "left arm"],
	"forearm.R": ["forearm.R", "hand.R", 0.042, "right forearm"], "forearm.L": ["forearm.L", "hand.L", 0.042, "left forearm"],
	"thigh.R": ["thigh.R", "shin.R", 0.072, "right leg"], "thigh.L": ["thigh.L", "shin.L", 0.072, "left leg"],
	"shin.R": ["shin.R", "foot.R", 0.05, "right leg"], "shin.L": ["shin.L", "foot.L", 0.05, "left leg"],
	"trunk": ["waist", "chest", 0.13, "body"], "chest": ["chest", "neck", 0.125, "chest"], "neck": ["neck", "head", 0.055, "neck"],
}
const HAND := 0.038
const HEAD_UP := 0.107
const HEAD_WIDE := 0.095
const MELT := 0.16

var clips: Dictionary
var fps := 60.0
var queue: Array = []
var clip := ""
var at := 0.0
var was_at := 0.0
var pace := 1.0
var free_in := 0.0
var held := false
var landed := false
var melt := 0.0
var melt_from := 0.0
var bones := {}
var was := {}
var now := {}

func arm(all: Dictionary, turned: bool) -> void:
	clips = all.clips
	fps = all.fps
	if turned:
		rotation.y = PI
	for n in ["hand.R", "hand.L"]:
		bones[n] = skeleton.find_bone(n)
	for limb in LIMBS.values():
		for n in [limb[0], limb[1]]:
			bones[n] = skeleton.find_bone(n)
	bones["head"] = skeleton.find_bone("head")

func start(names: Array, smooth := false) -> void:
	queue = names.duplicate()
	at = 0.0
	pace = 1.0
	free_in = 0.0
	held = false
	landed = false
	begin(queue.pop_front(), smooth)

func begin(next: String, smooth: bool) -> void:
	clip = next
	melt_from = 0.0
	if smooth:
		carry_into(clips[clip], Vector3.ZERO)
		melt = MELT
	else:
		carry = []
		melt = 0.0
	put(at)

func turn_to(next: String) -> void:
	if next == clip:
		return
	var old := []
	for n in skeleton.get_bone_count():
		old.append([skeleton.get_bone_pose_rotation(n), skeleton.get_bone_pose_position(n)])
	clip = next
	carry = []
	melt = 0.0
	put(at)
	for n in skeleton.get_bone_count():
		carry.append([(old[n][0] * skeleton.get_bone_pose_rotation(n).inverse()).normalized(), old[n][1] - skeleton.get_bone_pose_position(n)])
	melt = MELT
	melt_from = at
	put(at)

func length() -> float:
	return clips[clip].length

func done() -> bool:
	return queue.is_empty() and at >= length() - 0.001

func put(time: float) -> void:
	at = clampf(time, 0.0, length())
	var u := clampf(1.0 - (at - melt_from) / melt, 0.0, 1.0) if melt > 0.0 else 0.0
	pose(clips[clip], clips[clip].frames, at * fps, u * u * (3.0 - 2.0 * u))
	now = shape()

func advance(delta: float) -> void:
	was = now
	was_at = at
	if landed:
		return
	if free_in > 0.0:
		free_in -= delta
		return
	if held:
		return
	pace = move_toward(pace, 1.0, delta / 0.12)
	var next := at + delta * pace
	if next >= length() and not queue.is_empty():
		var over := next - length()
		put(length())
		at = over
		was_at = 0.0
		begin(queue.pop_front(), true)
	elif at < length():
		put(next)

func shape() -> Dictionary:
	var whole := skeleton.global_transform
	var steel := whole * skeleton.get_bone_global_pose(feder)
	var out := {"cross": steel.origin, "tip": steel * Vector3(0, 0, BLADE), "edge": steel.basis.x.normalized(), "spots": {}}
	for n in bones:
		out.spots[n] = whole * skeleton.get_bone_global_pose(bones[n])
	return out

func parts() -> Array:
	var out := []
	for limb in LIMBS.values():
		out.append([now.spots[limb[0]].origin, now.spots[limb[1]].origin, limb[2], limb[3]])
	var along: Vector3 = (now.tip - now.cross).normalized()
	for side in ["R", "L"]:
		var wrist: Vector3 = now.spots["hand." + side].origin
		var grip: Vector3 = now.cross + along * clampf((wrist - now.cross).dot(along), -0.27, -0.04)
		out.append([wrist, wrist.lerp(grip, 0.9), HAND, "right hand" if side == "R" else "left hand"])
	var skull: Transform3D = now.spots["head"]
	var centre := skull * Vector3(0, HEAD_UP, 0)
	out.append([centre, centre + skull.basis.y.normalized() * 0.03, HEAD_WIDE, "head"])
	return out
