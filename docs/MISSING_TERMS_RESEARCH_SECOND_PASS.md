# Missing Terms Research, Second Pass

Audited: 2026-04-18

Purpose: identify additional likely-missing glossary entries after the first expansion pass and the later accuracy/pruning pass.

Method:
- Compared the current live datasets against named source vocabulary on Wiktenauer.
- Favored terms that are:
  - explicitly named in the source tradition, or
  - structurally important enough that their absence leaves a real discoverability gap.
- Rejected terms that looked mostly like modern teaching shorthand unless the source support was still strong enough to justify inclusion.

Current live counts reviewed:
- Fiore: 39
- Vadi: 30
- Meyer: 24
- Liechtenauer: 29

## Fiore Longsword

Second-pass result: Fiore is now fairly complete on guards, blows, turns, and the best-known wide-play terms. The remaining real gap is close-play bind vocabulary.

### High-priority additions

- `Ligadura Mezana`
  - Why it matters: Fiore explicitly names the middle bind and cross-references it between dagger, sword in armor, sword in one hand, and sword in two hands. That makes it stronger than a casual play-description term.
  - Why it is still missing: the current Fiore set has `Zogho Stretto`, `Mezza Spada`, and `Coverta`, but not the named bind itself.
  - Sources:
    - https://wiktenauer.com/wiki/Fiore_de%27i_Liberi/Sword_in_Two_Hands/Narrow_Play
    - https://wiktenauer.com/wiki/Fiore_de%27i_Liberi/Sword_in_Armor
    - https://wiktenauer.com/wiki/Fiore_de%27i_Liberi/Sword_in_One_Hand

- `Ligadura Sottana`
  - Why it matters: Fiore also names the lower bind in armored sword material. If `Ligadura Mezana` is present, the lower companion term becomes more useful and less orphaned.
  - Caution: lower confidence than `Ligadura Mezana` for unarmored two-handed-sword discoverability, but still source-attested.
  - Sources:
    - https://wiktenauer.com/wiki/Fiore_de%27i_Liberi/Sword_in_Armor
    - https://wiktenauer.com/wiki/Fiore_de%27i_Liberi/Dagger/7th_master

### Medium-priority additions

- `Incrosada` / crossing-at-the-sword entry
  - Why it matters: Fiore repeatedly organizes decision-making around the crossing, especially in wide and narrow play.
  - Caution: I did not find a clean standalone headword page for this on Wiktenauer, so this is more of a structural concept recommendation than a confident immediate add.

### Fiore conclusion

- Best next Fiore add: `Ligadura Mezana`
- Good optional companion: `Ligadura Sottana`
- Fiore otherwise looks mature enough that future additions should stay conservative.

## Vadi Longsword

Second-pass result: Vadi is tighter than before, but the current set still underrepresents some of his explicit edge/blow-family language.

### High-priority additions

- `Falso`
  - Why it matters: Vadi explicitly distinguishes false and true edge in his sword theory. This is direct source vocabulary, not a modern extrapolation.
  - Why it is still missing: the dataset has `Taglio`, `Mandritto`, `Roverso`, and `Stramazzone`, but not the named false-edge term that helps connect them.
  - Sources:
    - https://wiktenauer.com/wiki/Vadi

- `Diritto`
  - Why it matters: paired with `Falso` in Vadi's edge-language and directly referenced in the chapter on thrusts and cuts.
  - Why it is still missing: without `Diritto`, the app has Vadi's directional cuts but not his explicit edge-pair vocabulary.
  - Sources:
    - https://wiktenauer.com/wiki/Vadi

### Medium-priority additions

- `Mezani` / middle blows
  - Why it matters: Vadi's seven-blows discussion explicitly includes two middle blows.
  - Caution: naming and singular/plural handling need care. This should only be added if the entry is framed as Vadi's middle-line blow family, not as a fake precision term.
  - Sources:
    - https://wiktenauer.com/wiki/Vadi

- `Stretto` as a dedicated Vadi entry
  - Why it matters: Vadi clearly uses the largo/stretto distinction in his theory.
  - Caution: you already have `stretta`, which may be enough depending on how you want to normalize the Italian spelling and gender in the UI. This may be an alias problem rather than a missing-term problem.
  - Sources:
    - https://wiktenauer.com/wiki/Vadi

### Vadi conclusion

- Best next Vadi adds: `Falso`, `Diritto`
- Optional after that: a carefully worded `Mezani`

## Meyer Longsword

Second-pass result: Meyer is still the thinnest dataset relative to the richness of his named handworks and secondary positions. This is the largest remaining discoverability gap in the app.

### High-priority additions

- `Mittelhut`
  - Why it matters: Meyer explicitly introduces the Middle Guard in longsword and uses it to teach the Rose. It is a real named guard, not just a hidden transition.
  - Why it is still missing: the current Meyer set has `Mittelhau` but not `Mittelhut`, which is an obvious lookup gap.
  - Sources:
    - https://wiktenauer.com/wiki/Mittelhut
    - https://wiktenauer.com/wiki/Rosen

