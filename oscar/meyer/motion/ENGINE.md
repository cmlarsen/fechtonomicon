# Toward a fencing engine: what we learned, and what to build

**Goal (set by the user, 2026-12-25):** an engine that makes moves on the fly: from any guard or cut to any other, and through whole plays with an opponent.

This file is the durable record for that goal. **Whoever works on motion adds to it in the same session**: a new finding goes under its heading with the number or the case that shows it, a finding that turns out wrong is corrected here, and the log at the end gets one line. How to run the tools is in `README.md`; this file says why they are as they are and what is missing.

Marks: **[M]** measured here, **[T]** Meyer's text (1570, read in Garber's translation, chapter numbers of the first part), **[I]** our own inference, not tested or not in the source.

## 1. Where we are

| Piece | State | Speed [M] |
|---|---|---|
| 31 two-man motions from film, with colliding swords (`fit.py`, `limbs.py`, `physics.py`) | done, 0 body faults | minutes each |
| 13 guards of Meyer in 14 forms, one man, eased until every joint is possible (`flow.py stations`) | done on both sides (`GUARD_other`), the left-handed man is the mirror of both | 9 minutes for all with eight processes on a busy machine |
| One move from guard to guard (`flow.py A-B`) | all 255 without a fault, also at 60 poses a second and for the outside judge; twelve of them begun from a route through a third guard (`flow.py via`, finding 41). On the other side 149 of the 156 pairs of the 13 guards, and all 26 from a guard to its twin (findings 44 to 48) | plan 0.01 s, search 0.4 s a way and 2.2 s for a full one, solve 11 s; 45 s with a few ways tried, up to 5 minutes with all; `via` 20 s a route |
| Joining solved moves so that they run into each other (`guards/pose.js`), tested pair by pair (`flow_joins.py`) | done, all 4,668 joins possible, through their guard, and carried by the feet | 0.01 ms a pose in JavaScript |
| Check of a body (`human.py`) | done | 0.3 s for 40 poses |
| Outside judge: floor, weight and muscles by Newton's laws (`verify.py`), and fresh agents who see only pictures | done, required for moves, joins and page; films only reported | about 0.1 s a move |
| Leaving a move in the middle for another guard, no solver (`guards/live.js`, tested by `flow_live.py`) | first version | a few hundredths of a ms a pose; the choice between moves needs a fast check, which is missing |
| An opponent who acts: one exchange out of Alber with three actions and three replies, contact found while it runs (`duel.py`, `stage/duel/` in Godot) | first version, action by action; one distance, one play | nine outcomes, 13 strokes; about 40 s to solve one |

Playing back is about a million times cheaper than solving. So the way to a live engine is **a library solved beforehand, joined and bent at run time, with a small correction per frame**, and not a faster full solver. Finding 20 supports this.

## 2. What motion is made of

### From Meyer [T]
- A guard is the outermost point of a lift, held "virtually only a blink of an eye" (ch. 11). Do not stay in one, always go from one into another (ch. 3). **Guards are places a motion passes, so the engine must not treat them as stops.**
- Strokes run on lines through three guards (ch. 3). Straight: Day, Longpoint, Fool. Diagonal: Wrath, Longpoint, Change. Back up the diagonal: with the long edge Side Guard, Longpoint, Unicorn; Change, Longpoint, Wrath. Lifting with crossed hands: Iron Gate or Crossed Guard, Hanging Point, Unicorn. Pulling the hilt to the chest gives the Key, and from it the thrust to Longpoint.
- Every stroke has its own step, and the two are simultaneous; a step after the stroke spoils it (ch. 7).
- Strokes are made with extended arms (ch. 4), from opening to opening in one sweeping motion (ch. 10).
- Before, After, Indes (ch. 8) are the timing of one man against the other. That is the engine's decision layer.

### From the 31 filmed motions [M]
- The fencer does not stop: in 23 of 30 measured motions the attacker is never wholly still between the first and the last movement of his sword.
- The passing foot travels 1.3 to 2.0 m, lifts about 0.65 s before the hit, and mostly lands within 0.1 s of it.
- Order in the stroke: the chest turns fastest 0.42 s before the hit, the hilt 0.34 s, the blade 0.32 s, the hips travel fastest 0.16 s before it (medians).
- In the big strokes the blade turns up to 600 to 900 degrees a second and the hilt moves at 4 to 5.7 m/s.
- The hips are 0.63 to 0.83 m high in most strokes, higher than in Meyer's plates (0.48 to 0.62 m), and rise while the feet pass.

