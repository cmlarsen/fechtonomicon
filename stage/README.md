# Fecht Stage

The fencer is the app: a Godot 4.7 project that shows Meyer's guards, cuts, footwork, one duel and a free fight with the 3D figure from `oscar/`, on the iPhone.

    stage.gd      room, camera, playback, controls        dial.gd, timeline.gd   the row of round pictures, the time line
    fencer.gd     one figure: skeleton, colours, sword trail
    chain.gd      moves in a row that run into each other  acts.gd                the row of cuts, thrust and step back
    prints.gd     footprints on the floor
    duel/         the fourth tab: one exchange against an opponent who answers, see duel/README.md
    spar/         the fifth tab: two fencers who choose for themselves, see spar/README.md
    bake/         turns solved poses and moves into `data/` and `tex/`
    test/         flow (largest movement in one frame), chain (random rows of cuts and guards: grip, feet, jumps), touch (gestures), flick (the row keeps its speed), fuzz (random fingers), shots and film (pictures)

`data/`, `tex/`, `oscar.glb`, `icon.png` and `bake/in/` are made on this machine and stay out of git. For a fresh copy bring `oscar.glb` and the folder `bake/in/` from this machine; `bake.sh` makes the rest and renews the guard moves and fingers in `bake/in/`. The guard moves themselves are in git (`flow_store.py restore` in `oscar/meyer/motion/`).

    WORK=<oscar-motion work folder> PYTHON=<oscar/.venv/bin/python> zsh bake/bake.sh   # moves, stations, fingers -> data, coins
    POSES=<other checkout>/oscar/meyer/motion                                          # only if the guards lie in another worktree
    zsh duel/bake/bake.sh                                                              # strokes of the duel -> data/duel.dat
    godot --headless --path . res://test/flow.tscn                                     # must say "smooth" everywhere
    SEED=1 N=60 godot --headless --path . res://test/chain.tscn                        # grip slip under 2 mm, feet under 0.1 cm off
    godot --path . --resolution 390x844 res://test/touch.tscn                          # must say "all passed"
    SEED=1 MS=40000 godot --path . --resolution 390x844 res://test/fuzz.tscn           # no errors
    zsh build.sh && PHONE=<device id> zsh phone.sh                                     # restarts the app on the phone

## Cuts, thrusts and steps

`acts` in `data/stage.dat` says for every action and every guard which moves to play: one, or first the change into the guard where the action begins. `perform()` adds them to the chain that is running, so a few taps make a sequence; `tight` holds how long two neighbours may overlap (`acts_joins.py`). Another guard picked meanwhile drops what has not begun (`divert()`). While neighbours overlap, `Fencer.hold()` keeps hands on the hilt and feet on the floor. The camera leans towards the blade for a stroke and steps back as far as the whole stroke needs (`survey()`, `stretch()`).

The Steps tab plays the moves in `steps` over and over; `stood` carries his place on. A white outline is the next footfall, gold is a foot that stands. `bake/prints.py` draws the soles and the round pictures from the same data.

## Sides and hands

A place on the stage is a guard on one side: the thirteen guards on the right, then the same on the left (`place()`). The side is the side of the body the sword is on (the user's rule), whichever foot leads; it comes out the same for all thirteen: right side with the left foot in front, left side with the right foot in front. Meyer drew Langort, Pflug, Hangetort, Eisenport and Wechsel on the left, the others on the right; `called()` finds out whether a place is his drawing or `GUARD_other` in `oscar/`. The side the user picks stays (`tab`), whatever guard or hand comes next. There is a move between any two guards of one side and between the two sides of one guard. A wish for another guard on the other side goes through one stop (`next_stop`).

`sides` in `data/stage.dat` holds the side of each drawing (`LEFT` in `flow.py`). `sources` says who describes each side; the screen does not show it at present.

The left-handed fencer is the same motion in a mirror (`facing()`, `stand_pair()`), so nothing is stored twice. In the cuts both men are mirrored and the attacker stays on the left.
