extends SceneTree

const GUARDS := {"Zornhut": ["Zornhut", "Wrath guard"], "Tag": ["Vom Tag", "From the roof"], "Ochs": ["Ochs", "Ox"], "Langort": ["Langort", "Long point"], "Pflug": ["Pflug", "Plow"], "Alber": ["Alber", "Fool"], "Einhorn": ["Einhorn", "Unicorn"], "Schluessel": ["Schlüssel", "Key"], "Hangetort": ["Hengetort", "Hanging point"], "Eisenport": ["Eisenport", "Iron gate"], "Schrankhut": ["Schrankhut", "Barrier guard"], "Nebenhut": ["Nebenhut", "Side guard"], "Wechsel": ["Wechsel", "Change guard"]}
const SOURCES := {"Zornhut": ["Drawn by Meyer", "Named by Meyer, arms are ours"], "Tag": ["Drawn by Meyer", "Drawn by Mair"], "Ochs": ["Drawn by Meyer", "Described by Meyer"], "Langort": ["Drawn by Meyer", "Described by Meyer"], "Pflug": ["Drawn by Meyer", "After present-day practice"], "Alber": ["Drawn by Meyer", "In the Danzig manuscript"], "Einhorn": ["Drawn by Meyer", "Our reconstruction"], "Schluessel": ["Drawn by Meyer", "Our reconstruction"], "Hangetort": ["Drawn by Meyer", "From an action in Meyer"], "Eisenport": ["From Meyer's words, no picture", "Our reconstruction"], "Schrankhut": ["Drawn by Meyer", "Described by Meyer"], "Nebenhut": ["After a period picture", "Named by Meyer, shape is ours"], "Wechsel": ["Drawn by Meyer", "Named by Meyer, foot is ours"]}
const FROM_LEFT := ["gluetzhau", "windhau"]
const DANZIG := {"TagShoulder": ["Vom Tag", "From the roof"], "TagRDL": ["High Vom Tag", "From the roof"], "OchsRDL": ["Ochs", "Ox"], "LangortRDL": ["Langort", "Long point"], "PflugRDL": ["Pflug", "Plow"], "AlberRDL": ["Alber", "Fool"], "SchrankhutRDL": ["Schrankhut", "Barrier guard"]}
const CUTS := [["oberhau", "Oberhau", "High cut"], ["zornhau", "Zornhau", "Wrath cut"], ["krumphau", "Krumphau", "Crooked cut"], ["zwerch", "Zwerchhau", "Thwart cut"], ["schielhau", "Schielhau", "Squinting cut"], ["kronhau", "Kronhau", "Crown cut"], ["mittelhau", "Mittelhau", "Middle cut"], ["kurzhau", "Kurzhau", "Short cut"], ["gluetzhau", "Glützhau", "Glancing cut"], ["sturzhau", "Sturzhau", "Plunge cut"], ["windhau", "Windhau", "Winding cut"], ["prellhau2", "Prellhau", "Rebound cut"]]
const PLAYS := [["absetzen", "Absetzen", "Setting a thrust aside", "ours on this side", "Thrust aside"], ["absetzen_cut", "Absetzen", "Setting a cut aside", "ours on this side", "Cut aside"], ["zornhau", "Zornhau", "Point to the face", "ours on this side", "Zornhau", "zornhau_rdl", 2.0], ["abnehmen", "Abnehmen", "Up, off, and to the head", "ours on this side", "Abnehmen", "abnehmen", 2.05], ["winden", "Winden", "Wind up, thrust from above", "ours on this side", "Winden", "winden", 2.55], ["duplieren", "Duplieren", "Behind his blade to the head", "with the short edge", "Duplieren", "duplieren", 2.55], ["mutieren", "Mutieren", "Over his blade, point low", "from the left", "Mutieren", "mutieren", 2.75]]
const MESSER := [
	{"id": "Luginsland", "ids": ["Luginsland", "Luginsland"], "both": false, "name": "Luginsland", "en": "Watchtower", "sources": ["Lecküchner Cgm 582 fol. 33r/33v", "Lecküchner Cgm 582 fol. 33r/33v"]},
	{"id": "Wacht", "ids": ["Wacht", "Wacht"], "both": false, "name": "Wacht", "en": "Watch", "sources": ["Lecküchner Cgm 582 fol. 63v/186r", "Lecküchner Cgm 582 fol. 63v/186r"]},
	{"id": "Stier", "ids": ["StierR", "StierL"], "both": true, "name": "Stier", "en": "Bull", "sources": ["Lecküchner Cgm 582 fol. 34r (right)", "Lecküchner Cgm 582 fol. 34r (left)"]},
	{"id": "Eber", "ids": ["EberR", "EberL"], "both": true, "name": "Eber", "en": "Boar", "sources": ["Lecküchner Cgm 582 fol. 33v (left)", "Lecküchner Cgm 582 fol. 33v (right)"]},
	{"id": "Bastei", "ids": ["Bastei", "BasteiL"], "both": true, "name": "Bastei", "en": "Bastion", "sources": ["Lecküchner Cgm 582 fol. 33r", "Lecküchner Cgm 582 fol. 200r/202v"]},
	{"id": "SchrankhutM", "ids": ["SchrankhutR", "SchrankhutL"], "both": true, "name": "Schrankhut", "en": "Barrier guard", "sources": ["Lecküchner Cgm 582 fol. 17v", "Lecküchner Cgm 582 fol. 17r"]},
	{"id": "LangerOrt", "ids": ["LangerOrt", "Sprechfenster"], "both": true, "name": "Langer Ort", "en": "Long point", "sources": ["Lecküchner Cgm 582 fol. 4r/200v", "Lecküchner Cgm 582 fol. 64r"]},
	{"id": "HangenderOrt", "ids": ["HangenderOrt", "HangenderOrt"], "both": false, "name": "Hangender Ort", "en": "Hanging point", "sources": ["Lecküchner Cgm 582 fol. 5v", "Lecküchner Cgm 582 fol. 5v"]},
	{"id": "GewappneteHand", "ids": ["GewappneteHand", "GewappneteHand"], "both": false, "name": "Gewappnete Hand", "coin": "Half-Messer", "en": "Armed hand", "sources": ["Lecküchner Cgm 582 fol. 140r", "Lecküchner Cgm 582 fol. 140r"]},
]
const FIORE := [
	{"id": "F_DonnaDestra", "ids": ["F_DonnaDestra", "F_DonnaDestra"], "both": false, "name": "Donna", "en": "Woman's guard", "sources": ["Getty MS Ludwig XV 13 fol. 23v", "Getty MS Ludwig XV 13 fol. 23v"], "term": "Posta di Donna"},
	{"id": "F_DonnaSinistra", "ids": ["F_DonnaSinistra", "F_DonnaSinistra"], "both": false, "name": "Donna Sinestra", "en": "Left woman's guard", "sources": ["Getty MS Ludwig XV 13 fol. 23v", "Getty MS Ludwig XV 13 fol. 23v"], "term": "Posta di Donna la Sinestra", "alias": "Posta di Fenestra la Sinestra", "coin": "Donna left"},
	{"id": "F_Finestra", "ids": ["F_Finestra", "F_Finestra"], "both": false, "name": "Fenestra", "en": "Window guard", "sources": ["Getty MS Ludwig XV 13 fol. 23v", "Getty MS Ludwig XV 13 fol. 23v"], "term": "Posta di Fenestra"},
	{"id": "F_Longa", "ids": ["F_Longa", "F_Longa"], "both": false, "name": "Posta Longa", "en": "Long guard", "sources": ["Getty MS Ludwig XV 13 fol. 24r", "Getty MS Ludwig XV 13 fol. 24r"], "coin": "Longa"},
	{"id": "F_Breve", "ids": ["F_Breve", "F_Breve"], "both": false, "name": "Posta Breve", "en": "Short guard", "sources": ["Getty MS Ludwig XV 13 fol. 24r", "Getty MS Ludwig XV 13 fol. 24r"], "coin": "Breve"},
	{"id": "F_PortaDiFerro", "ids": ["F_PortaDiFerro", "F_PortaDiFerro"], "both": false, "name": "Porta di Ferro", "en": "Full iron gate", "sources": ["Getty MS Ludwig XV 13 fol. 23v", "Getty MS Ludwig XV 13 fol. 23v"], "term": "Tutta Porta di Ferro (Porta di Ferro Piana Terrena)", "coin": "Iron gate"},
	{"id": "F_PortaMezana", "ids": ["F_PortaMezana", "F_PortaMezana"], "both": false, "name": "Mezana Porta", "en": "Middle iron gate", "sources": ["Getty MS Ludwig XV 13 fol. 24r", "Getty MS Ludwig XV 13 fol. 24r"], "term": "Mezana Porta di Ferro", "coin": "Mezana"},
	{"id": "F_Dente", "ids": ["F_Dente", "F_Dente"], "both": false, "name": "Dente di Cinghiaro", "en": "Boar's tooth", "sources": ["Getty MS Ludwig XV 13 fol. 24r", "Getty MS Ludwig XV 13 fol. 24r"], "term": "Posta Dente di Cinghiaro", "coin": "Dente"},
	{"id": "F_DenteMezano", "ids": ["F_DenteMezano", "F_DenteMezano"], "both": false, "name": "Dente Mezana", "en": "Middle boar's tooth", "sources": ["Getty MS Ludwig XV 13 fol. 24v", "Getty MS Ludwig XV 13 fol. 24v"], "term": "Posta Dente di Cinghiaro Mezana", "coin": "D. Mezana"},
	{"id": "F_CodaLonga", "ids": ["F_CodaLonga", "F_CodaLonga"], "both": false, "name": "Coda Longa", "en": "Long tail", "sources": ["Getty MS Ludwig XV 13 fol. 24v", "Getty MS Ludwig XV 13 fol. 24v"], "term": "Posta di Coda Longa"},
	{"id": "F_Bicorno", "ids": ["F_Bicorno", "F_Bicorno"], "both": false, "name": "Bicorno", "en": "Two-horned guard", "sources": ["Getty MS Ludwig XV 13 fol. 24v", "Getty MS Ludwig XV 13 fol. 24v"], "term": "Posta di Bicorno"},
	{"id": "F_Frontale", "ids": ["F_Frontale", "F_Frontale"], "both": false, "name": "Frontale", "en": "Crown guard", "sources": ["Getty MS Ludwig XV 13 fol. 24v", "Getty MS Ludwig XV 13 fol. 24v"], "term": "Posta Frontale (Posta di Corona)"},
]
const MESSER_STATIONS := ["Luginsland", "Wacht", "StierR", "StierL", "EberR", "EberL", "Bastei", "BasteiL", "SchrankhutR", "SchrankhutL", "LangerOrt", "Sprechfenster", "HangenderOrt", "GewappneteHand"]
const MESSER_PLAYS := [
	["messer_oberhau_bind-a", "Versetzen", "Horizontal parry & high bind"],
	["messer_bastei_winden-a", "Bastei Winden", "Low entry & winding bind", "Winden"],
	["messer_leckuechner_counter-a", "Stier Counter", "High hanging catch (fol. 158r)"],
	["messer_hauptstueck-a", "Absetzen", "High bind to chest thrust"],
	["messer_sources-a", "Over-Cut", "Parry, bind & short-edge cut to the head"],
	["messer_unterhau_thrust-a", "Eber Beat", "Low beat & thrust to the chest"],
	["messer_kal_thrust-a", "Wrist Trap", "Bind, wrist trap & cut to the head (Kal)"],
	["messer_uebergreyffen-a", "Übergreyffen", "Bind, arm wrap & cut to the head (Kal 73v)"],
]
var sk: Skeleton3D
var names: PackedStringArray
var fix := {}
var guards: Dictionary
var fingers: Dictionary
var out := ""
var slip := 0.0
var slip_at := ""

