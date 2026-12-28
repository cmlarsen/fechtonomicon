# Technical reference

## Frame and units
Metres. The figure faces **-Y** (the viewer), his **left is +X**, Z is up. Figure left is picture right when he faces you.
"As drawn" camera: orthographic, 10 degrees down. Files `_a` = seen from the viewer's right (+38 degrees), `_b` = from the viewer's left (-38),
`_back` = 165 degrees, `_hands` = close-up in the plate direction.
Sword bone and solver: origin at the cross, +Z to the point, +X the long edge, Y the flat. Hand space: y to the fingers, z the back of the hand.
Dimensions are in `body.py`: thigh .425, shin .41, upper arm .285, forearm .25, blade .96 from the cross, right hand .071 behind the cross, left .234.

## Pose fields (dict entries in `guards.py` and `set_*.py`)
| Field | Meaning |
|---|---|
| `img` | picture path from `meyer/`, or a number for `refs/<n>.jpg` |
| `k` | factor from picture pixels to landmark pixels. 1 in all new work (landmarks in the file's own pixels) |
| `s` | landmark pixels per metre of Oscar |
| `opp` | +1 opponent to the viewer's right, -1 left. Sets the head turn |
| `yaw` | (pelvis, chest) in degrees: 0 chest to the viewer, +90 facing right, -90 left, about 180 seen from behind |
| `lead` | 'L' or 'R', front foot |
| `text` | one line for the sheets |
| `px` | landmarks: `head shR shL elR elL wrR wrL cross tip pommel pel knR knL anR anL toR toL`. R and L are the figure's own. y grows downward. Leave out what is hidden |
| `hy`, `tipy` | wanted depth of the cross and of the point, metres, negative = toward the viewer |
| `show` | side of (right, left) hand the viewer sees: `B` back, `F` fingers, `-` no constraint. Default `FB` |

Optional keys. A key that is absent changes nothing for that pose:

| Key | Effect |
|---|---|
| `cross=(x,0,z)` | drawn direction of the crossguard. `sets_common.C(G,'NAME x z;...', **defaults)` sets it for many |
| `edge`, `ew` | wanted direction of the +X edge, and its weight |
| `tipw`, `tw` | landmark weight of the point (default .6), depth weight of the point (2) |
| `bw`, `aw`, `armL`, `lean`, `hw` | multiply the weight of blade direction, elbow directions, left-arm landmarks, trunk direction, head-to-hilt distance |
| `near='L'/'R'` | this forearm passes on the viewer's side of the other |
| `over` | blade passes behind the neck, over the shoulder |
| `behind` | blade hangs behind the back (Zornhut, Donna destra) |
| `guardclear` | crossguard ends stay off chest, shoulders and upper arms |
| `upright`, `gaze` | head level, face towards the opponent; `gaze`: how far the face may stay turned to the viewer (.22 = 12 degrees off the line, .8 = 39), the eyes do the rest |
| `handsoff` | (wrist, hand): least distance of both from the middle of the head, metres |
| `guardoff` | crossguard stays off the head, by so many metres more than the head is big |
| `rest='L'/'R'` | blade lies on this upper arm |
| `straight='L'/'R'` | this leg nearly straight (stops a sitting rear knee) |
| `ground`, `inline` | point on the floor; point ahead of the front foot |
| `tauL`, `back` | left hand's tilt along the handle in degrees; how squarely the back of a `B` hand must show |
| `Lz` | half-sword: left hand on the blade, metres from the cross |
| `flip` | which way the left hand takes the blade; `None` = try both (result in `flips.json`) |
| `free` | this hand need not stay in front of the chest |

Keys added after the user's review (most come in through `HANDS` in `sets_common.py`; use it for every new pose):

| Key | Effect |
|---|---|
| `gR='shake'` | switches on the clearance rules between arms, handle, shoulders and left hand. The grip itself comes from `gripuse.py` |
| `gL='pommel'` | no longer read: the left hand is on the pommel in every pose without `Lz` |
| `kn=(R,L)` | middle knuckles in line with the long edge, weights (default 3, 0; handshake only) |
| `wst={'R':w,'L':w}` | straight wrists, weights (default 1.2, 1) |
| `turn='R'` | no longer read |
| `toe='R'/'L'`, `lift` | this foot stands on its ball, heel raised by `lift` degrees (default 38). Fiore's rear feet want about 50 |
| `foot={'R':deg}` | direction of the foot, 0 = toward the viewer, +90 = picture right |
| `square=w` | straight back, level shoulders, chest and pelvis turned exactly as `yaw` says, weight (12 in Nebenhut) |
| `elback='R'` | this elbow points to his back, as on a hanging arm. Without it the solver may wind the arm the other way round: same outline from the front, impossible shoulder |
| `hipz` | height of the hips in metres, for photos whose camera looks down and makes the man crouch |
| `side` | the trunk bends sideways at most this many degrees against the pelvis |
| `offthigh` | right hand and crossguard stay this far (metres) from the axes of the thighs |
| `hands=(..,'loose')` | the left hand lies open on the pommel and may turn freely round the handle (Schluessel) |
| `stance` | least sideways distance of the feet, metres: stops feet on one line or crossed |
| `cline` | sword in the vertical plane through the middle of the body, weight |
| `between` | sword runs between the forearms |
| `bicep='L'` | blade lies on the middle of this upper arm, clear of the shoulder |
| `behindhead`, `front` | blade so far behind the head; how far in front of the chest the hands must stay (negative = may go behind) |
| `elhi=('R',m)` | this elbow at least m above the hand |
| `air={'R':m}` | this foot is off the floor by m (M3_Winden_B) |
| `crw` | weight of `cross` (8) |
| `elfar=('L',m)` | this elbow at least m further from the viewer than the middle of the head (a sleeve that comes out from behind the face) |
| `hyw` | weight of `hy`, the depth of the cross (3) |
| `erw` | multiplies the weight of shoulder to right elbow as a distance (M3_Winden_B: an elbow drawn far forward) |
| `xarms='R'/'L'` | the forearms cross as the viewer sees them, this one about 10 cm in front. Only for arms seen crossing between the elbows and hands; with the crossing hidden behind the head use `near` |
| `textonly=True` | no picture: the review page shows the whole text card (`qa/textcard.py`) as the source |

`R(G,'NAME ...',key=value,px='joint x y;...')` applies changes to several poses; `None` removes a key. Review changes stand at the end of each set file.

## solve.py
`solve.py [set:NAME] [pose ...]`. No set = the approved first eight: do not run it in place without a reason.
Reads the set, fits each pose from seeded starts on 8 processes, merges into `params.json`, then writes `poses.json` (joint positions and rotations for
**all** poses of the set) and `overlay.png` (picture with skeleton, and a top view with the viewer at the bottom, magenta = +X edge).
Residual groups in `resid()`: landmark positions (3.5 cm = 1 unit), limb directions `DIRS` (stronger), relative distances `RELS`, depth and balance springs,
joint limits (spine, collar bones, wrists, forearm roll), limb and blade clearance, then the optional terms above.
Printed per pose: `[how the two hands show] name mean/max landmark error, edge, tip, cross, pelvis, over (unreached cm of arms and legs), wrist (bend, tilt, roll), spine, headyaw`.

`solve.py warm ...` (also `solvepairs.py warm ...`) starts only from the stored solution: seconds instead of minutes, and the pose keeps its shape.
Use it after changing a weight or a clearance. Use a full solve after changing landmarks or the idea of the pose.

## solvepairs.py
`solvepairs.py set:NAME [play ...]`, for `NAME_A`/`NAME_B`. Starts from `params.json`, solves both men plus the second man's offset (x, y, turn).
Writes `params_pairs.json`, `pairs.json` (offset per play) and `poses.json`. Where the blades cross is computed from the landmarks.
`HIT[play]=(target on B, distance, 'tip'|'blade')`, `BEYOND` = the blade reaches past the target, `FRONT` = the blade is drawn before this part.
`MEET[play]=(part of B, +1/-1, distance, place on A's blade, place on B)` says what A's blade meets, and whether A is on the viewer's side (+1) or behind (-1). The part may be a forearm.
`LEVEL[play]=m` the blade passes the head this far above its middle. `STRONG[play]=(weight on A's place, on B's)` holds the meeting point harder (default 12). For `M3_` plays the crossing is measured beyond the ends of the parts too, or the solver sticks at an end.
`CORNER[play]=(place on A's lower crossguard arm in m, distance of the axes toward A's point, place on B's blade)` replaces `MEET`: B's blade is caught between A's crossguard and blade. `AWAY[play]=(m,m)` keeps B's blade off A's trunk axis and shoulders.
`FARSIDE` = the blade passes the head on the side away from the viewer. `SIDE[play]=m` B's wanted depth. `WIDER[play]=m` holds the distance between the men firmly, this much wider than drawn.
`ONHEAD` = the edge comes down on the crown, in the middle, long edge down.
Prints: bind positions (achieved / plate), hit distance (achieved / wanted), distance between the men (achieved / plate).

## repair.py, limits.py, motion/still.py
`repair.py [set:NAME] [pose or play ...] [try]` solves arms, trunk, legs, sword and, in a play, both men and their distance together: the picture and contacts as in the solvers, every joint inside `limits.py`, balance, arms clear of each other. The old pose holds firmly in the plane of the picture and weakly in depth. Eight starts with different swings of the elbows. Without names: every pose with a joint past its limit. `POOL` sets the number of processes. Poses in `edits/` are skipped.
`limits.py` is a numpy copy of the joint limits in `motion/human.py`; run it to compare the two (0.002 degrees). Change both together, and never widen a limit to make a pose pass.
`motion/still.py` is the check from outside: lines `MEN` list what passes through the other man; a blow that lies on its target shows a few mm.

## feet.py and tools/balance.py
`feet.py [set:NAME] [pose or play ...]` runs after the solvers. It keeps trunk, arms and sword exactly and moves only ankles, foot directions and knees, plus one height for the whole man (both men of a play together; none if a point is on the ground).
Wanted: centre of mass over the line between the feet and 8 cm inside them; left foot 18-34 cm to his left of the right one, across the line to the opponent (20-34 when the hips face the opponent; free when he faces the viewer, `opp` near 0); knees no more bent than before or than drawn; feet at their place from left to right in the picture; legs clear of swords, hands and the other man's legs.
Keys: `heel='R'` this foot lands on its heel, toes up by `heelup` degrees (18; set `air` to .055 with it). `feetx` (60) holds the feet to their place in the picture, `feetup` (25) holds the man to his old height: smaller = freer.
Writes `params.json` or `params_pairs.json`, and `poses.json`. Running it twice changes almost nothing. The poses before it are in `meyer/backup_v3/`.
`tools/balance.py [set ...]` prints the centre of mass (de Leva segment masses, 1.5 kg sword) against the soles, worst first. `build.py ... end` renders each figure along the line to the opponent, with the centre of mass in the middle of the picture; `tools/endsheet.py` puts them on sheets with a plumb line.

## The pose editor (`editor/`, `edits.py`)
| File | What it does |
|---|---|
| `editor/server.py [port]` | local server (127.0.0.1 only, port 8771). `/save` solves the pose once with `fk()` and stores it, `/revert`, `/render` runs `build.py` with `just:` and `out:` and compares the overlaps with `sets/*.log` |
| `editor/kin.js` | `fk`, `headrot`, `frames`, `proj`, centre of mass, wrist angles and rough clearances in JavaScript |
| `editor/app.js`, `index.html` | the page: handles, limits, undo, checks, the skeleton over the source picture. three.js r128 comes from a CDN |
| `editor/make_rig.py` | cuts `qa/3d` into parts per bone, writes `rig.json` (git-ignored). Hands keep their own shape per figure |
| `editor/test.py` | 148 poses, JavaScript against Python: joints under 0.03 mm apart |
| `variants.py`, `set_variants.py`, `variants/ID.json` | variations: `base`, `name`, `note`, `mirrored` (body mirrored), `lefty` (hands exchanged), `men`, `pair`, `start`. `mirror()` is exact (tested on all 74 figures, under 0.02 mm); `arms()` solves shoulders, elbows, blade roll and a little of the hilt's place for the other side, 10 starts, about 10 s; in plays the swords are held where they are. `python variants.py` reads jobs from stdin |
| `edits/ID.json` | `men`: `p` (the solver's parameters), `air`, `bend`, `headturn`; `pair`; `before`: what the solver had made |

Three options exist only for hand-made poses, read by `fk()` and `headrot()`: `air` (metres each foot is off the floor; also a field of the set files), `bend` (an extra rotation vector at each
of the three spine joints), `headturn` (an extra rotation vector after the head has turned to the opponent).
Limits in the editor: leg at most .8215 m, arm at most as long as the solver allows (`EXT`), elbow and knee not folded past .13 and .20 m, shoulder -12 to 32 and -22 to 34 degrees. Finger and grip shapes cannot be changed there.

## Does it rebuild the same poses?
Tested on 2026-12-15 by deleting every solved file in a copy and solving again (joint positions, worst joint):
- Of the 59 solved figures, 45 came out identical (under 0.1 mm), including all of `fiore` and `meyer2`.
- Ochs moved 5.5 mm and Pflug 0.2 mm, because the solver gained options after they were approved.
- The plays Schielhauw, ZwerchCaught, CrossMid, VillanoThrust and FaceThrust moved 0.5-13 mm.
- **FP_CrossPoint moved 75 mm:** the stored pose came from an earlier start point, so look at it again if you ever re-solve it.

So `poses.json` is data worth keeping, not a throw-away product. Name the poses you mean to change, and solve nothing else.
Times on this machine (all 8 cores): first eight 1.3 min, meyer2 1.3, meyer_action 2.8, fiore 5, fiore_plays 2.2, and about 3 per set for `solvepairs.py`.

## build.py
`$BL -b --factory-startup -P build.py -- [options]`. The meshes are modelled from scratch each time (signed-distance voxel sculpting, .003 m).

| Option | Effect |
|---|---|
| `set:NAME` | that set, into `sets/NAME/`. Without it: all sets in `Oscar_all.blend`, renders into `meyer/renders/` (the approved ones!) |
| `POSE ...` | limits renders and checks |
| `pairs` | two rigs and one play per frame; saves `Oscar_NAME_pairs.blend`; renders plays only |
| `fast` | 24 samples and half size (final: 64 samples, 1500 x 1200, plays 1650 x 1100) |
| `front` | skips `_a`, `_b`, `_back` |
| `hands`, `grips` | hands close-up; plus four views of each grip (`_Rf _Rt _Lf _Lt`) |
| `norender`, `nohit` | skip renders, skip the slow overlap check |
| `just:A,B` | build only these poses, as if the set had no others; `out:DIR` puts the renders into `DIR/renders`. Use both with `nosave` (pose editor) |
| `mesh3d` | light meshes for the 3D view into `qa/3d/`: `model.json` (shared triangles, colours) and one small file per pose (points in 0.1 mm). Run it without `set:` |

Printed: `CHECK` (largest difference between the IK rig and the solver), `CONTACT` (gap of middle/tip joint to the grip in mm, negative = pressed in),
`GRIP` (handle depth per finger, fingers touching the cross), `HITS` (overlap over 1 mm within one figure), `PAIRHITS` (between two men).
`Oscar_Meyer.blend` was made by `backup_v1/build.py`; today's script no longer writes that file.

**View through the eyes** (3D view on the page, button *Eyes*): `eyes()` in `qa/make_qa.py` takes the neck joint, the eye (`EYE`, half way up the head, just inside its front) and the direction of the face from `poses.json` and `pairs.json` and puts them into `index.html`; no `mesh3d` run is needed. `look` in `template.html` hides the head of that man, sets the camera there (78° high) and turns it with the drag; the neck carries 60% of the turn.

## The rig
Bones: `root, hips, waist, ribs, chest, neck, head`, and per side `clavicle, upper_arm, forearm, hand, thigh, shin, foot, toes`, finger bones `index.1-3` and so on.
Controls: `feder` carries both hands; `ctrl_hand.*`, `ctrl_foot.*` are IK targets; `pole_elbow.*`, `pole_knee.*` aim the joints. Finger bones are in a hidden bone collection.
Every pose is an action with a fake user and a pose asset, and a frame with a named marker. `tools/check_blend.py` lists them and tests that moving the sword moves the hands:
`$BL -b FILE.blend -P tools/check_blend.py`.

## Other files
`flips.json` stores the half-sword hand direction.
`compare.py`, `hands_sheet.py` make the two sheets of the first eight (`hands_sheet.py` needs `grips` renders). `*/research/scripts/` are the research agents' download and crop
scripts: a record, with dead paths in them, not tools.


## Hands and grips (in all poses since 15 December 2026)
The hand is a real hand mesh cut from the MakeHuman base mesh (CC0 1.0, mpfb2 commit 232321450cb8f1090efb30dd70465c6749dc94d6, licence text in `meyer/vendor/makehuman_hand_src/`; the three large source files there are git-ignored).

| File | Does |
|---|---|
| `hand_extract.py` | Source files -> `hand_source.json` (mesh, weights, joints in Oscar's hand space). Run once. |
| `handrig.py` | The hand in numpy: fingers 15 % longer and thicker, nails removed, 20 joints with two folding palm bones, dual-quaternion skin, `swell` (ball of the thumb, finger roots), `press()` (flesh flattened on the sword), `sword()`, `hilt_end()`, `slab()` (distance to handle with cross and blade, to the pommel end, to the flat blade). |
| `gripfit.py <grip> ... [nominal]` | Fits fingers, thumb, cup, swell and the place of the sword in the hand together, on the skin, for every 3 degrees of tilt. Contact zones and thumb rules per grip in `GR` and `resid()`. Writes `grip_hands.json`: `pose, C` (handle centre in the hand), `ax` (toward the point; blade: toward the thumb), `edge` (true edge), `cross` (place of the cross along `ax` from `C`; for `pommel` the hand's place on the sword), all in LEFT hand space; mirror x for the right hand. |
| `gripuse.py` | What the solver and Blender read: `on_sword()` (hand -> sword at any tilt and roll), `fingers()`, `RANGE` (allowed tilts), and **which pose has which grip** (`THUMB`, `assign()`). |
| `hand_build.py -- OUTDIR [save] [grip:tilt ...]` (Blender) | Both hands alone on the feder, checked against the fit, five views per grip. `save` writes `Oscar_hand.blend` (frames 1 open, 20 handshake, 40 hammer, 60 thumb). |

| Grip | Tilt fitted (used) | Rule for the thumb |
|---|---|---|
| `handshake` (right, the default) | 19-46 (20-45) | Across the near side, pad under the cross beside the index. Tilt 31 was approved by the user; `gripfit.py` reads it from `grip_hand.json` and never refits it. |
| `thumb` (right) | 16-43 (17-42) | Over the cross, pad on the flat of the blade; the hand is turned about 70 degrees round the handle, so the knuckles are NOT in line with the edge. |
| `hammer` (right, in no pose) | 1-19 | Closed over the middle segment of the index. |
| `pommel` (left, the default) | 10-46 (11-45) | Round the end of the handle, over the index; little finger and palm on the pommel. Turns freely round the handle unless `fixL`. |
| `blade` (left, every pose with `Lz`) | 1-25 (2-24) | Fist round the flat blade, flat in the palm, thumb over the index. Either edge may point to the fingers. |

**Thumb grip** only where the plate clearly shows the thumb past the cross: Wechsel, MA_Schielhauw_A, MA_ZwerchCircle_A. Looked at and left as handshake: MA_Windthauw_A (the thumb ends under the cross),
MA_Zwerch_A and _B (hand open or thumb hidden), every Fiore figure. To change a pose, edit `THUMB` and solve with `hold`.

**Options of the solvers for this change.** `hold` = start from the stored solution and keep every joint near `backup_v2/hold.json` (the poses before the new hands); use it for any change that must not move the stance.
`regrip` = the same, after converting a solution made with the old hand; needed only once per pose. `solvepairs.py` tries three nudged starts in both.

**In Blender** each hand has shape keys: `ball of the thumb`, `finger roots`, and one `press <pose>` (flesh on the sword in that pose), keyed on the timeline. A pose asset applied by hand moves the fingers but not these keys: set `press <pose>` to 1 yourself.
Bones: `palm.<finger>`, `<finger>.1-3`, `thumb.1-3`, and `wrist` (keeps the cuff inside the forearm, follows it by a constraint). `CONTACT` prints the deepest skin in the sword, then the gap of the palm and of each finger segment (mm, negative = pressed in).
Good: palm 0 or below, deepest under 1 (blade: under 2). With `nosave` and named poses only those poses get their press keys, so other poses report up to 5 mm at the pommel.
