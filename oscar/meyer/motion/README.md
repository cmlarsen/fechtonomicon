# Motion: Oscar moves, from video

A clip of a strike goes in, an animated Oscar comes out. `fit.py` solves the men and their swords, `physics.py` then lets the swords collide. Nothing is animated by hand, except where a spec has a `guide`: there the path of the sword was corrected by hand against the film.

    clip -> track.py (joints, blades in the picture) -> specs/NAME.json (what the picture hides) -> fit.py (3D, all frames, both men) -> limbs.py (bodies that a human can have) -> physics.py (two swords of solid steel) -> look -> correct the spec -> out

The clips are cut by `../video/cut.py` from `../video/clips.txt` into `~/Desktop/Meyer Class clips`. The footage belongs to Hammaborg (Björn Rüther): it stays out of this public repo. Working files are in `~/Library/Caches/oscar-motion/work/NAME/` (`OSCAR_WORK` overrides).
Python 3.12 with `../../requirements-motion.txt`. Setup, order of all steps and traps: `../../docs/REPRODUCE.md`.

**The goal behind all this is an engine that makes moves live, with an opponent. What we learned and what is missing is in `ENGINE.md`: add to it in every session.**

## Who is A, and what a blow must do
- **A is the attacker, the man whose strike lands: tan, always on the left.** In both Oberhau takes that is the man with the Unterhau. The spec keeps the side of the video (`side`); `left.py` turns both men and the impacts half round for the film, the model and the page where the video has A on the right. `look`, `arms`, `over` and `close` stay as filmed, so that they can be laid beside the video. On the page the video of such a take shows the other side.
- **A blow lands on first arrival**, on the head or on the arm the piece names, also where the men in the film pull it or lay the blade on afterwards (`land`).
- **It lands with the edge the text names**: `edges.py`, and `roll` where the fit has the flat.
- **A's sword stops B's blade** at the same time: `lock`, and `stop` where B's blade runs on.

## Commands (from this folder)
| Command | Makes |
|---|---|
| `./m track NAME` | joints and blades, `track.npz` (minutes; done once per clip) |
| `./m sheet NAME 8 [track or diff or fit]` | contact sheet `track.jpg`: green right, blue left, orange blade (red = not sure) |
| `./m zoom NAME A 10,14,18 [fit] [r=1.25]` | `zoom.jpg`: one man close up, below it the difference to the empty background, where the blade shows best. The rulers are in the clip's own pixels: read the point's place there |
| `./m go NAME 0,20,40` | fit (about 25 s), then `look.jpg`: the video beside Oscar from the front, left, behind, and along the line to the opponent. **These frame numbers count from the start of `trim`**; the yellow numbers on the sheet are clip frames |
| `./m depth NAME` | `depth.npz`: distance of each joint from the camera, from a second model (10 s; once per clip, after `track`, **before `fit`**) |
| `./m occlude NAME [--raw]` | `occlude.json`: CIELAB color-continuity check at 2D blade/arm/head crossings; suggests `front`, `nearer`, and flags `NODEPTH` where `depth.npz` contradicts visual occlusion |
| `./m arms NAME 0,7,14,20` | `arms.jpg`: each man close up, the video, then Oscar from the camera, from his two sides, from behind and from above. **Read every row before calling a motion done.** Frames count from the start of `trim` |
| `./m lean NAME ...` | how far each man's centre of mass is from the line between his feet; a guard, a bind or an end pose should stay under about 12 cm |
| `./m wr NAME` | wrist angles over time |
| `./m human NAME or FILE.json ... [all]` | **can a human body do this?** Every joint of both men in every pose: range and speed, length of the bones, limbs through limbs, trunk or the other man, balance. `all` prints the range that each joint uses. Must say 0 faults |
| `./m limbs NAME ...` | solves the bodies again so that `human` has no faults, about a minute; `physics` does this by itself and keeps the answer in `limbs.json` |
| `./m physics NAME` | the simulation, about 30 s after `limbs`: `physics.json`, 120 poses a second, bend of the blades, impacts. Reports how far hilt and point left the fit, every impact, and `SNAP` |
| `./all.sh physics [NAME ...]`, `./all.sh clash [NAME ...]` | the same for many or all motions, ten at a time; `clash` tests the result: do blades change sides, what overlaps, how deep, how long |
| `./m close NAME 40,44,50` | `close.jpg`: the crossing of the blades close up, the video beside five views. Frames count from the start of `trim` |
| `./m over NAME 40,41,42 [r=.7]` | `over.jpg`: the simulated swords and arms drawn over the film, beside it the difference to the empty background, where a blurred blade still shows. The quickest way to see whether a contact is where the film has it. Clip frames |
| `./m strip NAME 40,41,42 [r=.5]` | the video alone, close on the crossing: read here which blade is in front. Clip frames |
| `hold.py FILE NAME CLIP N` | when `lock` says `HIT`: tries N small changes of both holds on the solved men and lists those that leave B the fewest blows. Start of the file: how |
| `./m lock NAME [from=F] [to=F] [step=5]` | does the technique keep the other man from hitting back? From each of these frames B leaves the film and strikes by the shortest way at A's head, chest and hands, while A goes on. `steel` = A's sword stops it, `HIT` = it lands, `far` = out of reach. Strict: B may do anything, also in a pause that the film only makes to show the position |
| `./m edges NAME ...` | which edge of A meets B at every impact and at the end: 0 = true edge, 90 = flat, 180 = false edge; the place on the blade, and the gaps to head and blade |
| `./m order NAME [fit]` | which blade is nearer the camera in the motion, and where they cross |
| `./take.sh NAME ...` | takes a new fit from `try/` (made with `OSCAR_WORK=…/try ./m fit NAME`) into `work/`. Refuses anything but blade faults |