func _initialize() -> void:
	out = ProjectSettings.globalize_path("res://").trim_suffix("/")
	var doc := GLTFDocument.new(); var st := GLTFState.new(); doc.append_from_file("res://oscar.glb", st)
	var man := doc.generate_scene(st); root.add_child(man); await process_frame; await process_frame
	sk = man.find_children("*", "Skeleton3D", true, false)[0]
	for ap in man.find_children("*", "AnimationPlayer", true, false):
		var an: AnimationPlayer = ap; an.play(an.get_animation_list()[0]); an.seek(0.0, true); an.stop(true)
	guards = read("res://bake/in/guards.json"); fingers = read("res://bake/in/fingers.json")
	for b in sk.get_bone_count(): names.append(sk.get_bone_name(b))
	var g: Dictionary = guards["Ochs"]; var inv := glob("root").affine_inverse()
	for n in g:
		if sk.find_bone(n) >= 0: fix[n] = tf(g[n]).affine_inverse() * (inv * glob(n))
	for n in fingers["Ochs"]:
		if sk.find_bone(n) >= 0: fix[n] = (tf(g["hand." + n.right(1)]) * ftf(fingers["Ochs"][n])).affine_inverse() * (inv * glob(n))
	var args := OS.get_cmdline_user_args()
	if args.size() > 0:
		for a in args:
			for c in read("res://bake/clips/%s.json" % a).clips: save(change(c), "%s/data/moves/%s.dat" % [out, c.file])
		print("GRIP %s worst %.1f mm off the grip line, %s" % [args, slip * 1000, slip_at]); quit(); return
	var first: Dictionary = read("res://bake/clips/Zornhut.json"); var order: Array = first.order
	var pack := {"bones": names, "fps": 30.0, "rest": sk.global_transform, "guards": []}
	for id in order: pack.guards.append({"id": id, "name": GUARDS[id][0], "en": GUARDS[id][1], "sides": [first.sides[id][0].side, first.sides[id][1].side], "sources": SOURCES[id]})
	pack.danzig = []
	var after: Dictionary = read("res://bake/clips/TagShoulder.json")
	for id: String in after.order:
		var both: Array = after.sides[id]
		pack.danzig.append({"id": id, "name": DANZIG[id][0], "en": DANZIG[id][1], "sides": [both[0].side, both[1].side], "sources": [both[0].source, both[1].source]})
		if id == "TagRDL": pack.danzig[-1].term = "Vom Tag"
	if FileAccess.file_exists("res://bake/clips/Luginsland.json"):
		pack.messer = []
		for guard in MESSER:
			var item := {"id": guard.id, "ids": guard.ids, "both": guard.both, "name": guard.name, "en": guard.en, "sides": ["right", "left"], "sources": guard.sources}
			if guard.has("coin"): item.coin = guard.coin
			pack.messer.append(item)
	if FileAccess.file_exists("res://bake/clips/F_Longa.json"):
		pack.fiore = FIORE.map(func(guard: Dictionary) -> Dictionary: return guard.merged({"sides": ["right", "left"]}))
	pack.merge(read("res://bake/clips/plan.json"))
	save(pack, "%s/data/stage.dat" % out)
	var list := []
	for c in CUTS:
		var both := exchange(c[0] + "-a", c[0])
		list.append({"id": c[0], "name": c[1], "en": c[2], "left": c[0] in FROM_LEFT, "both": both})
	var plays := []
	for c in PLAYS:
		var id: String = c[5] if c.size() > 5 else c[0]
		plays.append({"id": id, "name": c[1], "en": c[2], "turned": c[3], "coin": c[4], "left": false, "both": exchange(c[0], id)})
		if c.size() > 6: plays[-1].shown = c[6]
	var messer_plays := []
	for c in MESSER_PLAYS:
		if FileAccess.file_exists("res://bake/in/%s.json" % c[0]):
			messer_plays.append({"id": c[0], "name": c[1], "en": c[2], "left": false, "both": exchange(c[0], c[0])})
			if c.size() > 3: messer_plays[-1].coin = c[3]
	save({"meyer": list, "danzig": plays, "messer": messer_plays}, "%s/data/cuts.dat" % out)
	icon()
	quit()

