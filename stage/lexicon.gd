class_name Lexicon
extends Control

signal left
signal wanted(place: Dictionary, left: bool)

const ORDER := ["guard", "strike", "thrust", "parry", "defensive", "handwork", "technique", "footwork", "wrestling", "timing", "tactical", "concept", "blade part", "weapon"]
const HEADS := {"guard": "Guards", "strike": "Cuts", "thrust": "Thrusts", "parry": "Parries", "defensive": "Defence", "handwork": "Handwork", "technique": "Techniques", "footwork": "Footwork", "wrestling": "Wrestling", "timing": "Timing", "tactical": "Tactics", "concept": "Ideas", "blade part": "Parts of the sword", "weapon": "The weapon"}
const KINDS := {"text": "Text", "plate": "Woodcut", "manuscript": "Manuscript", "article": "Article", "video": "Video"}
const PAPER := Color("1a2a31")
const LINK := "#ffd25e"
const LICENCE := "https://creativecommons.org/licenses/by/4.0/"
const TONGUES := ["text", "translation"]
const CREDITS := ["textCredit", "translationCredit"]

var stage: Node
var fonts: Array[Font] = []
var books: Array = []
var book := 0
var stale := true
var entry := {}
var reading := 0
var trail: Array = []
var back := Back.new()
var search := LineEdit.new()
var shelf := ScrollContainer.new()
var rows := VBoxContainer.new()
var page := ScrollContainer.new()
var leaf := VBoxContainer.new()
var heading := Label.new()
var none := Label.new()
var listed: Array = []
var links := RegEx.new()
var targets := {}
var sliding := false
var pane := Pane.new()
var place := {}
var left_side := false
var faces: Array[Button] = []
var laid := ""
var borrowed := false
var indexed := -1
var tongue := 1
var peers := Chooser.new()
var peer_ids := Tradition.peers("longsword", "lexicon")

func count() -> int:
	return books[book].size()

func take(i: int) -> void:
	if i == book:
		return
	book = i
	stale = true
	search.text = ""

func build(from: Node, plain: Font, medium: Font, strong: Font, top: float) -> Lexicon:
	stage = from
	fonts = [plain, medium, strong]
	books = Tradition.read()
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	visible = false
	var wall := ColorRect.new()
	wall.color = PAPER
	wall.set_anchors_preset(Control.PRESET_FULL_RECT)
	wall.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(wall)
	stage.style(heading, strong, 34, Color.WHITE)
	heading.text = "Lexicon"
	stage.place_control(self, heading, Rect2(20, top + 50, -40, 44), false)
	search.placeholder_text = "Search"
	search.clear_button_enabled = true
	search.add_theme_font_override("font", plain)
	search.add_theme_font_size_override("font_size", 17)
	search.add_theme_color_override("font_placeholder_color", Color(1, 1, 1, 0.55))
	for state in ["normal", "focus"]:
		var box: StyleBoxFlat = stage.rounded(Color(1, 1, 1, 0.13), 14, 8)
		box.content_margin_left = 14
		search.add_theme_stylebox_override(state, box)
	search.text_changed.connect(func(_t: String) -> void: sift())
	stage.place_control(self, search, Rect2(20, top + 104, -40, 44), false)
	make_scroll(shelf, rows, top + 160, 4)
	make_scroll(page, leaf, top + 56, 14)
	pane.build(stage, medium)
	pane.tapped.connect(replay)
	visibility_changed.connect(func() -> void: get_viewport().disable_3d = visible; watch())
	stage.style(none, plain, 17, Color(1, 1, 1, 0.7))
	none.text = "Nothing found"
	rows.add_child(none)
	back.tooltip_text = "Back"
	back.focus_mode = Control.FOCUS_NONE
	back.pressed.connect(go_back)
	add_child(back)
	stage.pin_top(back, 0.0, Rect2(20, top, 44, 44))
	stage.skin_button(back, false, 22, true)
	peers.big = 15
	peers.pad = 10
	peers.on_right = true
	add_child(peers.build(stage, medium, plain, peer_ids.map(func(i: int) -> String: return Tradition.ALL[i].name), peer_ids.map(func(i: int) -> String: return Tradition.ALL[i].line.get_slice(", ", 1)), 190, 20, top))
	peers.chosen.connect(func(k: int) -> void: stage.take_book(peer_ids[k]))
	return self