## The spec
Frames are clip frames (30 per second). A man is `A` (does the strike; tan) or `B` (receives it; blue).

| Key | Meaning |
|---|---|
| `clip`, `side` | file, and on which side of the picture A stands in the first frame |
| `weapon` | `"feder"` (default, two-handed) or `"messer"` (one-handed Langes Messer with free left hand and nagel) |
| `close` | 1: inter-man limb clearance in `fit.py` for close-quarters grappling plays |
| `trim` | [first, last]: leave out the fade at the start and the dead time at the end |
| `bind` | [[f0,f1],...]: the blades touch |
| `hit` | [{"f":[f0,f1],"by":"A","on":"head"}]; `on`: head, neck, chest, armR, armL, handR, handL |
| `A.tip`, `B.tip` | {"frame":[x,y]}: the point, read off `zoom`. Between marks at most 12 frames apart it runs in a straight line |
| `A.cross` | the same for the middle of the crossguard |
| `A.depth` | {"frame":m}: how far the point is behind (+) or in front of (-) the cross as the camera sees it, at most .96. **Needed where the blade is foreshortened**: a picture cannot say toward or away |
| `depthsq` | 1: hold the blade at its `depth` marks. **Use it in every new spec.** Without it the marks only set the first guess: the fit adds the difference without squaring it, which pulls every blade with a `depth` mark toward the camera, whatever the mark says. It is off by default so that the older specs, which were tuned without it, fit as before |
| `nopass` | 1, or `[[f0,f1],…]`: keep the arms and hands of each man, the blades and the other man's arms, and the two blades outside the `bind`, apart between frames too. When a part has gone through another one, the fit moves the shorter stretch back to the other side. Use it when the report says `THROUGH`. Say who is in front with `front` as well, as far as the video shows it. `through.py FILE.json` runs the same test on any motion file |
| `otherside` | `[[f0,f1],…]`: in these frames `nopass` moves the longer stretch instead. Use it when the lines `apart:` in the log show the fault wandering toward the start or the end and not going away |
| `A.behind` | [[f0,f1]]: the blade hangs behind the back (Zornhut) |
| `A.noblade` | [[f0,f1]]: the automatic blade is wrong here, ignore it |
| `A.cut` | [[f0,f1,"long" or "short" or "flat"]]: which edge leads while the blade swings. From Meyer's text, not from the picture |
| `A.edge` | [[f0,f1,[x,y,z]]]: direction of the true edge; x right, y away from the camera, z up |
| `A.yaw` | {"frame":deg}: only if the turn of the body is wrong: 0 = chest to the camera, 90 = facing right, -90 = left, 180 = back to the camera |
| `A.turn` | {"frame":deg}: which way the pelvis points, for `limbs`, only if it takes the wrong way round. 0 = facing the camera, counted against the clock from above |
| `A.chest` | {"frame":deg}: turns the chest by so much away from the fit, for `limbs`, plus = against the clock from above. Where the fit has a shoulder too near the hilt and the hand cannot reach the pommel without breaking the wrist (Blendhau 61r a, B) |
| `A.feetfree` | [[f0,f1]]: the feet may stand in line or crossed here; otherwise the left foot stays at least 10 cm to the left of the right one, seen along the line to the opponent |
| `A.looseL` | [[f0,f1]]: the left hand may open here and lie back along the hilt, fingers past the pommel (grip `loose` in `gripfit.py`), and its wrist may bend further. Only where the video shows the open hand; elsewhere it stays the closed pommel grip |
| `A.bow` | [[f0,f1,deg]]: how far down the face may point here, below level; 12 elsewhere. Only where the video shows a man looking down or bowing his head |
| `A.footR`, `A.footL` | {"frame":m}: first guess for the depth of the foot, in metres, minus = toward the camera; straight lines between the marks, held before the first and after the last. The pelvis then starts midway between the feet. Only a start: the fit moves the feet on from there. Needed where a foot steps far toward or away from the camera and the fit leaves it 20 cm or more too high or too low in the picture. Give `A.feetfree` as well if the feet come into line or cross |
| `A.plantedR/L`, `A.movingR/L` | [[f0,f1]]: correct the automatic foot contact |
| `front` | [[f0,f1,"A.forearmL","A.head"]]: where the two cross in the picture, the first is nearer the camera. Parts: upperarmR/L, forearmR/L, handR/L, head, neck, chest, blade, grip, thighR/L. **Write one for every arm that crosses a head, chest or other arm** |
| `nodepth` | [[f0,f1,"B"]]: the second model is wrong about this man (it often swaps the near and the far arm of a man seen from the side) |
| `depthw` | 0.7; weight of the second model |
| `balance` | 14; pulls the centre of mass over the feet, less while a foot moves |
| `over` | [[f0,f1,"A"]]: aim A's blade by its place against the other man's head, as in the video. Set automatically where `hit` is the head or neck; add it where a blade stops above or beside the head. Needs good `cross` and `tip` marks there. Both Oscars are equally tall, the two men in the video are not: without this the blade lands too low |
| `bindat` | [[f0,f1,a,b]]: where the blades cross, as a part of each blade's length from the crossguard (0 to 1), measured in the video |
| `A.joints` | {"elR":{"19":[x,y]}}: place of a joint by hand, where the tracker is wrong or the joint is hidden. Names: shR/L elR/L wrR/L hiR/L knR/L anR/L toR/L heR/L |
| `A.auto_long` | true for B when he has no `cut`: the long edge leads whenever his blade moves (a plain Oberhau). Give B a `cut` when he does something else |
| `nearer` | [[f0,f1,"A"]]: this man's blade is nearer the camera where the two cross. Read it off `strip`. The swords are moved in depth only, so the picture stays the same, and rest on each other inside `bind` |
| `above` | [[f0,f1,"A"]]: this man's blade passes over the other's where the two cross. Needed where a blade goes across the top, as in the Krumphau: `nearer` says nothing about up and down, and the fit then puts the blade underneath |
| `guide` | {"A":[[frame,dx,dy,dz,hx,hy,hz]]}: moves the point by dx,dy,dz metres (x right, y away from the camera, z up) while the sword turns about its cross; hx,hy,hz, optional, move the whole sword. For fast swings the fit cannot follow. Write it over several frames and use `calm` with it, or the arms snap |
| `calm` | {"A":[[f0,f1,width]]}: evens out the path of the sword; width in frames, about 1 in a swing, 3 in a hold |
| `land` | {"by":"A","from":F0,"at":F1,"like":[a,b],"spot":[left,back,up],"place":.88,"speed":.02,"press":.02,"slide":.04,"hilt":[x,y,z]}: the blow on the head lands once and stays there. The fit leaves a blade hovering and wandering over the head after a hit. From F0 the sword leaves the fit, comes down from outside, `speed` metres a frame, and rests from F1 on. The hilt rests where the film has it on average in frames a-b; `spot` is measured from the middle of the head, `place` from the crossguard, `hilt` moves the resting hilt. **Run `lock` afterwards**: a hilt that rests too low, or a large `press` with it, opens the line to B. More keys: `on` (head; armR, armL = upper arm; foreR, foreL); `follow` 1 = the hilt goes on along its path in the film and the blade slides over the spot, for a blow that lands while A still steps; `to` [F2,F3] = the blow is over at F2 and the sword is back on the fit at F3. Begin 5 to 10 frames before the hit: earlier, in the middle of the swing, the arms snap |
| `roll` | {"A":[[frame,degrees],...]}: the sword turns in the hands about its own length, as with the thumb on the blade; the hands stay. Used where the crossguard in the film leaves the edge open and the fit hits with the flat (Zwerchhau 60 degrees), or where Meyer names another edge than the film shows (Schielhau 57 and 55, turned before the blades meet; Glützhau 9 and 19). **Run `edges` and `lock` afterwards**: the crossguard turns with the edge, and it only stops B's blade while it points along it. If a large turn opens the hands, move the `spot` on the head first, so that a small turn is enough |
| `stop` | {"B":[F0,F1]}: this man's blow is stopped. His sword keeps the direction it has at F0, comes to rest until F1 and then goes along with his body |
| `still` | {"B":[F0,F1,F2,dy]}: from F1 on this man stands where he stands on average in F1-F2, for a hold in which the fit lets him glide. dy, optional: metres deeper, for a blow that falls short because the two stand too far apart in depth |
| `smooth` | 1; larger = calmer; 0.4 where a fast turn lags behind the video |
| `azimuth` | camera angle of the film, -18; choose the side that shows the action |