## 3. Findings that cost time

### The body
1. **Path of the sword first, body after.** The sword's path defines the move; the body is solved under it. Mixing two poses joint by joint sends hilt and arms through the chest.
2. **Plan the hands in the frame of the turning chest, as an arc round the shoulders.** In world coordinates the hands come out of reach as soon as the chest turns.
3. **There are several ways round, and the shortest is often wrong.** The point can pass left, right, over or under, and the edge can turn either way. Gradient descent never changes its choice, so a coarse search over all the ways comes first (`WAYS`), then a dynamic program over grip roll, elbows and left hand (`search`), and descent only polishes.
4. **Elbows need a reference that is carried along the path.** With a fixed pole the elbow flips when the arm passes the pole.
5. **Hips rise as the feet pass.** Without that, a man who goes from one deep guard to another walks bow-legged.
6. **Feet that pass each other are the most frequent last fault** (10 to 20 mm). Solving again with 8 mm more clearance fixes nearly all of them (`flow.py fix`).
7. **Solve with more clearance and tighter limits than the check demands.** Descent stops exactly at a limit, and between two frames the body is a little beyond it.
8. **Crossed arms are the hard case.** Nearly all unsolved moves touch Schrankhut, Schluessel or Nebenhut: forearm turn or left wrist at its limit. The grip has to change on the way (handshake to thumb, left hand turning on the pommel), and the solver only blends it evenly. A route through a middle guard works where the direct way fails, as Meyer's lines suggest.
9. **A drawn guard can be impossible.** The Schluessel needed 150 degrees of forearm turn. Ease a copy, never the file: `edits/` belongs to the user.
10. **Check all joints, in all frames, between frames as well, with a program**, then look close up at hands and arms. Every check that covered only part of the body missed a fault the user then saw.

11. **A check has blind spots where a joint is undefined.** With the arm almost straight nobody can say where the elbow points, so forearm turn was not measured there. The solver found the hole: it straightened the arm, flipped the elbow half round in a frame or two and bent it again (up to 109 degrees a frame at the Schrankhut). `elbow_swing` in `human.py` now carries the direction of the elbow along the arm and limits its speed also while the arm is straight. The 31 film motions stay below 29 degrees a frame. **A solver will use every hole in the check, so test its results with something it was not told about**, here the same move at 60 poses a second.
12. **Look at how near a guard sits to the limits, not only whether it passes.** Two crossed-arm guards passed with two joints at their limit, and most moves from there failed. Trying all directions of the elbow gave the Nebenhut a relaxed arm (forearm 60 instead of 82 degrees, elbow 70 instead of 19).
    **When every move out of a guard fails the same way, the guard is wrong, not the moves.** The arm of the Schrankhut was wound the wrong way round: same hand, same picture, but shoulder and forearm at opposite limits, so every move had to turn the forearm through 180 degrees to unwind it. The other winding looks the same from outside (elbow 8 cm lower) and is free. Test a new guard by its moves to its neighbours on Meyer's lines.
    A locked elbow hides an overloaded shoulder in the numbers. Keep about 15 degrees of bend.

### Swords and contact (from the two-man motions)
13. **Collisions are solved in time, not pose by pose.** Hands that hold the sword like springs and swords of solid steel (`physics.py`) give believable binds; pushing blades apart frame by frame lets them change sides.
14. **A technique is right only if it stops the other man.** `lock.py` lets B leave his path and strike at once: `HIT` means a double or an afterblow. This is already the scoring rule that the engine needs.
15. **A contact needs a target, an edge, a moment and a side**: which part it lands on, long or short edge, together with the step and the bind, and on which side of the other blade. These four belong in the data of a move.
16. The blow must land on first arrival and stay. A soft hand or a late hold makes the blade bounce and be placed again.
17. **One flat picture never settles depth.** Which blade is in front has to be read from the film or the text and written down.

