# Johannes Lecküchner's Langes Messer: Primary Sources, Guards, Strikes, and Footwork

Compiled 26 December 2026. Primary-source and video reference catalogue for building the 3D Langes Messer lexicon (stations, strikes, footwork, and guard-to-guard flow), matching the methodology of `oscar/meyer/research/CATALOGUE.md` and `oscar/liechtenauer/research/CATALOGUE.md`.

No third-party manuscript scans or video files are stored in git. All public-domain manuscript folios below are directly accessible via the Bayerische Staatsbibliothek (BSB) IIIF server (`api.digitale-sammlungen.de`).

## 1. Primary Sources

| Source | Contents | Digital ID / Scans | Licence |
|---|---|---|---|
| **Hans Lecküchner, BSB Cgm 582** (*Kunst des Messerfechtens*, Nuremberg, completed 19 Jan 1482) | 216 folios, **414 watercolor miniatures**: *Zettel*, 6 *Meisterhäue* (`3r–32v`), *Vier Leger* (`33r–35v`, `198v–203v`), *Schrankhut* (`17r–17v`), *Versetzen*, *Winden*, *Hängen*, *Ringen* & disarms. | `bsb00002184` (`https://api.digitale-sammlungen.de/iiif/presentation/v2/bsb00002184/manifest`) | Public domain (BSB MDZ) |
| **Hans Lecküchner, UB Heidelberg Cod. Pal. germ. 430** (1478) | Earlier text-only draft of the same *Langes Messer* treatise; cross-checked for terminology and footwork wording. | UB Heidelberg digital archive | Public domain |
| **Paulus Kal, BSB Cgm 1507** (*Fechtbuch*, c. 1470, ff. 71v–74v) | 7 full-page colored Messer plates: *Luginsland* (`71v`), high bind (`72r`), *Langer Ort* thrust (`73r`), *Übergreyffen* arm wrap & disarm (`73v–74v`). | `bsb00001840` (`https://api.digitale-sammlungen.de/iiif/presentation/v2/bsb00001840/manifest`) | Public domain (BSB MDZ) |
| **Codex Wallerstein, UB Augsburg Cod.I.6.4º.2** (c. 1470, ff. 29r–32v) | Augsburg-tradition Messer plays, winding (*Winden*), and close leverage. | UB Augsburg / Wiktenauer | Public domain |
| **Albrecht Dürer, Albertina MS 26-232** (c. 1512) | Messer sequences derived from the Augsburg/Wallerstein tradition; comparative posture check. | Albertina Vienna | Public domain |
| **Modern HEMA Reference Footage** (local scratch only, out of git) | Video 08 (*Lecküchner's langes messer guards*, front + side gym views), Video 09 (*Langes Messer Solo Training — Part II: Guards (Huten/Leger)*, 4K outdoor demos with *Cgm 582* quotes), Videos 02/07/10 (9 solved two-man & solo 3D mocap plays). | Local scratch only (copyright of creators; used for biomechanical verification, never copied into repo) | Reference only |

### Reading Conventions (Weapon & Off-Hand)
- **Weapon geometry (`weapon.py` `messer`):** single-edged blade `0.72 m`, riveted grip + hooked pommel `0.145 m` (`0.865 m` overall), mass `0.85 kg`, crossguard `0.15 m`, side-projecting **Nagel** (`-Y` in sword frame, guarding the back of the right hand in handshake grip).
- **Empty left hand (`hL: "free"`):** Lecküchner's illustrations in *Cgm 582* consistently keep the unarmed left hand tucked behind the back (`"keep your empty hand on your back, bringing it to your chest only when you close for grappling or Messer-taking"`). All 9 solo guard stations keep the empty left hand behind the back/lumbar, swinging subtly only for dynamic balance during steps and strikes.

---

## 2. The 9 Guard Stations (*Huten / Leger*)

| Station ID | German | English | Lead Foot | Hilt Height & Side | Point Target | Leading Edge Orientation | Primary *Cgm 582* Folio(s) | Video 09 / 08 Ref |
|---|---|---|---|---|---|---|---|---|
| `Luginsland` | Luginsland | Watchtower | Right (`R`) | High above/before head, arm extended | Up-forward (~45° above horizontal) | **Long edge** forward toward opponent | `33r` (left fig with pointing hand), `33v` (text: *setz deinen rechten fuß fur*), `200v`; Kal `71v` | Vid 09 `01:00–01:06`; Vid 08 `01:18–01:27` |
| `StierR` | Stier (rechts) | Bull (right) | Right (`R`) | High beside right side of head | Forward & slightly down to opponent's face | **Short edge** toward self, long edge outward/up, Nagel guarding right | `34r` (right fig), `35r` | Vid 09 `01:40–01:46`; Vid 08 `01:00–01:06` |
| `StierL` | Stier (links) | Bull (left) | Left (`L`) | High beside left side of head | Forward & slightly down to opponent's face | **Short edge** toward self, hilt before left side of head | `34r` (left fig & text: *stee mit deynem lincken fuß fur... zu der linckn seyttn*), `19r` | Vid 09 `01:32–01:38`; Vid 08 `01:08–01:12` |
| `EberR` | Eber (rechts) | Boar (right) | Left (`L`) | Low at right hip/thigh | Rising forward-up to opponent's face | **Short edge** upward, long edge downward | `33v` (left fig & text: *setz deinen lincken fuß fur*), `35v`, `198v` | Vid 09 `01:14–01:18`, `01:28`; Vid 08 `00:42–00:46` |
| `EberL` | Eber (links) | Boar (left) | Right (`R`) | Low at left hip/thigh | Rising forward-up to opponent's face | **Long edge** upward, short edge downward | `33v` (right fig), `35v` | Vid 09 `01:20–01:24`; Vid 08 `00:48–00:54` |
| `Bastei` | Bastei | Bastion | Right (`R`) | Low forward on stretched arm | Downward toward ground before lead foot | **Short edge** upward, long edge down/back | `33r` (right fig & text: *setz deinen rechten fuß vor*), `200r`, `200v` | Vid 09 `00:44–00:52`; Vid 08 `00:33–00:36` |
| `SchrankhutR` | Schrankhut (rechts) | Right Barrier | Left (`L`) | Low-mid at right flank | Downward toward ground to the right | **Short edge** toward opponent, arm coiled to spring | `17v` (left fig & text: *setz deinn linckn fuß fur... auff deinn rechtn seittn*) | Vid 09 `01:58–02:02`, `02:10–02:14` |
| `SchrankhutL` | Schrankhut (links) | Left Barrier | Right (`R`) | Low barred across body to left flank | Downward toward ground to the left | **Short edge** toward opponent, barred across chest/hip | `17r` (right fig & text: *setz deinn rechtn fuß vor... auff deinn linckn seittn*) | Vid 09 `01:50–01:56` |
| `LangerOrt` | Langer Ort | Long Point | Right (`R`) | Chest/shoulder height, arm stretched full | Straight forward into opponent's face/throat | **Long edge** down/slightly outward, point online | `4r` (right fig), `200v` (right fig); Kal `73r` | Vid 09 `02:16–02:36` |
| `Wacht` | Wacht | The Watch | Right (`R`) | High beside right shoulder/head, elbow bent | Nearly vertical upward | **Long edge** forward toward opponent | `63v` (left fig), `186r` (left fig), `199r` (right fig) | — |
| `BasteiL` | Bastei (links vor) | Bastion (left lead) | Left (`L`) | Low on right side, arm stretched | Downward toward ground | **Short edge** upward, long edge down/back | `200r` (text: *setz deinen lincken fuß fur*), `202v` | — |
| `Sprechfenster` | Sprechfenster | Speaking Window | Left (`L`) | Chest height, arm extended forward | Straight forward into opponent's face | **Long edge** down/outward, point testing bind | `64r` (left fig & text: *setz deynen lincken fuß fur*) | — |
| `HangenderOrt` | Hangender Ort | Hanging Point | Right (`R`) | High-forward before forehead | Sunk diagonally down toward chest | **Long edge** outward/up, covering head while threatening chest | `5v` (left fig & text: *senck im den hangendn ortt in sein prust*) | — |
| `GewappneteHand` | Gewappnete Hand | Half-Messer (Armed Hand) | Right (`R`) | Hilt high right, left hand bracing mid-blade | Forward-down toward opponent's chest | Two-handed close-range leverage for thrusts, throat presses & pommel strikes | `140r` (left fig), `139v`, `158r` | — |

### Detailed Source Notes per Guard

1. **`Luginsland` (Watchtower)** — *Cgm 582* fol. `33r` (left figure, grey hose, **right foot forward**, arm raised high-forward, empty left hand behind lumbar, indicated by the painted pointing hand in the left margin), `33v` (*"Item dy ander hut oder leger ist der luginslandt. Schick dich dar ein alzo: setz deinen rechten fuß fur vnd halt dein messer mit außgerecktem arm hoch fur dein haubt vnd dy lang schneid oder scharpff schneid gegn dem man stee, als obn gemalt stett da du ein handt gemalt sichst"* — *"Set your right foot forward and hold your Messer with outstretched arm high before your head with the long/sharp edge toward the man, as painted above where you see a hand painted"*), and `200v`. Also Paulus Kal *Cgm 1507* fol. `71v`. Scan: `https://api.digitale-sammlungen.de/iiif/image/v2/bsb00002184_00069/full/1000,/0/default.jpg` (`33r`), `..._00402/full/1000,/0/default.jpg` (`200v`). **Rating: A.**
2. **`StierL` & `StierR` (Bull, left & right)** — *Cgm 582* fol. `34r` left figure (grey hose, **left foot forward**, hilt high before the left side of the head, text: *"stee mit deynem lincken fuß fur vnd halt dein messer zu der linckn seyttn mit dem geheltz fur das haubt das dy kurtz schneyd gegn dir stee vnd der ortt zu dem gesicht"* — *"stand with your left foot forward and hold your Messer to the left side with the hilt before the head, short edge toward you and point to the face"*) and right figure (yellow/pink, **right foot forward**, hilt high beside the right side of the head: *"in den Styrn auff der andern seyttn schick dich wie vndn gemalt stet"*). Scan: `https://api.digitale-sammlungen.de/iiif/image/v2/bsb00002184_00071/full/1000,/0/default.jpg` (`34r`). **Rating: A.**
3. **`EberR` & `EberL` (Boar, right & left)** — *Cgm 582* fol. `33v` (left figure grey, **left foot forward**, hilt at right hip, *"setz deinen lincken fuß fur vnd halt dein messer pey dein rechten peyn auff der rechten seyttn mit dem geheltz neben der hüff das dy stumpff schneid obn stee vnd der ortt fursich auff stee dem man zu dem gesicht"*; right figure yellow/pink, **right foot forward**, hilt at left hip with long edge upward), `35v`, and `198v`. Scan: `https://api.digitale-sammlungen.de/iiif/image/v2/bsb00002184_00070/full/1000,/0/default.jpg` (`33v`). **Rating: A.**
4. **`Bastei` (Bastion)** — *Cgm 582* fol. `33r` (right figure, yellow hose, **right foot forward**, stretched low arm, point down toward earth) and `200r` (right figure). Text (`33r`): *"Item das erst leger oder hüt heysset dy pastey. Schick dich in dy alzo: setz deinen rechten fuß vor vnd halt dein messer mit gestracktem arm vor dir mit dem ortt auff der erdn das dy kurtz schneyd obn stee"* (*"Set your right foot forward and hold your Messer with an outstretched arm before you, point upon the earth, short edge above"*). Scan: `https://api.digitale-sammlungen.de/iiif/image/v2/bsb00002184_00069/full/1000,/0/default.jpg` (`33r`), `..._00401/full/1000,/0/default.jpg` (`200r`). **Rating: A.**
5. **`SchrankhutL` & `SchrankhutR` (Barrier Guard, left & right)** — *Cgm 582* fol. `17r` (right figure, **right foot forward**, point on ground to the left: *"setz deinn rechtn fuß vor vnd hallt dein messer mit dem ortt auff der erdn auff deinn linckn seittn das dy stumpff schneid gegn dem man stee"*) and `17v` (left figure, **left foot forward**, point on ground to the right: *"setz deinn linckn fuß fur vnd halt dein messer mit dem ortt auff deinn rechtn seittn das der ortt auff der erdn stee vnd dy kurtz schneid gegn dem man stee"*). Scan: `https://api.digitale-sammlungen.de/iiif/image/v2/bsb00002184_00037/full/1000,/0/default.jpg` (`17r`), `..._00038/full/1000,/0/default.jpg` (`17v`). **Rating: A.**
6. **`LangerOrt` (Long Point)** — *Cgm 582* fol. `4r` (right figure driving straight thrust with **right foot forward**, *"senck lanck ortt prüst sticht"*) and `200v` (right figure thrusting straight against *Luginsland*), plus Paulus Kal *Cgm 1507* fol. `73r`. Rated by Lecküchner as the single best defense in the Messer. Scan: `https://api.digitale-sammlungen.de/iiif/image/v2/bsb00002184_00011/full/1000,/0/default.jpg` (`4r`). **Rating: A.**

---

## 3. Canonical Strikes & Master Strikes (*Meisterhäue* & Common Cuts)

| Strike | German | *Cgm 582* Folio | Leading Edge | Footwork Pairing | Flow Lines (`from → to`) |
|---|---|---|---|---|---|
| **Wrath Cut** | *Zornhau* | `3r–4v` | Long edge (`+1`) | Passing step forward (*Vorschritt*) | `Wacht → LangerOrt`, ending with the point at the face (3v) |
| **Waker** | *Wecker* | `15r`, `19r`, `21r–22r` | Long edge (`+1`) into high point | **Offline leap right** (*Springen / Seitenschritt*) | `SchrankhutR → StierL`, `EberR → StierL`, `Luginsland → StierL` |
| **Disarming / Scaffolding Cut** | *Entrüsthau* | `25r`, `46v`, `81v`, `84r` | Short/blunt edge (`-1`) or strong | **Offline leap right** with the right foot (*Springen / Seitenschritt*); our moves still leap left | `SchrankhutL → StierR`, `Bastei → StierR`, `EberL → StierR` |
| **Constrainer** | *Zwinger* | `28v` | Short/blunt edge (`-1`) over blade | Passing step forward | `BasteiL → LangerOrt`, left foot in front at first (28v) |
| **Endangering Cut** | *Geférhau* | `29r–29v` | Long edge (`+1`), arm stays high, the point sinks to face or chest | Spring with the right foot, the left was in front | `Luginsland → EberR`, `Luginsland → SchrankhutR`, `Luginsland → Bastei` |
| **Waver** | *Wincker* | `30r` | Begins as a blow with the long edge, turns in the blow and hits with the short edge, then goes through to the other side | Passing step forward | `StierR → StierL`, `StierL → StierR`, `StierR → EberL` |
| **High Cut** | *Oberhau* | `3v`, `69v` | Long edge (`+1`) | Passing or gathering step | `Luginsland → LangerOrt`: after each blow fall into the point (39r, 38v) |
| **Rising Cut** | *Unterhau* | `33r`, `200r` | The short edge (`-1`) goes first, mostly from the left (65r) | Right foot first, the left one after | `SchrankhutL → LangerOrt` |
| **Thrust / Long Point** | *Stich / Langer Ort* | `4r`, `200v`; Kal `73r` | Point online (`thrust`) | Passing or lunge step | Any guard `→ LangerOrt` (especially `Bastei`, `EberR`, `EberL`, `StierR`, `StierL`, `SchrankhutR`) |

---

## 4. Canonical Messer Footwork (*Fußarbeit*)

Derived from Lecküchner *Cgm 582* (`66v`, `185v`, `186r`, `201v`, plus the balance proverb *"just as if standing on a set of scales"*) and verified biomechanically against our 9 filmed Messer plays:

| Term | German | Role in Flow Engine (`step`) | Mechanics & Application |
|---|---|---|---|
| **Passing Step** | *Schreiten / Vorschritt* | `pass` | Rear foot passes forward past the standing foot (`~0.75–1.05 m`), landing together with the cut or thrust; swaps lead foot (`L ↔ R`). |
| **Gathering Step & Lunge** | *Nachschritt / Ausfall* | `gather` | Lead foot advances (`~0.28–0.35 m`) with the cut or thrust while the rear foot follows to preserve guard stance and measure without swapping lead (`L → L` or `R → R`). |
| **Offline Leap / Side Step** | *Springen / Seitenschritt* | `offline` | Explosive diagonal-lateral step off the centerline (`±0.26 m` lateral + forward advance) powering *Wecker* (stepping right offline against *Stier*) and *Entrüsthau* (the text leaps right against *Luginsland*; our moves still go left). |
| **Retreating Step** | *Rückschritt / Abzug* | `back` | Front foot steps back past the rear foot to widen measure, fall back into *Bastei* / *Schrankhut*, or exit cleanly after a thrust (*Abzug*). |
| **Circular Stepping** | *Umbeschreiten* | Chain of `offline` + `pass` | Pivoting and stepping around the opponent's flank in close measure to win the outside line for *Winden*, *Durchlaufen*, and *Messer Nehmen*. |
| **Standing on the Scales** | *Auf der Waage stehen* | Zero-moment-point balance (`verify.py`) | Centered, poised weight distribution (*"wie auf einer Waage"*) allowing instantaneous shift forward, back, or offline without telegraphing or over-committing (`sway < 3 cm` in guards, `< 6 cm` in motion). |

---

## 5. Cross-Reference: 9 Extracted 3D Motion-Capture Messer Plays

These 9 real-footage 3D mocap plays (already verified in `oscar/meyer/motion/specs/messer_*.json`) serve as empirical ground truth for Messer timing, step length, blade speed, and close-quarters kinematics:

1. `messer_uebergreyffen-a` (Paulus Kal *Cgm 1507* `73v–74v`, Video 10) — *Übergreyffen* left-shoulder continuation & over-elbow arm pin.
2. `messer_hauptstueck-a` (Video 07) — High bind & straight *Stich* to chest.
3. `messer_solo_cut-a` (Video 09, 4K solo) — *Luginsland → Oberhau → Bastei → Eber* solo flow.
4. `messer_sources-a` (Video 02) — High bind & over-the-top counter head cut.
5. `messer_oberhau_bind-a` (Video 07) — *Luginsland → Oberhau* into horizontal parry/bind (`0` human faults).
6. `messer_bastei_winden-a` (Video 07) — *Bastei* entry into rising cross-bind & *Winden*.
7. `messer_kal_thrust-a` (Video 02, Paulus Kal) — Cross-bind, free-hand wrist trap & *Langer Ort* head thrust.
8. `messer_unterhau_thrust-a` (Video 02, Source 4) — Low *Eber* beat & straight chest thrust.
9. `messer_leckuechner_counter-a` (Video 10, Lecküchner *Cgm 582* `158r`) — Low guard into rising *Stier* counter against *Oberhau*.
