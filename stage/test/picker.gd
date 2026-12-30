extends "res://test/touch.gd"

func _ready() -> void:
	Engine.max_fps = 60
	Flags.all_on()
	stage = load("res://stage.tscn").instantiate()
	add_child(stage)
	await wait(0.4)
	await go("steps"); await wait(0.6)
	check("and no yielding cloth or tilting head to pay for", not stage.oscar.skeleton.has_node("Worn give"))
	var looks: Looks = stage.looks
	check("Oscar is as he was, with nothing on", worn(stage.oscar).is_empty() and stage.oscar.clay[0].albedo_color.is_equal_approx(Color("e0a873")) and stage.bart.clay[0].albedo_color.is_equal_approx(Color("6d8ba3")))
	check("and Spar still says Beige and Blue", stage.spar.names == ["Beige", "Blue"])
	check("a test never writes the saved look", not looks.kept)
	check("the gear is clear of the switches", not stage.gear.get_global_rect().intersects(stage.sides.get_global_rect()) and not stage.gear.get_global_rect().intersects(stage.back.get_global_rect()))
	check("Footwork has no gear", not stage.gear.visible)
	await tap(mid(stage.back)); await wait(0.7)
	await tap(mid(stage.gear)); await wait(0.6)
	check("the gear opens the sheet", looks.is_open and looks.side == 0)
	check("it stays on the screen", looks.sheet.get_global_rect().end.y <= 845 and looks.sheet.get_global_rect().position.y > 380 and looks.sheet.size.x <= 391)
	for b: Button in looks.people + looks.outfits + looks.dyes + looks.sides + looks.hands:
		if b.size.y < 43.9 or b.size.x < 43.9 or b.get_global_rect().end.x > 390:
			check("every button is big enough to tap: %s" % b.size, false)
	await shot("sheet")
	await tap(mid(looks.people[1])); await wait(0.5)
	check("a person comes dressed, for they have no plain look", looks.looks[0].who == "man-a" and looks.looks[0].outfit == "jacket" and "Worn jacket" in worn(stage.oscar))
	await tap(mid(looks.outfits[1])); await wait(0.3)
	check("mask and jacket", "Worn mask" in worn(stage.oscar) and "Worn hair" not in worn(stage.oscar))
	await tap(mid(looks.dyes[1])); await wait(0.3)
	check("blue trousers", dye_of(stage.oscar) == Color("1d4a9c"))
	await shot("kit")
	await tap(mid(looks.dyes[0])); await wait(0.3)
	await tap(mid(looks.sides[1])); await wait(0.3)
	check("Opponent shows the opponent on the stage", worn(stage.oscar).is_empty())
	await tap(mid(looks.people[4])); await wait(0.3)
	await tap(mid(looks.outfits[3])); await wait(0.3)
	check("and dresses the opponent", "Worn braces" in worn(stage.bart) and "Worn braces" in worn(stage.oscar) and looks.looks[0].outfit == "kit")
	await shot("opponent")
	await tap(mid(looks.done)); await wait(0.3)
	check("Done closes it and brings you back", not looks.is_open and "Worn mask" in worn(stage.oscar))
	await go("guards"); await wait(0.7)
	await tap(coin(at("Pflug"))); await wait(3.0)
	check("a guard change plays in the kit", stage.title.text == "Pflug" and stage.along == 1.0)
	await go("cuts"); await wait(0.6)
	check("the cuts have both", "Worn mask" in worn(stage.oscar) and "Worn braces" in worn(stage.bart) and stage.bart.visible)
	await shot("cuts")
	await go("duel"); await wait(0.6)
	check("the duel too", "Worn mask" in worn(stage.bout.play.a) and "Worn braces" in worn(stage.bout.play.b))
	await go("spar"); await wait(1.5)
	check("and Spar", "Worn mask" in worn(stage.spar.ring.men[0]) and "Worn braces" in worn(stage.spar.ring.men[1]))
	check("Spar names them by their colours", stage.spar.names == ["Red", "Blue"] and stage.spar.tally.text.begins_with("Red "))
	await shot("spar")
	await tap(mid(stage.gear)); await wait(0.6)
	await tap(mid(looks.dyes[1])); await wait(0.3)
	check("two of one colour are Left and Right", stage.spar.names == ["Left", "Right"])
	await tap(mid(looks.outfits[0])); await wait(0.3)
	check("Plain is Oscar's", looks.looks[0].who == "oscar" and worn(stage.spar.ring.men[0]).is_empty())
	await tap(mid(looks.outfits[1])); await wait(0.3)
	check("Oscar keeps his own head under the mask", "Worn mask" in worn(stage.oscar) and "Worn body cut" not in worn(stage.oscar) and not stage.oscar.figure.find_children("Oscar head*", "", true, false).is_empty())
	await tap(mid(looks.hands[0])); await wait(0.6)
	check("Left makes him left-handed", stage.lefty and looks.lefty)
	await tap(mid(looks.hands[1])); await wait(0.6)
	check("and Right right-handed", not stage.lefty)
	print("TOUCH ", bad, " failed" if bad else " all passed")
	get_tree().quit(bad)

func worn(man: Fencer) -> Array:
	return man.skeleton.get_children().map(func(n: Node) -> String: return n.name).filter(func(n: String) -> bool: return n.begins_with("Worn"))

func dye_of(man: Fencer) -> Color:
	return man.skeleton.get_node("Worn plunder").get_surface_override_material(0).get_shader_parameter("dye")

func shot(what: String) -> void:
	if OS.get_environment("OUT") != "":
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [OS.get_environment("OUT"), what])
