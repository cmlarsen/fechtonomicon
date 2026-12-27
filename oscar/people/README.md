# People on Oscar's skeleton

`make.py` makes a man or woman with MakeHuman (MPFB in Blender), dresses them and fits them to Oscar's joints, so every solved move works unchanged. The hands stay Oscar's. `people.json` says who they are: body, face, skin, hair, eyes, outfit. `joints.json` is Oscar's rest pose, written by `joints.gd`.

    W=~/Library/Caches/oscar-motion/makehuman; export BLENDER_USER_RESOURCES=$W/bl      # a Blender profile of its own
    blender -b --online-mode --command extension sync; blender -b --online-mode --command extension install --enable mpfb
    # unpack makehuman_system_assets, suits02 and hair01 from static.makehumancommunity.org/assets/assetpacks.html into $W/data
    blender -b -P make.py -- man-a ../../stage/people/man-a.glb
    zsh ../../stage/test/people.sh man-a      # pictures in stage/build/people; one person a run, runs may go side by side

Only CC0: `make.py` stops at any piece whose own file does not say so. The pack's label is not enough (rehmanpolanski_hair_bun_brown is in a CC0 pack and says AGPL3).
Used: Viking tunic, pants and boots by RehmanPolanski; everything else from the MakeHuman system assets.
The models stay out of git.

## Clothes made here

`sewn.py` cuts plunderhosen with braces, a shirt, stockings, a quilted fencing jacket and a fencing mask with bib around each person's own measurements; `dress.py` gives them cloth and binds them. The outfits are lists in `people.json` (`plunder`, `jacket`, `fencer`, `norse`), the colours are there too. Under sewn clothes only head, neck and wrists are kept of the body. Modelled after product photos, without the makers' marks.

    zsh try.sh fencer man-a woman-a      # builds stage/people/man-a-fencer.glb and so on, and takes pictures

In the app `Person.wear(figure, skeleton, "man-a-fencer")` dresses a fencer, `"oscar-fencer"` puts man-a's clothes on Oscar, `""` gives plain Oscar back.