## Physics

The fit knows points and lines, so blades could pass through each other. `physics.py` (MuJoCo, 9600 steps a second) makes both swords solid: section and taper from `body.py`, steel density, seven joints along the blade so that it bends over its flat. Each sword is pulled along its fitted path by hands that give a little, and hits the other sword and the other man. The arms are then solved again to the simulated hilt. `YOUNG` is set by eye, not measured: 3.9e11, stiffer than real steel (about 2.1e11). With 2.6e11 the points swung up to 29 cm off the straight blade and the swords looked floppy; now the most is 20 cm, right after a hard impact.

- **Simulated:** blade, crossguard and grip against blade, crossguard, body; bend and recoil; time, place and force of an impact.
- **Not simulated:** the men. Bodies follow the video and are not pushed. The strength of an impact comes from the fitted speed and an assumed grip, so read it as a comparison between motions, not as a measurement.
- Physics cannot know on which side a blade should pass. If the fit has the wrong blade in front, the swords meet from the wrong side and stay there. Set `nearer` first, then simulate.
- **Which blade is in front: prove it with the take from the other side.** Every strike was filmed from both sides, so the `nearer` of NAME-a and NAME-b must be opposite. A bright blade seems to lie in front of a dim one even when it does not: look at the pixels of the crossing, the blade in front is the one whose line is not interrupted. Both Blendhau motions and Sturzhau a had this wrong, and B struck A after A's hit although A's sword closes that line in the film.
- **Krumphau: A's hilt ends above B's blade and A's point hangs down on the far side of it.** Take a had B's blade nearer in clip frames 31-37, and so A's blade went under B's. At eight times the size, A's dim blade interrupts B's bright one. `nopass` for the whole clip makes the wind-up of take b jump; it covers 36-88 only.
- **`DOUBLE` in the report of `physics` = B's sword reaches A after A's hit.** Meyer's plays are there to prevent this, so take it as a fault in A's sword (wrong side, wrong lean), not in B's. `lock` tests the same for blows that the film does not show.
- The lean of a blade follows from the size of the two men in the picture: the smaller one stands farther away, and a blade that points at him leans away from the camera. Blendhau 14r a: B stands .8 m farther away at the hit, so his blade leans toward the camera by .3, not away.
- **A blade that is as long in the picture as it really is lies parallel to the picture: `depth` 0.** Length in the picture divided by pixels per metre at the man's feet; under .9 of the true length it leans. In vom Tag the guess was often -.3 to -.55 (toward the camera), and the fit bent an elbow the wrong way to reach it.
- `depth` marks count only where the next one is at most 12 frames away. Set one every 8 frames, also in a guard that does not move.
- `clash.py` needs `shapes.json` in the cache: `blender -b --factory-startup -P shapes.py`, again after a change to the body or the sword.
- An impact counts from .15 N s, after .1 s without contact. Sparks, sound and marks on the page are drawn from that list; the sparks are there to show the moment and are larger than life.
- **Check every body hit against the film with `over`.** A hit that neither the film nor the text of the piece has means a blade goes round the wrong side of an arm: Krumphau b first struck a hand that the film's blade passes behind.
- **Read the line `point ..., most N at clip F` of each man.** Over 10 cm in a hold means the sword is caught on the wrong side of a guard or a hand: compare with `over`, then free it with `guide`. In Zornhau b this is wanted: B's blade stays at A's guard (`stop`), although it slides off in the film.
- Both figures are 1.80 m, the men in the film are not (`camera.rel` in `motion.json`). Where the blades touch in space, `over` can therefore draw one of them 10 to 24 cm off the film. Contact wins; do not correct that with `guide`.
- Good: `clash` says `blades change sides at clip frames []`, no `SNAP`, and nothing deeper than about 1 cm in a body. Then look at `close` and `arms` in the frames around every impact, one by one: a sword can be right and the arms wrong.

