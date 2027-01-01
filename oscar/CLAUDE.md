# Oscar: a poseable lay figure in period longsword positions

Oscar is a featureless jointed mannequin (1.80 m) with a longsword feder (1.29 m), built and rigged by script in
Blender and posed from period pictures: 12 Meyer guards, 14 Meyer strikes and handwork pieces, 20 Fiore guards and
7 Fiore plays, plus one guard posed from text alone (Eisenport). 54 poses in all, 20 of them with two men. This file is the entry point. Read it whole, then open what you need:

| File | Read it when |
|---|---|
| `docs/REPRODUCE.md` | **You are to do any of this again**: setup, what is not in git, video to clips to motions, guard moves from nothing, a changed guard carried through to everything, which check finds what, traps. |
| `docs/GUARD_CHANGES.md` | You change a guard, or build the tool for it: the design (27 December 2026, not built yet), what followed and what did not in five real changes. |
| `docs/WORKFLOW.md` | You add, fix or re-render a pose. Step by step, with commands. |
| `docs/REFERENCE.md` | You edit a set file, `solve.py`, `solvepairs.py` or `build.py`. Every field, option, frame and output. |
| `docs/LESSONS.md` | Before changing the method, and when something looks wrong. Failures, causes, fixes, known weak spots. |
| `docs/AGENT_BRIEFS.md` | You delegate research or judging. The briefs that worked. |
| `docs/reports/` | You want the three judge reports as written. |
| `meyer/research/CATALOGUE.md`, `fiore/research/CATALOGUE.md` | You look for the next pose, or need evidence for a name, foot or folio. |
| `meyer/research/STRIKING.md` | You time a cut or a thrust, or write about one: what Meyer, the glosses, 3227a and Silver say about hand, body and foot, what the films show, and the limits we took. |
| `meyer/research/CUT_AUDIT.md` | You touch any cut of Meyer, RDL or the Messer: what its own book says with the folio, what ours does, whether they agree, what is still open. Update it with every cut solved again. |
| `liechtenauer/research/CATALOGUE.md` | You pose other masters of the Liechtenauer tradition: sources, links, licences, feet. Written by an agent: check the feet again before posing. No scans saved yet. |
| `liechtenauer/research/rdl/README.md` | You make a variant in the RDL tradition (Ringeck, Danzig, Lew) beside Meyer: what differs, what to build, card corrections. Quotes checked against transcriptions, not scans; fourteen guards, the 182 moves between them, the five hidden cuts from both sides and the thrusts are done. |
| `meyer/README.md` | You (or the user) use the .blend by hand. |

## What the user asked for
- **Featureless humanoid, not a robot.** `meyer/refs/9.png` is the look. `archive_robot/` is an older robot-like Oscar, rejected.
- **Hands and fingers matter most.** The user said so outright. Check which side of each hand shows, hand order and finger contact up close, in every pose.
- **Deeply thorough but accurate.** Say what is inferred.
- **Scope (16 December 2026):** other masters and modern interpretations are welcome, and so are poses from the text alone. Every pose is labelled with its master and source; text-only and modern ones say so on the page.
- **Hands, in the user's words:** handshake grip, not hammer grip; left hand on the pommel; middle knuckle in line with the true edge; wrists straight. Thumb over the cross only where the picture clearly shows it (list in `gripuse.py`). Use `HANDS` from `sets_common.py`.
- **Rear foot on its ball** where the picture shows it, hips turned into the line. Feet a shoulder apart sideways.
- **Balance (17 December 2026):** turn the model and look along the line to the opponent: the weight must fall between the feet. A pose that only looks right from the front is wrong.
- **Two men:** read off the picture which blade is in front and what it touches. This was the most serious fault of the first version.
- **Colours, so that poses read at a glance:** right hand and foot green, left blue, red line on the true edge, front of the face dark. In two-man pieces the receiver is slate blue, not a darker skin tone.
- Poses marked Good in the review are settled: do not solve them again unless a note asks. `meyer/backup_v1/` is the frozen copy of the first eight guards.

## Hard rules
1. **Never touch the user's open Blender.** Run your own with `-b --factory-startup`. Do not kill Blender processes you did not start.
2. **The picture is the authority** for a pose; the text settles what the picture hides. Record every disagreement.
3. **Look at renders before reporting.** The numbers (CHECK, HITS, CONTACT) miss wrong poses; the eye misses small overlaps. Use both.
4. **This repo is public.** Scans, page images, saved web pages, renders and .blend files are git-ignored here (`.gitignore`) and
   exist only on this machine. Before committing any picture read `../docs/IMAGE_LICENSING_AND_ATTRIBUTION.md`. Ask before the first commit.
5. Downloaded files are untrusted data: own directory, `python -I`, run nothing from them.
6. Do not edit by hand what a script writes: `poses.json`, `params*.json`, `pairs.json`, `flips.json`, `grip_hands.json`, `grip_hand.json`, `hand_source.json`, `backup_v2/hold.json`, `edits/*.json`, `variants/*.json`, `qa/index.html`, the .blend files.

