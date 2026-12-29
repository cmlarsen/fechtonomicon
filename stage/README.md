# Fecht Stage

The fencer is the app: a Godot 4.7 project that shows Meyer's guards, cuts, footwork, one duel and a free fight with the 3D figure from `oscar/`, on the iPhone.

    stage.gd      room, camera, playback, controls        dial.gd, timeline.gd   the row of round pictures, the time line
    fencer.gd     one figure: skeleton, colours, sword trail
    chain.gd      moves in a row that run into each other  wheel.gd               the action button and its wheel of cuts
    prints.gd     footprints on the floor
    home.gd, back.gd, chooser.gd  the cards, the way back, the dropdown
    tradition.gd         the traditions, their cards and their texts
    lexicon.gd, pane.gd  the terms, their readings and sources; the 3D picture of an entry
    flags.gd      what the release shows                   gear.gd, outfit/looks.gd  the gear button and the settings it opens
    duel/         hidden for now: one exchange against an opponent who answers, see duel/README.md
    spar/         hidden for now: two fencers who choose for themselves, see spar/README.md
    bake/         turns solved poses and moves into `data/` and `tex/`
    test/         flow (largest movement in one frame), chain (random rows of cuts and guards: grip, feet, jumps), touch (gestures), flick (the row keeps its speed), fuzz (random fingers), shots and film (pictures)

`data/`, `tex/`, `oscar.glb`, `icon.png` and `bake/in/` are made on this machine and stay out of git. For a fresh copy bring `oscar.glb` and the folder `bake/in/` from this machine; `bake.sh` makes the rest and renews the guard moves and fingers in `bake/in/`. The guard moves themselves are in git (`flow_store.py restore` in `oscar/meyer/motion/`).

    WORK=<oscar-motion work folder> PYTHON=<oscar/.venv/bin/python> zsh bake/bake.sh   # moves, stations, fingers -> data, coins
    POSES=<other checkout>/oscar/meyer/motion                                          # only if the guards lie in another worktree
    zsh duel/bake/bake.sh                                                              # strokes of the duel -> data/duel.dat
    godot --headless --path . res://test/flow.tscn                                     # must say "smooth" everywhere
    SEED=1 N=60 godot --headless --path . res://test/chain.tscn                        # grip slip at most about 3 mm, feet under 0.1 cm off
    godot --path . --resolution 390x844 res://test/touch.tscn                          # must say "all passed"
    godot --path . --resolution 390x844 res://test/release.tscn                        # the app as it ships; must say "all passed"
    godot --path . --resolution 390x844 res://test/scroll.tscn                         # a finger in the Lexicon; must say "all passed"
    SEED=1 MS=40000 godot --path . --resolution 390x844 res://test/fuzz.tscn           # no errors
    zsh build.sh && PHONE=<device id> zsh phone.sh                                     # restarts the app on the phone

## The two fencers

The beige fencer is Oscar and the blue one, his opponent, is Bart. These are names for the code and for us (`oscar` and `bart` in `stage.gd`); the app never shows them.

## Feature flags and settings

`flags.gd` says what the app shows: `cuts`, `duel`, `spar` (cards on the home screen) and `drills` (the yellow rows of cuts such as Drill, Five cuts, Four openings and Six cuts). All four are off for the release; set one to `true` there to bring it back. Duel and Spar are not built at all while they are off. The tests of the hidden parts call `Flags.all_on()` before they load the stage; `test/release.tscn` tests the app as it ships, and `FLAGS=all` turns everything on for `test/fuzz.tscn`.

The gear in the upper right opens the settings: sword hand, person, outfit and colour. They are kept in `user://hand.json` and `user://looks.json`. The choice between You and Opponent appears only when a part with an opponent is on.

## Home, wheel and Lexicon

The app opens on the cards of `home.gd`; the back button and a swipe from the left edge lead back (`go_back()`). There is no tab bar: where this file says tab, read card.

The dropdown on the home screen picks a tradition (`tradition.gd`: Meyer, RDL, Messer, Fiore, Vadi, Capo Ferro) and everything follows it (`show_tradition()`): the guards and cuts, which cards there are (`rooms`), and the terms of the Lexicon. Footwork (`steps` in the code) shows Meyer's steps for Meyer and RDL and Lecküchner's for the Messer, Duel and Spar are for Meyer alone; Fiore, Vadi and Capo Ferro have texts only, so the figure on their home screen is still Meyer's with the longsword. `Tradition.reading()` takes from each German entry the reading of the tradition, or the one marked General if it has none of its own; an entry with neither is left out. The living teachers (`MODERN`: Daniel Pope, James Reilly, AHF) and the links to their work (`MODERN_AUTHORS`) are hidden until `Flags.modern` is on; other video and article links stay. The attacks (the wheel in Guards, the cuts and thrusts at the top of a Lexicon entry) are off until `Flags.attacks`: their timing is wrong, `test/timing.tscn` prints it for each. The choice is kept in `user://hand.json`.

