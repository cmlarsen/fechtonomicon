# How to do all of this again

The order of the steps, what each needs, how to know it worked, and the traps. Written on 25 December 2026, after the video was split, 31 two-man motions were made from it, all still poses repaired and 255 moves between guards solved. Details stand elsewhere: commands and spec keys in `../meyer/motion/README.md`, reasons and measurements in `../meyer/motion/ENGINE.md`, still poses in `WORKFLOW.md` and `LESSONS.md`, texts for other agents in `AGENT_BRIEFS.md`.

| You want to | Go to |
|---|---|
| start on a new machine or in a new worktree | 1, 2 |
| split another video | 3 |
| turn a clip into a motion of two men | 4 |
| solve the moves between guards from nothing | 5 |
| change one guard and carry it through to everything | 6 |
| renew the figures on the app's cards | 7 |
| know which check finds which fault | 8 |
| know what the user expects | 9 |
| avoid what cost us time | 10 |
| share the work among agents | 11 |

## 1. Setup

Used here: macOS on Apple silicon, Python 3.12, Blender 5.1.2 in `/Applications`, node, `ffmpeg`, ImageMagick, `uv`. **On this machine the packages are there; a new worktree needs only the `ln` line.** From `oscar/`:

    C=~/Library/Caches/oscar-motion; mkdir -p $C/work
    uv venv --python 3.12 $C/venv && uv pip install --python $C/venv/bin/python -r requirements-motion.txt      # once a machine
    ln -s $C/venv .venv; ln -s $C/work meyer/motion/work      # in every worktree; if a folder .venv is already there, move it away first, or the link lands inside it

Run from `oscar/meyer/motion/` with `../../.venv/bin/python -W ignore`. The system's Python has no numpy. **Every worktree writes into the same results.** Before a trial point the scripts at a folder of your own, with a short path (`all.sh` fails with a long one):

    export OSCAR_WORK=~/Library/Caches/oscar-motion/try OSCAR_OUT=/tmp/oscar-out; mkdir -p $OSCAR_WORK

`OSCAR_OUT` is where `export.sh` and `page.sh` put films and page; without it they replace the ones on the Desktop. `guards/page.sh` takes the folder as its argument instead. Two things ignore `OSCAR_WORK`: the reports of `all.sh` always go to `~/Library/Caches/oscar-motion/clash/`, and `take.sh` always takes from `try/` into the good `work/`.
`shapes.json`, needed by `clash.py`: `blender -b --factory-startup -P shapes.py`, about once per change of body or sword.

## 2. What is not in git

Since 29 December 2026 all our own work in this table is also in git, packed in `oscar/archive/` (see its README). Only third-party footage, scans and plates stay out.

