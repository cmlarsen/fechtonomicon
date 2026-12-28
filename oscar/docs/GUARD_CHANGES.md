# Changing a guard without redoing everything

Status: design, after two rounds of independent review, 27 December 2026. Tried on the Zornhut the same day: the limits (`heads.py limits`), the list of what no longer fits (`guard.py stale`, `who`) and the test that a motion still means the same (`guard.py same`) are built; one command that runs all steps is not. [M] was measured, [I] is a judgement.

**You say what is wrong with a guard. You approve a picture of the new one. Its moves follow, and you hear only about those that could not. Until everything has followed, the app keeps the old guard.**

## Why anything is needed at all

A guard is not only a picture. Every move that starts or ends in it was worked out for that exact pose. The right Ochs has 54 such moves, and 10 cuts, thrusts and winds. If the pose changes and they do not, the man jumps, or an arm goes through his head.

That cannot be avoided. What made it painful can be, and the history shows what it was.

| Change | The remark | Moves touched [M] | From remark to commit [M] |
|---|---|---|---|
| Nebenhut (25 Dec) | broken, should be like the plate | 68 | pose alone 33 min |
| Pflug and Hangetort, other side (26 Dec) | left and right go by the side of the body | 49 | 7 h 38, with a new solver |
| RDL Tag and Ochs (26 Dec) | the hand covers the face | 34 | 1 h 47 |
| Meyer's Ochs (27 Dec) | head upright, hands and sword away from the face | 54 | 2 h 55 |

(On 25 December all poses were also repaired at once, and all 255 moves solved again.)

1. **The pose was shown last.** The first new Ochs had a nearly straight arm. We noticed after its 54 moves were solved, and solved them twice.
2. **A remark was used once and forgotten.** "The hand covers the face" was said about the RDL guards. Twelve hours later it had to be said again about Meyer's Ochs. Other guards still tilt the head: Zornhut 12 degrees, Nebenhut 10 and 20, Schrankhut 11 and 9 [M].
3. **Nobody knew what hangs on a guard.** Three winds still had the old Ochs in them and were found by reading code. The cards kept a broken Nebenhut after it was repaired.
4. **Some faults had no test.** 12 moves stepped backward instead of forward after an improving pass.
5. **Too much was tested.** Every pair of moves that meet in a guard, thousands for one change, though the app uses a tested overlap for only a small part of them.

## Can the moves follow by themselves?

Mostly yes, with a tool we already have. `warm.py` starts each move from its old way, fades the change of the guard in and corrects the rest. Tried on two real changes from the history, from the old guard to the new one [M]:

| Guard | Moves | Without a fault | Sword's path clearly rougher than before | Time |
|---|---|---|---|---|
| Ochs, right | 54 | 53 | 21 | 84 moves in 3.5 minutes, 11 processes |
| Pflug, other side | 30 | 30 | 4 | |

No move changed its kind or the direction of its step. Against the Ochs moves that are in the app now, which had the slower passes as well, 27 of 53 are rougher.

It does not work when an arm has to be held the other way round, with the elbow on the opposite side. Then the old move leads to the wrong place. A simpler version of the same idea gave 0 of 16 for the RDL Ochs and 0 of 19 for the other-side Hangetort [M]. Those need the full solver (`flow.py`, `flow.py via`), which found all of them when these guards were changed.

So about a third of the moves need a second pass for looks, and some guards need the slow way. Neither needs a new method.

## The design

One script, `guard.py`, that runs tools we have in the right order, plus the four things that are missing: the picture, the general limits, the list of what depends on what, and a test that a move still means the same.

```
remark ─> new pose ─> PICTURE ─> moves follow ─> checks ─> app + cards
                      you say yes      │
                                       └─ what fails: full solver ─> through a third guard
```

### 1. The picture comes before any move is solved

You get the old guard beside the new one, from the app's camera, from the front and from the side, bare and in clothes. A guard takes seconds to solve; its moves take minutes to hours.

- The picture shows the pose the *moves* use. That pose is eased a little from the drawn one, up to 6.6 cm in the Schrankhut, so showing the drawn one would be showing something else.
- What moved more than 3 cm is listed, so that a remark about the head does not quietly move the feet.
- A few moves are tried first, so that the picture can say whether the rest will follow quickly or need the slow solver.
- If you have said "keep going", a fresh agent judges the picture against your remark instead, and the report says so.
- A guard you posed by hand (`edits/`) is never solved again. The new form is put beside it and you choose.

### 2. A remark becomes a limit for all guards

One table, checked by `heads.py limits` on the pose as drawn and as eased for the moves (agreed by the user on 27 December 2026; built the same day):

| Limit | Value | Miss it (7 of 42 guards, with the new Zornhut) |
|---|---|---|
| Head tilted sideways | at most 5 degrees | Nebenhut 10, Nebenhut_other 20, Schrankhut 10, Schrankhut_other 10, Einhorn 6, Alber_other 7, Hangetort_other 6 |
| Wrist to the middle of the head | at least 20 cm | TagRDL 19.2, allowed by the user |
| Lowest point of the sword | at least 1 cm above the ground | none |
| Hands on the named side of the line from the hips to the opponent | always | Alber_other, AlberRDL, AlberRDL_other, by 0.4 to 2.5 cm: a guard held in the middle, allowed by the user |

A guard that misses a limit is **listed, never changed by itself**. You approved some of these poses, and a plate can ask for a leaning head. Such a guard gets an exception with the reason. This is the rules part, and it stays this small: rules say well that something is wrong, and badly what the pose should be.

### 3. The moves follow, in a place of their own

