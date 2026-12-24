# Motion: Oscar moves, from video

A clip of a strike goes in, an animated Oscar comes out. Everything is solved by `fit.py`; nothing is animated by hand.

    clip -> track.py (joints, blades in the picture) -> specs/NAME.json (what the picture hides) -> fit.py (3D, all frames, both men) -> look -> correct the spec -> out

The clips are cut by `../video/cut.py` from `../video/clips.txt` into `~/Desktop/Meyer Class clips`. The footage belongs to Hammaborg (Björn Rüther): it stays out of this public repo. Working files are in `~/Library/Caches/oscar-motion/work/NAME/` (`OSCAR_WORK` overrides).
Python: `uv venv --python 3.12 ../../.venv` with `../../requirements.txt` and `opencv-python-headless rtmlib onnxruntime torch`.

## Commands (from this folder)
| Command | Makes |
|---|---|
| `./m track NAME` | joints and blades, `track.npz` (minutes; done once per clip) |
| `./m sheet NAME 8 [track or diff or fit]` | contact sheet `track.jpg`: green right, blue left, orange blade (red = not sure) |
| `./m zoom NAME A 10,14,18 [fit] [r=1.25]` | `zoom.jpg`: one man close up, below it the difference to the empty background, where the blade shows best. The rulers are in the clip's own pixels: read the point's place there |
| `./m go NAME 0,20,40` | fit (about 25 s), then `look.jpg`: the video beside Oscar from the front, left, behind, and along the line to the opponent. **These frame numbers count from the start of `trim`**; the yellow numbers on the sheet are clip frames |
| `./m wr NAME` | wrist angles over time |

## The spec
Frames are clip frames (30 per second). A man is `A` (does the strike; tan) or `B` (receives it; blue).

| Key | Meaning |
|---|---|
| `clip`, `side` | file, and on which side of the picture A stands in the first frame |
| `trim` | [first, last]: leave out the fade at the start and the dead time at the end |
| `bind` | [[f0,f1],...]: the blades touch |
| `hit` | [{"f":[f0,f1],"by":"A","on":"head"}]; `on`: head, neck, chest, armR, armL, handR, handL |
| `A.tip`, `B.tip` | {"frame":[x,y]}: the point, read off `zoom`. Between marks at most 12 frames apart it runs in a straight line |
| `A.cross` | the same for the middle of the crossguard |
| `A.depth` | {"frame":m}: how far the point is behind (+) or in front of (-) the cross as the camera sees it, at most .96. **Needed where the blade is foreshortened**: a picture cannot say toward or away |
| `A.behind` | [[f0,f1]]: the blade hangs behind the back (Zornhut) |
| `A.noblade` | [[f0,f1]]: the automatic blade is wrong here, ignore it |
| `A.cut` | [[f0,f1,"long" or "short" or "flat"]]: which edge leads while the blade swings. From Meyer's text, not from the picture |
| `A.edge` | [[f0,f1,[x,y,z]]]: direction of the true edge; x right, y away from the camera, z up |
| `A.yaw` | {"frame":deg}: only if the turn of the body is wrong: 0 = chest to the camera, 90 = facing right, -90 = left, 180 = back to the camera |
| `A.plantedR/L`, `A.movingR/L` | [[f0,f1]]: correct the automatic foot contact |
| `smooth` | 1; larger = calmer |
| `azimuth` | camera angle of the film, -18; choose the side that shows the action |

## What good looks like
1. Joints and blades lie on the video in every frame (`./m sheet NAME 6 fit`). Mean joint error 2-5 cm.
2. **The blade of A is right through the whole swing**: which side it passes, in front of or behind the body, toward or away from the camera. This is where fits fail. Mark the point every 3-6 frames while it moves.
3. The bind is where the video shows it, the hit lands where the video shows it, no blade goes through a body.
4. From every side it looks like a man who can stand there: weight between the feet, knees and elbows bend the right way, both hands on the hilt, wrists at most about 45 degrees.
5. The edge is what Meyer says, and the picture does not contradict it.
6. No jumps, no sliding feet.

## Export

`./export.sh NAME ...` (three at a time, about 30 s each) writes to `~/Desktop/Oscar motions/`: `NAME.mp4` (film), `NAME.blend` (full rig, every frame keyed), `NAME.glb` (light model with the motion, plain colours, since glTF cannot carry the procedural ones), and `data/` for the page. `./page.sh` rebuilds the page alone. Open `index.html` there by double click: 3D view, scrubber, and the video in step. That folder contains third-party footage: keep it out of git and off public pages.