### Joining moves
18. **Overlap moves at the guard**: end of the first · (guard pose)⁻¹ · start of the second, for up to 0.3 s. Both moves start and end at rest in the same pose, so this needs no search and never jumps. This is what makes the man pass a guard without stopping.
19. **Joins need their own test, for two things.** Two possible moves can give an impossible overlap. And a long overlap skips the guard: with 0.3 s the blade came no nearer than 70 degrees to the Change between an Oberhau and a thrust. `flow_joins.py` takes the longest overlap at which the body is possible and the sword comes within 20 degrees and 9 cm of the guard.
    - **Flow is not the same as smooth.** The first moves looked fine and had low jerk, but reached each guard at 240 degrees a second and stopped dead in one frame, because nothing charged for speed at the ends. Pad a move with standing still before and after when its smoothness is measured, and let the planned path itself start and end at rest. Then 0.15 to 0.2 s of overlap passes the guard and the man is never still.
    - Look at speeds over time, not only at pictures. No contact sheet showed this fault.
20. **A man can leave a move in the middle without a solver, if he may choose among stored moves** [M]. The new move starts at once, and the difference in pose and speed dies away in 0.3 s (`leave` in `guards/live.js`). One given continuation is clean in 112 of 240 random cases. With free choice among all stored moves to the wanted guard, a clean way existed in 74 of 80 cases, and in 30 of 31 where no crossed-arm guard was involved (`flow_live.py 80`). With the first set of moves, which braked badly and had a wrongly wound guard, it was 33 of 40: **better stored moves make the live engine better**. About one stored move in six is clean, so the chooser must be able to test ten to twenty.
    - 0.3 s is better than 0.5 s (112 against 78 of 240): the longer the two moves are mixed, the further the pose strays from both.
    - Commonest faults: limbs through each other, then the foot in the air that has to land too far away, then the wrists.
    - Not measured yet for such a change: whether a standing foot slides, whether the blade still leads with its edge, and how such a change looks.

### Forces: what the outside judge taught (`verify.py`)
23. **A pose that is balanced does not make a movement that is possible.** All 206 moves passed every joint check, and by Newton's laws only 27 of them could have been done [M]. The hips glided evenly from guard to guard, whichever foot was on the floor: at 1.8 m/s, against 1.0 m/s for the filmed men, with the weight up to 23 cm from where it had to be and 357 Nm in the hip (median; filmed men 199).
    - The weight has to be planned, like the sword: push off from the rear foot, pass over the standing foot, brake on the new one. `carried` in `flow.py` solves that for the whole path at once (the point where the push of the floor acts must lie under a foot that stands on it). This is the robot builder's zero moment point.
    - **The step sets the time, not the wish.** `pace` takes the shortest time in which the feet can carry the weight. The median move grew to 1.4 s. A foot flies .20 s plus .30 s a metre, needs about .3 s of push before it lifts and .25 s to brake after it lands.
    - After this change: balance 0.5 cm (was 8.9), hip 180 Nm.
24. **1 mm of jitter is a fault.** At 30 poses a second it is 3.6 m/s^2, a third of the weight of the body. Nobody sees it on a picture. The solver now moves only smooth changes (`even`), which also made it twice as fast and brought all other costs down. Do this in every solver.
25. **Lift the foot before it travels.** Height and way on the same curve drag the sole for 6 cm at each end. And say that a flying foot stays 3 cm up, or the solver lets it scrape to win reach.
26. **Joins need the forces too.** A man brakes and pushes off long before and after the guard, so the judge has to see both moves whole. Of 3,400 joins about 780 needed a shorter overlap for grip or balance.
27. **Limits come from published data and from the filmed men, and every limit is tested with planted faults.** The first version missed a slowly sliding foot, a tremble of 4 mm and a blade turned flat. The present one finds 152 of 156.
    - Body: 80 kg, de Leva's table for men. Strength: mean and two deviations of young men for ankle, knee and hip (Anderson and others 2007: 0.095, 0.163, 0.161 of body weight times height); elbow and wrist from older men (Vidt and others 2012), because no table for young men was found. Shoulder, back, grip and shaking are our own numbers [I], set above what the filmed men need.
    - The 30 degrees that the point of a thrust may stray are our own choice [I].
    - One floor force is shared between two feet by a rule, not measured; two legs that push against each other are not seen.