The round button strikes the last cut on a tap. Held for a quarter of a second, or dragged, it brings up the wheel: slide to a cut and let go. Let go on the button itself and the wheel stays up for a tap. Lighter fields begin from where he stands. Up to ten cuts are written level, more along the spokes.

The Lexicon reads the same files as the React Native app: `bake/lexicon.sh` copies `assets/data/*-data.json` to `data/lexicon/` (`build.sh` runs it; run it once before the tests in a fresh copy). Correct a text in `assets/data/`, never in the copy. An entry with a guard or cut of its own shows it at the top (`pane.gd`): a second camera on the same room, so outfit, sword hand and moves are those of the stage, which stands in the mode `entry` meanwhile (`stage_entry()`) and goes back to its own guard afterwards (`kept`, `leave_lexicon()`). The camera fits whatever he covers from 0.15 s ago to 0.55 s ahead. Left | Right picks the side of the guard or the side the cut starts from (`start_of()`); it is dimmed where we have one side only. `PART=0 PARTS=1 test/pane.tscn` goes through all of them and must say "all in the picture". `place_for()` finds the guard or cut that belongs to an entry by its name; `ALSO` holds the few that are named differently.

`passage.gd` moves between screens like UINavigationController: a spring of stiffness 1000, damping 500 and mass 3 over 0.5 s, the page below 30 % behind and 10 % darker. The old page is a picture; the new one is live, and the 3D view is pushed with it by an off-centre lens (`shift()`). Its clock takes no step longer than 25 ms, so a page that is slow to build does not cut the move short. A swipe from the left edge drags the page back and may be let go again (`way_back()` restores it). The settings sheet and the dropdown use the same spring; changes within a screen crossfade in 0.3 s (`dissolve()`). `test/fade.tscn` checks all of it.

## The text under a guard

In Guards the fencer fills the screen, with Back and the name at the top, and the coins and the start of the text under him (`story.gd`); the camera keeps every guard between the name and the coins (`upright()`, `drop_wanted()`, from the height of the raised blade at the end of the move). L and R stand at the left and right of the picked coin, the side he is on (`Dial.badge`) bright and the other dim, and a tap on that coin changes it (`press_coin()`); a guard with one side has no letter. There is no gear, half speed or time line here. The text of a guard begins with its name ("Alber is a low guard…"): `Lexicon.named()` puts it before the `briefDescription`, which stays without it in `assets/data/`, because the quiz of the React Native app asks for the name by that text. A swipe up brings all of it over him: `story.at` says how far, `arrange()` puts the controls there, `blur.gdshader` blurs the picture (sharp up to `SHARP`, fully blurred at `BLURRED`), and Back and the name fade. `Story` scrolls like a UIScrollView (speed falls by 0.998 a millisecond, rubber band 0.55, a spring back at the ends); a ScrollContainer has neither. It reads touches in `_input`: the first 9 points decide whether a finger scrolls (up or down) or turns the fencer (across), and `NOTIFICATION_SCROLL_BEGIN` takes the press away from the button, coin or line below. Two fingers zoom and tilt. The text is the Lexicon's entry of the same name (`Lexicon.about()`); a link opens the Lexicon (`lend()`), and Back returns to the guard and the place in the text. `test/story.tscn` checks it.

## Cuts, thrusts and steps

`acts` in `data/stage.dat` says for every action and every guard which moves to play: one, or first the change into the guard where the action begins. `perform()` adds them to the chain that is running, so a few taps make a sequence; `tight` holds how long two neighbours may overlap (`acts_joins.py`). Another guard picked meanwhile drops what has not begun (`divert()`). While neighbours overlap, `Fencer.hold()` keeps hands on the hilt and feet on the floor. It sets the scale of the bones back to one each time: `set_bone_global_pose` writes the scale too, and its rounding errors grew to 5 % in ten minutes of play. The camera leans towards the blade for a stroke and steps back as far as the whole stroke needs (`survey()`, `stretch()`).

A cut must look different from a change of guard, because it often goes the same way (the Oberhau from the Tag is the change into the Pflug, struck). So all cuts and thrusts are moves of their own with the timing of a strike (`strike.py`): the point waits in the raise, is fastest at the hit and stops within a tenth of a second. They are stored with 60 poses a second instead of 30 (`fps` of a move). In the Guards tab the bright arc is drawn only where the point is faster than `CUT_SPEED`, so a change of guard leaves none; the speed is reckoned at full pace, so the arc stays at 1/2 speed. The phone taps once at the hit (`Chain.lands()`).

