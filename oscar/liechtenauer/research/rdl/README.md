# The RDL tradition next to Meyer

RDL is a modern short name for three 15th-century explanations (glosses) of Liechtenauer's verses: **R**ingeck, Pseudo-Peter von **D**anzig and **L**ew. Collected 26 December 2026 so that the app can show variants beside Joachim Meyer's (1570). Research only: nothing here is posed or animated yet.

| File | What is in it |
|---|---|
| `TEXTS.md` | manuscripts, folios, where each passage stands, the verses in our English, 21 disagreements between R, D and L, licences |
| `GUARDS.md` | each position: feet, hands, blade, edge, against Meyer; 21 open posing questions |
| `CUTS.md` | each blow, thrust and slice as one action; 19 open questions |
| `PLAYS.md` | principles, footwork, two-fencer plays beat by beat, ten exchanges ranked for animation |
| `INTERPRETATIONS.md` | who teaches it today, links, 14 disputed points, whom to ask |

Shared abbreviations: R = Dresden C 487 (or Glasgow E.1939.65.341), D = Rome 44 A 8, L = Augsburg I.6.4º.3. "Said" = in the text, "Seen" = in a picture, "Inferred" = ours or a named modern reader's.

## The differences that a viewer would see

1. **The point.** An RDL blow keeps the point on the opponent and most plays can end in a thrust. Meyer says thrusting with the sword is given up among the Germans (I.8r.3), and his versions mostly end in a cut to the head.
2. **Fewer guards.** Ochs, Pflug, Alber and vom Tag, with Langort and Schrankhut in use. Zornhut, Schluessel, Einhorn, Hangetort, Eisenport, Wechsel and Nebenhut are not RDL longsword guards on foot.
3. **Vom Tag may be at the shoulder** (R and D). Meyer's shoulder guard is the Zornhut.
4. **Absetzen is one motion**, a step with a thrust. Meyer parries and then flicks the short edge.
5. **The bind decides.** Hard or soft chooses the next action, and Indes is tied to that feeling.
6. **Edges do not mirror.** In Pflug and Schrankhut the upper edge changes with the side, so the left guard is not the right one in a mirror.

## What to build

Verdicts are the research files'.

**Done, 26 December 2026: ten guards as still poses** (`oscar/meyer/set_rdl.py`): Tag at the shoulder and overhead, Ochs, Pflug and Schrankhut on both sides, Alber (R and D), Langort. All were made new on one stance, taller than Meyer's, because his deep stance did not suit the hands. That stance is ours, not the glosses'. Every joint is possible, the points of Alber and Schrankhut are 12 to 13 cm off the ground. Known differences from the text: the long edge of the right Schrankhut is 39 degrees off straight up, the edges of both Ochs about 30 degrees off level.

**Changed the same day, after the user saw them on the phone:** Tag overhead and the right Ochs. In the first Tag the left forearm hid the face; in the first Ochs the hands were far in front of the head. Both now follow the drawings in Bill Grandy's [Call to Arms](https://myarmoury.com/feature_arms_gls.html) (Tag: hands just above the head, elbows bent on both sides of it, blade leaning back; Ochs: hilt beside the head, left forearm across the chest, right elbow bent and out to the side). They are modern readings: the glosses name neither the elbows nor the lean of the blade.

**Changed again, 28 December 2026: the right Ochs has crossed arms** (approved by the owner from a picture). With the right elbow out to the side, wrist and elbow lay on different sides of the handle, so that every move into or out of the guard drove the handle through the right forearm. Now the right elbow is high and inside, the left forearm in front of the chest, as in Meyer's right Ochs and as [GUARDS.md](GUARDS.md) (open question 5) suggests after picture #1. The sword stays where it was.

**Done, 26 December 2026: a move from each of the ten to each other** (`oscar/meyer/motion/flow_rdl.py`, 90 moves, no fault in `human.py` and `verify.py`), and a switch Meyer | Danzig on the Guards screen of the app. The glosses describe the guards, not the way between them, so the moves are ours.

**Done, 27 December 2026: the five hidden cuts, the plain Oberhau and the thrusts** (`oscar/meyer/motion/acts_rdl.py`), in a row under the guards. First from the right only; what is ours and not the glosses': where the hands are on the way, the length of the steps, and the guard at the end.