func exchange(from: String, id: String) -> bool:
	var both := FileAccess.file_exists("res://bake/in/%s_other.json" % from)
	for side: String in ["", "_other"] if both else [""]:
		var j: Dictionary = read("res://bake/in/%s%s.json" % [from, side]); var men := []
		for m in j.men: men.append(track(m, int(j.frames)))
		var hits := []
		for h in j.impacts: hits.append([h.t, h.kind])
		save({"frames": int(j.frames), "fps": float(j.fps), "length": float(j.length), "hits": hits, "men": men}, "%s/data/%s%s.dat" % [out, id, side])
	return both

func read(p: String) -> Variant: return JSON.parse_string(FileAccess.get_file_as_string(p))
func save(v: Variant, p: String) -> void:
	var f := FileAccess.open_compressed(p, FileAccess.WRITE, FileAccess.COMPRESSION_ZSTD); f.store_var(v); f.close()
func glob(n: String) -> Transform3D: return sk.get_bone_global_pose(sk.find_bone(n))
func tf(a: Array) -> Transform3D: return Transform3D(Basis(Vector3(a[0], a[3], a[6]), Vector3(a[1], a[4], a[7]), Vector3(a[2], a[5], a[8])), Vector3(a[9], a[10], a[11]))
func ftf(m: Array) -> Transform3D: return Transform3D(Basis(Vector3(m[0][0], m[1][0], m[2][0]), Vector3(m[0][1], m[1][1], m[2][1]), Vector3(m[0][2], m[1][2], m[2][2])), Vector3(m[0][3], m[1][3], m[2][3]))

