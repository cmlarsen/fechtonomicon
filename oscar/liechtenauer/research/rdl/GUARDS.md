# RDL guards and positions: Ringeck, Pseudo-Peter von Danzig, Lew

Research of 26 December 2026. Nothing here has been posed yet.

**R** = Sigmund ain Ringeck. **D** = Pseudo-Peter von Danzig. **L** = Lew. Unless another manuscript is named: R = Dresden, Mscr. Dresd. C 487; D = Rome, Cod. 44 A 8 (1452); L = Augsburg, Cod. I.6.4º.3 (1460s). R was also read in Glasgow, E.1939.65.341 (1508), and in the Salzburg and Rostock copies where they have the passage. L was compared with the Salzburg and Rostock copies and with Mair's Dresden and Vienna copies. Folio marks like 34v.1 are Wiktenauer's (folio and paragraph). Meyer = 1570, book I.

**Right** = the sword is on the right side of the body. The glosses use the word the same way: *neben deiner rechten seitten*, with the left foot forward.

**Said** = words of the text. **Seen** = a picture, by its number in `../CATALOGUE.md`; I did not open the pictures again. **Inferred** = my reading, or a modern one that is named. German quotes stand in double angle marks, as transcribed on Wiktenauer; line breaks are joined. English is mine.

**Our pose** = the current numbers in `oscar/meyer/poses.json` and `sets/*/poses.json`. `Pflug_other` and the like are the names used there for the side Meyer did not draw. Vectors are (towards the opponent, to his own left, up), as in `PLACE` in `oscar/meyer/set_other.py`; places are metres from the hips, heights from the floor. **Every suggested number is a starting value for the solver. None has been tested on the joints.**

## 1. Summary

| Position | Verdict | Difference from Meyer in one line | Evidence |
|---|---|---|---|
| **Ochs**, right and left | SMALL CHANGE (probable) | Same feet, hilt and target. RDL turns the sword: thumb underneath, edges to the sides. Point hangs at the face. | D 25v.2-3, L 28r.2-3, R 34r.2 |
| **Pflug, right** | SAME POSE as our right Pflug (`Pflug_other`) (probable) | Left foot forward, pommel at the right hip, hands crossed, short edge up. Meyer's own words for the right Pflug put the right foot forward. | D 25v.4, L 28v.2, R 34r |
| **Pflug, left** | NEW POSE NEEDED: arms and sword; feet stay (certain for the text, uncertain for the arms) | Pommel at the left hip, not by the front knee, and the **long** edge up. | D 25v.5, L 28v.3; R does not describe it |
| **Alber**, R and D | SAME POSE as our Alber with the right foot forward (`Alber_other`); stretch the left arm (certain) | R and D: right foot forward. Meyer: left. | R 34r.4, D 26r.2 |
| **Alber**, L | SAME AS MEYER (certain) | L has the left foot forward, like Meyer. | L 29r.2 |
| **Vom Tag, at the right shoulder** | NEW POSE NEEDED (certain) | Meyer has no Tag at the shoulder; his shoulder guard is the Zornhut with the blade hanging behind. | R 34v.2, D 26r.3; L does not have it in the guard list |
| **Vom Tag, overhead** | SMALL CHANGE (probable) | Arms stretched, long edge forward, point only a little back. Our blade lies too flat. | R 34v.2, D 26r.3, L 29r.3 |
| **Langort** | SAME AS MEYER'S TEXT: use the one with the left foot forward (`Langort_other`) (certain) | None in the words. Our drawn one follows Meyer's plate, which has the right foot forward. | R 47v.5, D 36v.3, L 50r.3 |
| **Sprechfenster** | SAME POSE as Langort, with a second man in the bind (certain) | Not Meyer's Brechfenster, which is over the head. | R 47r.1, D 36v.2-3, L 49r.2-50r.3 |
| **Upper Hengen**, both sides | SAME POSE as the RDL Ochs (certain for D and L) | Meyer's Hangetort is a guard of its own, right foot forward. | D 37v.1, L 51v |
| **Lower Hengen**, both sides | SAME POSE as the RDL Pflug (certain) | Meyer has no guard under this name. | D 36r.1, L 48r.1, R Glasgow 20r.2 |
| **Schrankhut, right** | NEW POSE NEEDED; start from our right Wechsel (`Wechsel_other`), not from our Schrankhut (certain for the text) | Point on the ground **beside** the right side, long edge up, hands not yet crossed. Meyer: before you, hands crossed. | D 17r.2, L 14r.2 |
| **Schrankhut, left** | NEW POSE NEEDED; start from our left Wechsel (`Wechsel`) (certain for the text) | Right foot forward, beside the left side, hands crossed, short edge up. | D 17r.3, L 14v.1 |
| **Krone** | NEW POSE NEEDED, as a parry, not a guard (certain) | Point and one end of the cross both up, hilt high. Meyer: cross held crosswise over the head. | D 25r.2, L 27r.2, R 33r.3-33v.1 |
| **Nebenhut** | NO RDL LONGSWORD GUARD on foot (certain) | Only on horseback in D and L, and in anonymous plays bound after Ringeck. | section 3.9 |
| **Wechsel** | NO RDL GUARD (certain) | One line in the Salzburg copy of R lets you lie "in the Wechselhau". | section 3.10 |
| **Eisenport** | NO RDL GUARD (certain) | The Glasgow copy of the anonymous plays says "Eysenen pfort" where Dresden says "Nebenhut". | section 3.11 |
| **Zornhut, Schluessel, Einhorn, Hangetort** | NOT IN RDL (certain) | Words not found in the period German on the R, D, L and verse pages. | section 3.12 |

**The three things that matter most**

1. **Feet.** The foot is swapped against Meyer's words in two guards only: Pflug (R, D and L on the right, D and L on the left), and Alber (R and D, not L). Ochs, Tag and Langort have the same foot. So only the Alber of R and D is a mirrored Meyer figure. The Pflug is not: the hilt also moves from the front knee to the rear hip. By the app's rule (side = where the sword is) our two Pflug poses already have the RDL feet.
2. **Edges.** D and L say which edge is up in Pflug and Schrankhut, and it changes with the side. A mirrored pose is therefore wrong. Right Pflug short edge up, left Pflug long edge up. Right Schrankhut long edge up, left Schrankhut short edge up.
3. **R, D and L are not one text.** They differ on Alber (foot), Tag (one form or two), Pflug (hip or knee) and Ochs (thumb or edge). A card marked only "Liechtenauer" hides this. The verse itself only names the four guards: «Vier leger allain Da von halt vnd fleuch dye gemain Ochs pflueg alber vom tag sey dir nicht unmär» (verse, Rome 5r.2): "Four stances only, hold to them and shun the common ones; Ochs, Pflug, Alber, vom Tag be not unwelcome to you."

## 2. What holds for all guards