| What | Where | How to get it back |
|---|---|---|
| Source video, a screen recording of about 40 minutes, 9.1 GB | the user's Desktop, a file of that size and length (not compared with the clips) | only from the user. Third-party footage: never in git, never on a page |
| 211 clips, 1.5 GB | `~/Desktop/Meyer Class clips` | section 3, from the video |
| Tracks, fits, simulations | `~/Library/Caches/oscar-motion/work/NAME/` | section 4, from clip and spec |
| The 766 solved moves (both sides, changes of side, and the legs between them), stations, joins | `~/Library/Caches/oscar-motion/work/flow/` | **`flow_store.py restore`, 4 seconds**, from `motion/solved/flow.jsonl`, which is in git; or section 5, hours of computing |
| The 13 strokes of the exchange out of Alber | `~/Library/Caches/oscar-motion/work/duel/` | **`duel.py restore`, under a minute**, from `motion/solved/duel.jsonl`; then `stage/duel/README.md` |
| The fifteen actions at the sword (nine, and six of them with the other foot in front) | `~/Library/Caches/oscar-motion/work/winds/` | nothing to restore: `stage/spar/bake/bake.sh` reads `motion/solved/winds.jsonl`. To solve again: `winds.py positions`, `moves`, `choice`, `save`. `nOrtR` and `nDuplR` are stored from an earlier try than the poses in `positions.json`; they are clean and complete in themselves |
| What two free fencers need: the shape of every move, `stage/data/spar.dat` | `stage/data/` | **`stage/bake/bake.sh` makes it at the end**, 2 s; alone with `stage/spar/bake.gd`. Tests in `stage/spar/README.md` |
| What films of sparring were measured for | `~/Library/Caches/oscar-motion/sparring/<id>/` (films private, never in git; the tracks of the joints are in `oscar/archive/`) | counts are in git: `motion/spar/exchanges/*.jsonl`, read with `spar/film_tally.py NAME=FILE.jsonl`. Anew: fetch the film, `spar/film_poses.py FILM OUT FROM TO PART PARTS` (15 pictures a second, needs `rtmlib`), `spar/film_measure.py NAME=OUT`; the exchanges were coded by eye from time-stamped sheets, one judge a film |
| The eight Langes Messer plays for two, solved from films (`messer_*-a`) | on the Mac `shop16`, `~/Library/Caches/oscar-motion/work/messer_*-a/`, with films and frames; their motion and models (`motion`, `limbs`, `physics.json`, `.glb`) also on `caleb-work2`, `~/Library/Caches/oscar-motion/work-plays/` | copy those four files a play into `$OSCAR_WORK`, then `stage/bake/bake.sh`. Specs are in git; solving again needs the clips. All eight go into the app. Five of them were solved again in parts with `messer_mend.py` (what for: ENGINE.md, findings 188 to 193 and the last log entry of 28 December), in many rounds that each start from the one before, so keep the four files: the rounds do not play back in one go. The state before is beside them as `*.before.json` |
| Films, models, pages | `~/Desktop/Oscar motions` | `export.sh`, `page.sh`, `guards/page.sh` |
| Plates and scans | nowhere on this machine as of 25 December 2026, except `meyer/refs/1.jpg` | links in the two `research/CATALOGUE.md` |

- **The Desktop is in iCloud, which removes the contents of files it thinks unused.** On 25 December the video, 84 of the 211 clips and 65 files of `Oscar motions` were only placeholders. `ls -lO FILE` shows `dataless`. Opening such a file starts the download and blocks until it is done: with the video, a harmless `ffprobe` hung. Check first; ask before you fetch 9 GB.
- **`~/Library/Caches` may be emptied by the system.** The moves cost hours, so they are also in git: run `flow_store.py save` whenever new moves have passed everything, and commit the file. Before a change of guards: `cd ~/Library/Caches/oscar-motion && cp -R work/flow flow_before_X`. To go back, copy the files of that folder into `work/flow` again. The poses of the commit that solved them belong to it, or no stamp fits.
- What **is** in git is enough to make the rest: the cut list `meyer/video/clips.txt`, one spec per motion in `motion/specs/`, the poses in `sets/*/poses.json`, the solved moves, all scripts.

**How exactly does it repeat?** Tested on 25 December 2026 in an empty working folder. `zwerch-a` from the raw clip (`track`, `depth`, `fit`, `ground`, under 3 minutes): no arm faults, joints 0.3 to 2 cm from the stored motion in the median, 6 cm at worst; after `physics` (100 s) `human` 0 faults, `verify.py` passes both men, the short edge on blade and head as before. So a film motion comes back alike, not equal: judge it again, do not compare numbers. The moves between guards come back equal: all 14 stations and the moves Tag-Langort and Alber-Pflug to the last digit, with the versions in `requirements-motion.txt`. Pflug-Ochs had one fault after the first pass and none after the first `fix`: that is what the later steps of section 5 are for. Not run again: all 255 moves, the joins, and the cutting of the video. An agent who knew nothing tried this file on paper and found 14 faults in it; they are mended here.

## 3. Split a video

1. Make a small copy (`ffmpeg`, 360 lines high) and work on that. Find the scene changes, read the title cards by text recognition, and look at contact sheets with the time on every picture. This `ffmpeg` has no `drawtext`; write the times with Pillow.
2. Learn the pattern of the teacher. Here: title card with Meyer's text, slow from side 1, slow from side 2, fast from both sides, slow motion. A montage at the start shows every strike again.
3. Write the list by hand: `meyer/video/clips.txt`, one block per technique (`@ NUMBER folder Name`), one line per clip (`name start end title`). Start 0.1 s after and end 0.1 s before a scene change, or the neighbour flashes up.
4. `python3 meyer/video/cut.py VIDEO OUT`. It skips clips that exist and writes `index.json`.
5. Look at the first, middle and last picture of every clip on one sheet.