## The whole body

The fit finds poses that match the picture one by one, and a flat picture leaves two answers for the hips and for every foot that passes the other. In Zwerchhau b A's pelvis jumped from one answer to the other, 129 degrees in one frame, and his right leg went through his left one. The check of that time looked at arms and swords only. So:

- **`human.py` checks all joints, none left out**: hips (bend, out, turn), knees, turn of the shin, ankles, toes, waist, spine, neck, collarbones, shoulders, elbows, forearms, wrists. The ranges (`LIMIT`) are those of a healthy adult, the speeds (`SPEED`, degrees per clip frame) those of a fast fencer. `RANGE` = no joint bends so far, `FAST` = it snaps, `THROUGH` = solid parts stand more than 15 mm in each other, also between two frames, `BONE` = a bone changes its length, `FALLS` = the man stands still with his weight more than 11 cm beside his feet. `HANDLE` = the handle or hilt goes more than 5 mm into the forearm of the other hand (`grip.py`; the solvers of the duel, the plays and the RDL guards avoid it with the same rule).
- **`limbs.py` solves the bodies again**, all frames together. The swords keep their places wherever they can touch something; far from the other man they may give a few centimetres. Which way the hips turn is the cheapest smooth path through both answers of the film, and a foot that passes goes round the other leg on the side the film allows.
- The other hand holds the pommel loosely and may turn round it and tilt; the hand at the crossguard may not.
- **If a wrist or forearm fault stays, the hilt is too near the shoulder.** Compare the distance from shoulder to hand with the film, then give the hands room with `guide` (hx, hy, hz) or turn the shoulders with `chest`. Do not widen the limits.
- A man who is short in the film is drawn at full size and with a full-size sword, so he bends his knees more than the man in the film does.