- `Hengen`
  - Why it matters: Meyer gives this as a named hanging action directly tied to Plow and subsequent winding. It is one of the clearest missing handworks.
  - Why it is still missing: the current set has `Hangort`, but not the active handwork `Hengen`.
  - Sources:
    - https://wiktenauer.com/wiki/Hengen
    - https://wiktenauer.com/wiki/Category%3AHandworks_%28Meyer%29

- `Rinde`
  - Why it matters: this is one of Meyer's distinctive circular deceiving actions and appears directly in his longsword teaching.
  - Why it is still missing: the current set has guards and major cuts, but not this very Meyer-flavored device.
  - Sources:
    - https://wiktenauer.com/wiki/Rinde
    - https://wiktenauer.com/wiki/Rosen

- `Zirckel`
  - Why it matters: it appears directly in Meyer's description of circling blade-work and supports both `Rinde` and `Rosen`.
  - Caution: this is more of a supporting action concept than a first-line beginner term, but it is still source-facing and useful.
  - Sources:
    - https://wiktenauer.com/wiki/Rosen
    - https://wiktenauer.com/wiki/Category%3AHandworks_%28Meyer%29

### Medium-priority additions

- `Binden`
  - Why it matters: Meyer absolutely lives in the bind even if the term is cross-traditional. Users will search for it.
  - Sources:
    - https://wiktenauer.com/wiki/Binden
    - https://wiktenauer.com/wiki/Category%3AHandworks_%28Meyer%29

- `Bleiben`
  - Why it matters: paired conceptually with staying in the work rather than instantly disengaging.
  - Caution: useful, but less urgent than `Hengen` or `Rinde`.
  - Sources:
    - https://wiktenauer.com/wiki/Category%3AHandworks_%28Meyer%29

- `Verschieben`
  - Why it matters: clearly named Meyer handwork with direct technical use.
  - Sources:
    - https://wiktenauer.com/wiki/Verschieben

### Meyer conclusion

- Best next Meyer adds: `Mittelhut`, `Hengen`, `Rinde`
- After that: `Zirckel`, `Binden`, `Verschieben`

## Liechtenauer Longsword

Second-pass result: the core is solid, but the current set still does not cover all of the high-value Hauptstücke and verse-level support terms users expect from a Liechtenauer glossary.

### High-priority additions

- `Überlaufen`
  - Why it matters: it is one of the 17 Hauptstücke and is still absent, which is a real doctrinal hole.
  - Sources:
    - https://wiktenauer.com/wiki/%C3%9Cberlaufen

- `Hande Trucken`
  - Why it matters: also one of the 17 Hauptstücke and a common lookup term in German longsword discussions of wrist cuts and post-bind work.
  - Sources:
    - https://wiktenauer.com/wiki/Hande_Trucken

- `Versetzen`
  - Why it matters: even though the app already has `Vier Versetzen` as a source in research notes and has `Absetzen` as a technique, the broader term `Versetzen` itself still matters in the verses and glosses as the displacement/counteraction concept.
  - Why it is still missing: users searching for the base term itself will not find it.
  - Sources:
    - https://wiktenauer.com/wiki/Liechtenauer
    - https://wiktenauer.com/wiki/Vier_Versetzen

### Medium-priority additions

- `Ansetzen`
  - Why it matters: it appears directly in the verses on the four displacements and refers to setting the point on the opponent/four openings.
  - Caution: this one is less commonly surfaced in beginner glossaries, so it should be added only if you want stronger verse-level completeness.
  - Source and inference:
    - The term is discussed in Wiktenauer's Liechtenauer notes on the four displacements.
    - This is an inference from the verse and glossary notes rather than a dedicated technique page:
      - https://wiktenauer.com/wiki/Liechtenauer

- `Schnitt`
  - Why it matters: slices/cuts in contact recur throughout the gloss tradition and pair naturally with your current bind vocabulary.
  - Caution: useful, but slightly less urgent than the missing Hauptstücke above.
  - Sources:
    - https://wiktenauer.com/wiki/Absetzen
    - https://wiktenauer.com/wiki/Category%3AOther_Techniques

- `Kron`
  - Why it matters: recognized German guard/technique term and sometimes expected by users even when not foregrounded in every beginner outline.
  - Caution: add only if you want broader German-term discoverability; it is less central than `Überlaufen`.
  - Sources:
    - https://wiktenauer.com/wiki/Kron

### Liechtenauer conclusion

- Best next Liechtenauer adds: `Überlaufen`, `Hande Trucken`, `Versetzen`
- Optional after that: `Ansetzen`, `Schnitt`

## Recommended Addition Order

If the goal is best payoff for the next content pass:

1. Meyer
   - `Mittelhut`
   - `Hengen`
   - `Rinde`

2. Liechtenauer
   - `Überlaufen`
   - `Hande Trucken`
   - `Versetzen`

3. Fiore
   - `Ligadura Mezana`
   - `Ligadura Sottana`

4. Vadi
   - `Falso`
   - `Diritto`

## Main Conclusion

- The biggest remaining gap is now Meyer, not Fiore or Vadi.
- Liechtenauer still needs a few canonical support terms to feel complete.
- Fiore's missing terms are narrower and mostly live in bind/close-play naming.
- Vadi should expand cautiously; the safest additions are explicit edge terms, not more speculative tactical labels.
