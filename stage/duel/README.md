# Duel, the third tab of Stage

One exchange against an opponent who answers. They wait in Alber, you fall on their sword and choose what comes next: bar, Longpoint or cut. They stay, strike up or change through. Every hit and every bind is found by collision between the moving swords and bodies, and the rules say what it means.

    rules.json    the play as data: actions, replies, firmness of each stroke, expected results, texts, sources (the screen does not show the sources)
    bout.gd       the tab: buttons, choice of the opponent's reply, slow replay; `stage.gd` opens it, moves it on and mirrors it
    exchange.gd   the referee: phases, binds, who gives way, hits, doubles
    steel.gd      contact between two moving blades, and between a blade and a body
    man.gd        one fencer with a clock of their own: queue of strokes, held, landed, shapes of the body
    bake/         turns the solved strokes into data/duel.dat
    test/         table, audit, replay, trace, touch, frame

## Making `data/duel.dat`

`duel/bake/bake.sh` is separate from Stage's own `bake/bake.sh`. It needs `bake/in/pose.mjs`, `bake/in/guards.json` and `bake/in/fingers.json`, which Stage's bake makes. The strokes are in git: `duel.py restore` in `oscar/meyer/motion/` puts them back into the working folder.

    zsh duel/bake/bake.sh                                   # stops if a stroke has a fault

## Tests

Run from `stage/`:

    godot --headless --path . -s res://duel/test/table.gd        # 3 waits x 3 actions x 3 replies against rules.json; LOUD=1, RATE=60
    godot --headless --path . -s res://duel/test/audit.gd        # nearest distance of blades, bodies, hands and crossguards in all nine
    godot --headless --path . -s res://duel/test/mesh.gd         # steel against the drawn body, also his own, in all nine
    JOBS='[["cut","stay",0.6,0]]' OUT=dir godot --path . res://duel/test/close.tscn   # hands and hilt close up
    godot --headless --path . -s res://duel/test/replay.gd       # the slow replay must end like the exchange it repeats
    CASES=bar/lift godot --headless --path . -s res://duel/test/trace.gd      # one case, moment by moment
    OUT=dir godot --path . --resolution 390x844 res://duel/test/touch.tscn    # the tab with simulated fingers; OUT saves pictures
    HAND=right godot --path . --resolution 390x844 res://duel/test/frame.tscn # feet and points of the swords stay in the picture; the way back to the start may leave it

## How a bind is decided

When two blades meet, the firmer one goes on. Firmness is the `hold` of the stroke plus up to 0.5 for how near the crossguard the contact is. The weaker sword is pushed on if its own path leads away from the contact, thrown up if `thrown` names a stroke for it, and otherwise held until the blades part; then it needs 0.22 s to start again. A man hit on hand or forearm stops his cut. After the first hit the other has 0.30 s to hit as well, which makes a double.

These numbers are settings of the game, not measurements.

## What comes from Meyer and what does not

From Meyer 1570: falling on the sword in Alber and barring with crossed hands (I.22v), changing through against short work (I.54v), Longpoint against changing through (I.55r). Our reading: the way the flick reaches the head, Longpoint losing to a strike from below, the cut losing to it, and the double against the change through. The screen says "Our reading" there.
