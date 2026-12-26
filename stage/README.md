# Fecht Stage

The fencer is the app: a Godot 4.7 project that shows Meyer's guards and cuts with the 3D figure from `oscar/`, on the iPhone.

    stage.gd      room, camera, playback, controls        dial.gd, timeline.gd   the row of round pictures, the time line
    fencer.gd     one figure: skeleton, colours, sword trail
    bake/         turns solved poses and moves into `data/` and `tex/`
    test/         flow (largest movement in one frame), touch (gestures), fuzz (random fingers), shots and film (pictures)

`data/`, `tex/`, `oscar.glb`, `icon.png` and `bake/in/` are made on this machine and stay out of git. For a fresh copy bring `oscar.glb` and the folder `bake/in/` from this machine; `bake.sh` makes the rest and renews the guard moves and fingers in `bake/in/`. The guard moves themselves are in git (`flow_store.py restore` in `oscar/meyer/motion/`).

    WORK=<oscar-motion work folder> PYTHON=<oscar/.venv/bin/python> zsh bake/bake.sh   # moves, stations, fingers -> data, coins
    POSES=<other checkout>/oscar/meyer/motion                                          # only if the guards lie in another worktree
    godot --headless --path . res://test/flow.tscn                                     # must say "smooth" everywhere
    godot --path . --resolution 390x844 res://test/touch.tscn                          # must say "all passed"
    SEED=1 MS=40000 godot --path . --resolution 390x844 res://test/fuzz.tscn           # no errors
    zsh build.sh && PHONE=<device id> zsh phone.sh                                     # restarts the app on the phone

## Sides and hands

A place on the stage is a guard on one side: `guard + side * 13`. Side 0 is the one Meyer drew, side 1 the other (`GUARD_other` in `oscar/`). There is a move between any two guards of one side and between the two sides of one guard. A wish for another guard on the other side goes through one stop (`next_stop`).

"Left" and "Right" on the buttons come from `sides` in `data/stage.dat`: the drawn Wechsel is already the left one, and guards that differ only by the foot say so. `sources` says who describes each side.

The left-handed fencer is the same motion in a mirror (`facing()`, `stand_pair()`), so nothing is stored twice. In the cuts both men are mirrored and the attacker stays on the left.