The clips keep both sides of a strike apart (`-a`, `-b`). **Both are needed later:** the second side settles which blade is in front.

## 4. A clip becomes a motion

**To redo an existing motion set `OSCAR_WORK` first (section 1), or the good one is overwritten.** One spec per clip. The solver knows joints and lines in the picture; the spec says what a flat picture hides. Take `specs/zwerch-a.json` as the pattern.

1. **Read the text of the piece first** (title card, `assets/data/german-longsword-data.json`): who strikes, from which guard, which edge, where it lands, what happens to the other blade.
2. Write `clip`, `side`, `trim`. A is the man whose strike lands, wherever he stands in the film.
3. `./m track NAME`, then `./m depth NAME` (before `fit`).
4. `./m sheet NAME 6` and `./m sheet NAME 6 diff`. Is green on the right limbs? Where is the blade red (not sure)?
5. `./m zoom NAME A frames`, the same for B. Mark `tip` and `cross` every 3 to 6 frames in the fast part, every 8 to 10 in a still guard. Set `depth` for every blade shorter in the picture than it is, always with `"depthsq": 1`.
6. A `front` line for every arm that crosses a head, chest or arm. Then `./m go NAME frames` (fit and four views). Correct the spec, not the result. Two to four rounds are normal. **If there is a `physics.json` from an earlier fit, delete it and `limbs.json` first**: `look`, `arms`, `over` and `human` show the simulated motion as soon as there is one, so you would look at the old state.
7. `./m strip NAME frames` (needs a fit), for this take and the one from the other side: which blade is in front? Write `nearer`, fit again. **`nearer` of `-a` and `-b` must be opposite.**
8. `./m arms NAME frames`: read every row, both men. The printed audit must say `arms: no faults`.
9. `./m physics NAME`: solves the bodies (`limbs`), then the swords. Only now `./m human NAME` can say 0 faults, a raw fit has a few. Look at `arms` again. Read every impact in the report. `DOUBLE`, `SNAP` or a hit that the film does not show is a fault in the spec, mostly the wrong blade in front.
10. `./m over`, `./m close`, `./all.sh clash NAME`, `./m edges NAME`, `./m lock NAME`, `verify.py films`.
11. A stranger checks it (section 8). Then `./export.sh NAME`; it refuses arm faults, sets the feet on the floor (`ground.py`) and simulates once more, so read `human` and `clash` again after it.

Repair in this order, since each can spoil the next: side and depth of the blades, arms, bind, landing (`land`), edge (`roll`), `lock`. After `guide`, `land` or `roll` run steps 8 to 10 again.

A trial in `try/` becomes the good one with `./take.sh NAME`. It reads the audit from `try/NAME/fit.log`, which you write yourself: `./m fit NAME > $OSCAR_WORK/NAME/fit.log`.

## 5. The moves between guards, from nothing

Only needed when guards or solver change. To have the present moves: `../../.venv/bin/python -W ignore flow_store.py restore`, then `guards/page.sh`. Restored places are within 1.5 mm of the solved ones, and all checks pass on them.

    P=(../../.venv/bin/python -W ignore); export OMP_NUM_THREADS=1      # brackets, or zsh takes it for one word
    $P still.py                                  # the guards themselves must be sound: every man without a fault
    $P flow.py stations                          # 9 minutes. Guards eased to possible joints; read "moved": the broken Nebenhut had to give 121 mm, sound guards 0 to 35, the Schrankhut 66 at the elbow
    $P flow.py all                               # 25 minutes with ten processes on a free machine; about 240 of 255
    $P flow.py fix; $P flow.py fix2; $P flow.py fix3; $P flow.py fix4      # 5 minutes each; stop when a round finds nothing
    $P flow.py point                             # the point stays on the opponent between two guards that threaten him
    $P flow.py via                               # what is left, begun from routes through a third guard
    guards/page.sh                               # writes page.json, which the next step reads
    $P flow_joins.py                             # 11 minutes: how far may two moves overlap
    guards/page.sh                               # again, now with the overlaps
    $P verify.py moves; $P flow_joins.py chains 150; $P flow_live.py 80
    $P move_look.py OUT A-B C-D+elbow ...        # sheets for a fresh judge, with planted faults
    $P flow_store.py save                        # when all is well: into git with it
    $P acts.py restore                           # the strokes and steps of one man; `acts.py cuts` and `acts.py steps` solve them anew
    $P messer_steps.py restore                   # the footwork with the Messer; without `restore` it is solved anew (needs work/messer_flow), `save` keeps it
    $P strike.py restore                         # the same strokes, and the cuts and thrusts of flow.py, with the timing of a blow; anew: `acts_joins.py page; strike.py all`, 15 minutes
    $P quick.py restore                          # 52 short strokes and feints for Spar; anew: `quick.py base; quick.py feints; quick.py time; quick.py save`, 66 tried, those with a fault are left out
    $P acts_joins.py; $P acts_joins.py whole     # their overlaps and the plan for the stage, 3 minutes with whole sequences; `whole` alone tests only those

