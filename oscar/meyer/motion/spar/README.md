# Spar: an opponent who weighs and answers (first test, no picture yet)

Tests whether the solved moves are enough for a duel that nobody wrote down. Needs the baked moves of the Stage app (`stage/data`) from the branch with cuts and steps. Everything it writes goes to `~/Library/Caches/oscar-motion/spar/`.

    cd <checkout>/stage && OUT=~/Library/Caches/oscar-motion/spar godot --headless --path . -s <here>/shapes.gd     # sword and 14 body parts of every move, 1 s
    python reach.py                                  # every stroke x every waiting guard x 9 turns x 5 distances, 70 s
    python answers.py 0.25 2.4 ; python answers_sum.py      # strokes x answers for one reaction time and distance, 14 s; the summary wants 0.15 0.25 0.35 0.5
    python check.py                                  # contacts on a five times finer grid; how long strokes look alike
    TELL=1 python bout.py 20 1 .25 .25 .15 .15       # exchanges, seed, reaction of A and B, care of A and B (small is careful)

`clash.py` finds the contacts. `bout.py` holds the decision: which strokes would land here (openings), which one to throw (chance by worth), what the other can tell from it after his reaction time (`ALIKE`), and which answer is worth most against everything it could still be.

Ours, not measured and not Meyer's: a fight is twice as fast as the library (`TEMPO`), who gives way in a bind (nearer the crossguard wins, a stroke beats a change of guard), a double within 0.3 s, the worth of a double, the care. Not in it: what follows from a bind, leaving a move in the middle, steps to win distance; each exchange starts from two guards at a chosen distance.

The fight on the screen is `stage/spar/`. `live.py FILE` checks its live poses with `human.py`; `stage/spar/test/dump.gd` writes FILE.