## Arms

A flat picture fits an arm in front of the head and an arm behind it equally well. The first Zwerchhau had this wrong, with a joint error of only 3 cm, and the user saw it at once. So `fit.py` has limits for the shoulder (how far the elbow goes behind and across the body), the turn of the upper arm (a hanging arm folds forward, an arm raised beside the head folds over or behind the head, at most 25 degrees forward) and the elbow, and prints an audit: `ARM` = no human can do this, `ORDER` = contradicts a `front` line, `LOOK` = the second model disagrees; check the video, either may be wrong. `JUMP` = a snap or flap within a frame or two. `edge` lists the angle of the true edge to the cut; `blade ... against the other head` how far the blade and its point are from their place in the video. `ARM`, `ORDER` and `JUMP` must be gone; `export.sh` refuses otherwise.

Wrong order of the blades and blades passing through something are printed but do not count as faults: `physics.py` settles them, and `clash` proves it.

`export.sh` first runs `ground.py` on `motion.json`: the fit raises the feet of the man farther from the camera to match the picture, so both men sink together until the standing feet are on the floor, and the legs are solved again. Everything above the hips keeps its place to the millimetre, so a motion checked before this step stays checked.

The shoulder girdle rises with the arm (up to about 28 degrees overhead), and raised hands and elbows are placed against the man's own head as in the video. Without that, hands held high sat 8-20 cm too low and covered the face.
A guard held still must give the same pose in all its frames. If it wanders, the blade is badly marked: give `tip`, `cross` and `depth` at least every 10 frames, also while nothing moves.

