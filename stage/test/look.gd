extends "res://test/picker.gd"

func _ready() -> void:
	Flags.attacks = OS.get_environment("ATTACKS") != ""
	stage = load("res://stage.tscn").instantiate()
	add_child(stage)
	await wait(1.0); await shot("0home")
	stage.go("guards"); await wait(0.8); await shot("1guards")
	if not Flags.attacks: stage.dial.go(6); await wait(0.5); await shot("2change"); get_tree().quit(); return
	stage.acts.open(); await wait(0.3); stage.acts.aim(stage.acts.spot("zwerchhau")); await wait(0.1); await shot("2wheel")
	stage.acts.close(); stage.go_back(); await wait(0.6); stage.home.traditions.open(true); await wait(0.6); await shot("3menu")
	stage.take_tradition(1); await wait(0.6); await shot("3rdl"); stage.take_tradition(2); await wait(0.6); await shot("3messer"); stage.take_tradition(5); await wait(0.6); await shot("3capoferro")
	stage.go("lexicon"); await wait(0.7); await shot("3rapier"); stage.go_back(); await wait(0.6); stage.take_tradition(0); await wait(0.5); stage.go("guards"); await wait(0.7); stage.take_school("danzig"); await wait(0.5); stage.acts.open(); await wait(0.3); stage.acts.aim(stage.acts.spot("press")); await wait(0.1); await shot("4wheel-rdl")
	stage.take_school("messer"); await wait(0.5); stage.acts.open(); await wait(0.3); stage.acts.aim(stage.acts.spot("entrusthau")); await wait(0.1); await shot("5wheel-messer")
	stage.take_school("meyer"); await wait(0.5); stage.perform("oberhau"); stage.perform("thrust"); stage.perform("back"); await wait(0.35); await shot("6cut")
	stage.go_back(); await wait(0.5); stage.go("steps"); await wait(1.2); await shot("7steps")
	stage.go_back(); await wait(0.5); stage.go("lexicon"); await wait(0.6); await shot("8lexicon")
	stage.lexicon.read_entry(stage.lexicon.books[0][2]); await wait(0.4); await shot("9entry")
	stage.lexicon.page.scroll_vertical = 620; await wait(0.3); await shot("Asources")
	get_tree().quit()
