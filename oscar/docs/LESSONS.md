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
- Each finger has three bones plus a three-joint thumb, and the curl is fitted to the handle for that hand's tilt (old hand, replaced on 15 December 2026).
- First version: fingers apart like prongs, thumbs arching off the grip. Both the user and the judge noticed. `CONTACT` now measures the skin-to-grip gap per finger.
- Comparing enlarged plate hands with enlarged render hands exposed wrong left hands in Alber, Wechsel and Nebenhut that nobody had seen at normal size.
- Forcing the right hand side can flip an elbow to another solution. Weight the arm's landmarks (`armL`, `aw`) at the same time.
- Half-sword: the grip is fitted to a thin rod instead of a flat blade, so finger joints stand up to 8.5 mm off it. Known and not solved. The fix would be a
  contact fit against the real blade section (25 x 5 mm).

- **The user's rules for hands** (review of 15 December 2026): handshake grip, not hammer grip; thumb toward the Schilt; left hand on the pommel; middle knuckles in line
  with the true edge; straight wrists. The first version broke them in most poses: knuckles up to 50 degrees off the edge, wrists bent 40 degrees. Print `phi`, `tau` and the wrist angles.
- (Old hand.) **Finger fits have a wrong second solution.** With the left hand tilted more than about 40 degrees along the handle (`tau`), the index folded flat into the palm under the thumb
  and the little finger into a V. The contact numbers looked fine; the user saw it in the Wechsel, and 17 poses had it. `FAR` in `wrap_()` (build.py) gives both their own start and limits.
  Look at each hand from four sides, and compare joint angles between neighbouring `tau` values in `grips.json`: a jump means a wrong solution. After changing `wrap_()` delete the affected keys there.
- The user prefers a small correction to a grip they call close over a new grip. Ask what is wrong with it before rebuilding it.
- A straight-wrist rule can flip a hand palm up (Donna sinistra). `fixL` stops that. In the Wechsel the plate really bends the left wrist, so the rule is off there.

## Feet
- Fiore draws the rear heel almost straight above the toes, toes toward the opponent. The old foot had no joint there, so every rear foot lay flat and turned out, and the hips with it.
- Two feet on one line, or crossed, do not show from the front. Print the sideways distance: the first Dente mezano had the feet 63 cm crossed.

## Two men
- **Where the blades cross is not enough: read off who is in front, and whether it is a blade at all.** Windthauw and Zwerch out of the circle cross an *arm*. The first version tied the blades
  together, or tied nothing. Enlarge each crossing in the plate before writing `MEET`.
- A cut to the head comes down edge first on the crown. A distance to the middle of the head alone lets the flat lie on the temple.

## Rig and Blender
- **Fully straight arms are singular for IK** (26 mm error). `EXT` limits reach to .985 in the newer sets. The first eight and `meyer2` use .995: do not unify it,
  it would move approved poses.
- Duplicating the rig for the second man left him in pieces until `parent_type`, `parent_bone` and `matrix_parent_inverse` were copied for each part.
- `build.py` writes its file from scratch. Anything posed by hand in it is lost on the next build; save under another name.
- Solver and Blender share `body.py`. Change a dimension there and every pose must be solved and built again.
- Elements named `Oscar ... core`, wrists and ankles are dark joint balls and are excluded from overlap checks.

## The pose editor
- **The parameters are the editor.** A pose is 45 numbers with fixed bone lengths, so the page moves those and not the mesh: nothing can stretch, and the result goes back into the pipeline as if it had been solved.
- **Nearly every part is rigid.** Comparing the light meshes of 74 figures gives the bone of every part without opening Blender. The page then differs from Blender by 0.5 mm as a rule; the 4-8 mm at a few forearms and shins is Blender's IK missing the solver's joint (`CHECK`), not the page.
- **Work from the start of the drag, not from the last frame,** else every correction at a limit adds up and the pose creeps.
- **Left or right Ochs is not a mirror image.** Mirroring gives a left-handed fencer. For the other side the body and sword mirror, the hands keep their places on the sword and the arms must be solved again. Half-sword guards have no such other side: the hilt would move 14 to 30 cm.
- Mirroring a half-sword grip keeps its `flip`; rotation vectors mirror as (x, -y, -z), the blade roll has to be worked out again from the edge.
- An overlap list is only useful against the same list of the original. The first eight had none on record (now `sets/first8.hits.log`), and without his name in the call the second man's hands are not pressed on (5 mm at the pommel).
- `TransformControls` of three.js r128 draws its arrows along the object even in world space. The page gives the proxy a straight rotation when moving.

## Checks that lie
- The skeleton fitting well does not mean the mesh is clear: the Donna blade first ran through the throat, and later the crossguard sat 41 mm inside the chest,
  in renders that looked fine from the front. `guardclear` and `over` came from these two.