| Question | Answer | Basis |
|---|---|---|
| Only four guards? | R: hold no other stance than the four: «Ist das dü võ kaine\~ leger nicht halte\~ solt / denn alain võ den viere\~» (R 34r.1). D calls them the four «da du aus fechten solt» (D 25v.1), and then calls the Langort a guard too: «das ist auch ein hu°t» (D 36r.2). D and L also use the Schrankhut. | Said |
| Which hand at the cross | Never said in a guard. The plays show it: «stos mit der lincken hant dein swertz knopff vnder deinen rechten arm\~» (D 16r.2; the same in R 24r.2 and L 12v.1), "push your pommel with the left hand under your right arm". So right hand at the cross, left at the pommel, on both sides of the body. | Inferred, certain |
| Left-hander | D 11r.3 and L 4r.2 tell him to make the first cut from his left. No gloss describes his guards. Mirror everything, edges included. | Inferred, probable |
| Foot spacing, knees, weight, lean of the body | **No gloss says anything about these in any guard.** D says only, about cuts that are followed by a step, that the body comes into balance: «So gibt sich dein leib do mit recht in die wag» (D 10v.1). | Said (that one line) |
| How long to stay | Do not stand and wait for his cuts (D 10v.2, R 13r.2, L 2v.1). Meyer says much the same (I.10r.2). | Said |
| Which side to begin from | A right-hander makes the first cut from the right (R 14r.2, D 11r.3, L 3v.2). In R, D and L most plays begin with the left foot forward and the sword at the right shoulder or on the right side. | Said |
| What the guards are for | **D and L set up the thrust.** Lie in Ochs or Pflug, and shoot the Langort in while he lifts or draws back his sword (D 27r.2, L 31v.1). Meyer says that thrusting with the sword has been given up among the Germans: «das stechen mit dem Schwerdt bey uns Teutschen auffgehaben» (I.8r.3). Yet his Ochs and Pflug still point at the face. | Said |

**The four breakers.** All three glosses agree (R 35r.2-5, D 26r.5-26v.3, L 29v.2-30r.3).

| Guard | Broken by | How the gloss has the man stand who breaks it |
|---|---|---|
| Ochs | Krumphau | D and L: against the **left** Ochs, from the right shoulder, left foot forward (D 16v.4-17r.1, L 13v). R names no side (R 35r.2). A second way in D and L: feign the Krumphau, change through below, thrust to the other side (D 18r.1, L 15v). |
| Vom Tag | Zwerchhau | Against the overhead form in D and L (D 18v.2-19r.1, L 16v.2). |
| Pflug | Schielhau | As he means to thrust from below (R 31v.1, D 23v.3, L 23r.2). |
| Alber | Scheitelhau | D: from the right shoulder (25r.2). L: from the overhead Tag (27r.2). R: does not say (32v.2). |
| Langort | Schielhau, with a glance at the point | R 32r.2, D 24r.4-24v.1, L 24v.2. |

Every pose below assumes a right-hander.

## 3. The positions

### 3.1 Ochs, right and left

**German and English**

- R, Dresden 34r.2: «stand mit dem lincke\~ fu°ß vor vnd halt din schwert neben diner rechte\~ sytte\~ vir din haupt Vnd laß Im den ort gege\~ de\~ gesicht hange\~». Stand with the left foot forward and hold your sword beside your right side before your head, and let the point hang towards his face. R, Glasgow 9v.2 adds the hilt: «mit dem gehiltz vor dem ha[ubt]».
- D, Rome 25v.2: «Stee mit dem lincken fuess vor vñ halt dein swert neben deiner rechten seittñ mit dem gehültz vor dem haubt das dein dawmen vnder dem swert sey vnd heng ÿm den ort gegen dem gesicht». Left foot forward, sword beside your right side, hilt before the head, so that your thumb is under the sword, and hang the point towards his face.
- D, Rome 25v.3, left: «Stee mit dem rechten fuess vor vnd halt dein swert neben deiner lincken seitten mit dem gehultz vor dem haubt das dein dawmen vnden seÿ». Right foot forward, beside your left side, hilt before the head, thumb underneath.
- L, Augsburg 28r.2: «das die kurtz sneide gegen dir stee vnd halt Im den ort also gegen dem gesichte». So that the short edge stands towards you, and hold the point so against his face. (The copy writes the words about the hilt twice.)
- L, Augsburg 28r.3, left: «Stee mit dem rechten fus vor vnd halt dein swert zu deiner lincken seitten mit dem gehultz für das haubt das die lang sneiden gegen dir stee». Right foot forward, sword at your left side, hilt before the head, so that the long edge stands towards you.

| Value | R | D | L | Meyer 1570 | Basis |
|---|---|---|---|---|---|
| Lead foot | right Ochs: left; no left Ochs described | right: left foot; left: right foot | as D | the same (I.6v.1) | Said |
| Spacing, knees | not said | not said | not said | not said | open |
| Weight, lean | not said | not said | not said | not said | open |
| Side of the sword | right | right and left | right and left | right and left | Said |
| Hilt | before the head | before the head | before the head | **beside** the head, high | Said |
| Hands crossed | not said | not said | not said | not said | Seen: crossed over the head in #1 |
| Hand at the cross | not said | not said | not said | not said | Inferred: right (section 2) |
| Thumb | not said | under the sword, both sides | not said | not said | Said (D) |
| Blade line | point hangs to his face | point hangs to his face | point held to his face | front point stands to his face | Said |
| Edge | not said | not said | towards yourself: right side short edge, left side long edge | not said | Said (L) |
| Arms | not said | not said | not said | not said here; at the Hangetort he says that in the Ochs the arms are held straight up high (I.9r.1) | Said (Meyer) |
| Target | face | face | face | face | Said |

**The turn of the sword (Inferred, probable).** D gives the thumb, L gives the edge. Together they fit one position: the blade lies with its edges to the sides, and the thumb is on the flat underneath. Right side: short edge towards the head, long edge out to the right. Left side: long edge towards the head, short edge out to the left. L's winding play confirms it. From the right Ochs you wind left with the **short** edge on his sword, «aber Inn ochsen» ("into the Ochs again"), and back to the right with the **long** edge on it (L 52r.2). In both cases it is the outer edge that meets him. D agrees for the first winding (37v.2), but for the last one, back to the left, D writes long edge (38r.3) where L writes short (52v.2). The other possible reading, "towards yourself" meaning the lower edge of a blade with a hanging point, is weaker: on the left the thumb would then lie on top, against D.

**Pictures.** #1 (Kal, right): left foot forward, arms crossed; its blade is level, not hanging. #61 (Ringeck, Glasgow 9v): foot and hanging point agree, seen from behind. #90 (Danzig 1v): hilt above the brow, very small. #22 (Wilhalm): hilt at the mouth, lower than the others. Left: #27, right man (Mair). **Pose from #1, with the point lowered as in #61. Left side: #27.** None of the entries shows thumb or edge clearly.

**Purpose, breakers, what leaves from it.** The two Ochs are the two upper hangings and give four of the eight windings (D 37v.1-38r.3, L 51v-52v). From it: the winding thrust to the face, and setting the point on (D 27r.2, L 31v.1). D counts it among the "short" positions, to be answered by changing through with the long point (D 24r.3; so also L 23v.2). Broken by the Krumphau. Meyer sees it as the guard of the upper half of the man (I.6v.1) and lets everything done from it be done from the Zornhut too (I.7v.3).

**Modern readings.** Many teach the Ochs with the thumb on the flat and the cross almost level; others keep a normal grip with the long edge up. I read this only in search summaries. See the interpreters file.

**Verdict: SMALL CHANGE, probable.** Turn the sword and the forearms about its long axis by some 90 degrees. Our two Ochs poses have the long edge up. Wanted long edge: right (.10, -.99, 0), left (-.12, -.99, 0), thumb on the flat below. Also right: our blade points 33 degrees past the opponent's face to our left, after Meyer's plate; aim it at the face, about (.97, .10, -.20), and bring the hilt from beside the head to before it, at or above the brow. Our left Ochs already points right.

### 3.2 Pflug, right

**German and English**