func mark() -> void:
	peers.open(false)
	peers.visible = book in peer_ids and stage.kept.get("mode", "") != "guards"
	if peers.visible:
		peers.show_choice(peer_ids.find(book))

func turn_over(was: Dictionary, wish: String) -> void:
	search.release_focus()
	turn_to(book)
	search.text = wish
	sift()
	trail.clear()
	borrowed = false
	place = {}
	entry = twin(was)
	if entry.is_empty():
		show_list()
	else:
		lay(0)

func twin(of: Dictionary) -> Dictionary:
	if of.is_empty():
		return {}
	for e: Dictionary in books[book]:
		if e.id == of.id:
			return e
	for name: String in names_of(of):
		var found := about(name, book)
		if not found.is_empty():
			return found
	return {}

func make_scroll(box: ScrollContainer, inside: VBoxContainer, top: float, gap: int) -> void:
	add_child(box)
	box.set_anchors_preset(Control.PRESET_FULL_RECT)
	box.offset_top = top
	box.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	box.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	box.scroll_deadzone = 8
	box.scroll_started.connect(func() -> void: sliding = true)
	var rim := MarginContainer.new()
	rim.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	rim.mouse_filter = Control.MOUSE_FILTER_PASS
	for side in ["left", "right"]:
		rim.add_theme_constant_override("margin_" + side, 20)
	rim.add_theme_constant_override("margin_bottom", 60)
	box.add_child(rim)
	inside.mouse_filter = Control.MOUSE_FILTER_PASS
	inside.add_theme_constant_override("separation", gap)
	rim.add_child(inside)

func _input(event: InputEvent) -> void:
	if event is InputEventScreenTouch and event.pressed:
		sliding = false

func open() -> void:
	visible = true
	if stale:
		turn_to(book)
	if trail.is_empty():
		show_list()

func marker() -> Dictionary:
	return {"entry": entry, "reading": reading, "scroll": page.scroll_vertical, "trail": trail.duplicate(), "left": left_side, "borrowed": borrowed}

func return_to(was: Dictionary) -> void:
	borrowed = was.borrowed
	if was.entry.is_empty():
		show_list()
		return
	entry = was.entry
	trail = was.trail
	left_side = was.left
	place = {}
	lay(was.reading, was.scroll, false)

func lend(e: Dictionary) -> void:
	borrowed = entry.is_empty() or borrowed
	visible = true
	read_entry(e)

func about(name: String, i: int) -> Dictionary:
	var wanted: String = stage.plain_name(name)
	for e: Dictionary in books[i]:
		if names_of(e).any(func(n: String) -> bool: return stage.plain_name(n) == wanted):
			index(i)
			return e
	return {}

func named(words: String, name: String) -> String:
	if not words.get_slice(" ", 0) in ["A", "An", "The", "One"]:
		return words
	return "%s is %s%s" % [name, words[0].to_lower(), words.substr(1)]

func forget() -> void:
	borrowed = false
	show_list()

func resume() -> void:
	visible = true
	place = {}
	if not entry.is_empty():
		lay(reading, page.scroll_vertical, false)

func watch() -> void:
	pane.wake(visible and page.visible and not place.is_empty())

func replay() -> void:
	if not sliding and place.get("act", "") != "":
		stage.on_coin()

func face(left: bool) -> void:
	if left == left_side or place.is_empty():
		return
	left_side = left
	if place.act != "":
		stage.play_act(place.act, left)
	else:
		stage.take_side(0 if left else 1)
	show_faces()

func show_faces() -> void:
	for i in 2:
		stage.skin_button(faces[i], left_side == (i == 0), 19, false)
		faces[i].disabled = not stage.can_face(place, i == 0)
		faces[i].modulate.a = 0.4 if faces[i].disabled else 1.0

func show_list() -> void:
	trail.clear()
	entry = {}
	place = {}
	page.visible = false
	watch()
	for part in [shelf, search, heading]:
		part.visible = true
	mark()

func turn_to(i: int) -> void:
	book = i
	stale = false
	for one in listed:
		one.row.queue_free()
	listed.clear()
	index(i)
	for kind: String in ORDER:
		var group: Array = books[i].filter(func(e: Dictionary) -> bool: return e.category == kind)
		if group.is_empty():
			continue
		var head := make_words(HEADS[kind], fonts[1], 14, Color(1, 1, 1, 0.6))
		head.custom_minimum_size.y = 40
		head.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
		rows.add_child(head)
		listed.append({"row": head, "head": true, "text": ""})
		for e: Dictionary in group:
			var row := make_row(e)
			rows.add_child(row)
			listed.append({"row": row, "head": false, "text": folded("%s %s %s" % [e.originalTerm, e.englishTerm, e.briefDescription]), "entry": e})
	shelf.scroll_vertical = 0
	sift()

