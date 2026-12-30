extends Node

var stage: Node
var gaps := PackedFloat32Array()
var recording := false
var ready_at := 0
var notes := ""

func _ready() -> void:
	stage = get_parent()
	ready_at = Time.get_ticks_msec()
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	await wait(1.0)
	note("%s screen %s at %d Hz, ready %d ms after launch" % [OS.get_model_name(), DisplayServer.screen_get_size(), DisplayServer.screen_get_refresh_rate(), ready_at])
	stage.enter("guards")
	await snap("guard")
	await measure("guards", 7.0, wander)
	if Flags.cuts:
		stage.enter("cuts")
		for i in [2, 5, 3]:
			stage.dial.go(i)
			await measure("cut %d" % i, 2.5, func() -> void: stage.spin = Vector2(0.6, 0))
			await snap("cut%d" % i)
	stage.looks.looks = [{"who": "man-a", "outfit": "kit", "dye": 0}, {"who": "woman-b", "outfit": "kit", "dye": 1}]
	var began := Time.get_ticks_msec()
	stage.dress()
	note("dressing took %d ms" % (Time.get_ticks_msec() - began))
	await wait(1.0)
	await measure("%s in full kit" % stage.mode, 4.0, func() -> void: stage.spin = Vector2(0.6, 0))
	await snap("kit-%s" % stage.mode)
	if Flags.spar:
		stage.enter("spar")
		await wait(1.0)
		await measure("spar in full kit", 30.0, func() -> void: pass)
		await snap("kit-spar")
	note("done")

func wander() -> void:
	for g in [5, 0, 7, 3, 12, 1]:
		stage.dial.go(g)
		await wait(1.15)

func wait(s: float) -> void: await get_tree().create_timer(s).timeout

func measure(tag: String, seconds: float, start: Callable) -> void:
	start.call()
	gaps.clear()
	recording = true
	await wait(seconds)
	recording = false
	gaps.sort()
	var total := 0.0
	for g in gaps: total += g
	var rid := get_viewport().get_viewport_rid()
	note("%s: %.0f fps average, slowest 1%% of frames %.1f ms, worst %.1f ms, cpu %.2f ms, gpu %.2f ms, memory %d MB" % [tag, gaps.size() / total, gaps[int(gaps.size() * 0.99)] * 1000, gaps[-1] * 1000, RenderingServer.viewport_get_measured_render_time_cpu(rid), RenderingServer.viewport_get_measured_render_time_gpu(rid), (OS.get_static_memory_usage() + RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED)) / 1048576])

func snap(tag: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("user://%s.png" % tag)
	await wait(0.4)

func _process(delta: float) -> void:
	if recording: gaps.append(delta)

func note(line: String) -> void:
	notes += line + "\n"
	var f := FileAccess.open("user://bench.txt", FileAccess.WRITE)
	f.store_string(notes)