- R, Dresden 34r (paragraph 3): «stand mit dem lincken fu°ß vor vnd halt din schwert gecru\~tzten hende\~ nebe\~ diner rechte\~ sytte\~ / ober dine\~ knÿe Also das Im der ort gegen dem gesicht ste». Left foot forward, hold your sword with crossed hands beside your right side, **over your knee**, so that the point stands towards his face. R, Glasgow 9v.3: «neben deiner rechten seÿtten ob dem knye».
- D, Rome 25v.4: «Stee mit dem lincken fuess vor vnd halt dein swert mit gekrautztñ henden mit dem knopff vnder sich neben deiner rechten seitten zu° der hüff das die kurtz schneid oben seÿ vnd der ort im stee gegen dem gesicht». Left foot forward, crossed hands, pommel down beside your right side **at the hip**, so that the short edge is up and the point stands towards his face.
- L, Augsburg 28v.2: «setze den lincken fus vor vnd halt dein swert mit gecreutzigten henden vnttersich zu deiner rechten seitten mit dem knopff neben deiner rechten hüfft das die kurtz sneid oben sej vnd der ort fürsich auf stee dem man gegen dem gesicht». As D; the point stands forward and up towards his face.

| Value | R | D | L | Meyer 1570 | Basis |
|---|---|---|---|---|---|
| Lead foot | left | left | left | **right** (I.6v.2) | Said |
| Spacing, knees | not said | not said | not said | not said | open |
| Weight, lean | not said | not said | not said | not said | open |
| Side of the sword | right | right | right | by the right knee, which is in front | Said |
| Place of the hands | over the knee (which knee is not said) | pommel down at the right hip | pommel beside the right hip, low | hilt beside the front knee | Said |
| Hands crossed | yes | yes | yes | not said | Said |
| Hand at the cross | not said | not said | not said | not said | Inferred: right |
| Thumb | not said | not said | not said | not said | open |
| Blade line | point to his face | point to his face | forward and **up** to his face | point to his face, as if thrusting from below | Said |
| Edge | not said | short edge up | short edge up | not said | Said |
| Arms | not said | not said | not said | not said | Seen: bent, #2 and #89 |
| Target | face | face | face | face | Said |

**Meyer's foot, settled.** Meyer: «Steh mit deinem Rechten fuß vor, halt deine Wehr mit dem Hefft neben deinem vorgesetzten Knie» (I.6v.2), "stand with your right foot forward, hold your weapon with the hilt beside your knee that is set forward". RDL: left foot forward, hilt at the **rear** hip. So the lead foot of the "right Pflug" is swapped, and the hilt goes from the front knee to the back hip. This is not a mirror image: a mirrored Meyer Pflug would have the hilt at the front left knee. In Ochs the feet are the same in both. Meyer's figure on plate B is filed in the app on the left side, because the hilt lies to the left of that knee.

**Pictures.** #2 (Ringeck, Glasgow 9v): foot, crossed hands and rising point agree with the text. #89 (Danzig 1v): the same, small. **Pose from #2.**

**Purpose, breakers, what leaves from it.** Lower hanging (D 36r.1, L 48r.1, R Glasgow 20r.2). Setting aside a thrust or a cut and thrusting with the right foot stepping in (R 40r, D 30r.2-30v.2, L 37v-38r.2). Setting the point on (D 27r.2, L 31v.1). Broken by the Schielhau. One difference in the glosses: against a cut to your upper left, D and L stand in the **right** Pflug (D 30v.2, L 38r.2), R in the **left** one: «In de\~ hu°t de pflu°gs võ dine\~ lincken sÿtten» (R 40v.2, and Glasgow 15r). Meyer says that both his Pflug are nothing else than a thrust from below (I.6v.2).

**Modern readings.** The hip version is the common one in modern clubs, also in some that present it as Meyer's (see the AHF reading on the app card).

**Verdict: SAME POSE as our right Pflug (`Pflug_other`), probable.** Measured: left foot forward; pommel 19 cm to the right, 12 cm in front and 2 cm above the hips; short edge up; blade rising 20 degrees. It was set after a photo and already is the RDL Pflug. It is Meyer's right Pflug that this pose does not show: label it so.

### 3.3 Pflug, left

**German and English**

- D, Rome 25v.5: «stee mit dem rechten fuess vor vnd halt dein swert neben deiner lincken seitten mit dem knopff vndersich zu° der hüff das die lang schneid oben seÿ vnd Im der ort ste gegen dem gesicht». Right foot forward, sword beside your left side with the pommel down at the hip, so that the **long** edge is up and the point stands towards his face.
- L, Augsburg 28v.3: «Setz den rechten fuß vor vnd halt dein swert neben deiner lincken seitten vnttersich zu deiner lincken hüfft das die lang sneid oben gewant sej vnd der ort übersich stee dem man ge= [29r.1] gen dem gesichte». As D; the long edge is turned up.
- R does not describe a left Pflug among the guards, but uses one (R 40v.2, above).

| Value | R | D | L | Meyer 1570 | Basis |
|---|---|---|---|---|---|
| Lead foot | not described | right | right | **left** (I.6v.2) | Said |
| Spacing, knees, weight, lean | - | not said | not said | not said | open |
| Side, place of the hands | - | left; pommel down at the hip | left; low at the left hip | left; hilt beside the front knee | Said |
| Hands crossed | - | not mentioned, though it is on the right | not mentioned, though it is on the right | not said | Inferred: not crossed, probable |
| Hand at the cross | - | not said | not said | not said | Inferred: right |
| Thumb | - | not said | not said | not said | open |
| Blade line, target | - | point to his face | point up to his face | point to his face | Said |
| Edge | - | **long** edge up | **long** edge up | not said | Said |
| Arms | - | not said | not said | not said | open |

**Pictures.** #57 (Kal 58r): right foot forward, pommel at the left hip, point up; agrees. The edge is not noted in the catalogue. #23 (Wilhalm): hilt at the rear knee and a level blade; does not fit as well. **Pose from #57.**

**Verdict: NEW POSE NEEDED for arms and sword.** Text certain, D and L agree. Feet and trunk of our left Pflug (`Pflug`) can stay. Bring the hilt back from 64 cm to about 40 cm in front of the hips, and turn the blade so that the long edge is up: our long edge is (.25, .73, -.64), wanted about (-.34, .02, .94). **Risk:** for a right-hander, palm and wrist must turn over almost fully. With a plain grip this may be impossible; with the thumb on the flat it is more likely. Try that first. If the joints refuse, accept the long edge up and to one side, and write that down as a compromise.

### 3.4 Alber

**German and English**

- R, Dresden 34r.4-34v.1: «stand mit deine\~ rechten fu°ß vor vnd halt din schwert mit vßgerechte\~ arme\~ võ dir mit de\~ ort vff die erde\~». Right foot forward, hold your sword with stretched arms before you with the point on the ground. Glasgow 10r.1 also has the right foot.
- D, Rome 26r.2: «Stee mit dem rechten füess vor vnd halt dein swert mit gerackten armen für dir mit dem ort auff der erd das die kurtz schneid oben gewäntt seÿ». The same, with the short edge turned up.
- L, Augsburg 29r.2: «Setz den lincken fus für vnd halt dein swert mit gestrackten armen vor dir mit dem ort auf der erden vnd das die kurtz sneid oben sein». **Left** foot forward; otherwise as D. The Salzburg (29v.2), Rostock (27r.2) and both Mair copies of L also have the left foot, so it is not a slip of one scribe.