28. **Fresh eyes see other things than numbers.** Two rounds, 16 good sheets and 7 planted faults among them (a man who falls, a reversed elbow, a blade in the belly, a leg through a leg). The stronger judge found 6 of 7, a smaller model 3 of 4 in the first round. Neither called a good move impossible with certainty, but the smaller one had doubts about a hilt behind the neck that a close look cleared. Both missed the reversed elbow once: **arms stay the weak spot of picture judges, so `human.py` and the close views remain necessary.** What they added is about fencing: **the point swings 60 to 70 degrees off the opponent between two guards that threaten him.** No number asked for that. `stray` in `flow.py` does now, and `flow.py point` brought 26 moves back to him (every way between Plow and Ox: 0 degrees more than in the guards, was 37). Left: the thrust from the Ox, 26 degrees, where the crossed forearms open; and the ways into the Hanging Point.
    - The way that keeps the point on him existed all along (hands further out, `WAYS` with .14) and was never tried, since the coarse search ranked it low.
    - The brief that worked: say what the sheet shows and what is intended (deep stances, crossed arms), ask for the picture number, how sure, how bad, and forbid other files. Say that there may be none or many faults.
    - Third round (Schielhau, Gluetzhau after the new edges, two planted faults): the four are possible; the leg through a leg was found, **the reversed elbow was missed again**, this time on a nearly straight arm. Plant elbow faults on a bent arm, and never take a judge's silence about arms as proof.
    - Fourth round (nine moves with the new Nebenhut, three planted faults): it found the fall and the leg without support, called the reversed elbow on a bent arm doubtful and named the right moments, and passed all six real moves. Elbow faults on bent arms are visible to a picture judge.
    - Fifth round (18 moves with the repaired guards, 4 planted faults, two judges, sheets from `move_look.py`): both found the reversed knee and the elbow on the wrong side. One had only a 25 percent doubt about a shoulder turned over, the other none; **neither saw a man who tips 26 degrees sideways and comes up again.** `human.py` flags all four. He leaned toward and away from the camera, so only a view along the line to the opponent would show it.
    - Sixth round (13 real moves from finding 41 and the new Schrankhut, 6 planted faults, two judges): found were the reversed knee and one elbow of three; the turned shoulder and the fall got 15 to 20 percent. The judges were worth it for something else: they saw the sword wound up past the throat (finding 41). `human.py` flags all six.
    - Seventh round (10 real moves with the repaired Schluessel, 3 planted faults, one judge): all three planted faults found (knee 93 percent sure, elbow and shoulder 75 each), no real move called impossible. Least natural: Schluessel to Wechsel, a roundabout way with the feet close together, and the same with a step back, where the weight goes back and then sharply forward.
    - Eighth round (14 real moves of the other side, 2 planted faults, one judge): the reversed knee found (97 percent), the elbow on the wrong side not ("possible", 87). No real move called impossible. It named the three least natural ones; the first led to finding 49.
    - Say in the brief that the blade of the Zornhut hangs behind the back. One judge doubted six sheets for it; the blade is 11.5 cm from the middle of the neck, and the plate shows it so.
29. **The judge on the filmed motions**: 44 of 61 men pass. These are real men, so what it flags there is the fit from one flat picture: weight a few cm off (median 2.9, worst 11.4), or a foot that slides 9 to 20 cm. Not repaired yet. Its two findings about technique were repaired on the user's decision, after Meyer and against the film (angle to the true edge: 0 true edge, 90 flat, 180 short edge):
    - **Schielhau a and b** came with the flat first. Now the short edge meets B's blade (144 and 138 degrees, was 80 and 77) and then the head (171). Meyer: "turn your short edge against their strike and hit equally with them".
    - **Gluetzhau a and b** landed with the flat. Now the flat glances down B's blade (75 and 69) and the short edge hits the head (176 and 173, was 113 and 75). Meyer: "the short edge hits the head". Prellhau lands with the flat and should: "with the outward, inverted flat".

### Edge, target and crossguard
32. **The edge that hits, the place it hits and the crossguard that protects are one problem.** The crossguard turns with the edge, and it stops a blade only while it points along it. The first Gluetzhau with the right edge was turned 50 to 70 degrees: 20 of 20 and 27 of 28 counter-blows reached A's hands, against 0 before [M]. Moving the landing spot 5 cm over the crown made the short edge face the head with 9 and 19 degrees of turn, and the hands were closed again (1 of 12, 0 of 14).
    - For the engine: choose the spot on the target first, so that the wanted edge faces it with little turn; then turn; then ask `lock`.
    - The turn may change during a stroke: 40 degrees for the flat at the bind, 9 at the head (Gluetzhau a).
33. **A parry with the short edge leaves the hands more open than one with the flat, in this model.** Schielhau: the head is closed in both versions, the chest in b. B still reaches the hands after 0.12 to 0.21 s, and in a the chest and arm after 0.19 to 0.26 s (9 of 12 and 6 of 12 blows; before 12 and 3). Meyer lets nobody stand there: the next action has to come within that time [I]. This gives the engine a clock for how long a position is safe.
34. **A preview on the fit does not predict `lock`.** The hands sit differently once the bodies are solved. Search on the solved men instead (`hold.py`), then solve again with the best hold.