- Expected on 26 December 2026: 752 of 752 stored moves pass `verify.py`, 0 of 21,025 joins with a fault (56 minutes with ten processes), 150 of 150 chains. 34 of the 566 moves of `ids()` stay open, all at Nebenhut2. `flow_live.py` was last run with the older 255 moves: about 75 of 80.
- **A work folder from before 26 December 2026** holds the 255 moves with the old stamp, because `flow.py` now knows the other side. Move the folder away and run `flow_store.py restore`, or give the moves the new stamp with `restamp.py`.
- The other side (`GUARD_other`): `other_side.py`, `lefty.py`, `still.py other`, `flow.py stations NAME_other ...`, then the moves of the stage:

      $P flow.py stage                             # 338 changes: within the right side, within the left side, every guard to its twin. About 1 hour with 13 processes
      $P flow.py stage undo                        # each pass keeps a move only if it is clean and its tip runs better
      $P flow.py via A-B ...                       # what still has a fault
      $P flow.py stage drawn_in; $P flow.py stage straight; $P flow.py stage undo; $P flow.py stage fair

  Then `guards/man.py` for the fingers and `stage/bake/bake.sh`.
- The guards after Ringeck, Danzig and Lew: `rdl_side.py` (about 2 minutes for all fourteen, or name some), then `still.py rdl`: 14 of 14 without a fault. Their moves, all 182 (`flow_rdl.py` is `flow.py` with other lists; its results lie in `work/flow_rdl`, in git as `solved/flow_rdl.jsonl`):

      $P flow_rdl.py store restore                 # or solve them, about 90 minutes with 11 processes:
      $P flow_rdl.py flow stations; $P flow_rdl.py flow stage
      $P flow_rdl.py flow stage undo               # then straight, drawn_in, undo, fair, undo
      $P flow_rdl.py mend A-B ...                  # a limit missed by a little: the same way with more time
      $P flow_rdl.py flow via A-B ...              # what still has a fault, or throws the trunk far back; it is also the quickest (1 minute)
      $P flow_rdl.py store save

  Their cuts and thrusts (`acts_rdl.py` is `acts.py`, `strike.py` and `acts_joins.py` with other lists; results in `work/acts_rdl` and `work/strikes_rdl`, in git as `solved/acts_rdl.jsonl` and `solved/strikes_rdl.jsonl`). The cuts from the left start from moves of `flow_rdl.py`, so these must be there first:

      $P acts_rdl.py restore; $P acts_rdl.py strike restore        # or solve them, about 15 minutes with 10 processes:
      $P acts_rdl.py cuts; $P acts_rdl.py strike all
      STARTS=26 $P acts_rdl.py strike zwerch_low_other             # with 8 beginnings the point wobbles
      STARTS=14 $P acts_rdl.py strike zwerchhau_other              # most beginnings turn this into a cut from above
      PACES=.8,.9,1.0 $P acts_rdl.py strike OchsRDL-LangortRDL     # this thrust turns the forearm far and needs more time
      $P acts_rdl.py joins                                         # about 950 joins, 6 minutes, then whole sequences; with names only the pairs that hold these

  `more_rdl.py` holds the list of the later moves (low Zwerchhau, Fehler, Verkehrer, Krone, slices, pressing the hands); `acts_rdl.py` reads it. Expected: no fault in the 25 strokes of `acts_rdl` and the 25 of `strikes_rdl`, all joins, 192 of 196 sequences. In the other four the right elbow swings 31 degrees in a frame where 30 are possible: the Krumphau from the right is at that limit by itself.

  Fingers: a folder with a link `flow` to `flow_rdl` as `OSCAR_WORK` for `guards/man.py -- man glb`. `stage/bake/bake.sh` takes them in by `gather_danzig.py`.