| Value | R | D | L | Meyer 1570 | Basis |
|---|---|---|---|---|---|
| Lead foot | **right** | **right** | **left** | left (I.7v.2) | Said |
| Spacing, knees, weight, lean | not said | not said | not said | not said | open |
| Side of the sword | before you | before you | before you | before you, in front of the front foot | Said |
| Height of the hands | not said | not said | not said | not said | Seen: low, #60 |
| Hands crossed | not said | not said | not said | not said | Inferred: no |
| Hand at the cross, thumb | not said | not said | not said | not said | Inferred: right; thumb open |
| Blade line | point on the ground | point on the ground | point on the ground | point stretched out on the ground | Said |
| Edge | not said | short edge up | short edge up | short edge up, long edge down | Said |
| Arms | stretched | stretched | stretched | he stretches the sword out | Said |
| Target | none named | none named | none named | none named | Said |

**Pictures.** #60 (Ringeck, Glasgow 10r): right foot, long low arms; agrees with R and D; the point is cut off. #92 (Danzig 2r): right foot likely. #62, right man (Wilhalm): right foot, and the caption says it is also called Eisenport. #59 (Kal) and #93 (Mair, text): left foot, agree with L. #41 is a clear modern photo with the right foot. **R and D: pose from #60, point from #41. L: our Meyer Alber.**

**Purpose, breakers, what leaves from it.** If he falls on your sword before you can come up, stay below on his sword and lift hard with the short edge; if he presses down, sweep off and cut in above on the other side (D 34r.3-34v.1, L 44v.2-45r.1). If he falls on it near the hilt: up with the pommel over his sword and snap to the head (D 34v.2, L 45r.2). Nachreisen from below (D 28r.3-28v.1, L 34r.2). R has the play with the pommel, but from an under-cut and without naming the Alber (R 35v.2-36r.1). Broken by the Scheitelhau. Meyer calls the guard simple-minded, because no finished cut can come from it before a parry (I.7v.2). **No gloss says that, or explains the name.**

**Verdict.** R and D: **SAME POSE** as `Alber_other`, certain; its left elbow is at 66 degrees, so stretch that arm. L: **SAME AS MEYER**, `Alber`, certain. In the app's side rule the right foot in front falls on the "left" slot, although the sword is in the middle and no gloss gives the Alber a side. Meyer and L against R and D is one stance against its mirror. The left-foot card and the right-foot card must not both be called simply "Liechtenauer".

### 3.5 Vom Tag, at the right shoulder

**German and English**

- R, Dresden 34v.2: «stand mit lincke\~ fu°ß vor vnd halt din schwert an diner rechten achseln Oder halt es mit vßgerechte\~ arme\~ v\~be\~ din haup». Left foot forward and hold your sword at your right shoulder, or hold it with stretched arms over your head. Glasgow 10r.2 has both forms too.
- D, Rome 26r.3: «Stee mit dem lincken fueß vor vnd halt dein swert an deiner rechtñ achsel oder mit auff gerackten armen hoch über dem haubt vnd stee also in der hu°t». Left foot forward, sword at your right shoulder, or with arms stretched up high over the head, and stand so in the guard.
- L: only the overhead form is in the guard list (3.6). But L's plays also begin at the right shoulder, and for the Zwerchhau L says how the blade lies there: «halt dein swert mit der flech an deiner rechten achsel» (L 17r.1), "hold your sword with the flat at your right shoulder". For the Krumphau L calls the shoulder position a guard: «halt dein swert an der rechten achseln yn der hut» (L 13v).

| Value | R | D | L | Meyer 1570 | Basis |
|---|---|---|---|---|---|
| Lead foot | left | left | left (plays) | no such Tag; his Zornhut: left (I.7v.3) | Said |
| Spacing, knees, weight, lean | not said | not said | not said | not said | open |
| Side, place of the hands | at the right shoulder | at the right shoulder | at the right shoulder | Zornhut: on the right shoulder | Said |
| Hands crossed | not said | not said | not said | not said | Seen: no, #3 |
| Hand at the cross | not said | not said | not said | not said | Seen: right, #3, #91 |
| Thumb | not said | not said | not said | not said | open |
| Blade line | not said | not said | not said | Zornhut: hangs down behind | Seen: up and back over the shoulder, #3 |
| Edge | not said | not said | flat to the shoulder (Zwerchhau play only) | not said | Said (L); from that, long edge to the front: Inferred, probable |
| Arms | not said | not said | not said | not said | Seen: bent, pommel before the chest, #3 |
| Target | none named | none named | none named | none named | - |

**Pictures.** #3 (Ringeck, Glasgow 10r): agrees; the text beside it describes it. #91 (Danzig 2r): the same pose. #42, #43, #120 modern. **Pose from #3.**

**Purpose, breakers, what leaves from it.** The starting place of most cuts: Zornhau (R 19r.1: «von diner rechte\~ achslen»; D 13r.3 and L 7v.2 say only "from your right side"), Krumphau (D 17r.1, L 13v), Zwerchhau (D 19r.1, L 17r.1), Schielhau (D 23v.2, L 22v.2), Scheitelhau in D (25r.2). Nachreisen from the "hut vom tag" (D 27v.3, L 32v.2), without saying which form. Broken by the Zwerchhau.

**No left form.** All three describe only the right shoulder. D does let the other man cut «von seiner lincken achsal» (D 16r.3), "from his left shoulder", and speaks of standing with the right foot forward and cutting from the left (D 10r.3), so the place exists; no gloss calls it a guard. Roger Norling (HROARR, 2011) also found no left vom Tag described or drawn, and argues that there was no need for one.

**Verdict: NEW POSE NEEDED, certain.** Feet and trunk can come from our Tag or Zornhut. Hands: right hand just in front of the right shoulder, pommel before the chest. Start: cross (.02, -.20, 1.15), blade (-.45, -.05, .89), long edge (.89, 0, .45). It is not our Zornhut: there the point hangs behind the back.

### 3.6 Vom Tag, overhead

**German and English.** R and D: see 3.5. L, Augsburg 29r.3: «Setz den lincken fus für vnd halt dein swert mit ausgerackten armen hoch über dein haubt vnd wende die langen sneiden für vnd las den ort ein wenig zeruck hangen vnd stee also In der hutt». Left foot forward, hold your sword with stretched arms high over your head, turn the long edge forward, let the point hang back **a little**, and stand so in the guard.

| Value | R | D | L | Meyer 1570 | Basis |
|---|---|---|---|---|---|
| Lead foot | left | left | left | left (I.6v.3) | Said |
| Spacing, knees, weight, lean | not said | not said | not said | not said | open |
| Side | over the head | over the head | over the head | over the head | Said |
| Hands crossed, thumb | not said | not said | not said | not said | Seen: not crossed; thumb open |
| Hand at the cross | not said | not said | not said | not said | Inferred: right |
| Blade line | not said | not said | point a little back | point **straight up** | Said |
| Edge | not said | not said | long edge forward | not said | Said (L) |
| Arms | stretched | stretched up | stretched | not said | Said |
| Target | none | none | none | none | - |

**Pictures.** #28, right man (Mair) and #58 (Kal) show the overhead form, but both men have the **right** foot forward, against all the texts. #120 and #121 are modern photos. **Pose the arms from #28, the feet from the text.**

**Purpose.** This is the form that the Zwerchhau breaks in D and L (D 19r.1, L 16v.2), and from which L makes the Scheitelhau (27r.2).