func index(i: int) -> void:
	if i == indexed:
		return
	indexed = i
	targets.clear()
	var words := []
	for e: Dictionary in books[i]:
		for name in names_of(e):
			targets[name.to_lower()] = e
			words.append(name)
	words.sort_custom(func(a: String, b: String) -> bool: return a.length() > b.length())
	links.compile("(?i)(?<![\\p{L}\\p{N}])(" + "|".join(words.map(quoted)) + ")(?![\\p{L}\\p{N}])")

func names_of(e: Dictionary) -> Array:
	var out := []
	for part: String in e.originalTerm.replace("(", "/").replace(")", "/").split("/", false):
		if part.strip_edges().length() > 1:
			out.append(part.strip_edges())
	return out

func quoted(words: String) -> String:
	var out := ""
	for c in words:
		out += ("\\" + c) if c in ".*+?^${}()|[]\\/" else c
	return out

func folded(words: String) -> String:
	var out := words.to_lower()
	for pair in [["ä", "a"], ["ö", "o"], ["ü", "u"], ["é", "e"], ["è", "e"], ["à", "a"], ["ß", "ss"], ["ì", "i"], ["ò", "o"], ["ù", "u"]]:
		out = out.replace(pair[0], pair[1])
	return out

func sift() -> void:
	var wish := folded(search.text.strip_edges())
	var head: Control = null
	var found := false
	for one in listed:
		if one.head:
			head = one.row
			head.visible = false
			continue
		one.row.visible = wish == "" or wish in one.text
		if one.row.visible:
			head.visible = true
			found = true
	none.visible = not found
	shelf.scroll_vertical = 0

func make_words(words: String, font: Font, big: int, ink: Color, wrap := false) -> Label:
	var out := Label.new()
	stage.style(out, font, big, ink)
	out.text = words
	if wrap:
		out.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	else:
		out.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	return out

func make_row(e: Dictionary) -> Button:
	var row: Button = stage.make_tab(fonts[1], 17, Vector2(0, 68))
	row.mouse_filter = Control.MOUSE_FILTER_PASS
	stage.skin_button(row, false, 16, true)
	var box := VBoxContainer.new()
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.set_anchors_preset(Control.PRESET_FULL_RECT)
	box.offset_left = 16
	box.offset_right = -16
	box.alignment = BoxContainer.ALIGNMENT_CENTER
	box.add_theme_constant_override("separation", 1)
	row.add_child(box)
	var line := HBoxContainer.new()
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.add_theme_constant_override("separation", 10)
	box.add_child(line)
	var name := make_words(e.originalTerm, fonts[1], 17, Color.WHITE)
	name.text_overrun_behavior = TextServer.OVERRUN_NO_TRIMMING
	if e.originalTerm.length() > 26:
		name.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		name.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	line.add_child(name)
	var english := make_words(e.englishTerm, fonts[0], 15, Color(1, 1, 1, 0.66))
	english.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if e.originalTerm.length() <= 26:
		line.add_child(english)
	else:
		english.queue_free()
	box.add_child(make_words(e.briefDescription, fonts[0], 14, Color(1, 1, 1, 0.72)))
	row.pressed.connect(func() -> void: read_entry(e))
	return row

func read_entry(e: Dictionary, at := 0) -> void:
	if search.has_focus():
		search.release_focus()
	stage.passage.slide(true)
	if not entry.is_empty():
		trail.append([entry, reading, page.scroll_vertical])
	entry = e
	lay(at)

func go_back() -> void:
	if entry.is_empty():
		search.release_focus()
		left.emit()
	elif trail.is_empty() and borrowed:
		borrowed = false
		show_list()
		left.emit()
	elif trail.is_empty():
		stage.passage.slide(false)
		show_list()
	else:
		stage.passage.slide(false)
		var last: Array = trail.pop_back()
		entry = last[0]
		lay(last[1], last[2])

func voices() -> Array:
	var label: Variant = entry.get("interpretationLabel")
	var first := entry.duplicate()
	first["label"] = label if label else "Text"
	return [first] + (entry.get("interpretations") if entry.get("interpretations") else [])