- Fiore's twelve longsword guards (`flow_fiore.py`, set `fiore`, one side each): `still.py fiore` first, 12 of 12 without a fault. Then their stations and all 132 moves (results in `work/flow_fiore`, in git as `solved/flow_fiore.jsonl`):

      $P flow_fiore.py store restore               # or solve them, with POOL=9 processes:
      $P flow_fiore.py flow stations; $P flow_fiore.py flow stage
      $P flow_fiore.py flow stage undo             # then straight, drawn_in, undo, fair, undo
      $P flow_fiore.py mend A-B ...; $P flow_fiore.py flow via A-B ...
      $P flow_fiore.py page OUT; $P flow_fiore.py joins; $P flow_fiore.py store save
      OSCAR_FLOW_WORK=$OSCAR_WORK/flow_fiore blender -b --factory-startup -P guards/man.py -- man glb

  `stage/bake/bake.sh` takes them in by `gather_fiore.py`.
  Expected on 29 December 2026: 121 of 132 moves without a fault, all pass `verify.py`; the other 11 (nine of them at Dente Mezano) the app plays as two moves through a third guard. First pass about 75 minutes with 8 processes, `via` 5 minutes, the six smoothing passes 15, joins 8.
- To do this while somebody works on the Mac: put `nice -n 15` before the solver, with POOL a few below the number of cores (`taskpolicy -c utility` holds each process at 40 % of a slow core, `-c background` at less), and run Godot by `stage/test/quiet.py`, which renders without a window and never takes the focus.
- The filmed exchanges from the other side (after `limbs.py` and `physics.py` have made `work/NAME`): `$P film_other.py zornhau-a zwerch-a mittelhau-a sturzhau-a windhau-a`, 3 to 6 minutes each; the six in `TRY` need another beginning: `$P film_other.py oberhau-a try=1,0,0,0,0,0,1,1`, then `$P film_other.py keep oberhau-a_other-1_0_0_0_0_0_1_1`. All eleven without a fault, the blow lands at the time of the film. `prellhau2-a` has none yet: 20 tries left the forearms through each other at the second blow or the upper arm 15 mm in the head. Then `anim.py -- NAME-a_other glb` in Blender and `stage/bake/pair.py ~/Library/Caches/oscar-motion/work NAME-a_other ...`.
- The plays for two after Ringeck, Danzig and Lew: `$P plays.py restore; $P plays.py meet; $P follow.py restore; $P follow.py meet`, then for each play `blender -b --factory-startup -P anim.py -- PLAY glb` and `stage/bake/pair.py WORK PLAY PLAY_other`, then `stage/bake/bake.sh`. The Zornhau is packed as `zornhau` and goes into the app as `zornhau_rdl`, because Meyer's has the name already. From nothing: `$P plays.py ends PLAY`, `b`, `a`, `meet`, about 80 seconds in all (`ENGINE.md`, 162 to 169).
- A run can be stopped and started again: finished moves are kept as long as solver text and guards are the same.
- `fix` and `point` always look at all moves, also when you name some. `flow.py A-B` solves one, `flow.py via A-B` one from routes.
- `POOL=5` limits the processes. Look at `uptime` first: other sessions work on this machine.
- **Page before joins, joins before page, chains last.** With new moves and old joins 4 of 150 chains failed.

## 6. Change one guard, everywhere

This was forgotten in parts more than once. Nebenhut stayed broken on the cards after it was mended in the guard moves.

