# Spar, the fifth tab of Stage

Two fencers who choose for themselves. Nobody wrote the exchanges down: each fencer looks for openings, picks one by chance, sees the other's blow after a reaction time, and picks an answer. The numbers were first tested without pictures in `oscar/meyer/motion/spar/`.

    bake.gd       every move of the library as cross, point and 14 body parts, 60 a second -> data/spar.dat
    line.gd       the moves one fencer has done and will do, with a turn and a change of stride for each step
    stand.gd      stands a move up: people who spar stand higher and narrower than the figures of the book
    plan.gd       what a plan would hit, bind and suffer; openings, answers, what a blow can still turn out to be; choice by chance
    shell.gd      69 capsules fitted to the drawn body, and a rougher set for planning
    clear.gd      does steel, a limb or a wrist go where it may not between two frames
    bake/         turns the solved actions at the sword (oscar/meyer/motion/winds.py) into moves; bake/bake.sh of Stage calls it
    fighter.gd    one fencer: pose, feet that stay where they stand, a sword that gives way, limits of the legs
    ring.gd       the fight: perceiving, thinking in a thread, binds, hits, doubles, distance, parting
    spar.gd       the tab: words, score, skill, slow motion at a hit
    test/         see below

## How a fencer decides

1. They see the other as they were one reaction time ago (Novice 0.36 s, Skilled 0.20 s, Master 0.12 s; 0.13 s while the blades touch).
2. If a blow is coming, they try every cut, thrust, step back and change of guard against it. A blow that could still be another one counts as each of them. An answer that ends on the other's sword is worth more than one that only gets out of the way.
3. If not, they try the short strokes of their guard (`quick.py`: thrust, cut to the same side, cut round to the other side, feints), the seven cuts of the books and the thrust. Those that would land on the man are the openings; reaching his sword earns nothing. The best four are weighed against the other's answers and against the other starting at the same moment.
4. The choice falls by chance, in proportion to the worth. `care` says how closely: 0.04 for a Master, 0.60 for a Novice. The percentage on the screen is this chance.
5. A blow that has not begun may still be dropped for an answer. Many changes of guard count together as one option, so that they do not crowd out the one good parry.
6. A feint looks like the stroke it begins with until the points are 16 cm apart. Each stroke counts by how common it is (feint 0.35).
7. Stepping out of reach is an answer too.

## Distance

An exchange ends with a hit or after a time drawn at its start (`ENOUGH`). Then both step apart and rest for 0.7 to 4.2 s (`PAUSE`), 2.65 to 3.2 m apart, chest to chest (`OUT_OF_REACH`). One of them, drawn by chance (`bold`), then steps in to 1.95 to 2.2 m (`IN_REACH`); nobody begins a stroke from beyond 2.65 m. At rest the point keeps moving a little (`play`).

The moves of the library stand as deep as the figures of the book. `stand.gd` stands them up for Spar only: ways along the line times 0.55, hips higher, legs solved again, trunk, arms and sword as they were. Guards, Steps and Duel keep the poses of the book.

 For a short stroke from too far the rear foot closes up first (`GATHER`, 0.15 s), then the front foot goes. While they walk apart after a phrase, two in three take another guard (`settle_in`, `RESTS`); guards that turn the back to the opponent are rare (`STRANGE`). Who is handled first is drawn for each exchange (`turns`), otherwise one of two equal fencers wins more.

`test/feel.gd` measures what a film of sparring was measured for: distance, how long hands are still, time from decision to hit, blows a minute, stance. `test/bouts.gd` counts exchanges the way they were counted in four films. The films' numbers: `oscar/meyer/motion/ENGINE.md`, findings 110 and 123 to 128, and `oscar/meyer/motion/spar/exchanges/`.

While the blades press, both slow down for up to 0.45 s and decide by feel: stay, or work at the sword. After a hit the other has 0.2 s to hit as well, which makes a double; a man who is hit stops his move, staggers and steps to catch himself. A man who runs onto a standing point is hit by it (`run_on`). The blade stays on the body, is drawn out, and both step back and begin again.

These are our settings, not measurements and not Meyer's: reaction times, care, who gives way in a bind (nearer the crossguard wins, a blow beats a change of guard), the worth of a double, the pace (1.2 for blows, as they were solved, 1.5 for everything else).

## Work at the sword

