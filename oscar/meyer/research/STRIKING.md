# How the masters strike: who goes first, and when the foot lands

Collected 1 January 2027 for issue #41, because our cuts were led by the body. Read in transcription (Wiktenauer), not in the scans. German is quoted in short pieces only; the English is ours unless a name is given. What is checked by `oscar/meyer/motion/lead.py` stands in the last table.

## In one paragraph

The sword starts. The body follows into the cut. The foot leaves the ground with the sword or just after it, travels under the cut and lands at about the hit. Meyer wants cut and step *together*, the three glosses want the foot to *follow* the cut, and Silver and Giganti say outright that the hand goes before the foot. Our filmed cuts do the same.

## What each source says

| Source | Place | What it says | Order it supports |
|---|---|---|---|
| Meyer 1570 | I.23v.3 | "Wer Trit erst nach den Häuwen, Darff sich seiner kunst wenig frewen" | the step is not an afterthought |
| Meyer 1570 | I.23v.4 to 24r.1 | every stroke has its own step, "zugleich mit dem streich"; too early or too late ruins the piece | together |
| Meyer 1570 | I.12v | Zwerchhau: step "zugleich" with the cut | together |
| Meyer 1570, Dusack | II.5v.1 | gather the back foot while the weapon is pulled up, then turn the right side well *after* the cut | body follows |
| Meyer 1570, Dusack | II.25v.2 | step and stroke "mit einander vollendet" | finish together |
| Ringeck | 11v.2 to 12v.2 | "folg dem haw nach" with the right foot; otherwise that side stays behind and the cut is false and too short | foot follows |
| Danzig | 10r.2 to 10v.1 | the same; so the body comes rightly into balance and the cuts are long and true | foot follows |
| Lew | 01v to 02r.2 | the same | foot follows |
| Silver, *Paradoxes* 1599 | §14, §18 | "whatsoever is done with the hand before the foot or feet is true fight"; true times run hand, body, foot; false ones begin with the foot | hand, body, foot |
| Giganti 1606 | fig. 27 | first the sword, then the body, then the foot (rapier thrusts) | hand, body, foot |
| Manciolino 1531, dall'Agocchie 1572, Swetnam 1617 | rule 31; 14r | hand and foot together | together |
| Lecküchner, Cgm 582 | | never states an order. Names a leap with the right foot for Wecker, Entrüsthau and Geferhau, no step for Zornhau, Zwinger and Wincker | open |

**Against it.** Viggiani 1575 (79r to 79v) moves the foot and then the shoulder at once. Capo Ferro 1610 (art. 81) lets the rear leg drive. Sport kendo starts with the foot (Kanzaki and Ito 2005, cited after Murase 2017, not read by us). So "blade first" is a choice with good support, not a law of nature.

**Attribute with care.** "The hand leads, the foot follows" is Silver and Giganti. "Step and cut finish together" is Meyer. "The foot follows the cut" is Ringeck, Danzig and Lew. None of it is Lecküchner.

## What else they ask of a stroke

- **Extended arms, long edge, at the opponent** (Meyer I.10v.2). Arms kept at the chest make a fencer easy to deceive, and the reach has to stay within bounds (Meyer II, dusack cuts).
- **The whole strength of the body**, close, to head and body, with the point staying before face or chest (Ringeck 13v.2, Danzig 11r.1).
- **Through three guards**: beginning, middle and end (Meyer I.9v). No cut stops at the hit for its own sake.
- **As soon as you can reach**: do not stand long in a guard (Meyer I.10r.2). The first blow comes when one step or one leap would reach (Nuremberg 3227a 20r.2).
- **Steps measured**, neither too short nor too long (3227a 20r.2). Measure in everything; no blow so hasty that you cannot recover (22v.4).
- **Straight**: the point goes as if a cord or thread were tied to it and pulled it to the opening (3227a 22r.2, said of a thrust out of the bind). To the man and not to the sword; who cuts wide is often shamed (23v.2).
- **Always in motion** (3227a 22v.3).
- **The step is on the side you cut from** (Ringeck 12v.2, Meyer I.59r.1).

## What the films show

Measured with `lead.py films all` on the cuts we tracked. One man's cut, `oberhau-a`, is a cut out of a step that was already under way; it fails the check and is left out.

Lowest, middle and highest value of each, seconds or share of the whole way.

| | Eleven filmed cuts | Our 32 cuts before | Our 23 thrusts before |
|---|---|---|---|
| Hips done when the blade starts | 2, 11, 37 % | 2, 54, 84 % | 0, 46, 73 % |
| Chest turned then | 2, 16, 37 % | 1, 21, 85 % | 0, 27, 82 % |
| Foot leaves the ground, after the blade starts | -0.03, +0.10, +0.44 s | -0.88, -0.37, +0.35 s | -0.67, +0.03, +0.15 s |
| Foot lands, after the hit | -0.09, -0.04, +0.21 s | -0.38, +0.05, +0.18 s | 0, 0, +0.20 s |
| Hips when the point has made half its way | 24, 61, 75 % | 64, 82, 101 % | 27, 49, 82 % |
| Foot then | 2, 51, 74 % | 68, 88, 100 % | 10, 38, 88 % |
| Top speed of the point | 7.6, 13.5, 18.6 m/s | 8.9, 11.6, 14.8 m/s | 3.2, 4.0, 5.3 m/s |
| Pass the check | 11 of 11 | 1 of 32 | 10 of 23 |

So in our cuts the foot left the ground 0.37 s before the blade moved, where the filmed men start the blade first. The landing was right all along, which is why the fault was hard to name.

Modern fencers, mostly cuts for show or for practice. A cut in earnest may look different. No study of who moves first in a longsword cut has been found. Merkert's thesis (2019) has a mean top speed of 11.1 m/s and 0.52 s from the first motion; Renk has 250 to 350 ms without a step and over 600 ms with one.

## What we build from it

| | Cut | Thrust |
|---|---|---|
| Blade starts | first | first |
| Hips then | at most 40 % of their way done | at most 40 % |
| Chest then | at most 45 % of its turn | at most 60 % |
| Point half way | hips and foot at most 75 % | at most 75 % |
| Foot leaves the ground | not more than 0.05 s before the blade | the same |
| Foot lands | 0.10 s before to 0.22 s after the hit | 0.10 s before to 0.25 s after |

The limits are ours: the range of the films with a margin. The thrust has no film behind it, only Silver and Giganti, and its numbers are not tried on a new stroke yet.

## Open

- A Fehler is two actions. The check looks at the last one only.
- The Messer: a one-handed weapon may lead more with the wrist. Lecküchner leaves the order open.
- Our Entrüsthau leaps to the left. Lecküchner leaps "well to your right side" (Cgm 582, 25r, and in the other copies). To be solved again with the other Messer attacks.
