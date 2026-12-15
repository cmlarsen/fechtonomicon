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
| `rest='L'/'R'` | blade lies on this upper arm |
| `straight='L'/'R'` | this leg nearly straight (stops a sitting rear knee) |
| `ground`, `inline` | point on the floor; point ahead of the front foot |
| `tauL`, `back` | left hand's tilt along the handle in degrees; how squarely the back of a `B` hand must show |
| `Lz` | half-sword: left hand on the blade, metres from the cross |
| `flip` | which way the left hand takes the blade; `None` = try both (result in `flips.json`) |
| `free` | this hand need not stay in front of the chest |

## solve.py
`solve.py [set:NAME] [pose ...]`. No set = the approved first eight: do not run it in place without a reason.
Reads the set, fits each pose from seeded starts on 8 processes, merges into `params.json`, then writes `poses.json` (joint positions and rotations for
**all** poses of the set) and `overlay.png` (picture with skeleton, and a top view with the viewer at the bottom, magenta = +X edge).
Residual groups in `resid()`: landmark positions (3.5 cm = 1 unit), limb directions `DIRS` (stronger), relative distances `RELS`, depth and balance springs,
joint limits (spine, collar bones, wrists, forearm roll), limb and blade clearance, then the optional terms above.
Printed per pose: `[how the two hands show] name mean/max landmark error, edge, tip, cross, pelvis, over (unreached cm of arms and legs), wrist (bend, tilt, roll), spine, headyaw`.

## solvepairs.py
`solvepairs.py set:NAME [play ...]`, for `NAME_A`/`NAME_B`. Starts from `params.json`, solves both men plus the second man's offset (x, y, turn).
Writes `params_pairs.json`, `pairs.json` (offset per play) and `poses.json`. Where the blades cross is computed from the landmarks.
`HIT[play]=(target on B, distance, 'tip'|'blade')`, `BEYOND` = the blade reaches past the target, `FRONT` = the blade is drawn before this part.
Prints: bind positions (achieved / plate), hit distance (achieved / wanted), distance between the men (achieved / plate).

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

Printed: `CHECK` (largest difference between the IK rig and the solver), `CONTACT` (gap of middle/tip joint to the grip in mm, negative = pressed in),
`GRIP` (handle depth per finger, fingers touching the cross), `HITS` (overlap over 1 mm within one figure), `PAIRHITS` (between two men).
`Oscar_Meyer.blend` was made by `backup_v1/build.py`; today's script no longer writes that file.

## The rig
Bones: `root, hips, waist, ribs, chest, neck, head`, and per side `clavicle, upper_arm, forearm, hand, thigh, shin, foot`, finger bones `index.1-3` and so on.
Controls: `feder` carries both hands; `ctrl_hand.*`, `ctrl_foot.*` are IK targets; `pole_elbow.*`, `pole_knee.*` aim the joints. Finger bones are in a hidden bone collection.
Every pose is an action with a fake user and a pose asset, and a frame with a named marker. `tools/check_blend.py` lists them and tests that moving the sword moves the hands:
`$BL -b FILE.blend -P tools/check_blend.py`.

## Other files
`grips.json` caches fitted finger curls; delete it only if hand or handle dimensions change (it is refitted slowly). `flips.json` stores the half-sword hand direction.
`compare.py`, `hands_sheet.py` make the two sheets of the first eight (`hands_sheet.py` needs `grips` renders). `*/research/scripts/` are the research agents' download and crop
scripts: a record, with dead paths in them, not tools.