- Depth values against open shells (`yoke`) can be nonsense (144 mm, 859 mm). Do not dismiss the line, though: look at the other parts it names.
- A judge's score is for the version it saw. Keep track of what changed since.
- Judges get left and right and lead feet wrong too. The first judge called Langort's left lead "correct" and took it back when pointed to the doublet buttons.

- After new grips or arm rules run the overlap check before the long render. It found the pommel 37 mm inside a forearm in an Alber that looked right in all five views.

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

## Small background pairs and crossed hands (16 December 2026)
- Crossed hands need a side-on chest, the sword turned toward the viewer and `xarms`. Without these the left forearm stays outside the right one and the picture reads as an open grip.
- A meeting point measured with clipped ends gives the solver no slope at the end of a blade: the opponent's blade sat in the striker's hand until `line2` let the crossing run past it.
- **A short drawn blade is the artist's short blade.** Winden was first solved by letting both blades run away from the viewer, so that the crossing fell where drawn. That pulled both of the winder's hands toward the viewer and straightened his arms, and the user rejected the arms. Fit the arms first (hand at the brow, the far elbow beside the head: see where the sleeve comes out), then let the blade run on past the head (`BEYOND`, `FARSIDE`) and the men stand a little wider (`WIDER`).
- **A bind at the hilt needs the crossguard.** In Krumphau it was not enough that the blades met: the user wants the opponent's blade caught between crossguard and blade, and pushed off the body (`CORNER`, `AWAY`). Always look at plays from `_a` and `_b`: the plate view hid a blade lying on a chest.
- The feder is wide at the base: where blades meet near a hilt, set the axes 26-32 mm apart, not 6-13.
- Judged by a separate agent on 16 December 2026 before the final render. Departures left: Fehler, crossguard flatter than drawn and the right hand closed; Kurzhau, opponent's sword about 10 degrees too steep; Unterhau, men 30 cm closer than drawn.
- Feet and arms hidden in a small pair are inferred. Say which, on the page.

- **Right from the front, falling over from the side.** The user turned the 3D view (17 December 2026) and found many men off balance sideways. Cause: the feet's depth came from the few pixels one ankle is drawn lower than the other, divided by sin 10 degrees, so every drawing error grew sixfold (feet up to 78 cm apart in depth, seven men with crossed feet, the mass up to 26 cm beside the foot line). The checks looked from 38 degrees and hid it. Depth of the feet is now set by balance (`feet.py`), and the view along the fencing line is part of the check.
- **Feet brought in make a man sit.** The pelvis had been fitted low to reach feet that were too far apart. Moving the feet alone bent the rear knee of Serpentino to 108 degrees. `feet.py` therefore lets the whole man rise, in a play both men by the same height so that no contact changes.

## Known weak spots
| Pose | What |
|---|---|
| Pflug | head a little upright |
| Langort | lead foot undecided between plate and text |
| F_SerpentinoSoprano | stance a little wider than drawn |
| F_Sagittaria | the drawn arm lies along the blade, which a closed hand cannot do: the sword stands farther in front of the chest than drawn and the crossguard is tilted about 50 degrees |
| F_CodaLonga | rear knee more bent than drawn |
| FP_VillanoThrust | the attacker's hands reach 6 cm less far than drawn: the drawn reach overstretches the right arm |
| MA_Zwerch | men closer than drawn, because the drawn blade is longer than the feder: the blades cross at .24 of A's blade, drawn .52. The edge is not named in the text; long edge, as for a cut to his right side |
| MA_HangingCatch | right elbow 7 cm inside the drawn one |
| Zornhut | blade points more away from the viewer than drawn (66 cm seen, 91 drawn) |
| Einhorn | pommel behind the crown instead of beside it: the drawn handle is longer than the feder's |
| MA_Windthauw, MA_PrellhauwDouble, FP_VillanoCover | men 20-30 cm closer than drawn |