### Guards
35. **A broken guard makes broken moves.** The first Nebenhut had the right arm wound the wrong way round (`shoulder_turn` 72 degrees, 14 possible). `flow.py stations` eased that to the nearest possible pose, so every check on the moves passed, and the guard still looked wrong. Look at `moved` in the output of `stations`: the old Nebenhut had to move 121 mm, the new one 13 mm, the upright one 21 mm [M]. Schluessel (146) and Schrankhut (81) were both posed by the user in the editor; repaired, the Schluessel moves 10 mm at the wrist. The user chose the repaired ones (finding 42).
36. **One guard may have several forms.** Nebenhut (deep, after the plate) and Nebenhut2 (upright, after a photo of a fencer of today) are two stations with the same strokes. For the engine a guard is a family of poses; the chooser takes the form nearest to where the body is [I].

37. **A better guard does not make every move easier.** All still poses were repaired with `limits.py`; nine guards changed. The direct moves without a fault went from 244 to 240 [M]: the arm of the new Wechsel lies as drawn, and from there the ways to Ochs and Schluessel are narrow. Pose the guard after the picture first, then search the moves again.
38. **More room and more ways still find moves.** Of the 15 that were left, `fix3` gave one, `fix4` two, `fix6` none, about 5 minutes each round. The 12 that remained ended with crossed forearms in each other or a wrist turned too far on every way tried. It was a limit of the search: finding 41.
39. **The repaired guards move a little better** [M]. All 255 moves were solved in a separate copy with the repaired Schrankhut and Schluessel: 6 of the 68 moves from or to these two are missing, against 7 with the user's; of the 60 that both have, 45 cost less. Schrankhut to Alber and to Nebenhut2 fail only with the user's Schrankhut, by 1 cm of reach at the start.
40. **After every new move, fit the joins again** (`flow_joins.py`, 11 minutes), then build the page. With the new moves and the old joins 4 of 150 chains failed, after it none.

41. **What no direct way solves, a route through a third guard does** [M]. `flow.py via` plays two clean moves A - G - B with 0.3, 0.5 or 0.7 s of overlap, takes the result as the start and lets the solver smooth it as one move. All 10 moves that were left were solved, nearly every route tried was clean, and the man is never still on the way. Hands, elbows and grip are already on a possible way; the search along one sweep of the sword had never offered that way. The grip shift that finding 8 asks for was not needed. **For the engine: a known clean chain is a better first guess than a new plan.** Rules that came out of it:
    - A stroke must have landed before the overlap begins, or the second half cuts its corner: with 0.7 s the cuts from the Zornhut missed Longpoint by 34 degrees, with 0.5 s by 4 to 7.
    - Count how far the blade turns in all. The cheapest route from Wechsel to Ochs passed every check, but wound the sword up past the throat, 400 degrees for a change of 61. A picture judge saw it. With 0.5 a degree in the cost the way through Einhorn wins, 118 degrees.