func lay(at: int, scroll := 0, afresh := true) -> void:
	var turned: bool = afresh and laid != entry.id
	laid = entry.id
	reading = at
	index(book)
	for part in [shelf, search, heading]:
		part.visible = false
	mark()
	page.visible = true
	for old in leaf.get_children():
		leaf.remove_child(old)
		if old != pane:
			old.queue_free()
	leaf.add_child(make_words(entry.originalTerm, fonts[2], 34, Color.WHITE, true))
	leaf.add_child(make_words("%s  ·  %s" % [entry.englishTerm, Tradition.ALL[book].name], fonts[0], 17, Color(1, 1, 1, 0.76), true))
	var all := voices()
	if all.size() > 1:
		var chips := HFlowContainer.new()
		chips.mouse_filter = Control.MOUSE_FILTER_PASS
		chips.add_theme_constant_override("h_separation", 6)
		chips.add_theme_constant_override("v_separation", 6)
		leaf.add_child(chips)
		for i in all.size():
			var chip: Button = stage.make_tab(fonts[1], 14, Vector2(62, 44))
			chip.mouse_filter = Control.MOUSE_FILTER_PASS
			chip.text = "  %s  " % all[i].label
			stage.skin_button(chip, i == at, 22, true)
			chip.pressed.connect(func() -> void: lay(i))
			chips.add_child(chip)
	var voice: Dictionary = all[at]
	var found: Dictionary = stage.place_for(names_of(entry), book)
	if not found.is_empty():
		add_pane(found, turned)
	place = found
	watch()
	var brief: String = voice.briefDescription if voice.get("briefDescription") else ""
	if found.get("guard", -1) >= 0:
		brief = named(brief, stage.term(stage.data[found.school][found.guard]))
	elif entry.category == "guard":
		brief = named(brief, names_of(entry)[0])
	var first := add_leaf()
	add_text(brief, 19, first)
	add_text(voice.get("fullDescription"), 17, first)
	if voice.get("original"):
		add_original(voice.original, add_leaf(), func() -> bool: return sliding)
	if voice.get("briefApplication") or voice.get("fullApplication"):
		var use := add_leaf("How to use it")
		add_text(voice.get("briefApplication"), 19, use)
		add_text(voice.get("fullApplication"), 17, use)
	var sources: Array = voice.get("sources") if voice.get("sources") else []
	var by: Variant = voice.get("attribution")
	if by or not sources.is_empty():
		add_sources(by, sources, add_leaf("Sources"))
	page.scroll_vertical = 0
	if scroll > 0:
		await get_tree().process_frame
		await get_tree().process_frame
		page.scroll_vertical = scroll

func add_pane(found: Dictionary, turned: bool) -> void:
	leaf.add_child(pane)
	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_PASS
	leaf.add_child(row)
	var pair := PanelContainer.new()
	pair.mouse_filter = Control.MOUSE_FILTER_PASS
	faces = stage.make_pair(row, pair, fonts[1], 64, ["Left", "Right"], func(i: int) -> void: face(i == 0))
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	gap.mouse_filter = Control.MOUSE_FILTER_PASS
	row.add_child(gap)
	var go: Button = stage.make_tab(fonts[1], 14, Vector2(140, 44))
	go.text = "Open in Guards"
	stage.skin_button(go, false, 22, true)
	go.pressed.connect(func() -> void: if not place.is_empty(): wanted.emit(place, left_side))
	row.add_child(go)
	for button: Button in faces + [go]:
		button.mouse_filter = Control.MOUSE_FILTER_PASS
	pane.caption = found.words
	pane.can_play = found.act != ""
	if turned:
		left_side = false
	if turned or found != place:
		stage.stage_entry(found, left_side)
		if not stage.can_face(found, left_side):
			left_side = not left_side
			stage.stage_entry(found, left_side)
	place = found
	show_faces()

func add_leaf(head := "") -> Control:
	var card := make_card(leaf, head)
	card.mouse_filter = Control.MOUSE_FILTER_PASS
	return card.get_child(0)

func make_card(into: Control, head := "") -> PanelContainer:
	var card: PanelContainer = stage.make_card(into)
	if head != "":
		card.get_child(0).add_child(make_words(head, fonts[2], 20, Color.WHITE))
	return card