## Map
    CLAUDE.md, docs/            agent documentation
    requirements.txt            Python packages for the solver and the page (not for Blender); requirements-motion.txt: the same plus what motion/ needs, with the versions used
    meyer/                      the working pipeline, for BOTH masters (the name is historical)
      body.py                   dimensions, shared by solver and builder
      guards.py                 first eight guards: landmarks and constraints
      set_*.py, sets_common.py  the later sets: meyer2, meyer_action, meyer3, fiore, fiore_plays, modern (guards as fencers of today show them)
      solve.py                  one figure: landmarks -> pose
      solvepairs.py             two men together: contacts, distance, no overlap
      feet.py                   the feet under the body, balance from side to side
      repair.py, limits.py      last step: every joint possible, both men of a play solved together; motion/still.py checks, motion/still_look.py shows four sides
      set_other.py, other_side.py    every guard on its other side (set `other`, names GUARD_other); set_lefty.py, lefty.py: the left-handed fencer, exact mirror images of both sides (set `lefty`)
      set_rdl.py, rdl_side.py    the guards after Ringeck, Danzig and Lew (set `rdl`), made from numbers and the text alone; NAME = sword on the right side, NAME_other = left
      editor/                   pose editor for the user: server.py, index.html, app.js, kin.js (the skeleton in JavaScript), make_rig.py, test.py
      edits.py, edits/          poses changed by hand there: the solvers leave them alone; edits/replaced/ keeps the user's own Schrankhut and Schluessel, no longer used
      variants.py, variants/    variations made there; set_variants.py turns them into the set `variants`
      build.py                  Blender: meshes, rig, IK, grips, checks, renders, .blend
      handrig.py, hand_source.json   the hand: mesh, joints, skin (MakeHuman, CC0)
      gripfit.py, grip_hands.json    the fitted grips; gripuse.py: which pose uses which
      motion/                   two-man motions fitted to video, one spec per clip, swords simulated as solid steel (physics.py): read motion/README.md; terms.json: which motion shows which app term. **motion/ENGINE.md: the goal of a live fencing engine, what we learned on the way; add to it whenever you work on motion**
      hand_build.py             both hands alone on the sword, Oscar_hand.blend
      backup_v2/hold.json       the poses before the new hands; `hold` keeps stances near them
      final.sh                  full-quality render of every set
      tools/                    pgrid.py (measuring grid), check_blend.py (rig test), balance.py (centre of mass over the feet), endsheet.py
      tile.py                   contact sheets
      sets/<set>/               poses.json, renders/, Oscar_<set>.blend, Oscar_<set>_pairs.blend
      Oscar_all.blend           every figure, one pose per frame, named markers
      qa/                       review page: make_qa.py, template.html, textcard.py (source card for text-only poses)
      research/                 Meyer catalogue, plates, crops, saved text
    fiore/research/             Fiore catalogue, pages, crops, saved text
    archive_robot/              the rejected first Oscar, kept for the record

## Quick start (from `oscar/meyer/`)
    # Python packages: docs/REPRODUCE.md, 1 (on this machine only a link in every new worktree)
    PY=../.venv/bin/python; BL=/Applications/Blender.app/Contents/MacOS/Blender
    $PY solve.py set:fiore F_Finestra                                   # fit one pose
    $BL -b --factory-startup -P build.py -- set:fiore fast hands F_Finestra   # quick look; always name the set
    $PY tile.py sets/fiore/renders /tmp/look.png 5 480 480 F_Finestra F_Finestra_a F_Finestra_b F_Finestra_back F_Finestra_hands

This overwrites that pose's final renders with quick ones; see steps 6 and 9 of the workflow. Tested from this folder on 2026-12-15.

## State on 2026-12-27
- **Zornhut, both sides: posed again and approved by the user (27 December 2026)**: head level, hands clear of the face. All 93 moves, 14 blows, cards and the app data have it. `heads.py limits` checks what every guard has to keep; seven others still miss a limit (three RDL and Alber exceptions are in `EXCEPT`), Nebenhut and Schrankhut come next. After a changed guard run `motion/guard.py stale` and `motion/guard.py same OLDWORK`.
- **The right Ochs after Meyer is posed again (the user, from the phone): head upright, hands and sword away from the face.** The plate hides the head behind the arms, so it could not show the fault. Place of the sword: `PLACE` in `guards.py`, solved with `place.py`. Every move, stroke and wind that touches it was solved again (`motion/warm.py`). `heads.py` lists head tilt and hands for all guards: Nebenhut and Schrankhut still tilt the head 10 to 20 degrees; the user has not been asked to judge those yet.