## What good looks like
0. **`human` says 0 faults for both men**, and from the front, the side and above the feet step round each other as in the video.
0. `arms: no faults`, and every row of `arms.jpg` shows the arm position of the video: which arm is in front, the height of elbow and hand, and a pose you could take yourself.
1. Joints and blades lie on the video in every frame (`./m sheet NAME 6 fit`). Mean joint error 2-5 cm.
2. **The blade of A is right through the whole swing**: which side it passes, in front of or behind the body, toward or away from the camera. This is where fits fail. Mark the point every 3-6 frames while it moves.
3. The bind is where the video shows it, the blow lands on first arrival on the part the piece names, with the right edge, no blade goes through a body.
4. From every side it looks like a man who can stand there: weight between the feet, knees and elbows bend the right way, both hands on the hilt, wrists at most about 45 degrees.
5. The edge is what Meyer says, and the picture does not contradict it.
6. No jumps, no sliding feet.

## Export

`./export.sh NAME ...` (three at a time, 1 to 3 minutes each; the simulation runs first where it is missing or older than the fit or the spec) writes to `~/Desktop/Oscar motions/`: `NAME.mp4` (film, 60 frames a second, with the sound of the impacts from `sound.py`, synthesized), `NAME.blend` (full rig, every frame keyed, impacts as timeline markers), `NAME.glb` (light model with the motion, plain colours, since glTF cannot carry the procedural ones), and `data/` for the page. `./page.sh` rebuilds the page alone. `./artifact.sh DIR` makes a copy without the footage. Open `index.html` there by double click: 3D view, scrubber with a mark for every impact, slow motion at impacts, sound, and the video in step. That folder contains third-party footage: keep it out of git and off public pages.

## The outside judge