- **Loose grip = wrong hand, not wrong angles.** Fitting capsule fingers round a handle left the palm up to 4 mm and the thumb side 7 to 12 mm off it. A real hand mesh, fitted on its skin with the palm, web, heel and ball of the thumb as contact zones, closed it (palm 0 to 0.8 mm). Take an existing CC0 asset before modelling anatomy by hand. Cross-sections along the handle show the gaps that renders hide.
- **A finger bends more than 180 degrees in all.** Dual-quaternion signs must be aligned bone by bone along the chain, not against the hand; otherwise the fingertip tears.
- **Change the hands, hold the body.** The new grips moved the sword in the hand by up to 2 cm. With a light spring from every joint to its old place (`hold`) no body joint moved more than 5 cm and the approved stances stayed. Without it the solver would have been free to find another pose.
- **A solver can stop on the spot.** MA_Zwerch came back unchanged with an arm 17 mm too short, at the same cost, after the full number of steps. Three slightly shifted starts freed it (cost 49.7 to 34.6). If nothing at all moved, distrust it.
- **The grip decides the roll of the blade.** Zwerch out of the circle had its crossguard upright although the picture draws it slanting. With the thumb on the flat it fell into the drawn direction by itself.
- Straight wrists can cost more than they give: in Donna destra they pushed the hilt 2 cm into the shoulder, so the right wrist stays bent there.
- **A good outline can hide a broken arm.** The first Nebenhut matched every point of the plate, and was still impossible: the right arm was wound the wrong way (elbow in front of the arm, shoulder turned 72 degrees, 14 possible), the hips were 9 cm too low, the back crooked. Our reviews looked at outlines, hands and overlaps, so it passed; the user saw it on the turned model. Test every still pose with the joint limits of `motion/human.py` (`shoulder_turn` first) and look at it from the side and from behind. `elback`, `square` and a smaller scale `s` repaired it.
- **The same test on all 75 still men (25 December 2026): 38 failed, 13 of them with a wound arm.** All repaired with `repair.py` (arms, trunk, legs, sword and both men together, inside the joint limits) including Schrankhut and Schluessel, which the user had posed by hand: they chose the repaired versions, and their own lie in `edits/replaced/`.
- **Clean numbers are not yet the right pose.** After the repair every joint was possible, and a look beside each plate still found long edges the wrong way up (MA_Schielhauw_B, MA_Windthauw_B), an elbow measured in mid-sleeve (Zornhut), flat rear feet that are drawn on the ball, a blade behind an arm instead of in front of it (FP_VillanoThrust). Run `motion/still.py` first, then look at plate and render side by side: forearms first, then which side of each hand shows, then the edge.
- **Judges who look at pictures do not see an overturned shoulder.** Three fresh agents saw 55 repaired poses and 6 known bad ones, unmarked, from four sides (every row went to two of them). They called no repaired pose impossible. Of the bad ones all who saw the reversed knee and the old Nebenhut found them, one of two doubted the falling man, and nobody found the three shoulders turned 80 to 126 degrees, 14 possible. Only the joint check finds those: use both.
- **On macOS worker processes start fresh.** Settings read in `__main__` never reach them: `repair.py` solved half-sword poses with the wrong turn of the left hand until `flips.json` was read at the top of the file.
- **Name the target after the text, not after the drawing.** The thrust to the face was aimed at the middle of the neck, because the drawn blade vanishes there, and stood 2 cm inside the throat. Fiore writes face: `facef` in `solvepairs.py`.
- **A photo taken from above makes the man crouch.** The camera here is level. In Nebenhut2 the fit sank the hips 14 cm; `hipz` sets their height from the man's build.
- **A mirrored sword is not yet the other guard.** The first left Pflug and Eisenport mirrored the plate: the arms were possible, but the hilt stood 26 and 19 cm to the right of the left knee, because the drawn hilts already stand inside the knee. Every check passed; a judge with the text in hand found it. Place the sword by the words (`PLACE`), then let the arms follow. **Corrected on 26 December 2026:** for the Pflug even that was wrong. Meyer's words belong to the side he describes; used for the other foot they put the hilt over the left thigh. The right Pflug now follows a photo the user sent (hilt at the right hip, hands crossed). For the other side look at how people fence it today before trusting a sentence about the first side.
- **The other side needs another turn of the chest.** For a right-handed man the right arm has to reach across. With the mirrored chest the left Ochs pointed 24 to 33 degrees past the opponent; with the chest turned 45 degrees to him the point comes to his face.
- **"His left" depends on where the chest looks.** In Zornhut, Ochs and Schluessel the chest is turned a quarter away from the opponent. "Left of the line to the opponent" is then in front of the chest, and the left shoulder is behind him. The first text-based left Zornhut lay behind his right shoulder for that reason, with the wrong arm across; no body check objected. Write a place on the body in the frame of the chest, then turn it into (towards the opponent, to his left, up).
- **Blind judges with planted faults work for single poses.** Three fresh agents saw the poses unnamed, from four sides, with head, knee and elbow faults planted among them. The first two found all five, the third found the elbow and only doubted the head turned too far. None called a good pose impossible; what they called strained was also what the judge with the text faulted.

- **A pose inside all joint limits can still be one that nobody would take.** In the overhead Tag and both Ochs the solver laid an upper arm across the chest, under the chin; the checks passed and a fresh judge saw it. Ask for the elbow: `elhi` (not far below the hand), `elow` (not far above the shoulder), `elback` (behind the arm).
- **When a hilt will not come to its place, turn the chest first.** Pulling harder at the sword broke the shoulders in the right Ochs. Turning the chest 20 degrees brought it there with no fault.
- **Head upright, hands clear of the face (the user, 27 December 2026).** The plate of the right Ochs hides the head behind the arms, and the solver had rolled it aside and laid the right wrist against it. `upright` in a guard keeps the head level whatever the trunk does; `bare` keeps arms and hands out of the opponent's view of the face; `crook` bends an elbow. `meyer/heads.py` lists all guards.