42. **The repaired Schrankhut and Schluessel are the stations now** (the user's choice, 2026-12-25). Both are in the set `meyer2`; the user's own poses lie in `edits/replaced/` and are used nowhere. With the repaired Schluessel only Wechsel-Schluessel and Schluessel-Wechsel, with both steps, had no direct way; `via` solved all four at once.

### The other side of a guard
44. **A mirrored guard is a left-handed man; the other side needs its own arms** [M]. `other_side.py` mirrors legs and trunk and searches the arms again with the right hand at the cross. A left-handed fencer costs nothing: mirror the solved motion while it plays (negative scale across his line), all checks hold. So one library of moves serves four cases: two sides, two hands.
45. **When nearly every direct move of a guard fails, take routes, not a new pose** [M]. Of the 26 moves from or to the new Hangetort 22 failed, of the new Nebenhut 10. Both had an almost straight right arm (17 degrees at the elbow). Bending it (`ext` .94 and .95) freed almost nothing: 22 and 9 still failed, with 58 faults instead of 81 at the Hangetort, most of them the right elbow swinging round too fast. `via` then solved most of them, at the Hangetort mostly over the Einhorn, where the right arm is already up; finding 48 has the rest.
46. **To change sides, borrow a guard of the other side** [M]. Three of the thirteen direct changes from a guard to its twin (Zornhut, Nebenhut, Hangetort) had no direct way. `via` needs legs that cross over, which `ids()` does not ask for: solve a few by name first (`flow.py Nebenhut-Pflug_other`), then run `via`. Zornhut goes over Tag, Nebenhut through Pflug, as a fencer would. The legs are not hard: all 32 asked for by name came out clean.
47. **`stations` are read anew for every move**, so a guard may be corrected while a run is going on. Its earlier moves lose their stamp and are found by comparing stamps. `flow.py` itself must not change above `# ---- running` during a run.
48. **Seven pairs are still open, all at the left Hangetort: both ways with Pflug, Langort and Eisenport, and to Wechsel** [M]. All stop at the same place: the right elbow has to swing round by 37 to 63 degrees in one frame, where 30 are possible. The widest search (`wide` 3 in `job`, 5 to 10 minutes a move) freed two of nine: Wechsel_other to Hangetort_other and Nebenhut_other to Einhorn_other. The stage sends the seven through a third guard.
49. **A clean move can still be a detour; look for moves that wind the blade for nothing** [M]. Ochs to its twin and Einhorn to its twin passed every check with the blade swung once round over the head, 250 degrees more than needed. A picture judge called it roundabout. Moved out of the way and begun again with `via` (which never replaces a clean move by itself) they drop through Pflug or Langort with the point on the opponent. `wound()` in `flow.py` gives the number. A detour is forced where both guards point behind the man (Zornhut, Nebenhut): the blade has to come round the front, 340 degrees at least.

### Two men who choose (`duel.py`, `stage/duel/`)
71. **A guard change is not a strike.** The library move Alber to Tag first took the sword 60 cm away from the other blade, so "striking up" never touched the man above. A reply needs its own stroke, with contact and target as goals [M].
72. **A thrust aims at where the other man will be.** Strokes solved against a man who stands still missed by 8 to 18 cm as soon as both moved. Each pair of action and reply now has a version of the stroke that aims at the other man's place at the moment of the hit; the game changes to it when the choice is made. This is abstraction 7 done by hand, and the first thing to replace when more plays come [M].
73. **Say where the point must be, not only the direction of the sword.** Eight degrees of slack in direction are 12 cm at the point; poses with almost no cost held the blade beside the head. A cost on the striking point itself (`aim`) put it within 1 cm [M].
74. **Put the step into the bar, not into the flick.** With a step the flick needed 0.95 s from leaving the bind to the head, and the barred man hit first. With the arms alone it takes about 0.6 s and lands 0.37 s before his blow. Meyer's flick is a movement of the hands; the clock says why [M, I].
75. **Model the hands and the crossguard.** All checks passed while three strokes grazed 1 to 2 cm through the other man's hand, because no shape stood for it. A picture judge saw it in one of them. The exemption for the first frames of a stroke that starts in contact hid the rest [M].
76. **A blade that has landed must still give way** while the man it hit keeps moving, or he walks onto it. Also seen by a picture judge first.
77. **What the referee needs for a bind**: which sword is firmer, and then one of four things: the weaker one is pushed on along its own path, thrown up with a stroke of its own, held, or free again when the blades part. Holding alone led to standstills.
78. **The outcomes come from the clock, so test the margin too.** Widen the window for doubles and look at who would have hit how much later. A result near the window would change by chance.

### An opponent who weighs and answers (`spar/`; numbers from 61 on)
61. **Solved moves are enough for a duel nobody wrote down [M].** Shapes instead of poses (sword and 14 capsules, read out in 1 s) make 1,000 to 3,500 exchanges a second in Python, and 897 of 900 results stay the same on a time grid five times finer.
62. **Strokes solved against the air need aiming [M].** Without turning the man, Mittelhau, Unterhau and Schielhau land on a waiting man in 0 to 14 of 100 cases at 1.8 to 2.4 m. With the best of nine turns up to 40 degrees, at 2.1 m Zornhau reaches 100, Mittelhau 88, Unterhau 87, Oberhau 84, Schielhau 29 of 100. Turning the whole man is a stand-in for aiming with the step and has not been judged as a motion.
63. **There is time to answer [M, sample of 1,007 strokes that would land, 2.4 m].** With 0.25 s reaction 63 of 100 can be beaten outright and 98 of 100 parried or avoided by an answer in the library; with 0.5 s 49 and 90. This is with the stroke known. A stroke looks like 1.6 of the other 7 until about 0.3 s (points of the swords less than 12 cm apart).
64. **Weighing with chance gives a duel, and skill is two numbers [M, 260 exchanges each].** Reaction 0.15 against 0.50 s: 76 to 14 hits. Careful against careless: 105 to 8. Equal: 29 to 25, and most exchanges end without a hit. Most answers that save a man are getting out of the way, not binding (126 to 39): the engine does not yet prefer to stay on the sword as Meyer teaches.

### The tools
30. Results carry a hash of the solver text and the guards they came from. Changing one line above `# ---- running` in `flow.py` makes all results invalid, so keep run options below it, and do not edit above it during a run. If the change cannot touch a move (a help text, where a guard is read from), give the old results the new stamp (`restamp.py`) after solving three moves again and finding them equal number for number.
31. The skeleton exists twice, in Python and in JavaScript. They agree within 1 mm; test that after every change (`guards/run.js`).

43. **Ask the outside judge about solved moves at 60 poses a second or more.** At 30 `verify.one(..., True, ...)` flags every move, old and new, for shaking and strength; at 60 and 120 none [M].

## 4. The abstractions to build

What exists is written for one purpose each. These are the parts to pull out, in the order in which they unlock things.

1. **State**: 76 numbers a pose (10 turns, 12 places, foot lift) **plus their speeds**, for one man, relative to his own standing place. `pack` in `flow_page.py` and `guards/pose.js` have the pose; the speeds are missing.
2. **Move as data**: from, to, line (guards passed), kind, leading edge, step, key times, target. Today this sits in `LINES`, `EDGE`, `PASS` and in the branches of `plan`. It should be one JSON file that a fencer can read and correct.
3. **Guard graph**: guards are nodes, solved moves are edges with length, step and threat. A direct move that has no solution becomes a route. Openings, reach and which guards a stroke threatens hang on the nodes.
4. **Start from anywhere**: `leave` exists (finding 20). Missing is the **chooser**: given pose, speed and wish, rank the stored moves by how near their beginning is, check the best few, take the first clean one. For that the check of `human.py` (0.3 s for 40 poses) must run in JavaScript in well under a frame for one candidate: joint limits as they are, bodies as capsules like `parts` and `gap` in `flow.py`. This gives feints, breaking off a stroke, and answers in the middle of a move.
5. **Weight as a state of its own** (findings 23 and 26): where the weight is, how fast it goes, which foot carries it. It decides which moves can start now, and how soon. Leaving a move in the middle (`leave`) does not look at it yet, so test `flow_live.py` with `verify.one` next.
6. **Correction per frame at run time**: a few steps on one pose for reach, joint limits, clearance and feet on the floor. In Python one evaluation of all limits takes 2.4 ms a pose; the skeleton in JavaScript takes 0.01 ms, so there is room for it [I].
7. **Aim**: bend a stroke in space and time so that its point or edge arrives at a target that moves. Position of the feet, length of the step and the last 0.3 s of the hilt path are the free quantities [I].
8. **Two men**: distance and line between them, who is in the Before; each man's state is input to the other's choice. Binds with the simulated swords of `physics.py`; MuJoCo also runs in the browser [I, not tried here].
9. **Plays**: a play is a small tree: opening move, what the other does, the answer. Meyer's pieces (`stucke`) are the content. `lock.py` decides whether a branch leaves the man open.

## 5. Steps, each one useful by itself

| Step | Done when |
|---|---|
| A. Guards in flow: 13 guards, all moves and joins tested, page to chain them | done 2026-12-25 |
| B. Both sides: the mirrored guards and the moves between left and right | mostly done 2026-12-26: all guards on both sides and in both hands, 149 of 156 moves of the other side, all changes to the twin. Open: seven pairs (finding 48), overlapped joins of the new moves, moves of Nebenhut2_other, moves between different guards of different sides |
| C. Moves as data and the guard graph (2, 3) | `plan` holds no names of guards |
| D. The strokes of the 31 films as moves in the same graph | Zwerch, Krump, Schiel and the rest start and end in guards |
| E. Start from anywhere (1, 4), with the weight (5), and correction (6) | break off at 1,000 random moments: 0 faults in `human.test` |
| F. A target that moves (7), one man against a pell | the edge lands within 2 cm, together with the foot |
| G. Second man, distance, binds (8) | the 31 filmed plays come out of the engine without their film, judged by `clash`, `edges`, `lock` |
| H. Plays and choices (9) | Meyer's pieces run from their text |

Next for E: port the check to JavaScript as capsules, compare its verdicts with `human.py`, then write the chooser. Questions to settle by a test: how many descent steps does a solved move need after a small change of start pose? Is a small network trained on the solved moves steadier than correction per frame? Which clearance can be tested in JavaScript 60 times a second for two men?

## 6. Log
- 2026-12-25: file started. Guard moves solved: 182 of 220 at first, 205 after the pass with more clearance.
- 2026-12-25: elbow swing added to `human.py` after the solver used the blind spot of the straight arm; Nebenhut and other guards eased again; all moves solved again.
- 2026-12-25: speed at the ends of a move now costs effort, the planned sword path starts and ends at rest, joins must reach their guard; all moves solved a third time, 206 of 220.
- 2026-12-25: first test of leaving a move in the middle (finding 20). It worked better than expected and settles the direction: stored moves plus a chooser.
- 2026-12-25: outside judge added at the user's wish (`verify.py`, and fresh agents who see only pictures). It failed 179 of 206 moves. Weight, pace, foot lift and smooth changes added to the solver, all moves solved a fourth time. Page, joins and solver now ask the judge.
- 2026-12-25: 210 of 220 moves pass everything; `flow_live.py 80` with these moves: 71 of 80 (32 of 34 without crossed-arm guards), judged by `human.py` only.
- 2026-12-25: Schielhau and Gluetzhau after Meyer's edges (findings 29, 32 to 34); `hold.py` added.
- 2026-12-25: Nebenhut posed again and Nebenhut2 added (findings 35, 36); 68 moves solved, 244 of 255 pass, all 1,473 joins with the two forms and 150 of 150 random chains; `flow_live.py 80`: 78 of 80 (71 before).
- 2026-12-25: all still poses repaired, nine guards eased again, all moves solved again: 240 of 255, 243 after wider searches; 4,254 joins, all possible; 150 of 150 chains; `flow_live.py 80`: 75 of 80 (28 of 28 without the crossed-arm guards; 78 before, with other random situations). `move_look.py` added (findings 37 to 40).
- 2026-12-25: all 255 moves solved. Repaired Schrankhut taken as station (245), the last ten begun from routes through a third guard (`flow.py via`, finding 41). 255 of 255 for `verify.py`, 4,668 joins, all possible, 150 of 150 chains (`flow_joins.py chains`), `flow_live.py 80`: 75 of 80, as before.
- 2026-12-25: repaired Schluessel taken as station too (finding 42). 255 of 255 for `verify.py`, the 936 joins at the Schluessel tested again without a fault, 150 of 150 chains, `flow_live.py 80`: 75 of 80. The app cards were built again from the repaired poses.
- 2026-12-25: `docs/REPRODUCE.md` written: the order of all steps, what is not in git, a changed guard carried through, traps. Tested in an empty folder: stations and two of three moves equal to the last digit, the third after `fix`; a film motion within 2 cm (median). `restamp.py` added; `order.py`, `sound.py` and the guard page now follow `OSCAR_WORK`.
- 2026-12-25: the solved moves are in git (`flow_store.py`, `solved/flow.jsonl`). Restored into an empty folder: 255 of 255 fit the solver, pass `verify.py`, 150 of 150 chains.
- 2026-12-26: the other side of every guard and the left-handed man (step B, findings 44 to 49). 462 moves stored: the 255 as before, 149 of 156 on the other side, 26 changes to the twin, 32 legs that change side and guard at once. All pass `human.py` and `verify.py`. In the stage: 338 changes, 7 of them through a third guard, no blade inside the body, largest step of the hips in one frame 3.6 cm. Not tested: overlapped joins of the new moves (`flow_joins.py`); the stage stops in every guard and does not need them.
- 2026-12-26: first exchange with an opponent who chooses (`duel.py`, Duel tab of the Godot app, `stage/duel/`): 13 strokes, 0 faults for body and forces; 27 of 27 cases as in `rules.json` at 60, 120 and 545 steps a second; slow replay equal in 27 of 27; nothing deeper than 0.5 cm. Two rounds of picture judges found all three planted faults, and three of ours that the checks had missed (findings 71 to 78). After the second round the cuts and the thrown sword were solved again and looked at by the maker only.
- 2026-12-26: tested a duel with openings, chance and answers (`spar/`), numbers only, no picture: findings 61 to 64. Missing: play after a bind, leaving a move in the middle, winning distance by steps.