`human.py` shares its joint limits with the solvers, so a solver that has found a hole in them is told that all is well. Two judges therefore share nothing with them:

**`verify.py`, by Newton's laws.** It reads only where the joints and the sword are. From the weights of the parts of the body it works out what the floor, the joints and the hands would have to do, and compares that with what a strong man can do.

| Command | Does |
|---|---|
| `verify.py moves` | every guard move as the page plays it, 5 s. `flow.py` keeps no move that fails here, `flow_joins.py` no join, and the page takes only judged moves |
| `verify.py chains 400` | random chains of five moves, 15 s |
| `verify.py films` | the men of the filmed motions, 5 s. **Run it after every new or changed motion** and read the list; it does not stop `export.sh` |
| `verify.py plant` | puts 13 known faults into good moves and prints how many the judge finds. **Run it after every change to the judge** |

What it measures: standing foot slides or sinks, no foot on the floor, balance (how many cm his weight would have to be elsewhere for the floor to carry him), friction, push of the floor and shaking in it, moments in ankle, knee, hip, back, shoulder, elbow and wrist, force of each hand on the hilt, bones that change length, limbs or sword in the own body, a stroke that arrives with the flat, a thrust whose point leaves the opponent. The limits stand in `MAX`; where they come from is in `ENGINE.md`, section 3.

**Fresh eyes.** A separate agent gets contact sheets with neutral names and nothing else: no names of moves, no word about what was checked or found. Put two or three sheets with a planted fault among them and score the judge on those first. Brief and results: `ENGINE.md`, finding 28.

## Guards in flow

One man goes from guard to guard: cuts, thrusts and plain changes between Meyer's thirteen guards, chained in the browser. There is no film behind these moves. The guards are the posed ones, the way of moving comes from Meyer's text, timing and order of the body from the filmed motions (numbers and chapters in `ENGINE.md`), the path in between is worked out by the solver and is **inferred**.

