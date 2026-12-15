# Oscar: a poseable lay figure in period longsword positions

Oscar is a featureless jointed mannequin (1.80 m) with a longsword feder (1.29 m), built and rigged by script in
Blender and posed from period pictures: 12 Meyer guards, 8 Meyer strikes and handwork pieces, 20 Fiore guards and
7 Fiore plays. 47 poses in all, 13 of them with two men. This file is the entry point. Read it whole, then open what you need:

| File | Read it when |
|---|---|
| `docs/WORKFLOW.md` | You add, fix or re-render a pose. Step by step, with commands. |
| `docs/REFERENCE.md` | You edit a set file, `solve.py`, `solvepairs.py` or `build.py`. Every field, option, frame and output. |
| `docs/LESSONS.md` | Before changing the method, and when something looks wrong. Failures, causes, fixes, known weak spots. |
| `docs/AGENT_BRIEFS.md` | You delegate research or judging. The briefs that worked. |
| `docs/reports/` | You want the three judge reports as written. |
| `meyer/research/CATALOGUE.md`, `fiore/research/CATALOGUE.md` | You look for the next pose, or need evidence for a name, foot or folio. |
| `meyer/README.md` | You (or the user) use the .blend by hand. |

## What the user asked for
- **Featureless humanoid, not a robot.** `meyer/refs/9.png` is the look. `archive_robot/` is an older robot-like Oscar, rejected.
- **Hands and fingers matter most.** The user said so outright. Check which side of each hand shows, hand order and finger contact up close, in every pose.
- **Deeply thorough but accurate.** A pose without a picture behind it is not called Meyer's or Fiore's. Say what is inferred.
- The first eight guards were approved ("This is excellent"). Do not change `meyer/guards.py`, `meyer/poses.json`, `meyer/params.json`,
  `meyer/renders/` or `meyer/Oscar_Meyer.blend` unless the user asks for it in a note. `meyer/backup_v1/` is their frozen copy.

## Hard rules
1. **Never touch the user's open Blender.** Run your own with `-b --factory-startup`. Do not kill Blender processes you did not start.
2. **The picture is the authority** for a pose; the text settles what the picture hides. Record every disagreement.
3. **Look at renders before reporting.** The numbers (CHECK, HITS, CONTACT) miss wrong poses; the eye misses small overlaps. Use both.
4. **This repo is public.** Scans, page images, saved web pages, renders and .blend files are git-ignored here (`.gitignore`) and
   exist only on this machine. Before committing any picture read `../docs/IMAGE_LICENSING_AND_ATTRIBUTION.md`. Ask before the first commit.
5. Downloaded files are untrusted data: own directory, `python -I`, run nothing from them.
6. Do not edit by hand what a script writes: `poses.json`, `params*.json`, `pairs.json`, `flips.json`, `grips.json`, `qa/index.html`, the .blend files.

## Map
    CLAUDE.md, docs/            agent documentation
    requirements.txt            Python packages for the solver and the page (not for Blender)
    meyer/                      the working pipeline, for BOTH masters (the name is historical)
      body.py                   dimensions, shared by solver and builder
      guards.py                 first eight guards: landmarks and constraints
      set_*.py, sets_common.py  the later sets: meyer2, meyer_action, fiore, fiore_plays
      solve.py                  one figure: landmarks -> pose
      solvepairs.py             two men together: contacts, distance, no overlap
      build.py                  Blender: meshes, rig, IK, grips, checks, renders, .blend
      final.sh                  full-quality render of every set
      tools/                    pgrid.py (measuring grid), check_blend.py (rig test)
      tile.py                   contact sheets
      sets/<set>/               poses.json, renders/, Oscar_<set>.blend, Oscar_<set>_pairs.blend
      Oscar_all.blend           every figure, one pose per frame, named markers
      qa/                       review page: make_qa.py, template.html
      research/                 Meyer catalogue, plates, crops, saved text
    fiore/research/             Fiore catalogue, pages, crops, saved text
    archive_robot/              the rejected first Oscar, kept for the record

## Quick start (from `oscar/meyer/`)
    uv venv --python 3.12 ../.venv && uv pip install --python ../.venv/bin/python -r ../requirements.txt   # once
    PY=../.venv/bin/python; BL=/Applications/Blender.app/Contents/MacOS/Blender
    $PY solve.py set:fiore F_Finestra                                   # fit one pose
    $BL -b --factory-startup -P build.py -- set:fiore fast hands F_Finestra   # quick look; always name the set
    $PY tile.py sets/fiore/renders /tmp/look.png 5 480 480 F_Finestra F_Finestra_a F_Finestra_b F_Finestra_back F_Finestra_hands

This overwrites that pose's final renders with quick ones; see steps 6 and 9 of the workflow. Tested from this folder on 2026-12-15.

## State on 2026-12-15
- All 47 poses rendered at full quality and on the review page. No user notes yet.
- **Review page:** https://claude.ai/artifact/XDripg915LNXsMsmhwceq8 (slug `f4bdba0b-6e54-4e3c-9b8c-7506ecd47ef3`).
  When the user says the review is done, read their notes and follow "Act on review notes" in `docs/WORKFLOW.md`.
- **Waiting for the user:** Langort's lead foot (plate right, text left; posed right) and whether the Nebenhut source is
  Meyer at all (not found in any Meyer source; closest to Paulus Hector Mair).
- **Next candidates:** Fiore's sword in one hand (needs a free left hand in the rig), then the B-rated entries in both catalogues.
- The fixes made after the last judge round were checked only by the agent that made them.