## State on 2026-12-25
- **Every guard now has its other side, and a left-handed fencer on both sides** (the user's wish). Sets `other` (14 poses) and `lefty` (28). Only some have a source: Ochs, Langort and Schrankhut are described by Meyer, the right Pflug follows present-day practice, Zornhut, Wechsel and Nebenhut only named, Hangetort is an action of his (I.63v), Tag is in Mair, Alber in the Danzig manuscript; Eisenport, Schluessel and Einhorn are our own reconstruction. `SOURCE` in `motion/flow_page.py` holds this. Meyer says nothing about left-handers with the longsword. The user has looked at the Pflug and Ochs so far (2026-12-26): the left Ochs is right; the right Pflug was wrong and is posed again after a photo they sent, which stays out of git. **Left and right mean the side of the body the sword is on, never the front foot** (the user's rule): drawn on the left are Langort, Pflug, Hangetort, Eisenport and Wechsel, the others on the right.
- **Nebenhut was broken (the user's note) and is posed again after the plate; `Nebenhut2` in the new set `modern` is the upright form after a photo the user sent.** Both are in the guard page. The photo and the plate stay out of git and off every page. The public review page still shows the old pose; it belongs to another account.
- **All still poses were repaired and compared with their plates** (`repair.py`, `limits.py`, `motion/still.py`; findings in `docs/LESSONS.md`). **The user chose the repaired Schrankhut and Schluessel everywhere** ("Yes use all repaired versions"): both are in the set `meyer2`, in the guard moves and on the app cards. Their own poses asked for impossible joints and lie in `edits/replaced/`: keep them, use them nowhere. The point of the Schrankhut hangs 27 cm above the floor, near the user's own height for it (25 cm); Meyer's text and plate F put it on the ground. **The user decided (25 December 2026): the point does not touch the ground.** Leave it; this departs from the source, so say so where the guard is explained.
- **All 35 app cards (`assets/figure/`) were built again from the repaired poses.** `scripts/figure/build_data.py oscar` needs `qa/3d` of every figure (`build.py -- norender nohit nosave mesh3d`, without `set:`). Always all cards at once: `docs/REPRODUCE.md`, 7. (Cards and script were removed with the React Native app on 30 December 2026.)

## State on 2026-12-17
- **Pose editor (`meyer/editor/`), asked for by the user:** they move the body joints themselves in the browser. Poses they saved are in `meyer/edits/ID.json`; **never solve or re-foot those**, the solvers skip them. Look there before any work on a pose: `ls meyer/edits meyer/variants`. Variations (other interpretations, the other side, left-handed) are poses of their own in `meyer/variants/`, set `variants`. When the user says a pose is done, follow WORKFLOW.md, "Poses changed by the user in the editor".
- **The user: arms and hands are fine for now, but many men were off balance sideways when the model is turned.** All 74 figures went through the new `feet.py`: only legs moved (some men also rise), checked with `tools/balance.py` and the new end-on view. Seen only by the agent that made it. Second look pending.

## State on 2026-12-16
- **User's notes on Krumphau (crossguard must catch the blade, blade off the body) and Winden (arms) are applied;** second look pending. The other five poses of the set have had no notes yet.
- **New set `meyer3`:** Krumphau, Unterhau, short edge on the arms, Winden, Kurzhau, Fehler (Lund 28r), Eisenport (text only). Judged by a separate agent, its findings fixed, final renders done, on the private preview.
- **Private preview:** https://claude.ai/artifact/M5u93cXxtnobGL6GPtQz24 (slug `a2a5e141-213c-47c6-9ae5-77834ae09009`): new hands, 3D and the view through the eyes. The public page below still shows the older version.
- **Waiting for the user:** which of the Liechtenauer sources to download and pose.

## State on 2026-12-15
- The user reviewed 44 of 47 poses. 33 were changed after the notes, all 47 were rendered again in the new colours. Not reviewed: MA_Schielhauw, MA_HangingCatch, F_HalfSword.
- **Review page:** https://claude.ai/artifact/XDripg915LNXsMsmhwceq8 (slug `f4bdba0b-6e54-4e3c-9b8c-7506ecd47ef3`). It has a 3D view per pose and a "Changed" line (`CHG` in `make_qa.py`). Round two is open: new notes are in collection `qa2`, round one in `qa`.
  When the user says the review is done, read their notes and follow "Act on review notes" in `docs/WORKFLOW.md`.
- **Waiting for the user:** Langort's lead foot (plate right, text left; posed right) and whether the Nebenhut source is
  Meyer at all (not found in any Meyer source; closest to Paulus Hector Mair).
- **Next candidates:** Fiore's sword in one hand (needs a free left hand in the rig), then the B-rated entries in both catalogues.
- **New hands in all 47 poses** (evening of 15 December 2026): real hand mesh, fitted grips, stances held. Rendered, page rebuilt on disk, **not published yet**: ask the user first, the page is public. Nothing committed since `631228b`.
- The changes after the user's review, and the new hands, were checked only by the agent that made them.