**Verdict: SMALL CHANGE, probable.** Lift the blade: ours rises only about 22 degrees and points back and to the left. Wanted about 60 to 70 degrees, straight back: (-.35, 0, .94), long edge (.94, 0, .35). Open the elbows (now 104 and 117 degrees). The change also brings the pose nearer to Meyer's own words.

### 3.7 Langort and Sprechfenster

**German and English**

- R, Dresden 47v.5, headed «waß do haÿsset der lang ort»: «So secze dine\~ lincken fu°ß vor vnd halt Im den ort auß gerächten [123r.1] armen lang gegen dem gesicht oder der bru\~st». Before you come too close to him, set your left foot forward and hold the point long at him from stretched arms, against the face or the breast.
- D, Rome 36v.3: «So setz den lincken fues vor vnd halt Im den ort lanck aus den armen gegen dem gesicht oder der prust ee wenn dw Im an das [37r.1] swert pindest». The same, before you bind on his sword.
- L, Augsburg 50r.3: «So setz den lincken fus für vnd halt Im den ort langk aus den armen gegen dem gesicht oder der prust ee wann du Im an das swert pindest». As D.
- Sprechfenster in the bind, R 47r.1: «So belib starck auß gerechtenn armen mitt der lange\~ schniden am schwert mitt dem ort im vor dem gesichte vñ stand freÿlich vnd besich sin sach». Stay strong on the sword with stretched arms and the long edge, the point before his face, stand at ease and watch what he does.
- D, Rome 36v.2: «mit welichem haw du denn an ÿn kumpst es seÿ vnder oder ein ober haw So lass ÿm den ort albeg lanck mit dem haw ein schiessen zw dem gesicht oder der prust». With whatever cut you reach him, under or over, always let the point shoot in long with it to the face or breast. Then: «so pleib im starck mit der langen schneid auff dem swert». L 49r.2 the same.
- L, Augsburg 49v.2: «das sein zwo hut aus dem langen ortt eine am swert vnd die andern [50r.1] vor dem man». Two guards out of the Langort, one on the sword, one before the man; and yet in itself it is only one guard: «nit mee dann ein hut».

**How the glosses divide the names.** R keeps them apart: Sprechfenster = in the bind, Langort = before the bind. D and L call both Sprechfenster, and say that this guard **is** the Langort (D 36r.2, L 48v).

| Value | R | D | L | Meyer 1570, Langort | Basis |
|---|---|---|---|---|---|
| Lead foot, before the bind | left | left | left | left (I.7v.4); the plate shows the right | Said |
| Lead foot, in the bind | not said | not said | not said | - | Inferred: the foot that followed the cut, so the right after a cut from the right (D 10r.2) |
| Spacing, knees, weight, lean | not said | not said | not said | not said | open; "stand at ease" is said for the bind |
| Side | not said | not said | not said | before the face | Said |
| Height of the hands | not said | not said | not said | arms long before your face | Said (Meyer) |
| Hands crossed, thumb | not said | not said | not said | not said | open |
| Hand at the cross | not said | not said | not said | not said | Inferred: right |
| Blade line | point before his face | point to face or breast | point to face or breast | point to his face | Said |
| Edge | in the bind: long edge on his sword | in the bind: long edge | in the bind: long edge | not said | Said; before the bind nobody says |
| Arms | stretched | long | long | stretched long | Said |
| Target | face or breast | face or breast | face or breast | face | Said |

**Pictures.** Langort: #47, modern after Ringeck, left foot forward, agrees; #67 (Wilhalm 22r), period and sharp, foot not given. **Pose from #47, check the arms with #67.** Sprechfenster: #72 (Kal 70v), left foot forward, in the bind. **Pose from #72**; its blade points up and forward, so put the point to the face as the text says. #70 (Wilhalm) crosses the forearms before the chest; not in R, D or L. #94 (Mair) is the upright Brechfenster, another position.

**Purpose, breakers, what leaves from it.** «der ist die edelst vnd die pëst wer am swert» (D 36r.2), the noblest and best defence with the sword. If he cuts to the head: wind up into the Ochs and thrust. If he cuts at your sword: change through. If he runs in high: under-slice or wrestle (D 37r.1, L 50v; R 123r.1-4 in part). In the bind: follow if he leaves, bind after him if he goes round, Duplieren if he stays (D 36v.2). Broken by the Schielhau. **Against Meyer:** in RDL it is the place to stand, wait and thrust from. In Meyer it is the middle of every cut from above and the end of all binds (I.9v.2, I.41r.1). He says that the old masters called the Langort the Brechfenster (I.41r.1), and he also has another guard named Brechfenster, used only in the bind, with the sword over the head (I.42v.3-4).