From the bind a fencer may wind (`winden`, hilt before the head), thrust along the blade (`ort`), cut behind it with the short edge (`duplieren`), pull off and cut round to the other side (`umschlagen`), or wind over the blade and thrust below (`mutieren`). Each is solved for both sides, and six of the nine for the other foot in front (`n...`). `grasp` lays it on the pose the man has, `can_take` tries the way into it, `take_up` begins it. The actions come from Meyer (I.19r.4, I.18r.3, I.20v.3 to 21r.1, I.63r.4 to 64v.1) and the glosses of Liechtenauer; lengths, steps and feet are ours.

## Nothing passes through anything

`ring.gd` `guarantee` compares every frame with the last good one. If steel or a limb goes deeper into the other man, a sword crosses a sword, or a man's own arms, legs, trunk or wrists go beyond what the solved moves do, the frame is taken back and another way is tried. If nobody gets on for 0.5 s they break off without a score, and after 0.6 s more they walk back the way they came.

## Tests

Run from `stage/`, after `bake/bake.sh`:

    SEED=1 N=6 godot --headless --path . -s res://spar/test/audit.gd        # blades, bodies, jumps, doubles over N x 40 s; SKILL=20 is Master against Novice
    SEED=1 godot --headless --path . -s res://spar/test/plan.gd             # how long thinking takes
    SEED=900 N=3 godot --headless --path . -s res://spar/test/feel.gd       # does it go like a fight: distance, still hands, decision to hit, blows a minute
    SEED=900 N=4 godot --headless --path . -s res://spar/test/bouts.gd      # exchanges: length, pause, strokes, steps, first answer, binds, leaving after a hit; compare with film_tally.py
    godot --headless --path . -s res://spar/test/tick.gd                    # how long one step of the fight takes, with threads
    TELL=1 SEED=1 SECONDS_=30 godot --headless --path . -s res://spar/test/fight.gd
    SEED=300 N=1 godot --headless --path . -s res://spar/test/mesh.gd       # steel against the drawn mesh of the other man
    SEED=300 N=3 godot --headless --path . -s res://spar/test/stuck.gd      # who wins, and the longest standstill
    SEED=700 N=4 godot --headless --path . -s res://spar/test/grip.gd       # hands on the handle while a wind begins
    SEED=800 N=3 TELL=1 godot --headless --path . -s res://spar/test/work.gd  # binds, winds, hits, doubles
    SHARE=0/8 godot --headless --path . -s res://spar/test/own.gd           # every move: his own sword in his own body
    godot --headless --path . -s res://spar/test/limbs.gd                   # every move: his own limbs in each other
    SEED=1 godot --headless --path . -s res://spar/test/deep.gd             # every frame with a blade deeper than 1.5 cm in a body; feet.gd: every foot that jumps
    SEED=300 N=6 godot --headless --path . -s res://spar/test/cross.gd      # blades through limbs, men who lean beyond their feet, slipping feet, feet off the floor
    OUT=/dir/f1 SEED=1 SECONDS_=40 godot --headless --path . -s res://spar/test/dump.gd      # poses for the body check:
    <oscar-motion venv>/bin/python ../oscar/meyer/motion/spar/live.py /dir/f1                # human.py on every joint, 4 s at a time
    godot --path . --resolution 390x844 res://spar/test/touch.tscn          # the tab with simulated fingers; keep the window uncovered, macOS slows covered windows
    SEED=1 FROM=0 TO=12 EVERY=12 OUT=/dir godot --path . --resolution 390x844 res://spar/test/film.tscn     # pictures
    JOBS='[{"seed":1,"want":"hits","fault":"","name":"a"}]' OUT=/dir godot --path . --resolution 560x640 res://spar/test/strip.tscn   # strips for judges; `fault` plants an error

`ALONE=1` with `dump.gd` plays plain library moves without an opponent. They must come out of `live.py` without a RANGE line; that tests the converter itself.

## Known

- In the approved Schluessel the crossguard stands up to 2.8 cm in the left upper arm. The pose is kept as it is.
- Body, 240 s with two men, `human.py`: about 14 places where a joint is past its limit for some frames, mostly wrists by 3 degrees; about 12 where a joint turns too fast; 1 to 4 contacts of limbs of 15 to 16 mm by its own thicker shapes; no moment out of balance.
- A standing foot may slip along the floor, 3 to 6 cm per second on average, once 10, when a man is held back in a step.
- After a hit one foot in about fifty stands 2 to 6 cm above the floor.
- Only whole moves: nobody breaks off a stroke outside the bind.
- They work from the bind about once in 20 s; most phrases end with a direct blow, a parry or a step out of reach.
- They answer later than people (0.35 s after the attack, films 0.1 s), hit more often (about 60 percent of the exchanges, films 46) and feint less. The high hanging parry is missing.
- While a man walks, his rear foot is partly pulled along the floor instead of lifted.
