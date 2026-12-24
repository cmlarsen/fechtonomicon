# Using the Oscar .blend files

`Oscar_Meyer.blend` holds a featureless jointed mannequin (about 1.80 m), a 1.29 m feder, the rig and the poses.

## Move the joints in the browser (easier than Blender)
Double-click `editor/Open pose editor.command`, or run `.venv/bin/python meyer/editor/server.py` in `oscar/` and open http://127.0.0.1:8771 on this computer.
- Drag a dot to move that joint. Click it for arrows (Move) and rings (Turn). Drag beside the figure to turn the view, scroll to zoom.
- Keys: arrows nudge by 5 mm or 2 degrees (with Shift a fifth of that), W move, E turn, Cmd Z undo, Cmd S save, Esc let go.
- Save keeps your version apart from Oscar's. "Reset all" and Save undoes it completely.
- "New variation" makes a separate pose from what you see: another interpretation, the other side, or a left-handed fencer. The original stays as it is.
- "Render in Blender" takes about two minutes and reports new overlaps.

## Use
- Timeline: frame 1 is Rest, 2-9 are Ochs, Pflug, Tag, Alber, Zornhut, Langort, Wechsel, Nebenhut (markers name them).
- Each guard is also its own action, marked as a pose asset.
- Select `Oscar rig`, enter Pose Mode:
  - `feder`: moves the sword, and both hands follow it.
  - `ctrl_hand.L/R`: hand position on the grip. `ctrl_foot.L/R`: feet.
  - `pole_elbow.*`, `pole_knee.*`: where elbows and knees point.
  - `hips`, `waist`, `ribs`, `chest`, `neck`, `head`, `clavicle.*`: rotate the body.
  - Finger bones are in the hidden `Fingers` bone collection.
- The sword is in the `Feder` collection, +X on its bone is the long edge.

## Rebuild
See `../docs/WORKFLOW.md` (steps) and `../docs/REFERENCE.md` (fields and options). `Oscar_Meyer.blend` is the approved first version, made by
`backup_v1/build.py`; the current `build.py` writes `Oscar_all.blend` and the files in `sets/`. Both build from scratch, so save hand-made poses under another file name.

## Sources
Guard names: captions in the hema101.com article. Wording: Meyer 1570, ch. 3 (Wiktenauer translation).
Plate and text disagree for Langort: the plate shows the right foot leading, the text says left. The pose follows the plate.
Depth (towards or away from the viewer) is not in a plate; it is inferred from balance, reach and the text.

## More poses (December 2026)
- `set_meyer2.py` 4 more Meyer guards, `set_meyer_action.py` Meyer strikes and handwork, `set_fiore.py` 20 Fiore guards (6 at the half-sword), `set_fiore_plays.py` 7 Fiore plays. `_A` does the piece, `_B` receives it.
- Files: `sets/<set>/Oscar_<set>.blend`; the two-man scenes are `sets/<set>/Oscar_<set>_pairs.blend` (two independent rigs, one play per frame). `Oscar_all.blend` has every single-figure pose, one per frame, named by markers.
- Sources and catalogues: `research/CATALOGUE.md` (Meyer), `../fiore/research/CATALOGUE.md` (Fiore).
