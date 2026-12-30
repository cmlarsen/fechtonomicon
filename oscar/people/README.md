# People on Oscar's skeleton

`make.py` makes a man or woman with MakeHuman (MPFB in Blender), dresses them and fits them to Oscar's joints, so every solved move works unchanged. The hands stay Oscar's. `people.json` says who they are: body, face, skin, hair, eyes, and every piece of clothing to build. `joints.json` is Oscar's rest pose, written by `joints.gd`.

    W=~/Library/Caches/oscar-motion/makehuman; export BLENDER_USER_RESOURCES=$W/bl      # a Blender profile of its own
    blender -b --online-mode --command extension sync; blender -b --online-mode --command extension install --enable mpfb
    # unpack makehuman_system_assets, suits02 and hair01 from static.makehumancommunity.org/assets/assetpacks.html into $W/data
    blender -b -P make.py -- man-a ../../stage/people/man-a.glb
    zsh ../../stage/test/people.sh man-a:kit      # pictures in stage/build/people; one person a run, runs may go side by side

Only CC0: `make.py` stops at any piece whose own file does not say so. The pack's label is not enough (rehmanpolanski_hair_bun_brown is in a CC0 pack and says AGPL3).
Used: Viking tunic, pants and boots by RehmanPolanski; everything else from the MakeHuman system assets.
The models are in git (`stage/people/`); `make.py` makes the same ones again, to the last point.

## Clothes made here

`sewn.py` cuts plunderhosen with braces, a shirt, stockings, a quilted fencing jacket and a fencing mask with bib around each person's own measurements; `dress.py` binds them. Modelled after product photos, without the makers' marks. Every person is one file with all pieces in it. Outfits (lists of pieces), cloth and colours are in `stage/outfit/person.gd`.

    zsh try.sh man-a:kit woman-a:braces man-b:norse:2      # builds and takes pictures; the last number is the colour
    zsh ../../stage/test/faces.sh      # the pictures of the picker, after a change of person

In the app `Person.wear(fencer, {"who": "man-a", "outfit": "kit", "dye": 0})` dresses a fencer; `who` "oscar" keeps his own head and hands, `outfit` "plain" gives him back as he was. The picker is `stage/outfit/looks.gd`, its test `stage/test/picker.tscn`.

## Nothing through the clothes

The moves were solved for Oscar's bare body, so clothes have to make room. `stage/outfit/give.gd` runs after each pose: it hands the arms and the sword to `wear.gdshader`, which presses the cloth in, and leans the head (at most 30 degrees) away from the fencer's own arms and sword. The app never sees that lean: `get_bone_global_pose` still gives the solved pose, so hits in Duel and Spar are judged as before.

Head and neck are never pressed (`firm` in `person.gd`): the skin of the head goes on into the mouth, and pressing turned the mouth lining out over the face in Ochs. The wrists are marked the same way by `make.py`, in the second UV set.

    zsh check/run.sh man-a kit      # every move and cut

With the mask, 146 of 436 motions went more than 20 mm into its cage; with the lean it is 26, each for a moment, worst 79 mm (Tag-Schluessel), most of them in or out of Zornhut, where the arms go over the head. Those need the move solved again around a head as large as the mask. The numbers for cloth only say how far it must yield: once it has, the nearest point on folded cloth misleads, so look at pictures instead (`JOBS` with `"move"` and `"frame"` in `people.sh`).