func change(c: Dictionary) -> Dictionary:
	var hold := [[], []]; var n: int = c.frames.size(); var q := PackedFloat32Array(); var p := PackedFloat32Array(); var last: Array[Quaternion] = []; last.resize(names.size()); var rt := glob("root")
	for i in n:
		var g: Dictionary = c.frames[i]; var u := smoothstep(0.0, 1.0, i / float(n - 1)); var got := {}
		for b in names.size():
			var nm := names[b]; var par := sk.get_bone_parent(b); var up: Transform3D = got[par] if par >= 0 else Transform3D(); var l := sk.get_bone_pose(b)
			if fix.has(nm):
				var w: Transform3D
				if g.has(nm): w = tf(g[nm])
				else: w = tf(g["hand." + nm.right(1)]) * ftf(fingers[c.from][nm]).orthonormalized().interpolate_with(ftf(fingers[c.to][nm]).orthonormalized(), u)
				l = up.affine_inverse() * (rt * w * fix[nm])
			got[b] = up * l; var r := l.basis.orthonormalized().get_rotation_quaternion()
			if i > 0 and r.dot(last[b]) < 0.0: r = -r
			last[b] = r; q.append_array([r.x, r.y, r.z, r.w]); p.append_array([l.origin.x, l.origin.y, l.origin.z])
		for h in 2:
			var s := (got[names.find("feder")] as Transform3D).affine_inverse() * (got[names.find(["hand.R", "hand.L"][h])] as Transform3D).origin
			hold[h].append(Vector2(s.x, s.y).length())
	var one_hand: bool = c.from in MESSER_STATIONS
	for h in (1 if one_hand else 2):
		var top := maxf(hold[h][0], hold[h][-1])
		for i in n:
			if hold[h][i] - top > slip: slip = hold[h][i] - top; slip_at = "%s-%s frame %d hand %s" % [c.from, c.to, i, "RL"[h]]
	var floor_ := sk.global_transform * rt; var stands := []
	for s in c.stands:
		var ways := [s[5], s[6]].map(func(a: float) -> float: var way := floor_.basis * Vector3(cos(a), sin(a), 0); return atan2(-way.z, way.x))
		stands.append([s[0], s[1], s[2], floor_ * Vector3(s[3], s[4], 0), ways[0], ways[1]])
	var turn := Basis(floor_.basis.orthonormalized() * Vector3(0, 0, 1), c.turn)
	return {"from": c.from, "to": c.to, "via": c.via, "length": c.length, "frames": n, "shift": floor_.basis * Vector3(c.shift[0], c.shift[1], 0), "turn": turn, "hit": c.hit, "step": c.step, "stands": stands, "q": q, "p": p}