**Modern readings.** Keith Farrell (2015, read only through another author's summary) also concludes that for Ringeck the Langort is unbound and the Sprechfenster bound.

**Verdict: SAME POSE, certain.** Use our Langort with the left foot forward (`Langort_other`). Its left elbow is at 119 degrees: open it more, all three say stretched arms. For the breast lower the point. The Sprechfenster needs no pose of its own, only the partner and long edge on his blade.

### 3.8 The hangings (Hengen) as positions

**German and English**

- D, Rome 37v.1: «der hengen sein vier der ochs oben von paiden seitten Das sind die oberñ zwaÿ hengen vnd der phlueg vnden von paiden seittñ Das sind die vnderñ zwaÿ hengen». There are four hangings: the Ochs above on both sides, the Pflug below on both sides.
- L, Augsburg 51v: «Die obern das ist der ochs Die vndern das ist der pflug zu beiden seitten». The same.
- R, Dresden 46r.3-46v, does not name guards. It describes an action at the sword: «So heng dinen schwert knopff gegen der erden vñ stich im von vnde\~ auff vß dem henge\~ zu° dem gesichte», "so hang your pommel towards the ground and thrust from below out of the hanging to his face". If he parries upward, stay on the sword, go up with him, and hang the point down to his face from above. The Glasgow copy of R (20r.2) adds: «die hengen von paidñ seÿttñ das ist der pflu\~g von paidñ seÿttñ».
- For the windings R speaks of four **binds**, two upper and two lower (R 124r.3), where D and L speak of four hangings.

| Value | R | D | L | Meyer 1570, Hangetort (I.9r.1) | Basis |
|---|---|---|---|---|---|
| Lead foot | not said | as Ochs and Pflug | as Ochs and Pflug | right | Said |
| Spacing, knees, weight, lean | not said | not said | not said | not said | open |
| Hands | below: pommel to the ground; above: arms well up | as Ochs and Pflug | as Ochs and Pflug | arms stretched before the face | Said |
| Crossed, hand at the cross, thumb | not said | as Ochs and Pflug | as Ochs and Pflug | not said | - |
| Blade line | below: point up to the face; above: point down to the face | as Ochs and Pflug | as Ochs and Pflug | blade hangs somewhat **to the ground** | Said |
| Edge | left bind: short edge on his sword; right bind: long edge (R 124v.1-2) | as Ochs and Pflug | as Ochs and Pflug | not said | Said |
| Target | face | face | face | none named | Said |

**Pictures.** #34 (Mair, "oberes Hengen"): point down, right foot forward; nearer to Meyer's Hangetort. #68 (Wilhalm): hilt at the brow, blade level. **Use the Ochs and Pflug pictures.**

**Verdict: NO OWN POSE, certain for D and L.** Hanging means that the point (above) or the pommel (below) hangs. It is not Meyer's Hangetort. The nearest Meyer figure is his Ochs, and he himself calls the Hangetort almost like the Ochs.

### 3.9 Schrankhut

**German and English**

- D, Rome 17r.2, right: «So ste mit dem lincken fuess vor vnd halt dein swert mit dem ort neben deiner rechten seitten auff der erden das die lang schneid oben seÿ vnd gib dich plöß mit der lincken seitten». Stand with the left foot forward and hold your sword with the point beside your right side on the ground, so that the long edge is up, and give yourself open on the left.
- D, Rome 17r.3-17v.1, left: «So stee mit dem rechten fuëß vor vnd [17v.1] halt dein swert neben deiner lincken seÿtten auff der erden mit gekräutzten henden das die kurtz schneid oben seÿ vnd gib dich plos mit der rechten seÿtten». Right foot forward, sword beside your left side on the ground with **crossed hands**, so that the short edge is up, and give yourself open on the right.
- L, Augsburg 14r.2 and 14v.1: the same on both sides. L on the left also names the point: «mit dem ort neben deiner lincken seitten auf der erden mit gecreutzigten henden das die kurtz sneiden am swertt oben sein».
- **R does not describe the position in the gloss.** In R it is where a Krumphau **ends**: «so schrÿt mitt dem rechten fu°ß vff sÿn lincke sÿten v\~ber sin schwert / mit dem ort [25v.1] vff die erden In die schranckhüte» (R 25r.2-25v.1), "step with the right foot to his left side over his sword, with the point on the ground, into the Schrankhut". It adds that this is done on both sides.
- Not R, but bound after him: the anonymous plays, Dresden 51v.2: «So stand mitt dem lincken fu°ß für vñ leg dz schwert mitt dem ort vff die erde zu° diner rechte\~ sÿtten vñ dz die lang schnid oben sÿ». They continue for the left side: «vñ võ der lincken sÿtten die kurcz schnid vnden» (Dresden, short edge **below**); Glasgow 23v.1 has «vnd von de rlincken seyttñ die kurtz schneid / vnd der recht fu\~ß vor», the short edge (up, by the sense), right foot forward. Dresden stands alone against Glasgow, D and L: probably a slip.

| Value | R | D | L | Meyer 1570 (I.8r.5) | Basis |
|---|---|---|---|---|---|
| Lead foot | end of a step with the right foot | right side: left foot; left side: right foot | as D | not said; left on the plate | Said |
| Spacing, knees, weight, lean | not said | not said | not said | not said | open |
| Side of the sword | not said | beside the right or the left side | as D | **before you** | Said |
| Height of the hands | not said | not said | not said | not said | open |
| Hands crossed | in the cut before it: yes | right: not mentioned; left: **yes** | as D | **yes** | Said |
| Hand at the cross, thumb | not said | not said | not said | not said | Inferred: right; thumb open |
| Blade line | point on the ground | point (left: sword) on the ground | point on the ground | point on the ground | Said |
| Edge | not said | right: long edge up; left: short edge up | as D | not said | Said |
| Arms | not said | not said | not said | not said | open |
| Target | the hands, by the cut that follows | the same | the same | - | Said |

**Right side: hands not crossed (Inferred, probable).** L's play from the right Schrankhut says that you push the pommel under your right arm **while cutting**: «stos mit der lincken hant den knopff deines swertes untter deinen rechten arm vnd slag In mit gecreutzigten henden» (L 14r.2). So they were not crossed before.

**Forward, beside or behind?** The texts say only "beside". No gloss says that the point is behind the man.

**Pictures.** #46 (modern, after Ringeck): left man with the left foot forward, but with crossed hands; right man the mirror side. #33 (Mair 49v): sword upright on its point, hands crossed, both sides; does not fit "beside". No period picture of the R, D or L form is in the catalogue. **Pose from #46 for the stance, from the text for side, hands and edge.**

**Purpose, breakers, what leaves from it.** A bait. You leave one side open; he cuts there; you spring out of the cut and strike his hands with the Krumphau: long edge and crossed hands from the right, short edge from the left (D 17r.2-17v.1, L 14r.2-14v.1). Also against masters: Krumphau at his blade, then wind and thrust or cut with the short edge (D 17v.2, L 14v.2-15r). No cut is named that breaks it; it is outside the four. Meyer treats it as what the inexperienced use in place of the Eisenport (I.8r.3) and gives it one sentence.

**Modern readings.** Ken McKenzie (2026) thinks that Schrankhut and Nebenhut may be two names for one guard, because Paurenfeyndt (1516, 34.1) prints this same description under the heading «Neben Hut». Others hold the Nebenhut as a "tail" guard with the point behind.

**Verdict: NEW POSE NEEDED on both sides, certain that ours does not fit.** In our right Schrankhut the point is 130 cm in front and 48 cm to the **left**. **Start from our Wechsel poses instead**; they already have the right foot, side and grounded point:

| Side | Start from | Turn | Suggested values |
|---|---|---|---|
| right | `Wechsel_other`: left foot forward, point 112 cm to the right | long edge from backward to up | cross (.20, -.25, .75), blade (.38, -.49, -.78), long edge (.48, -.62, .62) |
| left | `Wechsel`: right foot forward, point 101 cm to the left | long edge to below, short edge up; cross the hands | cross (.20, .25, .75), blade (.38, .49, -.78), long edge (-.48, -.62, -.62) |

D, L and the anonymous plays say that the point is on the ground. The owner decided on 26 December 2026 that no sword touches the ground in the app: pose the point low beside the body, just clear of it.

### 3.10 Nebenhut

**What the RDL glosses have.** Nothing for the longsword on foot. The word stands in the **mounted** glosses, for a sword held by the rider's right leg: «von deinem rechten pain aus der neben hu°t mit stichen aus dem langen ort» (D, Rome 44r.1; again 44r.3 and 44v.1), and in L's mounted gloss: «Item die stuck soltu treiben auff der nebenhut bej dem rechtten pein» (L, Augsburg, after 106r). You thrust long from it to the face.

**The anonymous plays bound with Ringeck.** Dresden C 487, ff. 49r-54r, and Glasgow E.1939.65.341, ff. 22v-24r; also printed by Paurenfeyndt in 1516. Wiktenauer calls the text "Stuck im aufstreichen" and lists it as anonymous.

- They **are**: a short separate set of longsword plays in the same manuscripts, with the same vocabulary (duplieren, Zwerch, Schnappen, Absetzen from the Pflug). The text itself says that the sweeping cuts are not named in the Zettel, although the plays come out of it: «Wie wol sÿ in der zedel nicht benampt sin» (Dresden 49r.2).
- They are **not**: part of Ringeck's gloss, a comment on a verse, or signed by him. Do not label them "Ringeck".
- Dresden 49r.3: «wann du ligst In der nebenhu°t vff dine\~ lincken sÿtten Vnnd ainer hawet vff dich võ oben nider So streÿch Von vnden vff vast in sin schwert mitt der kurczen schnid\~». When you lie in the Nebenhut on your left side and he cuts from above, sweep up hard into his sword from below with the short edge.
- They prefer the left, because from the right the sweeps are not so sure (Dresden 49r.2, Glasgow 22v.2).
- Glasgow 22v has «der eyserñ pforten» in the same places. So two copies of one text give two names for the same starting place.

| Value | Anonymous plays | Meyer 1570 (I.8r.2) | Basis |
|---|---|---|---|
| Side | left (right possible, not so sure) | right | Said |
| Lead foot, hands, blade line, edge, arms | **nothing said** | left foot forward, point on the ground, pommel up, short edge towards you | Said |
| First action | sweep up with the short edge | - | Said |

**Pictures.** None under this name. #108 (Talhoffer) and #45 (modern) only look like it.

**Verdict: no RDL variant for this card (certain).** If the anonymous plays are wanted, label them so, and use the left Schrankhut or left Wechsel as the start (Inferred, uncertain).

### 3.11 Wechsel and Eisenport

**Wechsel.** Not a guard in R, D or L; in these glosses *wechseln* means changing through. One exception as a place to lie, in the Salzburg copy of R (M I 29, 40v.3), at the hangings: «so leg dich in den pflug oder in den wechsel haulb es sy von welcher siten es woll so heng din schwerttz knopf gegen der erden», "lie in the Pflug or in the Wechselhau, from whichever side, and hang your pommel to the ground". It does not describe the position. The Dresden and Glasgow copies do not have these words. A related picture: #5 (Talhoffer, "Wechsselhow"), right foot forward, point on the ground. Meyer: right foot forward, point on the ground at your side, short edge towards the man (I.8r.1). **Verdict: no RDL variant, certain.**

**Eisenport.** Not in R, D or L. Related places, all point **down**, unlike Meyer's (I.8r.4: right foot forward, hilt before the knee, point up to his face):

- the anonymous plays, Glasgow 22v.1: «aus der huet die da haist die Eysenen pfort» (position not described);
- MS 3227a, 32r.3, which is not RDL, for a point laid before you on the ground or to the side: «das heyssen ander / dy schranckhute / ader dy pforte», "others call this the Schrankhut or the Pforte";
- Wilhalm 1523 (#62): the Alber "is also called the Eisenport";
- Talhoffer 1467 (#8): blade sloping down and forward.

**Verdict: no RDL variant, certain.** The RDL figure closest to Meyer's Eisenport is the Pflug.

### 3.12 Zornhut, Schluessel, Einhorn, Hangetort

I searched the period German on the Wiktenauer pages of Ringeck, Danzig, Lew, the verses and MS 3227a for these names in several spellings. None occurs as a guard. "Schluessel" occurs once in D as a figure of speech, Indes as "the key of the art" (D 29v.1), and so in R (39r.2).

| Meyer guard | Nearest thing in RDL | Related tradition that names it |
|---|---|---|
| Zornhut (I.7v.3) | vom Tag at the right shoulder (3.5); the Zornhau starts from that shoulder in R | none found in the catalogue; Meyer's earlier book has a "Zornleger" |
| Schluessel (I.9r.2) | none | Mair, 1540s, a "reversed Schluessel", by Norling's article; not checked here |
| Einhorn (I.9r.3) | none; the raised left Ochs only looks similar | Mair, by a modern summary; not checked here |
| Hangetort (I.9r.1) | the upper hanging, which is the Ochs (3.8) | Mair's "oberes Hengen" (#34) |

**Verdict: no RDL variant for these four cards, certain.** Show the nearest RDL position as a pointer, not as another version of the same guard.

### 3.13 Krone

Not a guard but a high parry against the Scheitelhau. It needs a pose if the play is shown.

- D, Rome 25r.2: «das sein ort vnd das ain gehultz paide übersich stenn das selb haist die kron». When his point and **one** end of his cross both stand up, that is called the Krone. L 27r.2: «der ort vnd das ein gehültz an seinem swertt baide übersich steen».
- R, Dresden 33r.3-33v.1: «versetzt er mit de\~ gehulcze hoch ob [33v.1] ob sine\~ haupt Die versatzu\~ng hayst die kron». He parries with the hilt high above his head.
- Meyer, I.60v.3: «Merck wann du mit uberzwerchen kreutz hoch uber deinem Haupt versetzest, das heist die Kron». When you parry high over your head with the cross held crosswise.

| Value | R | D | L | Meyer | Basis |
|---|---|---|---|---|---|
| Hilt | high above the head | not said | he goes up with it | high over the head | Said |
| Blade | not said | point up | point up | not said | Said |
| Cross | not said | one end up | one end up | crosswise | Said |
| Hands, crossed or not, thumb, edge, arms | not said | not said | not said | not said | Seen: both hands on the hilt, #87 |
| Feet, spacing, weight | not said | not said | not said | not said | open |
| What he does next | runs in | pushes your point up with the hilt | the same | - | Said |

If the point **and** one end of the cross are both above the level of the hands, the blade must lean to one side, about halfway between upright and level (Inferred, from the shape of a sword). Broken by a slice under his hands into the arms (R 33v.2, D 25r.2, L 27r.2-27v.1).

**Pictures.** #87, right man (Glasgow 9r): agrees, blade leaves the page. #115 modern. #131 (Wilhalm) has one hand on the blade: another Krone. **Pose from #87.** **Verdict: NEW POSE NEEDED, certain; its details are uncertain.**

### 3.14 Other names met on the way

| Word | Where | What it is |
|---|---|---|
| «der öber vnd den vnder haw» / «den eber, Vnd den untterhaw» | D 16v.4 / L 13v | What the Krumphau breaks besides the Ochs. D: the over-cut and the under-cut. L (and its Salzburg and Dresden Mair copies) writes "Eber", boar. R has "over-cut or under-cut" at this place (R 24v.2). So "Eber" looks like a misread "öber", not an RDL guard. Inferred, probable. |
| «In vorhu°t vom tag» | anonymous plays, Dresden 52v.2 | Glasgow 23v.6 has only «in der huet vom tag». No separate guard. |
| Redel ("little wheel") | anonymous plays, Dresden 52r.3 | A way to approach: arms stretched, **thumb on top of the sword**, point turning like a wheel. A movement. Meyer has a similar word for a movement, not compared here. |
| First to fourth guard, also "upper" and "lower" | the armoured part of R, Dresden from f. 97v on | Half-sword guards. Another weapon use; not to be mixed in. |
| MS 3227a, 32r.3-6 | side witness, **not RDL** | The same four names with other contents: Pflug = point laid on the ground before you or to the side; Ochs = "upper hanging from the shoulder"; Alber = "lower hanging"; vom Tag = "the Langort". Do not use it to fill gaps in R, D or L. |

## 4. What the texts leave open, and a suggested decision

All decisions are Inferred.

| # | Open question | Suggested decision |
|---|---|---|
| 1 | Width of the stance, bend of the knees, weight, lean | Take one RDL stance for all guards, upright and a little shorter than our Meyer stances (the ankles of most of them are now 86 to 110 cm apart, front to back). Judge the length from #2 and #3. Say on the card that the text gives none of this. |
| 2 | Whose guard on one card? | Name the gloss: "Ringeck", "Danzig", "Lew". If one figure must stand for all: D, which is the fullest, with notes on L's Alber and R's knee. |
| 3 | Ochs: which way the edges lie | Edges to the sides, thumb on the flat below (3.1). |
| 4 | Ochs: height of the hilt | At or just above the brow, as #1, #61 and #90, and in front of the head, not beside it. |
| 5 | Ochs: arms crossed? | Right side: crossed, as #1. Left side: not crossed. The solver may choose; no text forbids either. |
| 6 | Right Pflug: hip or knee | Pommel at the hip (D, L). The hilt then hangs above and behind the front knee, near enough to R's "over your knee" with a normal stance. |
| 7 | Left Pflug: are the hands crossed? | Not crossed. D and L say "crossed" for the right side and leave it out here. |
| 8 | Left Pflug: thumb | Thumb on the flat. Test the wrist before anything else. |
| 9 | Alber: right or left foot | Right foot (R, D). Offer L's as a note, since it is our Meyer pose. |
| 10 | Alber: which slot in the app | The slot with the right foot forward. Tell the user that no gloss names a side. |
| 11 | Shoulder Tag: blade angle and edge | Up and back, about 60 degrees, long edge to the front, flat near the shoulder. |
| 12 | Shoulder Tag: touching the shoulder or in front of it | *An der achsel* allows both. Hands just in front, blade not resting. |
| 13 | A left Tag | Do not show one as a guard. If the app needs both slots, grey it out or label it "not in the glosses". |
| 14 | Overhead Tag: how far back is "a little" | 20 to 30 degrees behind upright. |
| 15 | Langort: height of the hands and the edge | Hands at shoulder height, long edge down, as our pose has it. |
| 16 | Sprechfenster: feet | After a cut from the right: right foot forward. Kal's picture (#72) has the left. Choose by the play that leads into it. |
| 17 | Schrankhut: does the point lie in front, beside or behind | Beside and forward: point out to the side, about level with the front foot. Not behind. |
| 18 | Right Schrankhut: are the hands crossed? | Not crossed (3.9). |
| 19 | Schrankhut: point on or off the ground | Decided by the owner: off the ground, just clear of it, as for Meyer's. This holds for Alber too. |
| 20 | Krone: which way the blade leans | Towards the side the cut comes from, so that the cross catches it. Uncertain; check with the Scheitelhau play. |
| 21 | Left-hander | Mirror the finished right-handed pose, edges included. |

## 5. The "Liechtenauer" readings on the app's guard cards

File: `assets/data/german-longsword-data.json`. All these readings are written from D and say so in the attribution. Checked against the German of D, and against R and L. I changed nothing.

**Statements that D does not support, or that are misleading for a poser**

| Card id | Statement | Problem |
|---|---|---|
| `meyer1570.long.alber` | "Invite an attack from above, then work from underneath their blade." | No gloss says invite. D 34r.3 says: if he falls on your sword before you come up. |
| `meyer1570.long.alber` | "it reaches the head from above while your point is still on the ground" | A modern reason. D 25r.2 only says to cut strongly down to the head. |
| `meyer1570.long.ochs` | "wind to your left with the short edge on their sword, **staying in Ochs**" | D 37v.2 has «aber in den ochsen», into the Ochs **again**: the wind ends in the **left** Ochs. The same words are on `meyer1570.long.winden`. |
| `meyer1570.long.ochs` | "On the left, put your right foot forward and mirror it." | True for foot, hilt and thumb in D. By L the edges do not mirror (3.1). Safer: "and hold it on your left side, the thumb again underneath". |
| `meyer1570.long.schrankhut` | short text: "with the point **near** the ground" | D 17r.2 and L 14r.2: **on** the ground. The long text on the same card is right. |

**Statements that are right for D but not for R or L, while the label says "Liechtenauer"**

| Card id | Statement | The other glosses |
|---|---|---|
| `meyer1570.long.alber` | right foot forward | L: left foot. R agrees with D. |
| `meyer1570.long.vom_tag` | shoulder or overhead, "accepts both positions as the same guard" | R agrees. L's guard list has only the overhead form, with long edge forward and the point a little back. |
| `meyer1570.long.pflug` | hilt at the hip; short edge up right, long edge up left | L agrees. R: over the knee; no edge; no left side described. |
| `meyer1570.long.ochs` | thumb under the sword | R and L do not mention the thumb. L gives the edge instead. |
| `meyer1570.long.schrankhut` | the whole description | L agrees. R only names it as the end of a Krumphau. |
| `meyer1570.long.sprechfenster` | two forms | L agrees. R uses the name only for the form in the bind. |
| `meyer1570.long.scheitelhau` | sword on the right shoulder against Alber | L: from the overhead Tag. R does not say. |

**Checked and supported by D:** the other sentences of the readings on `vom_tag`, `pflug`, `langort`, `sprechfenster` and `schrankhut`. The cards `hengetort`, `eisenport`, `schluessel`, `einhorn`, `nebenhut`, `zornhut` and `wechselhut` have no Liechtenauer reading. By 3.10 to 3.12 that is right.

## 6. Sources and checks

| Source | Link |
|---|---|
| Sigmund ain Ringeck (Dresden, Glasgow, Salzburg, Rostock; transcriptions by Dierk Hagedorn) | https://wiktenauer.com/wiki/Sigmund_ain_Ringeck |
| Pseudo-Peter von Danzig (Rome; transcription by Dierk Hagedorn) | https://wiktenauer.com/wiki/Pseudo-Peter_von_Danzig |
| Lew (Augsburg, Salzburg, Rostock by Dierk Hagedorn; Mair's Dresden copy by Pierre-Henry Bas) | https://wiktenauer.com/wiki/Lew |
| Verses | https://wiktenauer.com/wiki/Johannes_Liechtenauer |
| MS 3227a, side witness | https://wiktenauer.com/wiki/Pol_Hausbuch_(MS_3227a) |
| Meyer 1570 | https://wiktenauer.com/wiki/Joachim_Meyer |
| Anonymous plays, "Stuck im aufstreichen" | https://wiktenauer.com/wiki/Stuck_im_aufstreichen |
| Contents of Dresden C 487 | https://wiktenauer.com/wiki/Johan_Liechtnawers_Fechtbuch_geschriebenn_(MS_Dresd.C.487) |
| Roger Norling, article on a left vom Tag, 2011 | https://hroarr.com/temp/2011-site/articles/article-left-vom-tag.php |
| Ken McKenzie, on Eisenpforte and Nebenhut, 2026 | https://eisenfest.substack.com/p/eisenpforte-and-nebenhut-what-the |
| The Fencing Hindquarters, on secondary guards (source for Farrell 2015 and for Mair's Einhorn) | https://mindhost.tumblr.com/post/151381536147/secondary-german-longsword-guards |
| Cambridge HEMA, four guards | https://www.cambridgehema.uk/syllabus/vier-hutten/vorsetzen-vier-leger/ |

**Where translators differ from my reading.** For the left Pflug in D the draft translation of 2022 on Wiktenauer writes "right side"; the German has *lincken seitten*, and the 2016 translation has left. For R's Pflug an older English translation on Wiktenauer names the right knee; the German says only "your knee". The modern summary page above credits the preference for the left Nebenhut to Ringeck; the text is anonymous.

**Not read:** https://www.jamescolton.com/articles/liechtenauer-longsword/ (refuses automated reading) and a thread on the Schrankhut on swordforum.com (server not found). R's Nuremberg copy has no transcription. The Rome and Glasgow pictures were taken from the catalogue, not looked at again.

**Checks made**

- **German quotes:** 72 of 72 found by script in the saved Wiktenauer transcriptions (white space, line breaks, folio marks and abbreviation strokes ignored). 62 are in the pages of R, D, L, the verses, MS 3227a and Meyer; 10 are in "Stuck im aufstreichen". This proves that the quotes match the transcriptions, not that the transcriptions match the manuscripts.
- **Folio marks:** every R, D and L reference written with its letter, and every Meyer reference, was looked up by script; each exists on the page. Where a paragraph runs over a page break, the mark is of its beginning or of the page on which the words stand.
- **Links:** 12 of 12 source pages answered. The one listed as not read refuses (HTTP 403).
- **Pictures:** not opened again. **Poses:** no suggested value was tried in the solver.