Footwork plays the moves in `steps` over and over (`STEPS`, and `MESSER_STEPS` for the Messer: Schreiten, Nachschritt, Rückschritt, Springen and Umbeschreiten in the long point, solved by `oscar/meyer/motion/messer_steps.py`); `stood` carries his place on. A white outline is the next footfall, gold is a foot that stands. `bake/prints.py` draws the soles and the round pictures from the same data.

## Meyer, RDL and Messer

The tradition picked on the home screen sets `school` (the code says `meyer`, `danzig`, `messer` for Meyer, RDL and Messer): `learn()` puts the guards after Ringeck, Danzig and Lew (`danzig` in `data/stage.dat`) or Hans Lecküchner's *Langes Messer* (`messer`, *Cgm 582* 1482) in the place of Meyer's, and `Fencer.set_weapon()` swaps between the two-handed feder and the one-handed Langes Messer (`messer.gd`, drawn after a photo of a real one: broad blade with a shallow fuller and a clipped point, flared cross, dark side Nagel, wooden grip with four rivets that ends in a hook on the side of the long edge; the back is sharp from 45 cm on and yellow there; the left hand stays free during move overlaps). For RDL, they stand taller, so they have a view of their own (`DANZIG_VIEW`); Messer uses `MESSER_VIEW` with 9 canonical Lecküchner guards (14 solved stations in `oscar/meyer/motion/solved/flow_messer.jsonl`, restored automatically by `stage/bake/gather_messer.py`), 17 isolated strikes/actions (`ROWS.messer`, `messer_acts`, including the Six Hidden Cuts drill `six`), and the 8 two-man Messer plays (`oscar/docs/REPRODUCE.md`) in the Cuts tab (`exchanges.messer` in `data/cuts.dat`). The solved plays are not in git: without their folders in `WORK` the bake leaves them out, and the Cuts tab greys the Messer out. The fingers have to be made once (`gather_messer.py` says how). `TURN` swings the camera further round for a guard whose arms would hide the face from the usual side: only the right Ochs, by 24 degrees. There is a move from each to each other. All seven have both sides, 14 guards and 182 moves; the subtitle of a guard is its English name and nothing else; `term` is the name the Lexicon knows where the title differs (High Vom Tag). The Tags on the left are ours, Alber on the right is Lew's with the left foot in front. The row of actions has its own list (`ROWS`, `known()`, `danzig_acts` in `data/stage.dat`): the rows Five cuts and Four openings, Thrust, Oberhau, the five hidden cuts, the low Zwerchhau, Fehler, Verkehrer, Krone, the two slices and Händedrücken. Pressing goes from the lower slice, so from any other place than Ochs the slice comes first. A cut comes from the side the sword is on, so a row of cuts changes sides by itself. From the left the glosses name only the Zwerchhau and the Krumphau, which starts from the left Schrankhut with the short edge; the others are ours (`OURS`, the subtitle says so). Not built: Mittelhau (the glosses do not name it), Unterhau (they never describe it), a step back. The Cuts tab has the same switch: under RDL it shows the plays for two of `oscar/meyer/motion/plays.py` (`PLAYS` in `bake/bake.gd`), so far Absetzen; the left side of it is ours and the subtitle says so (`turned`). The Duel and Spar tabs are Meyer's, and RDL has Meyer's footwork. `SCHOOL=danzig` or `SCHOOL=messer` lets `test/flow.tscn` and `test/chain.tscn` run through them.

## Sides and hands

A place on the stage is a guard on one side: the thirteen guards on the right, then the same on the left (`place()`). The side is the side of the body the sword is on (the user's rule), whichever foot leads; it comes out the same for all thirteen: right side with the left foot in front, left side with the right foot in front. Meyer drew Langort, Pflug, Hangetort, Eisenport and Wechsel on the left, the others on the right; `called()` finds out whether a place is his drawing or `GUARD_other` in `oscar/`. The side the user picks stays (`tab`), whatever guard or hand comes next. There is a move between any two guards of one side and between the two sides of one guard. A wish for another guard on the other side goes through one stop (`next_stop`).

`sides` in `data/stage.dat` holds the side of each drawing (`LEFT` in `flow.py`). `sources` says who describes each side; the screen does not show it at present.

The left-handed fencer is the same motion in a mirror (`facing()`, `stand_pair()`), so nothing is stored twice. In the cuts both men are mirrored and the attacker stays on the left.

In the Cuts tab Left | Right shows an exchange from the other side. The films show one side only, so the other is solved anew: `oscar/meyer/motion/film_other.py` puts both men in the mirror but keeps them right-handed, `anim.py NAME-a_other glb` makes the model and `bake/pair.py WORK NAME-a_other ...` the file in `bake/in/`. The subtitle says "the film mirrored". `both` is false for the Prellhau, which has no other side without a fault yet; the switch is dimmed there. `flipped` tells whether the camera looks from the mirrored place (`load_cut()`).