| Command | Makes |
|---|---|
| `flow.py stations [GUARD ...]` | the thirteen guards turned to one opponent and eased until every joint is possible, with a list of what moved. The files of the sets are only read |
| `flow.py A-B[-back] ...` | one move, 30 to 120 s. `all`: every pair, about 25 minutes with ten processes |
| `flow.py point` | solves the moves between two threatening guards again whose point strays from the opponent, and keeps the better one |
| `flow.py fix` | solves the moves that still have faults again, from more ways and with more room between the limbs. `fix2`, `fix3` ...: two more ways and 4 mm more room each time |
| `flow.py via [A-B ...]` | the moves that no direct way solves (or the named ones), begun from clean routes through a third guard and smoothed into one move. A better move is kept, so delete the old file to solve one again. About 20 s a route |
| `flow_store.py save`, `flow_store.py restore` | the solved moves, small enough for git (`solved/flow.jsonl`, 2.5 MB), and back into `work/flow` in a few seconds. Save after new moves have passed everything |
| `acts.py cuts`, `acts.py steps`, `acts.py NAME ... [fresh]` | strokes and footwork that are not a change between two guards of one side, listed in `acts_list.py`, into `work/acts`. `list` shows them, `save` and `restore` keep them in git (`solved/acts.jsonl`) |
| `strike.py cuts`, `strike.py thrusts`, `strike.py NAME ... [fresh]` | the 32 cuts and thrusts of the stage with the timing of a blow, from the solved moves, into `work/strikes`, 60 poses a second at the shown pace. `list`, `save` and `restore` as above (`solved/strikes.jsonl`). `check()` and the ranking ask `lead.py` too; `restore` names the strokes that are still led by the body. `harder NAME ...` takes clean cuts further, a faster turn of the blade step by step (`STEPS=7`), and keeps the last one without a fault; `lead.lever()` measures the turn. Cuts out of a Tag are made in one plane (`flat=1`, `flattened()`), and `lead.hooked()` fails one whose point swings out and back |
| `lead.py films\|strikes\|rdl\|FILE ... [all]` | who goes first in a stroke: the blade starts, the body follows, the foot lands with the hit or just after. Measures filmed cuts and our strokes alike. Why: `../research/STRIKING.md` |
| `more_rdl.py` | the list of the later moves after Ringeck, Danzig and Lew for `acts_rdl.py`: low Zwerchhau, Fehler, Verkehrer, Krone, slices, pressing the hands |
| `film_other.py NAME ... [try=...]`, `keep` | a filmed exchange from the other side: both men mirrored but still right-handed, arms and swords solved anew. Writes `work/NAME_other/` |
| `plays.py ends\|b\|a\|meet\|save\|restore [PLAY ...]` | a play for two after R, D and L without a film: end poses, the attacker's way, the answer against his moving blade, both swords as steel. Writes `work/plays/` and `work/PLAY/`, kept in `solved/plays.jsonl`. The attack is a thrust with its own keys, or a solved blow (`lib`). `TRY="PLAY:A.free:.03 ..."` and `PLAYS_OUT=DIR` try other settings beside each other |
| `follow.py ends\|b\|a\|meet\|save\|restore [PLAY ...]` | what follows a bind: the same steps, starting from a play that is already solved (`zorn`). Same folder and same store as `plays.py`; `TRYF="PLAY:A.back:.1 ..."` tries other settings |
| `acts_joins.py [whole\|page\|ID ...]` | which moves make a cut, a thrust or a step back from each guard, how far neighbours may overlap, and whole sequences judged. Writes `work/acts/plan.json` and `tight.json`, which `stage/bake` reads |
| `grip.py` | not run by itself: where the handle lies beside the forearms, used by `duel.py`, `plays.py`, `flow_rdl.py` and `human.py`. `rdl_ways.json` holds the paths of the sword that three RDL cuts keep when a new guard bends them out of a guard change (`way` in `acts_rdl.py`) |
| `duel.py positions`, `moves`, `choice`, `polish`, `save`, `restore` | one exchange of two men out of Alber, for the Duel tab of the Godot app, `stage/duel/`: end positions with sword and target, the strokes between them, the same with other bodies, the last small faults; the solved strokes to and from `solved/duel.jsonl` |
| `winds.py positions`, `moves [NAME]`, `choice`, `save` | work at the sword from a bind, for the Spar tab: Winden, Ort, Duplieren, Umschlagen, Mutieren, from the bind to the hit and on into a guard; to `solved/winds.jsonl` |
| `move_look.py OUT A-B C-D+fall ...` | moves as numbered sheets of 8 moments from two sides for a fresh judge, with planted faults (`+elbow`, `+shoulder`, `+fall`, `+knee`). `strike:NAME` takes a stroke of `strike.py`, with the pictures close to the hit. `key.json` stays with you |
| `guards/page.sh [OUT]` | the page, to `~/Desktop/Oscar motions/guards/`. Only moves with 0 faults, also from the outside judge, go on it; a pair without a direct move gets a way through one other guard |
| `flow_joins.py [TEXT]` | tests every pair of moves that meet in a guard as the page plays them, with `human.py` and `verify.py`, about 10 minutes, and shortens the overlap where a body cannot do it (`tight.json`). Run it after new moves, then build the page again |
| `flow_joins.py chains [N]` | N random chains of four moves played as a whole and judged, 40 s for 150 |
| `flow_live.py [N]` | the first piece of the live engine: a man in the middle of a random move must go to a random guard, without a solver. Prints how often a stored move does it cleanly |

Python is `../../.venv/bin/python -W ignore`. Results: `~/Library/Caches/oscar-motion/work/flow/`. `guards/pose.js` holds the skeleton and the joining of moves, for the page and for `guards/run.js`, which plays a chain in node so that `human.py` can test it. Moves know which solver text made them: after a change above `# ---- running` in `flow.py` everything has to be solved again.