1. Has the user posed it by hand (`ls meyer/edits`)? Then do not solve it. Make a version beside it, show both, let them choose. Afterwards the old one goes to `edits/replaced/`, never away.
2. Which set it is in stands in `SETS` in `flow.py` (Hangetort: `meyer2`; empty: `guards.py`). Change the constraints there, not `poses.json`. `solve.py set:NAME POSE`, then `repair.py` (`WORKFLOW.md`, 5). In a set that also has plays (`meyer3`: Eisenport) run `solve.py set:meyer3 warm M3_Eisenport` in between: `repair.py` starts from `params_pairs.json`, which plain `solve.py` leaves as it was, and would bring the old pose back. A guard whose picture hides head or hands: name the place of the sword in `PLACE` (`guards.py`) and run `place.py NAME`, as for the right Ochs; plain `solve.py Ochs` would lay the hands against the face again.
3. `motion/still.py NAME`, `motion/still_look.py`, beside the plate (links in `meyer/research/CATALOGUE.md`, download into a git-ignored folder): forearms, side of the hands, edge.
4. Copy `work/flow` (section 2), then `flow.py stations NAME`. The other stations stay as they are.
5. `flow.py all` solves only the moves that touch the guard. Then `fix`, `point`, `via`, as in section 5. If all moves out of the guard fail the same way, the guard is wrong, not the moves. **For a small change** copy `work/flow` first, then `warm.py COPY A-B ...` and `warm.py acts OLDWORK NAME ...` begin from the old ways, minutes instead of an hour (`ENGINE.md`, 141). Then `guard.py stale` (what still has the old guard) and `guard.py same OLDWORK` (what changed its step, edge or blow); both must be explained line by line (`ENGINE.md`, 170 to 174). Do not run `undo` on moves with a step (142). The strokes that touch the guard: `acts.py`, `strike.py`, `quick.py`, and the winds whose `up`, `low` or `to` names it.
6. `guards/page.sh`, `flow_joins.py NAME`, `guards/page.sh`, `verify.py moves`, `flow_joins.py chains 150`, a judge, `flow_store.py save`.
7. The app's cards: section 7.
8. The private page "Oscar guards in flow": only `data/moves.js` and `data/man.js` change. No film pictures, photos or plates on it.
9. The set's renders, its .blend and the review page: `WORKFLOW.md`, 9 and 10. The public review page belongs to another account and cannot be changed from here.
10. `CLAUDE.md` (state), `ENGINE.md` (finding, log).

## 7. The figures in the app

From the root of the repo:

    (cd oscar/meyer && /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build.py -- norender nohit nosave mesh3d)     # every figure, into meyer/qa/3d
    oscar/.venv/bin/python scripts/figure/build_data.py oscar       # rig.json and 35 poses in assets/figure
    yarn install --frozen-lockfile
    node scripts/figure/preview.js OUT                              # all 35 in the app's own viewer: OUT/index.html
    yarn format:check && yarn lint && yarn typecheck && yarn test:ci

**Always all cards at once, without `set:`.** Cards and rig belong together: another run of Blender may number the corners of the meshes differently, and one new card on an old rig falls apart. Look at all 35 on the preview, also with `?turn=1.6`, and at a few on a phone.

## 8. Which check finds which fault

No single check was enough. Every one of these missed faults that another found.

