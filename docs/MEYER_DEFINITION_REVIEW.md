# Meyer definition review

Reviewed 15 December 2026. All 68 German longsword cards were compared with the visual-reference research (`research/meyer-refs/`) and with Meyer's 1570 text, using the transcription and Rebecca Garber's English translation on [Wiktenauer](https://wiktenauer.com/wiki/Joachim_Meyer).

**Status: applied.** The findings below describe the cards as they were before the fixes. "Suggested wording" is what was proposed, and the cards may word it differently.

- All 24 contradictions, 12 minor fixes and 5 terms from outside the 1570 longsword are dealt with, and Ablaufen is restored.
- 27 cards first gained a Liechtenauer or Meyer reading beside the main one. The Liechtenauer readings were written from the Pseudo-Peter von Danzig gloss ([Cory Winslow's translation](https://wiktenauer.com/wiki/Pseudo-Peter_von_Danzig/Cory_Winslow_2016)), not from our old text.
- Abnehmen, Durchlaufen, Sprechfenster, Mutieren and Ansetzen open on the Liechtenauer reading, with Meyer second. The other 22 open on Meyer.
- Vom Tag and Pflug also have a modern reading, from the Academy of Historical Fencing's guide.
- Added 16 December 2026: readings from two modern instructors, Daniel Pope (17 cards) and James Reilly (14 cards). They are summaries of their own articles and videos, linked on each card. This brings the total to 40 cards with more than one reading.
- On Vor, Nach, Indes, Binden and Abzug the first tab is labelled "General", because our text there mixes Meyer, the older glosses and modern advice.

Folio numbers such as I.11r are linked under Sources on each card.

| Result | Cards |
|---|---|
| Aligned | 27 |
| Minor fix | 12 |
| Term or technique is not from the 1570 longsword | 5 |
| Contradicts Meyer, or another of our cards | 24 |

Most of the 24 share one cause: the card describes the older Liechtenauer tradition (thrust-based, "this cut breaks that guard") under Meyer's name.

## Decided

Cards can hold several readings of one term, so older-tradition material stays as its own labelled reading, and terms Meyer doesn't define keep their cards. `docs/ADDING_NEW_DATA_SETS.md` explains how to add one.

## Restore: Ablaufen

PR #26 replaced the corrected technical details with the older generic version, and the text now ends in a stray "F". The rest of the card still describes Meyer's action correctly (I.18r). Restore the previous text with:

`git show bbf4103~1:assets/data/german-longsword-data.json`

The likely cause is that the edit was sent from an app build that still had the old text. The edit function replaces the whole field, so any outdated build can undo newer corrections. It now puts a warning on the pull request when the edit was written against older text.

## Contradictions

### Guards

| Card | What we say | What Meyer says | Suggested wording |
|---|---|---|---|
| Vom Tag | Sword above the head or on the shoulder, blade back about 45 degrees | Left foot forward, sword high over the head, point straight up (I.6v). At the shoulder with the blade hanging behind is Zornhut (I.7v) | "A high guard with the left foot forward, the sword held high over the head and the point straight up." |
| Ochs | Blade 30 to 45 degrees from vertical; also called the upper hanging | Hilt beside the head, point at the opponent's face (I.6v). Plate B shows the blade nearly level | "Left foot forward, hilt high beside the right side of your head, point toward the opponent's face." Drop the angle |
| Pflug | Hilt beside the hip | Right foot forward, hilt beside the forward knee, point at the face as if thrusting from below (I.6v) | "Right foot forward, hilt beside the forward knee, point turned up toward the opponent's face." |
| Langort | Sometimes called Sprechfenster | The old masters called it the Brechfenster, the Breaking Window (I.41r). Left foot forward, point at the face (I.7v) | Replace the Sprechfenster sentence with the Brechfenster one |
| Sprechfenster | An extended point resting on the opponent's blade | The 1570 guard is Brechfenster: used only in the bind, once you are under the opponent's sword, with your own sword over your head (I.42v) | Rename to Brechfenster, "Breaking Window": "A high guard used only in the bind, after you have come under the opponent's sword, with your sword held over your head." |
| Hengetort | Catches with the true edge, then thrusts | Catches on the flat, then winds the short edge in at the head (I.39v) | "Catch the cut on your flat, then wind the short edge in at the head." |
| Einhorn | Point toward the opponent's face | Crossed hands lifted to the right, point outward and upward (I.9r) | End the description at "so the point stands upward and outward" |
| Nebenhut | Plays receive with a hanging deflection, then cut or thrust | Fence from it mainly with the Krumphau: step well right and cut with crossed hands behind the blade at the head (I.40r) | Replace the second application paragraph with that play |

### Cuts

| Card | What we say | What Meyer says | Suggested wording |
|---|---|---|---|
| Oberhau | A family that includes the Zornhau | Straight down at the parting of the hair, also called Scheitelhau (I.11r). The Zornhau is a separate principal cut. He does also call the Schielhau and Sturzhau high cuts | "A straight cut from above at the top of the head. Meyer also calls it the Scheitelhau." |
| Scheitelhau | A separate cut that breaks Alber | Another name for the Oberhau (I.11r). Alber is where the cut ends (I.9v), not a guard it breaks | Say it is the Oberhau under its master-cut name, and label the Alber counter "older tradition" |
| Zwerchhau | One of the four chief cuts; starts from Vom Tag | One of the inverted cuts (I.10v). From Zornhut: cut across from below with the short edge, crossguard high over the head, stepping to the opponent's left (I.12v) | Change the start to Zornhut, and remove "four chief cuts". Keep the counter to Vom Tag, which Meyer confirms (I.55v) |
| Mittelhau | Either edge, at torso height | A long-edge principal cut (I.10v), made like the Zornhau but horizontal (I.11v). His examples aim at the ear and arms, as at I.39v | "A horizontal long-edge cut, made like the Zornhau but straight across." |
| Unterhau | Starts in Alber or Pflug, rises straight or diagonally | Cut into right Ochs, then step and cut across from below at the left arm, ending with the crossguard high over the head (I.11v) | "A cut across and upward from below at the opponent's left arm, ending with your crossguard high over your head." |
| Krumphau | Specifically breaks Ochs | No Ochs counter in 1570. Any cut with crossed hands is a Krumphau, with either edge (I.47r). The main version uses the long edge (I.12v) | Label the Ochs use "older tradition", and add that either edge counts |
| Schnitt | Says Abschneiden slices across the hands | As they strike around, follow with the long edge onto the arm, push them away and cut (I.18r). Abschneiden slices off incoming cuts (I.21v), as our own Abschneiden card says | Lead with the I.18r action and correct the Abschneiden line |

### Parrying and handwork

| Card | What we say | What Meyer says | Suggested wording |
|---|---|---|---|
| Versetzen | Built on four cuts breaking four guards | Two kinds: parry first and then cut, or parry and hit at once (I.15v to I.16r). The second uses the inverted cuts: Schielhau, Glützhau, Kronhau, Zwerchhau | Open with the two kinds. Keep the Zwerchhau and Schielhau examples, and label the other two "older tradition" |
| Absetzen | A counter with the point on line | Rise with the long edge into the cut while stepping, then flick the short edge at the head (I.18v) | "Set the cut aside with your long edge as you step, then at once flick the short edge at the head." |
| Durchwechseln | A disengage that ends in a thrust | Let the point drop through below, step, and cut long to the other upper opening (I.21r) | "When they cut at your sword instead of your body, let your point drop through below and cut to the other side." |
| Winden | Keep the point on the opponent | Stay firm in the bind and turn the front of the blade in toward the head and out again, flicking with the short edge (I.20v to I.21r) | "Staying firm in the bind, turn the front of your blade in toward the opponent's head and back out." |
| Fühlen, Hart | Zucken pulls away so their pressure falls into empty space | Zucken feints to the other side, then returns with the short edge (I.19r), as our own Zucken card says | Use the Zucken card's description in both |
| Abzug | One general method; return to Pflug | Three ways: before them, after them, or together with them (I.23r). No recovery guard is named | "Leave before the opponent, after them, or together with them, and cut as you go." |
| Lange Schneide | The Krumphau uses the short edge | The Krumphau is made with the long edge (I.12v), though either counts (I.47r). Our Krumphau card says long edge | Remove both Krumphau claims. He does call the short edge the "crooked edge" once (I.58r) |

## Not defined in the 1570 longsword

| Card | Finding | Suggestion |
|---|---|---|
| Abnehmen | Not a technique here. The action we describe is Umbschlagen, striking around (I.18r) | Rename to Umbschlagen |
| Durchlaufen | His term is Einlaufen, running in (I.22v) | Rename to Einlaufen |
| Mutieren | Used only for changing your plan (I.60r). The thrust comes from his rapier and his 1561 manuscript | Keep, with a source label |
| Ansetzen | Used only in passing (I.21v, I.62r). He does set the point on the chest in one play (I.42r) | Keep, with an older-tradition label |
| Überlaufen | Named without a definition (I.45r, I.48v). The first part of our description is sound: he drops the long edge onto a low cut, then strikes the nearest opening (I.49v) | Keep, and cite I.49v |

## Minor fixes

| Card | Fix |
|---|---|
| Alber | The point rests on the ground in front of the forward foot, not at 45 degrees (I.7v). Label the Scheitelhau counter "older tradition" |
| Eisenport | Our description matches I.8r. Add that his plays under this name are really from the Schrankhut (I.40r) |
| Zornhau | Start it from Zornhut. Add that he calls it the strongest cut (I.11r). Label the thrust follow-up "older tradition" |
| Kronhau | Add his warning not to rely on it, because a feint beats it (I.60v) |
| Duplieren, Vier Blößen | "Double above, mutate below" is from his 1561 manuscript, not the 1570 verses |
| Nach | Update the Absetzen mentions once that card is fixed |
| Indes | Add his main sense: alert perception of openings and of the opponent's intent (I.25r) |
| Weich, Handarbeit | Mutieren is listed as a Meyer technique |
| Schwertnehmen | Lead with his play: grab both blades at the bind with the left hand and lever the hilt through (I.41r). Joint locks and crossguard hooks are not in the text |
| Ort | The quote about thrusts is from his 1561 manuscript. The claim about civic law has no support in the text |

## Aligned

Schlüssel, Schrankhut, Zornhut, Wechsel, Schielhau, Prellhau, Sturzhau, Blendhau, Glützhau, Wechselhau, Kurzhau, Stich, Binden, Zucken, Abschneiden, Verkehren, Nachreisen, Vor, Zufechten, Krieg, Ringen am Schwert, Kurze Schneide, Stärke, Schwäche, Kreuz, Knopf, Fehlen.

Several of these also carry general coaching advice that isn't from Meyer. It doesn't contradict him.

## Where the research was wrong

Don't carry these over from the research notes:

- **Schielhau against Pflug** is in Meyer, under the heading "Counter to the Plow" (I.53r). The research called it older tradition only.
- **Überlaufen** does have a basis in 1570 (I.49v), though not under that name.
- **The sword-taking quote** comes from the 1561 manuscript (10v), not 1570. The 1570 version is at I.41r.
- **Striking the face with the hilt** does appear in the longsword, with the pommel (I.61r).
- **Codex 44 A 8** dates from 1452, not the 16th century.

## About the links

- Links marked "Older Liechtenauer tradition" on a card don't show Meyer's own version.
- References the research marked as only related were left out, except on Überlaufen, which had no others.
- Every link opened on the review date, and the YouTube titles match. Nobody has watched the videos for technical accuracy.
- The research covers only this deck. The Italian, Vadi, Capo Ferro and Messer cards have no source links yet.