- **Each change gets its own git worktree and its own work folder**, filled from the store. A work folder alone is not enough: `place.py` writes the poses in the repo, and `winds.py` reads its guards from there, so the winds would be solved for the old guard. This way the running app stays as it is, two sessions do not disturb each other, and an interrupted run goes on where it stopped. One change may name several guards; a move between two of them is solved once.
- **Who is concerned** comes from two places. Moves name their two guards. For everything else there is one table written by hand, because the code hides it:
  - winds start from binds built on Langort and Pflug;
  - duel actions borrow bodies from Schrankhut, Langort, Pflug and Alber;
  - the Unterhau, the other-side Zwerchhau and the feints are made of other strokes;
  - the other side of a guard, and the left-handed poses, are made from the first;
  - some rules hang on a guard's name: `LINES`, `EDGE` and `OVER` in `flow.py`, `WIND`, and the camera's `TURN` in `stage.gd`.
- **Order of work:** the moves first, and saved; then strokes, then winds, which build on them. For moves: `warm.py`; for what has a fault or is clearly rougher, the passes of `flow.py` (without `undo`, which turned the 12 steps round).
- **What still has a fault** goes through a third guard, which the app can already play, and the report names it. Two kinds may not: a move that leads into the start of a cut, and the cuts, thrusts and winds themselves. If one of those stays faulty, the change is not released and you are asked.
- **What is clean but stays rough** is released and listed.

### 4. Checks: each motion once

| Check | Which motions |
|---|---|
| Body, forces, blade through the body | every one that changed |
| **New:** same kind, same direction of step, same leading edge, blow at the same place and time | every one that changed |
| Overlap with the next move | only pairs the app plays with an overlap (`acts_joins.py`, a few minutes) |
| Random chains, and a blind judge with planted faults | a sample |

For a guard move the full pair test can go. It begins and ends at rest, so the next one may simply start when it has ended. That is **not** true for strokes: 21 of 53 short strokes and 4 of 15 winds begin or end with the point still moving faster than 0.3 m/s [M]. The short strokes are therefore tested with the move before them. The four winds are different: they start out of the bind, not after a guard, and are tested in Spar.

A pair without a tested overlap must be written as 0, not left out. The app reads a missing one as 0, our own page and the chain test read it as the longest, 0.3 s.

One change to the store goes with this. A motion counts as good when it fits its guards and passed the checks. Today its stamp also holds the text of the solver, so any better solver makes hundreds of good moves look out of date.

### 5. Release in one go

Store, fingers, app data for guards, Duel and Spar, pictures and the 35 cards are all built in the worktree of the change. Nothing else sees them until the app's tests pass there. Then one commit, a merge, and the phone. Going back is `git revert` and one build.

## How to build it

**First step, and perhaps the only one: do it on Zornhut**, whose head is tilted.

1. The limits for all guards, and the picture of a new Zornhut. **Stop for your yes.**
2. `guard.py` around the existing tools: the worktree, the table of what depends on what, a `restore` for the winds, and the test that a move still means the same.
3. Release to the phone.

It is done when: today's Ochs change, replayed, names all 54 moves and the 12 stored strokes and winds that were out of date (a 13th was new); Zornhut reaches the phone without a hand-typed step in between; no motion has a fault it did not have before.

Then we look at what was slow or went wrong, and build more only for that. Nebenhut and Schrankhut come next and will show whether it holds.

The picture should come within minutes of the remark [I]. For the rest I give no time: Zornhut has 48 moves, four of the seven cuts start there, and cuts have only been carried through small changes. Its run will give the first real figure.

## What the Zornhut showed

- **Followed by themselves:** 92 of 93 moves without a fault in ten minutes, 11 processes [M]. The last one is its own `-back` twin again. Two came out clearly rougher.
- **What no old check saw:** seven moves with other feet, two with another route, a Krumphau that missed the hands (ENGINE.md, 170 and 171). The test of the meaning found all of them.
- **Strokes took longer than moves:** six followed, the right Zwerchhau needed the film again. Their timed versions and the overlaps after them took about an hour, most of the whole run.
- **The full pair test at the guard** (3,726 joins, 17 minutes) found no fault. It can go, as planned in part 4.
- **Hand-typed steps remained**, so the goal "without a hand-typed step in between" is not reached.

## Left out on purpose

- **A new bending method.** We tried one: 96 of 137 clean, no better than `warm.py` where both ran.
- **Poses computed from rules**, for the reason in part 2.
- **Moves made live in the app.** 98 of 137 bent moves had a fault before the solver corrected them [M]. That goal stays in `ENGINE.md`, step E.
- **Every move through one middle guard.** It would cut the number of moves sharply, but you asked to go straight from one guard to another.
- **Solvers that record what they used, and version numbers for the checks.** The table by hand and one full check are enough for the first guards.
- **Building only what changed.** The whole app data takes about three minutes.

## Not known yet

1. When a rougher path is visible. The limit here is 60 points in `ugly()` (`flow.py`), our own number. Somebody has to look at a dozen moves side by side.
2. How long the second pass takes for the rougher third.
3. Whether cuts keep their hit when their guard changes a lot. Only small changes were carried so far.

## What the review changed

A separate agent checked the design against code and data twice.

- **First round:** the design had a new bending tool, a rule that sorted changes by the swing of the elbow, a file of tests for every guard and a background job for overlaps. The agent showed that a missing overlap means opposite things in two places, that strokes do not start at rest, that winds and duel actions hide where they take their bodies from, and that `warm.py` had never been compared. We checked these points, ran the comparison and cut all four parts.
- **Second round:** a work folder alone would have solved the winds for the old guard, a third guard is no way out for moves that lead into a cut, and the promised hour had no basis. All three are corrected above.
