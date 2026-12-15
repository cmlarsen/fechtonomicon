# Lessons

What went wrong, why, and what now prevents it. Numbers are from the December 2026 work.

## Method
- **Solve, do not pose by eye.** Fitting a skeleton to landmarks gives a checkable error and lets one
  remark ("hilt half a head lower") become one changed number.
- **A flat picture says nothing about depth.** The first fits matched the plates perfectly from the front while the bodies bent toward or away from the viewer.
  Strong springs now keep trunk, head and feet in the fencing plane, with balance between the feet. Always look at the top view in `overlay.png` and at the side renders.
- **Match angles more than positions.** Woodcut bodies are shorter than Oscar, so position-only fits curled the spine to copy the artist's short trunk.
  Limb directions (`DIRS`) carry more weight than absolute points, and the spine is stiff.
- **Blades foreshorten.** A long sword drawn short is usually the artist's proportion or lack of room, not a point aimed at you. Low tip weight (`tipw`) with
  a strong depth spring on the tip (`tw`) stops the solver from swinging blades at the viewer. Fiore needed this most.
- **The crossguard shows the blade's roll.** Without its drawn direction the edge is arbitrary and the wrists come out wrong.
- **Two men must be solved together.** Placed one after the other, blades missed their binds and hits fell short. `solvepairs.py` refits both men plus distance
  and turn. The price: in several plays the men stand about 20-40 cm closer than drawn, so that a real-length blade reaches what the drawn one reaches.
- **The fit has several local minima** (elbow up or down), so each pose gets 16 seeded starts, 32 when the half-sword grip direction is undecided.

## Hands
- Each finger has three bones plus a three-joint thumb, and the curl is fitted to the handle for that hand's tilt (`wrap()`, cached in `grips.json`).
- First version: fingers apart like prongs, thumbs arching off the grip. Both the user and the judge noticed. `CONTACT` now measures the skin-to-grip gap per finger.
- Comparing enlarged plate hands with enlarged render hands exposed wrong left hands in Alber, Wechsel and Nebenhut that nobody had seen at normal size.
- Forcing the right hand side can flip an elbow to another solution. Weight the arm's landmarks (`armL`, `aw`) at the same time.
- Half-sword: the grip is fitted to a thin rod instead of a flat blade, so finger joints stand up to 8.5 mm off it. Known and not solved. The fix would be a
  contact fit against the real blade section (25 x 5 mm).

## Rig and Blender
- **Fully straight arms are singular for IK** (26 mm error). `EXT` limits reach to .985 in the newer sets. The first eight and `meyer2` use .995: do not unify it,
  it would move approved poses.
- Duplicating the rig for the second man left him in pieces until `parent_type`, `parent_bone` and `matrix_parent_inverse` were copied for each part.
- `build.py` writes its file from scratch. Anything posed by hand in it is lost on the next build; save under another name.
- Solver and Blender share `body.py`. Change a dimension there and every pose must be solved and built again.
- Elements named `Oscar ... core`, wrists and ankles are dark joint balls and are excluded from overlap checks.

## Checks that lie
- The skeleton fitting well does not mean the mesh is clear: the Donna blade first ran through the throat, and later the crossguard sat 41 mm inside the chest,
  in renders that looked fine from the front. `guardclear` and `over` came from these two.
- Depth values against open shells (`yoke`) can be nonsense (144 mm, 859 mm). Do not dismiss the line, though: look at the other parts it names.
- A judge's score is for the version it saw. Keep track of what changed since.
- Judges get left and right and lead feet wrong too. The first judge called Langort's left lead "correct" and took it back when pointed to the doublet buttons.

## Sources
- `meyer/research/CATALOGUE.md` and the Fiore one carry the evidence. Plate letters vary between copies of the 1570 book: identify plates by picture.
- Meyer names twelve secondary cuts but ties few of them to a figure. Fiore's blow pages show a standing man with swords drawn over him, not a strike.
- The Nebenhut picture supplied by the user is not in any Meyer source checked. Meyer describes that guard only in words.
- The Pisani Dossi drawings are known from a retouched 1902 facsimile. Prefer the Getty manuscript.
- Getty images are CC0. Terms for Morgan and Paris were not readable; check before use.

## Process
- The long final render was started once before the judge had reported, and had to be run again. Judge on fast renders, freeze the poses, then render.
- `make_qa.py` skips poses without renders, so the page can be reviewed while rendering continues. Read its "missing" list at the end.
- Extra grip close-ups (`grips`) add four renders per pose and are rarely needed.
- Scratch directories vanish. The saved period texts and the measuring tool only survived because they were copied here.

## Known weak spots
| Pose | What |
|---|---|
| Pflug, Alber | head a little upright; hilt a little low |
| Langort | lead foot undecided between plate and text |
| F_DonnaContraDente | left elbow a little higher than drawn |
| F_Sagittaria | body less side-on than drawn |
| F_Finestra | blade rises a little, Fiore draws it level |
| Half-sword set | finger gaps, see above |
| FP_FaceThrust | point 2 cm inside the throat, blade grazing the player's grip by 3 mm |
| FP_VillanoThrust | point lands a little short; player's point close to his own back foot |
| FP_CutBehind_A | rig 10 mm off the solved forearm |
| MA_Windthauw, MA_Zwerch, FP_VillanoCover, FP_LegSlip | men closer than drawn |