| Check | Finds | Blind for |
|---|---|---|
| `human.py`, `still.py` | joints bent too far or too fast, limbs through limbs, bones that change length | what its limits do not name: the solver shares them and slips through every hole |
| `verify.py` (Newton's laws, no shared code) | weight, sliding feet, tremble, strength, flat strokes | wrong technique; needs 60 poses a second or more |
| `physics.py`, `clash.py` | blades through each other, unwanted hits | which side the blade should be on |
| `lock.py`, `edges.py` | the other man can still strike; the wrong edge | whether it looks like fencing |
| a fresh agent with pictures | reversed knees, falls, detours, a point that strays | **shoulders and elbows** on nearly straight arms |
| your own close look (`arms`) | arms that do not match the film | what you expect to see |
| the user | everything above that we had passed | |

- **Plant faults among the sheets and score the judge first.** A judge who misses them proves nothing by silence. `move_look.py` plants an elbow, a shoulder, a knee and a fall. Keep `key.json` to yourself.
- Give the judge pictures with numbers, what is intended (deep stance, crossed arms, the blade behind the back in Zornhut), and nothing about what you found or hope.
- After every change to a check: `verify.py plant`, and the 31 film motions as a yardstick, since real men did them.
- When a check fails everything, old results too, suspect the check.
- Report what is flagged, also when you think it is wrong.

## 9. What the user corrected, as rules

| They saw | Rule |
|---|---|
| arms that no human has and that did not match the picture | arms first, close up, against the picture, before showing anything |
| blades through each other | swords are solid; collisions are solved in time |
| the other man struck back after the hit | a technique must prevent the double: `lock` |
| the blade bounced on the head | land once and stay |
| swords too floppy | stiffness is set by eye: `YOUNG` in `physics.py` |
| A was blue, or stood on the right | A attacks, beige, on the left, always |
| strikes that missed or were laid on afterwards | the blow lands on first arrival, also where the film pulls it |
| Zwerch with the flat | the edge the text names |
| hips and legs twisted through each other | all joints of both men in all frames, none skipped |
| guards that did not flow | a guard is a place one passes; learn from Meyer and the films how a man moves |
| Nebenhut broken | test the still poses too, and look from behind |
| Schrankhut | its point does not touch the ground, although plate and text have it there |

They want it thorough and correct before fast, work without being asked at each step, and an outside check before they see it. Where picture, text and taste differ, the user decides; write the decision down, so that nobody "corrects" it.

## 10. Traps

**Solvers**
- **A solver uses every hole in its check.** Seen: the elbow turned over while the arm was straight; the forearm turned half round where the wrist stood at exactly 90 degrees, because its turn is not defined there; an angle that jumps from +180 to -180 counted as small. Carry directions along the path, and reject poses at the seam.
- **A good outline can hide a wrong arm.** The same hand can be reached with the arm wound the other way. Try all directions of the elbow at the start; descent never changes its choice.
- A term that is added without its square only pulls in one direction. This was the fault behind `depthsq`: eight motions had passed with a blade on the wrong side.
- Repeated `front` lines in a spec are deliberate: each one adds weight.
- The crossguard can catch on the man's own head or thigh. A check that looks at the blade alone misses it.
- Do not repair an old fault at the price of the arms. For Prellhau 2 a six variants mended a blade by 5 to 11 cm and all spoiled the arms; the old one stayed.

**Running**
- Text above `# ---- running` in `flow.py` is part of the stamp of every move. Changing a word there, even a comment, or editing during a run makes all moves invalid. If the change cannot touch a move, `restamp.py` gives the old results the new stamp (`ENGINE.md`, finding 30).
- Worker processes on macOS start fresh and import the file again. Read `sys.argv` and start pools only under `__main__`, or they breed.
- Too many processes make everything slower and time out. Six trackers at once brought the load to 56. One queue.
- Do not cut the output of a long run with `head`: the pipe closes and the run dies.
- A trial folder made with `OSCAR_WORK` needs the `track.npz` and `frames` of the clip, or sheets show old pictures without a word.
- The shell forgets its folder between calls. Begin commands with `cd` and the full path. zsh does not split variables into words. `xargs -I` on macOS allows 255 characters.
- Scratch folders vanish on restart. Tools that helped twice belong in the repo.

**Pages**
- `python3 -m http.server` cannot jump within a video. Open pages with film by `file://`.
- In `anim.py` and `build.py` names are global: a script that runs them with `exec` can have its own `W` overwritten.

**Reporting**
- Count before you write a number, and take the hash of a commit from `git rev-parse`, not from memory. Both went wrong once.

## 11. Sharing the work among agents

- By technique, one agent for a handful of clips, each in its own worktree below this one, each editing only its own `specs/*.json`. The scripts belong to one agent: others report what they lack.
- Makers and checkers are different agents. The checker does not see the maker's report, writes a table of faults (man, frame, what the film shows, what Oscar shows, how large), and mends nothing. The first eight motions all failed this check, and it took about 24 such rounds until all had passed.
- When one agent finds a fault in the method, tell all of them, with the commit to merge.
- Briefs that worked: `AGENT_BRIEFS.md`, 5 to 7.
- `ENGINE.md` is written by several sessions. Append findings and log lines at the end of their lists; that merges cleanly.