func track(m: Dictionary, n: int) -> Dictionary:
	var q := PackedFloat32Array(); var p := PackedFloat32Array(); var last: Array[Quaternion] = []; last.resize(names.size()); var a: Array = m.root
	for i in n:
		for b in names.size():
			var nm := names[b]; var r := sk.get_bone_pose_rotation(b); var o := sk.get_bone_pose_position(b)
			if m.bones.has(nm):
				var bq: Array = m.bones[nm].q; var bp: Array = m.bones[nm].p; var k := mini(i, bq.size() / 4 - 1) * 4; var h := mini(i, bp.size() / 3 - 1) * 3
				r = Quaternion(bq[k], bq[k + 1], bq[k + 2], bq[k + 3]).normalized(); o = Vector3(bp[h], bp[h + 1], bp[h + 2])
			if i > 0 and r.dot(last[b]) < 0.0: r = -r
			last[b] = r; q.append_array([r.x, r.y, r.z, r.w]); p.append_array([o.x, o.y, o.z])
	return {"q": q, "p": p, "root": Transform3D(Basis(Vector3(a[0], a[4], a[8]), Vector3(a[1], a[5], a[9]), Vector3(a[2], a[6], a[10])), Vector3(a[3], a[7], a[11]))}

func icon() -> void:
	var b: Array = read("res://bake/in/body.json")["t-Ochs"]; var big := Image.load_from_file("%s/bake/in/coins/t-Ochs.webp" % out); big.convert(Image.FORMAT_RGBA8)
	var z := int(360 * 5.2); big.resize(z, z, Image.INTERPOLATE_LANCZOS); var o := Image.create(1024, 1024, false, Image.FORMAT_RGBA8); o.fill(Color("22343b"))
	o.blend_rect(big, Rect2i(0, 0, z, z), Vector2i(int(512 - (b[0] + b[2]) / 2.0 * 5.2), int(512 - (b[1] + b[3]) / 2.0 * 5.2))); o.convert(Image.FORMAT_RGB8); o.save_png("%s/icon.png" % out)