func add_sources(by: Variant, sources: Array, into: Control) -> void:
	if by:
		into.add_child(make_words(by, fonts[0], 15, Color(1, 1, 1, 0.76), true))
	for source: Dictionary in sources:
		add_source(source, into)

func add_text(words: Variant, big: int, into: Control, own: String = entry.id, chosen: Callable = follow) -> void:
	if not words:
		return
	var out := make_text(big, into)
	out.text = linked(words, own)
	out.meta_clicked.connect(chosen)

func make_text(big: int, into: Control) -> RichTextLabel:
	var out := RichTextLabel.new()
	out.bbcode_enabled = true
	out.fit_content = true
	out.scroll_active = false
	out.mouse_filter = Control.MOUSE_FILTER_PASS
	out.add_theme_font_override("normal_font", fonts[1 if big > 17 else 0])
	out.add_theme_font_size_override("normal_font_size", big)
	out.add_theme_color_override("default_color", Color(1, 1, 1, 0.94))
	out.add_theme_constant_override("line_separation", 5)
	into.add_child(out)
	return out

func add_original(original: Dictionary, into: Control, moving: Callable) -> void:
	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_PASS
	into.add_child(row)
	var head := make_words("Original text", fonts[2], 20, Color.WHITE)
	head.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(head)
	var pair := PanelContainer.new()
	pair.mouse_filter = Control.MOUSE_FILTER_PASS
	var words := make_text(17, into)
	var place_line := make_text(15, into)
	place_line.text = "[url=%s][color=%s]%s[/color][/url]" % [original.url, LINK, plain_text(original.place)]
	var credit := make_text(14, into)
	credit.add_theme_color_override("default_color", Color(1, 1, 1, 0.66))
	var tabs: Array[Button] = []
	var show_words := func(i: int) -> void:
		tongue = i
		words.text = plain_text(original[TONGUES[i]])
		credit.text = plain_text(original.get(CREDITS[i], "")).replace("CC BY 4.0", "[url=%s]CC BY 4.0[/url]" % LICENCE)
		credit.visible = credit.text != ""
		for k in 2:
			stage.skin_button(tabs[k], k == i, 19, false)
	tabs.assign(stage.make_pair(row, pair, fonts[1], 68, ["German", "English"], show_words))
	for tab in tabs:
		tab.mouse_filter = Control.MOUSE_FILTER_PASS
	show_words.call(tongue)
	for line: RichTextLabel in [place_line, credit]:
		line.meta_clicked.connect(func(url: Variant) -> void:
			if not moving.call():
				OS.shell_open(str(url)))

func linked(words: String, own := "") -> String:
	var out := ""
	var from := 0
	var seen := {}
	for hit in links.search_all(words):
		var to: Dictionary = targets[hit.get_string().to_lower()]
		if to.id == own or seen.has(to.id):
			continue
		seen[to.id] = true
		out += plain_text(words.substr(from, hit.get_start() - from)) + "[url=%s][color=%s]%s[/color][/url]" % [to.id, LINK, plain_text(hit.get_string())]
		from = hit.get_end()
	return out + plain_text(words.substr(from))

func plain_text(words: String) -> String:
	return words.replace("[", "[lb]")

func follow(id: Variant) -> void:
	if sliding:
		return
	for e: Dictionary in books[book]:
		if e.id == str(id):
			read_entry(e)
			return

func add_source(source: Dictionary, into: Control) -> void:
	var row: Button = stage.make_tab(fonts[1], 16, Vector2(0, 64))
	row.mouse_filter = Control.MOUSE_FILTER_PASS
	stage.skin_button(row, false, 16, true)
	var box := VBoxContainer.new()
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.set_anchors_preset(Control.PRESET_FULL_RECT)
	box.offset_left = 16
	box.offset_right = -16
	box.alignment = BoxContainer.ALIGNMENT_CENTER
	box.add_theme_constant_override("separation", 1)
	row.add_child(box)
	box.add_child(make_words(source.title, fonts[1], 16, Color(LINK)))
	var below := [KINDS.get(source.get("type", ""), ""), source.get("author", ""), source.get("note", "")].filter(func(w: Variant) -> bool: return w is String and w != "")
	box.add_child(make_words("  ·  ".join(below), fonts[0], 14, Color(1, 1, 1, 0.72)))
	row.pressed.connect(func() -> void: OS.shell_open(source.url))
	into.add_child(row)