- **Zornhau**: cut from the shoulder, the blade stops at the height of the head, then the point goes in from there.
- **Krumphau**: from the shoulder or straight up from the right Schrankhut, long edge, right foot well to the right; ends in the left Schrankhut, point off the ground. The one from the left Schrankhut (short edge, left foot) came later the same day, see below.
- **Zwerchhau**: right foot to the right, short edge, thumb below, hilt before the head; ends in the left Ochs.
- **Schielhau**: short edge, down onto the right shoulder. It also ends in the left Ochs, which is higher than CUTS.md 5.7 asks for.
- **Scheitelhau**: from the Tag overhead, hands stay high, then the point sinks to face and breast.
- **Thrusts**: from Ochs, Pflug and Alber on their own; from Tag, Langort and the right Schrankhut through the Pflug.

**Done, 27 December 2026: left and right for all of it** (the owner missed them). Fourteen guards, 182 moves, and each cut from both sides.

| New | What the texts say | What is ours |
|---|---|---|
| Alber, left foot in front | L 29r | the pose |
| Langort, right foot in front | not said | the feet |
| Vom Tag on the left, shoulder and overhead | the guard is described once, and everything is to be done from both sides | the pose |
| Zwerchhau from the left | the second Zwerchhau, long edge | the way of the arms |
| Krumphau from the left | from the left Schrankhut, short edge | none from the left shoulder: the texts give none, so the fencer goes to the Schrankhut first |
| Zornhau, Schielhau, Scheitelhau from the left | not said | all; the Schielhau leads with the long edge there, because the short edge asks more of the wrist than it can turn |

**Done, 27 December 2026: seven more moves of one man, from both sides** (`oscar/meyer/motion/more_rdl.py`), and the row "Four openings".

| Move | What the texts say | What is ours |
|---|---|---|
| Zwerchhau to the low openings | the opening, step and edge (R 28v, D 21r) | the slope of the blade (32 to 37 degrees), the point at the hip |
| Four openings | one after the other, both sides (R, D) | the order low left, high right, high left, low right; each next cut goes round through Vom Tag |
| Fehler | D 22r: a false over-cut, pulled, then the Zwerchhau to a low opening | how far the false cut goes; the one that begins on the left |
| Verkehrer | D 22r: half cut from the right with the long edge turned up, left foot leading, then the point hung in | the size of the half cut, one instead of "again and again"; the one on the left |
| Krone | D 25r, L 27r: point and one end of the cross both up, hilt high | where the hands stand (picture 87, moved to his left so that the face stays free), the lean of the blade, the long point after it; the one on the left |
| Upper and lower slice | target and edge, both sides (R 44v, D 34v, L 45v) | the way there from the Langort, slower than a cut |
| Händedrücken | from the slice below to the one above (PLAYS.md 3.16) | the way of the hands |

No new move was needed for two things: Krumphau to the blade and Schielhau with the point are the cut and then Thrust in the row. Our Krumphau goes lower than the text wants it at the blade. Sprechfenster and the windings need the other man and come with the plays.

**Guards**

| Position | Work | Start from |
|---|---|---|
| Pflug, right | none | `Pflug_other` |
| Langort, Sprechfenster | none | `Langort_other` |
| Alber (R, D) | straighten the left arm | `Alber_other` |
| Alber (L) | none | `Alber` |
| Ochs, both sides | turn the sword about 90 degrees; thumb below | `Ochs`, `Ochs_other` |
| Vom Tag, overhead | steeper blade | `Tag` |
| Pflug, left | new arms and sword; test the wrist first | `Pflug` (feet) |
| Vom Tag, right shoulder | new pose | - |
| Schrankhut, right and left | new poses, point low beside the body, just clear of the ground (decided) | `Wechsel_other`, `Wechsel` |
| Krone | new pose, a parry | - |

**Single actions**

