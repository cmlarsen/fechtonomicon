# Spar, the fifth tab of Stage

Two fencers who choose for themselves. Nobody wrote the exchanges down: each fencer looks for openings, picks one by chance, sees the other's blow after a reaction time, and picks an answer. The numbers were first tested without pictures in `oscar/meyer/motion/spar/`.

    bake.gd       every move of the library as cross, point and 14 body parts, 60 a second -> data/spar.dat
    line.gd       the moves one fencer has done and will do, with a turn and a change of stride for each step
    plan.gd       what a plan would hit, bind and suffer; openings, answers, what a blow can still turn out to be; choice by chance
    fighter.gd    one fencer: pose, feet that stay where they stand, a sword that gives way, limits of the legs
    ring.gd       the fight: perceiving, thinking in a thread, binds, hits, doubles, distance, parting
    spar.gd       the tab: words, score, skill, slow motion at a hit
    test/         see below

## How a fencer decides

1. They see the other as they were one reaction time ago (Novice 0.45 s, Skilled 0.30 s, Master 0.15 s; 0.13 s while the blades touch).
2. If a blow is coming, they try every cut, thrust, step back and change of guard against it. A blow that could still be another one counts as each of them. An answer that ends on the other's sword is worth more than one that only gets out of the way.
3. If not, they try the seven cuts and the thrust. Those that would land are the openings. The best four are weighed against the other's answers and against the other starting at the same moment.
4. The choice falls by chance, in proportion to the worth. `care` says how closely: 0.04 for a Master, 0.60 for a Novice. The percentage on the screen is this chance.
5. A blow that has not begun may still be dropped for an answer.

While the blades press, both slow down for up to 0.45 s and decide by feel. After a hit the other has 0.2 s to hit as well, which makes a double; a man who is hit stops his move, staggers and steps to catch himself. The blade stays on the body, is drawn out, and both step back and begin again.

These are our settings, not measurements and not Meyer's: reaction times, care, who gives way in a bind (nearer the crossguard wins, a blow beats a change of guard), the worth of a double, the pace (1.2 for blows, as they were solved, 1.5 for everything else).

## Tests

Run from `stage/`, after `bake/bake.sh`:

    SEED=1 N=6 godot --headless --path . -s res://spar/test/audit.gd        # blades, bodies, jumps, doubles over N x 40 s; SKILL=20 is Master against Novice
    SEED=1 godot --headless --path . -s res://spar/test/plan.gd             # how long thinking takes
    godot --headless --path . -s res://spar/test/tick.gd                    # how long one step of the fight takes, with threads
    TELL=1 SEED=1 SECONDS_=30 godot --headless --path . -s res://spar/test/fight.gd
    SEED=1 godot --headless --path . -s res://spar/test/deep.gd             # every frame with a blade deeper than 1.5 cm in a body; feet.gd: every foot that jumps
    SEED=300 N=6 godot --headless --path . -s res://spar/test/cross.gd      # blades through limbs, men who lean beyond their feet, slipping feet, feet off the floor
    OUT=/dir/f1 SEED=1 SECONDS_=40 godot --headless --path . -s res://spar/test/dump.gd      # poses for the body check:
    <oscar-motion venv>/bin/python ../oscar/meyer/motion/spar/live.py /dir/f1                # human.py on every joint, 4 s at a time
    godot --path . --resolution 390x844 res://spar/test/touch.tscn          # the tab with simulated fingers; keep the window uncovered, macOS slows covered windows
    SEED=1 FROM=0 TO=12 EVERY=12 OUT=/dir godot --path . --resolution 390x844 res://spar/test/film.tscn     # pictures
    JOBS='[{"seed":1,"want":"hits","fault":"","name":"a"}]' OUT=/dir godot --path . --resolution 560x640 res://spar/test/strip.tscn   # strips for judges; `fault` plants an error

`ALONE=1` with `dump.gd` plays plain library moves without an opponent. They must come out of `live.py` without a RANGE line; that tests the converter itself.

## Known

- Body, 240 s with two men, `human.py`: 13 to 17 places where a joint is past its limit for some frames, mostly wrists while blades press and ankles to the side.
- A blade passes through a limb about 5 times in 24 minutes of fight (`cross.gd`), mostly a slow change of guard through a forearm.
- A standing foot may slip along the floor, about 2 cm per second on average, when a man is held back in a step.
- After a hit one foot in about twelve stands 2 to 4 cm above or below the floor.
- The blade is stopped at a shape a little thinner than the drawn body, so it can dip into the drawing.
- Only whole moves: nobody breaks off a stroke, and nobody winds at the sword. Follow-ups after a bind are new strokes.
- Feet of the two men may stand on each other at close distance.