| Action | Work |
|---|---|
| Plain Oberhau; Zwerchhau to the head | reuse Meyer's motion |
| Plain Unterhau | reuse; the glosses never describe it, so say so |
| Zornhau with the point; Krumphau to the hands; low Zwerchhau; Schielhau against a cut; Fehler; thrusts from Ochs and Pflug | small change |
| Scheitelhau; Schielhau against Pflug or Langort; Krumphau from each Schrankhut; Krumphau to the blade; Verkehrer; slices above and below | new motion |
| Mittelhau, Sturzhau, Wechselhau | none: not named as cuts in R, D or L |

**Two fencers, in this order:** Absetzen against a thrust; Zornhau with the point and its three answers; Mutieren; Duplieren; Sprechfenster.

## Order suggested

1. Test the left Pflug wrist, then make the guards.
2. Zornhau with the point and the Scheitelhau: they differ most clearly from Meyer.
3. Absetzen as the first exchange for two, beside Meyer's own Absetzen. Done against a thrust, 27 December 2026 (`meyer/motion/plays.py`); against a cut, 28 December 2026.
4. Zornhau with the point, Abnehmen and winding above. Done, 28 December 2026 (`meyer/motion/follow.py`).
5. Mutieren and Duplieren out of the same bind, both sides. Done, 28 December 2026. Next: Durchwechseln, Nachreisen, Zucken, Überlaufen.
6. The rest of the table.

## Rules for the app

- **No sword touches the ground**, in any tradition (the owner's decision, 26 December 2026). R, D and L say "on the ground" for Alber, D and L for Schrankhut; the text may say so, the figure keeps the point just clear.
- Name the master on each variant. "Liechtenauer" alone is right only for the verse. The cards say "Danzig" on the tab (the owner's choice) and "Pseudo-Peter von Danzig" in the credit line, because the author is not known.
- Where R, D and L differ, show D and note the others (`TEXTS.md`, section 5).
- Stance width, knees and weight, and the feet in the windings, Duplieren, Mutieren, Abnehmen and Durchwechseln, are not in the glosses. What we show there is ours and must be marked so.
- English is always our own. German: short quotes with credit. For the whole verse, use a transcription that is free to copy (`TEXTS.md`, section 6).
- A video or article is linked and credited. Copying a motion from it needs its maker's leave.

## Card corrections found

Made in the app on 26 December 2026: `krieg`, `ochs`, `winden`, `krumphau`, `schielhau`, `stich`, `alber`, `berlaufen`, `duplieren`, `abnehmen`, `ansetzen`, `weich`. The 27 readings from Danzig are now labelled "Danzig", and `nachreisen`, `indes`, `f_hlen` and `krieg` have a reading from Danzig. The label also settles most of the last row below. Readings for Ringeck and Lew where they differ, and the cards in PLAYS 5.2, are still to be written.

| Card | Correction | Where |
|---|---|---|
| `krieg` | not "Meyer's term": it is in the verse and all three glosses | PLAYS 5.1 |
| `alber` | "invite" and the reach argument are not in the glosses | GUARDS 5 |
| `ochs`, `winden` | the winding ends in the **other** Ochs, not "staying in Ochs" | GUARDS 5 |
| `krumphau` | short edge from the left Schrankhut; "flat" is only in the verse | CUTS 13 |
| `schielhau` | "takes the opening" is not in D; its Talhoffer link shows another action | CUTS 13 |
| `berlaufen`, `stich` | a reason and a neat target rule that D does not give | CUTS 13 |
| `duplieren`, `mutieren`, `abnehmen`, `ansetzen`, `zucken`, `abschneiden`, `hart`, `weich`, `f_hlen`, `indes` | our explanations, or true for only some of the three | PLAYS 5.1 |

Cards with no RDL reading that need one first: `nachreisen`, `indes`, `f_hlen`, `krieg`; the others are in PLAYS 5.2.

## Checks

- All 406 pieces of German in the five files were found in the saved transcriptions, by a second script written separately from the authors' own. That shows they were copied correctly, not that the transcriptions match the manuscripts: no scan was read for this.
- Read again by hand in the transcriptions: the foot in Alber (R, D, L), the feet and edges of both Pflugs (D), the point on the ground in both Schrankhuts (D).
- The other claims rest on one researcher's reading each.
- No video was watched. Links were only shown to exist.
