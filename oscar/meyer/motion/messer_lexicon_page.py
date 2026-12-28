"""messer_lexicon_page.py OUT [EXPORT_DIR] : builds data/lexicon.js for the Isolated Messer Lexicon (Guards, Strikes, Parries/Binds, Footwork) with verbatim 1482 German and English translations."""
import json, shutil, sys
from pathlib import Path
from messer_flow import GUARD_SPECS

OUT = Path(sys.argv[1])
EXP = Path(sys.argv[2]) if len(sys.argv) > 2 else None
DATA = OUT / 'data'
(DATA / 'parries').mkdir(parents=True, exist_ok=True)

# (hud, quoteDe, quoteEn, desc) — transcribed directly from BSB Cgm 582 (1482) scans
GUARD_INFO = {
    'Luginsland': (
        'Right foot forward, right arm stretched high before the head with the long edge toward the opponent, empty left hand behind the back.',
        'Item dy ander hut oder leger ist der luginslandt. Schick dich dar ein alzo: setz deinen rechten fuß fur vnd halt dein messer mit außgerecktem arm hoch fur dein haubt vnd dy lang schneid oder scharpff schneid gegn dem man stee, als obn gemalt stett da du ein handt gemalt sichst.',
        'Item, the second ward or guard is the Luginsland [Watchtower]. Set yourself into it thus: set your right foot forward and hold your Messer with an outstretched arm high before your head, so that the long or sharp edge stands toward the man—as is painted above [on fol. 33r], where you see a hand painted.',
        'Both Lecküchner\'s 1482 text (fol. 33v) and the miniature on fol. 33r (indicated by the pointing hand in the margin) explicitly place the right foot forward. High watchtower posture commanding the upper line for descending cuts and Geférhau.',
    ),
    'StierR': (
        'Right foot forward, hilt raised high beside the right side of the head, point angled forward-down to the opponent\'s face, Nagel guarding right.',
        'Item in den Styrn auff der andern seyttn schick dich wie vndn gemalt stet.',
        'Item, into the Stier [Bull] on the other [right] side, set yourself as is painted below [fol. 34r, right figure: right foot forward, hilt high beside the right side of the head, point forward-down].',
        'Matches fol. 34r right figure (yellow/pink): right foot forward, hilt carried high on the right side to catch high cuts and wind into descending face thrusts.',
    ),
    'StierL': (
        'Left foot forward, hilt high beside the left side of the head, short edge toward yourself, point aimed forward-down at the opponent\'s face.',
        'Die vierdt hut heysset der Stir. Schick dich in den alzo: stee mit deynem lincken fuß fur vnd halt dein messer zu der linckn seyttn mit dem geheltz fur das haubt das dy kurtz schneyd gegn dir stee vnd der ortt zu dem gesicht.',
        'The fourth ward is called the Stier [Bull]. Set yourself into it thus: stand with your left foot forward and hold your Messer to the left side with the hilt before the head, so that the short edge stands toward you and the point toward the face.',
        'Matches both fol. 34r text and fol. 34r left figure (grey): left foot forward, hilt raised high before the left side of the head with the blade hanging forward like a bull\'s horn.',
    ),
    'EberR': (
        'Left foot forward, hilt low beside the right hip, short (blunt) edge upward, point rising toward the opponent\'s face like a boar\'s tusk.',
        'Item in den Eber schick dich alzo: setz deinen lincken fuß fur vnd halt dein messer pey dein rechten peyn auff der rechten seyttn mit dem geheltz neben der hüff das dy stumpff schneid obn stee vnd der ortt fursich auff stee dem man zu dem gesicht.',
        'Item, into the Eber [Boar] set yourself thus: set your left foot forward and hold your Messer by your right leg on the right side with the hilt beside the hip, so that the blunt [short] edge stands above and the point stands forward and upward toward the man\'s face.',
        'Matches fol. 33v text and left figure (grey): left foot forward, hilt low at right hip, coiled to set aside incoming thrusts and shoot Langer Ort upward.',
    ),
    'EberL': (
        'Right foot forward, hilt low beside the left hip, long (sharp) edge upward, point rising toward the opponent\'s face.',
        'Item du solt den Eber treybn auch vo der linckn seyttn mit dem messer vnd schick dich in dy hutt alzo: halt dein messer neben deiner linckn seyttn neben bey der hüff das dy lang schneyd obn gewendt sy vnd das geheltz sy ein wenygk gesenckt gegn der erdn vnd der ortt vbersich stee dem man zu dem gesicht, wie vndn gemalt stet.',
        'Item, you should also work the Eber from the left side with the Messer, and set yourself into the ward thus: hold your Messer beside your left side near the hip, so that the long edge is turned upward and the hilt is sunk a little toward the earth and the point stands upward toward the man\'s face, as is painted below.',
        'Matches fol. 33v right figure (yellow/pink): right foot forward, blade low at the left hip with the long edge turned upward.',
    ),
    'Bastei': (
        'Right foot forward, stretched right arm low before the body, point angled toward the earth, short edge upward.',
        'Item das erst leger oder hüt heysset dy pastey. Schick dich in dy alzo: setz deinen rechten fuß vor vnd halt dein messer mit gestracktem arm vor dir mit dem ortt auff der erdn das dy kurtz schneyd obn stee.',
        'Item, the first guard or ward is called the Bastei [Bastion]. Set yourself in it thus: set your right foot forward and hold your Messer with an outstretched arm before you, with the point upon the earth, so that the short edge stands above.',
        'Both Lecküchner\'s 1482 text (fol. 33r) and the right figure on fol. 33r explicitly put the right foot forward. Invites high attacks and strips them upward into Langer Ort.',
    ),
    'SchrankhutR': (
        'Left foot forward, hilt low at the right flank, point angled to the ground on the right, short edge turned toward the opponent.',
        'Item alzo schick dich in dy schranckhuet deinn rechtn seittn: wenn du mit dem zuvechtn zu dem man kumbst, so setz deinn linckn fuß fur vnd halt dein messer mit dem ortt auff deinn rechtn seittn das der ortt auff der erdn stee vnd dy kurtz schneid gegn dem man stee.',
        'Item, thus set yourself into the Schrankhut [Barrier Guard] on your right side: when you come to the man in the onset, set your left foot forward and hold your Messer with the point on your right side, so that the point stands upon the earth and the short edge stands toward the man.',
        'Matches fol. 17v text and left figure (yellow/pink): left foot forward, point down on the right side, coiled to spring right offline with the Wecker.',
    ),
    'SchrankhutL': (
        'Right foot forward, arm barred low across the torso to the left flank, point toward the ground on the left, short edge toward opponent.',
        'Item wiß das dy schranckhuet ist gutt... wenn dw mit dem zuvechtn zu dem man kumbst, so setz deinn rechtn fuß vor vnd hallt dein messer mit dem ortt auff der erdn auff deinn linckn seittn das dy stumpff schneid gegn dem man stee.',
        'Item, know that the Schrankhut [Barrier Guard] is good... when you come to the man in the onset, set your right foot forward and hold your Messer with the point upon the earth on your left side, so that the blunt [short] edge stands toward the man.',
        'Matches fol. 17r text and right figure (yellow/pink): right foot forward, arm barred across to the left, launching point for Entrüsthau and Wecker from the left.',
    ),
    'LangerOrt': (
        'Right foot forward in an extended lunge, arm stretched full before the chest, point aimed straight into the opponent\'s face.',
        'Zornhaw ortt auff dich gericht / haw das recept senck lanck ortt prust sticht.',
        'When the Zornhau point is directed against you, strike the counter, sink the Long Point and thrust to the chest.',
        'Matches fol. 4r right figure (yellow/pink), fol. 200v right figure, and Paulus Kal Cgm 1507 fol. 73r: right foot forward, stretched straight arm driving the point online—rated by Lecküchner as the surest defense in the Messer.',
    ),
    'Wacht': (
        'Right foot forward, elbow bent near the right shoulder/head with the Messer held high and nearly vertical, long edge facing forward.',
        'Item ste mit deynem rechtn fuß fur... halt dein messer hoch auff deiner rechtn seyttn.',
        'Stand with your right foot forward and hold your Messer high upright beside your right side/head, coiled to cut down sharply.',
        'High chambered watch posture shown on Cgm 582 fols. 63v (left fig), 186r (left fig), and 199r (right fig): tighter and better protected from hand snipes than outstretched Luginsland, primed for Zornhau Ort and Mittelhau.',
    ),
    'BasteiL': (
        'Left foot forward, right arm stretched low on the right side with the point toward the ground and short edge upward.',
        'Item will du dich auß der pastey wern... so setz deinen lincken fuß fur vnd hallt das messer mit dem ortt gegn der erdn... so du lygst in der hutt pastey auff deiner rechtn seyttn so der linck fuß vor stett.',
        'Item, if you wish to defend yourself out of the Bastei... set your left foot forward and hold the Messer with the point toward the earth... when you lie in the guard Bastei on your right side with the left foot standing forward.',
        'Follows Lecküchner\'s explicit text on fols. 200r and 202v for the left-lead right-side Bastei (note: the illuminator on fol. 200r painted the mirror leg, whereas the text explicitly specifies left foot forward). Invites high strikes to rise underneath into Langer Ort.',
    ),
    'Sprechfenster': (
        'Left foot forward, arm extended forward at chest height with the point held online toward the opponent\'s face to test the bind.',
        'Item aber ein durchwechslen: wenn du mit dem zuvechtn zu im kumbst so setz deynen lincken fuß fur vnd halt im den langen ortt gegn dem gesicht.',
        'Item, another changing-through: when you come to him in the onset, set your left foot forward and hold the Long Point toward his face.',
        'Matches Cgm 582 fol. 64r text and left figure: left-lead extended point-forward testing posture (Sprechfenster) forcing the opponent to react so you can feel his pressure (Fühlen) or slip beneath (Durchwechseln).',
    ),
    'HangenderOrt': (
        'Right foot forward, hilt raised high before the forehead while the point sinks diagonally downward toward the opponent\'s chest.',
        'Will er zwerch schlagen zu den orn / Senck ortt zu prust wiltu in betorn... so senck im den hangendn ortt in sein prust vnd scheub in mit dem messer alzo von dir.',
        'If he wants to strike thwart to the ears, sink the point to the chest if you wish to confound him... sink the hanging point into his chest and shove him away from you with the Messer.',
        'Matches Cgm 582 fol. 5v text and left figure: raised hilt screens high thwart blows to the head while the diagonally sunken point drives straight into the chest.',
    ),
    'GewappneteHand': (
        'Right foot forward, right hand holding the hilt high beside the right temple while the free left hand braces the middle of the blade (Half-Messer).',
        'Item du magst auch durchwechslen mit dem kurtzn ortt vnd thu dem also so du lygst vor im mit gewappnder handt... Indes fall in dy stich schnitt oder haw.',
        'Item, you may also change through with the short point, and do it thus when you lie before him with the armed hand [left hand on the blade]... Indes fall into the thrust, slice, or cut.',
        'Matches Cgm 582 fol. 140r text and left figure (see also fols. 139v & 158r): Lecküchner\'s signature Half-Messer (Gewappnete Hand) posture providing two-handed close-quarters leverage for short-point thrusts, throat presses, and pommel strikes.',
    ),
}

guards = [
    dict(
        id=f'guard_{k}', kind='guard', guard=k,
        name=sp['german'], english=sp['english'],
        badge=f"{'Left' if sp['lead'] == 'L' else 'Right'} lead",
        source=sp['folio'],
        plate=f'data/plates/{k}.jpg',
        plateCaption=f"Hans Lecküchner, BSB {sp['folio']} (1482)",
        hud=GUARD_INFO[k][0],
        quoteDe=GUARD_INFO[k][1],
        quoteEn=GUARD_INFO[k][2],
        desc=GUARD_INFO[k][3],
    )
    for k, sp in GUARD_SPECS.items()
]

STRIKE_ITEMS = [
    ('zornhau', 'Zornhau', 'Wrath Cut', 'Luginsland-SchrankhutL', 'Gathering lunge', 'Cgm 582 fol. 3r–4v',
     'Diagonal descending long-edge cut from Luginsland down into Left Barrier.',
     'Was auff dich wirt gericht, Zorenhaw ortt das gar pricht.',
     'Whatever is directed against you from above, the Zornhau with its point breaks it completely.',
     'The first of Lecküchner\'s six hidden master strikes: cuts diagonally with the long edge into an opponent\'s descending Oberhau to win the bind and immediately threaten Zornhau Ort.'),
    ('wecker', 'Wecker', 'Waker', 'SchrankhutR-StierL', 'Offline leap R', 'Cgm 582 fol. 15r, 17v, 19r',
     'Rousing long-edge cross-cut from Right Barrier into Left Bull with a lateral offline leap to the right.',
     'Ort zu gesicht, wecker ist wenden; mit schritten weit, wecker vil haw ist strecken.',
     'Point to the face, the Wecker turns it aside; whoever wakes well with wide steps stretches many strokes.',
     'Breaks the high Stier and low Eber: leap offline right out of the opponent\'s point line while sweeping the long edge onto his Messer and winding the point into his face.'),
    ('entrusthau', 'Entrüsthau', 'Disarming Cut', 'SchrankhutL-StierR', 'Offline leap L', 'Cgm 582 fol. 25r, 46v',
     'Dislodging short-edge cut from Left Barrier into Right Bull with a lateral offline leap to the left.',
     'Der entrust nymbt was von obn dar kumbt.',
     'The Entrüsthau takes away whatever comes down from above.',
     'Breaks Luginsland and every descending stroke: step offline left, meet his blade with strong leverage or short edge, and command the upper line.'),
    ('zwinger', 'Zwinger', 'Constrainer', 'Bastei-StierL', 'Passing step', 'Cgm 582 fol. 28v',
     'Constraining short-edge rising cut from Bastei into Left Bull with a forward passing step.',
     'Der zwinger ein pricht was puffel haut od sticht.',
     'The Zwinger breaks in against whatever the buffalo strikes or thrusts.',
     'Breaks the Eber and low point-forward guards by driving the short/blunt edge up and over the opponent\'s blade into the high line.'),
    ('geferhau', 'Geférhau', 'Endangering Cut', 'Luginsland-EberR', 'Passing step', 'Cgm 582 fol. 29r–29v',
     'Descending long-edge endangering cut from Luginsland dropping the point into Right Boar with a passing step.',
     'Der gefer mit seynem ortt, ein meister wirt der prust wort.',
     'The Geférhau with its point makes a master of the chest [and breaks the Bastei].',
     'Breaks the Bastei: cuts long from high Watchtower while sinking the point straight toward the face or chest, ready to change through (Durchwechseln) if parried.'),
    ('wincker', 'Wincker', 'Waver', 'StierR-StierL', 'Passing step', 'Cgm 582 fol. 30r',
     'Winding cross-cut from Right Bull to Left Bull with a passing step, unique to Lecküchner\'s Messer.',
     'Den wincker soltu erstrecken, wilt du meister da mit erschrecken.',
     'You should extend the Wincker if you wish to startle masters with it.',
     'A sixth master strike not in Liechtenauer\'s longsword: enters long-edge and winds over/around an opponent\'s open parry to strike the far side of the head.'),
    ('oberhau', 'Oberhau', 'High Descending Cut', 'StierR-Bastei', 'Gathering lunge', 'Cgm 582 fol. 3v, 69v',
     'Clean vertical/diagonal long-edge cut from Right Bull down through Long Point into Bastei.',
     'Wenn er von der rechten seitten oben zu dem kopff schlacht, so haw von deiner rechten seiten oben ein.',
     'When he strikes from his right side from above to your head, hew in from your right side from above.',
     'The foundational descending long-edge strike driving through the centerline with the step landing together with the cut.'),
    ('unterhau', 'Unterhau', 'Rising Cut', 'Bastei-Luginsland', 'Gathering lunge', 'Cgm 582 fol. 33r, 200r',
     'Rising cut from low Bastei straight up through Long Point into high Luginsland.',
     'Wer der pastey zu setzt, auß dem luginslandt wirt er geletzt.',
     'Whoever presses against the Bastei is hurt from the Luginsland [and the rising point].',
     'Strikes upward from the low bastion line to strip away an incoming blow or cut the underside of an extended weapon arm.'),
    ('stich', 'Stich (Langer Ort)', 'Straight Thrust', 'EberR-LangerOrt', 'Passing lunge', 'Cgm 582 fol. 4r, 200v; Kal 73r',
     'Straight point-online thrust from Right Boar to full Long Point with a right-foot passing lunge.',
     'So versetz im nicht, sunder scheub im mit gestracktem arm den ortt geradt zu dem gesicht.',
     'Do not merely displace him, but shove the point straight to his face with an outstretched arm.',
     'Extends the point directly into the opponent\'s face or throat without telegraphing — Lecküchner\'s highest-rated counter against heavy cuts.'),
    ('zornhau_ort', 'Zornhau Ort', 'Wrath Cut to Point', 'Wacht-LangerOrt', 'Gathering lunge', 'Cgm 582 fol. 3v–4r',
     'Diagonal descending Wrath Cut from upright Wacht snapping straight into extended Long Point.',
     'Zornhaw ortt auff dich gericht / haw das recept senck lanck ortt prust sticht.',
     'When the Zornhau point is directed against you, strike the counter, sink the Long Point and thrust to the chest.',
     'Combines the descending long-edge Zornhau with an immediate forward point extension so the opponent is threatened on the centerline in one tempo.'),
    ('mittelhau', 'Mittelhau', 'Middle Horizontal Cut', 'BasteiL-EberL', 'Passing step', 'Cgm 582 fol. 69v',
     'Level horizontal long-edge sweep from Left-Lead Bastei across the middle line into Left Boar with a passing step.',
     'Zuck dein messer an dich vnd schreyt auff sein rechte seyttn... vnd schlag im zu den oren.',
     'Pull your Messer back toward yourself, step toward his right side, and strike him to the ears.',
     'Cuts horizontally across the mid-line (ears, neck, or ribs) to punish raised high guards or follow a twitch-off (Zucken) from a high bind.'),
    ('umschlagen', 'Umschlagen', 'Short-Edge Snap', 'HangenderOrt-StierL', 'Passing step', 'Cgm 582 fol. 6r',
     'Short-edge snap-around from Hanging Point into Left Bull, flipping the false edge onto the opponent\'s face.',
     'Indes verwende dein handt vnd schlag im dy kurtz schneid in sein gesicht.',
     'Instantly turn your hand over and strike him with the short edge into his face.',
     'Classic one-handed Messer reversal (Verkehren / Umschlagen): keeps the hilt high to cover the head while snapping the short edge around a parry.'),
    ('schnitt', 'Vier Schnitte (Schnitt)', 'Close-Range Slice', 'HangenderOrt-EberL', 'Gathering lunge', 'Cgm 582 fol. 6r, 199v',
     'Pressing slice from high Hanging Point down across the opponent\'s arms/face into Left Boar.',
     'Als offt du windest so gedenck in eynem yclichen winden an den haw, an den stich, vnd an den schnydt.',
     'As often as you wind, remember in every single winding the cut, the thrust, and the slice.',
     'Represents Lecküchner\'s Four Slices (one of the Three Wounders): laying the edge directly onto arms, wrists, or face in close quarters when swinging room disappears.'),
    ('fehlen', 'Fehlen / Verführen', 'Feint / Failing Cut', 'Wacht-EberR', 'Passing step', 'Cgm 582 fol. 29r, 69v',
     'Deceptive high cut from Wacht that drops beneath the opponent\'s rising parry into Right Boar.',
     'Thu gleych sam du im oben zu dem kopff wellest hawn, vnd far vntrsich zu der andrn plöß.',
     'Act as though you intend to cut above to his head, and drop underneath to the other opening.',
     'Deliberate failing/misleading strike (Fehlen / Verführen) to draw a static high displacement and attack the uncovered lower line.'),
    ('durchwechseln', 'Durchwechseln', 'Changing Through', 'Sprechfenster-LangerOrt', 'Passing lunge', 'Cgm 582 fol. 63r–64r',
     'Point drops cleanly beneath the opponent\'s beat from left-lead Sprechfenster and shoots straight forward into right-lead Long Point.',
     'Wenn du mit dem zuvechtn zu im kumbst so setz deynen lincken fuß fur vnd halt im den langen ortt... laß den ortt vntrsich durch zuckn vnd stich im zu der andrn seyttn.',
     'When you come to him in the onset, set your left foot forward and hold the Long Point... let the point twitch underneath and thrust to his other side.',
     'Direct reconstruction of Cgm 582 fol. 64r: slips below an opponent\'s attempt to beat or bind your Sprechfenster and thrusts cleanly on the opposite side.'),
    ('abnehmen', 'Abnehmen', 'Taking Off', 'Sprechfenster-StierL', 'Gathering step', 'Cgm 582 fol. 203r',
     'Lifts off a hard bind from Sprechfenster up into high Left Bull to strike the opposite upper opening.',
     'Dringtt er im anpindn / Ortt zu gesicht solt winden.',
     'If he presses hard in the bind, lift off or wind the point toward his face.',
     'Key answer to hard resistance (Hart) in the bind: instead of pushing back against strength, lift cleanly off his steel and take the high line.'),
    ('halbmesser', 'Halbmesser Stich', 'Armed-Hand Thrust', 'GewappneteHand-LangerOrt', 'Gathering lunge', 'Cgm 582 fol. 140r',
     'Close-quarters thrust driven out of the Half-Messer (Gewappnete Hand) grip into full Long Point extension.',
     'So du lygst vor im mit gewappnder handt... Indes fall in dy stich schnitt oder haw.',
     'When you lie before him with the armed hand... Indes fall into the thrust, slice, or cut.',
     'Direct reconstruction of Cgm 582 fol. 140r: transitions out of the two-handed Half-Messer close-leverage stance into a committed thrust.'),
]

strikes = [
    dict(
        id=f'strike_{slug}', kind='move', move=mv,
        name=nm, english=en, badge=badge, source=src,
        plate=f'data/plates/strike_{slug}.jpg',
        plateCaption=f'Hans Lecküchner, BSB {src} (1482)',
        hud=hud, quoteDe=qde, quoteEn=qen, desc=desc,
    )
    for slug, nm, en, mv, badge, src, hud, qde, qen, desc in STRIKE_ITEMS
]

PARRY_ITEMS = [
    ('messer_oberhau_bind-a', 'Versetzen (Horizontal Parry)', 'Parry & High Bind', '0 human faults',
     'Project Hauptstück 00 · Two-man MuJoCo bind',
     'B raises the Messer cleanly from low guard to catch A\'s Luginsland Oberhau squarely on the strong (2.20 N·s steel impact).',
     'Wer nur versetzt, der wirt von aller kunst geletzt.',
     'Whoever only displaces will be hurt by the entire art.',
     'Clean structural displacement (Versetzen): B keeps the empty left hand behind her back, absorbs A\'s descending Oberhau on the strong/cross, and stops the cut cold without collapsing posture.'),
    ('messer_bastei_winden-a', 'Bastei Parry & Winden', 'Low Entry & Winding Bind', 'verify.py 2/2',
     'Project Hauptstück 00 · Two-man MuJoCo bind',
     'B intercepts A\'s low thrust/entry with a rising Bastei parry, locking steel and winding up into command of the center.',
     'Am messer ler winden, wiltu recht kunst erfinden.',
     'Learn to wind on the Messer if you wish to discover true art.',
     'Shows how Bastei works defensively in contact: rising underneath an entry cut to bind on the camera side and wind upward while keeping the point threatening.'),
    ('messer_leckuechner_counter-a', 'Stier / Kron Rising Counter', 'High Hanging Catch', 'Cgm 582 158r',
     'Hans Lecküchner Cgm 582 fol. 158r · Two-man MuJoCo bind',
     'A rises from a low guard into a high hanging Stier/Kron parry, catching B\'s descending Oberhau above the head.',
     'Far hoch mit dem arm vnd heng den ortt ein zu seinem gesicht.',
     'Go high with the arm and hang the point in toward his face.',
     'Direct reconstruction of Lecküchner Cgm 582 158r: lifting the hilt high before the mask with the blade angled back over the head to catch an overhead cut on the strong and step into close play.'),
    ('messer_hauptstueck-a', 'High Bind & Absetzen', 'Bind to Chest Thrust', '0 human faults',
     'Project Hauptstück 00 · Two-man MuJoCo bind',
     'After meeting high in the bind, A winds the point online and drives a straight chest thrust through the opening.',
     'Setz ab mit dem ortt zu der negstn ploß.',
     'Set aside with the point to the nearest opening.',
     'Demonstrates Lecküchner\'s rule that whoever only displaces will be beaten: immediately turning the parry/bind into a live point thrust.'),
    ('messer_sources-a', 'High Bind & Over-Cut', 'Parry to Head Counter', 'Four Sources',
     'Four Sources on Messer Combat · Two-man MuJoCo bind',
     'From a high bind, the defender clears the line and cuts over the top to the opponent\'s head.',
     'Duplier hinter dem messer auff sein haubt.',
     'Double behind the Messer onto his head.',
     'Shows breaking out of a strong bind by coming over the cross/blade to strike the upper opening on the far side.'),
    ('messer_unterhau_thrust-a', 'Low Eber Beat & Thrust', 'Beat Displacement to Stich', 'Source 4',
     'Four Sources on Messer Combat · Two-man MuJoCo bind',
     'From low Eber, a sharp beat clears the opponent\'s low blade followed immediately by a straight chest thrust.',
     'Schlag im sein messer ab vnd stich im zu der prust.',
     'Beat his Messer aside and thrust to his chest.',
     'Low-line displacement (Abschlag/Versetzen) turning straight into a committed chest thrust while the opponent counters high.'),
    ('messer_kal_thrust-a', 'Bind, Wrist Trap & Thrust', 'Paulus Kal Grapple Counter', 'verify.py 2/2',
     'Paulus Kal · Four Sources on Messer Combat · Two-man MuJoCo bind',
     'From a cross-bind, A traps B\'s weapon wrist with the free left hand, drives B\'s Messer straight down, and thrusts to the face.',
     'Greiff im nach der handt vnd stich im zu dem gesicht.',
     'Seize his hand and thrust to his face.',
     'Shows when Lecküchner\'s empty left hand finally leaves the back: stepping into close measure to check the opponent\'s weapon arm while finishing cleanly with the point.'),
    ('messer_uebergreyffen-a', 'Übergreyffen (Arm Wrap)', 'Beat, Wrap & Hand Pin', 'Kal Cgm 1507 73v',
     'Paulus Kal Cgm 1507 fol. 73v–74v · Two-man MuJoCo bind',
     'A beats B\'s blade aside continuing over his left shoulder while wrapping his left arm over B\'s right elbow to pin B\'s hilt against his body.',
     'Hie greiff im vber den arm mit deiner lincken handt vnd druck sein handt an dein leib.',
     'Here reach over his arm with your left hand and press his hand against your body.',
     'Classic Paulus Kal close-quarters disarm/grapple counter: the weapon arm clears steel left while the free left hand wraps over the opponent\'s elbow to lock the weapon hand.'),
]

parries = []
for play, nm, en, badge, src, hud, qde, qen, desc in PARRY_ITEMS:
    vid_rel = None
    if EXP and (EXP / 'data' / f'{play}.js').exists():
        shutil.copy2(EXP / 'data' / f'{play}.js', DATA / 'parries' / f'{play}.js')
        if (EXP / 'data' / f'{play}-video.mp4').exists():
            shutil.copy2(EXP / 'data' / f'{play}-video.mp4', DATA / 'parries' / f'{play}-video.mp4')
            vid_rel = f'data/parries/{play}-video.mp4'
        parries.append(dict(
            id=f'parry_{play}', kind='parry', play=play,
            name=nm, english=en, badge=badge, source=src,
            video=vid_rel, plateCaption=f'Synced reference footage ({play})',
            hud=hud, quoteDe=qde, quoteEn=qen, desc=desc,
        ))

FOOTWORK_ITEMS = [
    ('schreiten', 'Schreiten / Vorschritt', 'Passing Step', 'EberR-EberL', 'pass · L → R', 'Cgm 582 fol. 33v (passim)',
     'Rear right foot passes cleanly forward past the left foot while shifting smoothly from Right Boar to Left Boar.',
     'Tritt mit deynem rechten fuß fur in dem haw.',
     'Step forward with your right foot together with the stroke.',
     'Passing step (Schreiten): closes measure in one tempo and turns the hips behind cuts and thrusts while keeping shoulder-width lateral balance.'),
    ('nachschritt', 'Nachschritt / Ausfall', 'Gathering Step & Lunge', 'Luginsland-SchrankhutL', 'gather · R → R', 'Cgm 582 fol. 3v',
     'Lead right foot advances into the Zornhau while the rear left foot gathers smoothly behind it without swapping lead.',
     'Lauff mit kurtzen schritten vnd ste recht auff der wag.',
     'Move with short steps and stand properly poised on the scales.',
     'Gathering lunge (Nachschritt / Ausfall): delivers rapid reach while keeping the same flank forward and returning immediately to scales-like balance.'),
    ('springen_r', 'Springen (rechts)', 'Offline Leap Right', 'SchrankhutR-StierL', 'offline · -Y', 'Cgm 582 fol. 17v, 19r',
     'Explosive diagonal step off the centerline to the right (-Y) powering the Wecker.',
     'Schreit mit deinn rechtn fuß woll auß dem haw auff dein rechte seittn.',
     'Step/leap with your right foot well out of the cut onto your right side.',
     'Offline right leap: clears your head from the opponent\'s point while attacking his blade at an angle.'),
    ('springen_l', 'Springen (links)', 'Offline Leap Left', 'SchrankhutL-StierR', 'offline · +Y', 'Cgm 582 fol. 17r, 25r',
     'Explosive diagonal step off the centerline to the left (+Y) powering the Entrüsthau.',
     'So spring auß dem haw mit deinn linckn fuß woll auff sein rechte seittn.',
     'Then leap out of the cut with your left foot well toward his right side.',
     'Offline left leap: carries the body clear of a descending Oberhau while driving the short edge or strong into the upper opening.'),
    ('ruckschritt', 'Rückschritt / Abzug', 'Retreating Step', 'LangerOrt-SchrankhutR-back', 'back · R → L', 'Cgm 582 fol. 200r',
     'Lead right foot steps cleanly back past the left foot, withdrawing out of measure into Right Barrier under cover of the blade.',
     'Zeuch deinen hindern fuß nach dir vnd fall wider in dy hut.',
     'Draw your rear foot back after yourself and fall again into the guard.',
     'Retreating step (Rückschritt / Abzug): widens distance cleanly after a thrust or voids an incoming cut without leaning backward off balance.'),
]

footwork = [
    dict(
        id=f'foot_{slug}', kind='move', move=mv,
        name=nm, english=en, badge=badge, source=src,
        plate='data/plates/EberR.jpg' if slug == 'schreiten' else ('data/plates/strike_wecker.jpg' if slug == 'springen_r' else ('data/plates/strike_entrusthau.jpg' if slug == 'springen_l' else ('data/plates/SchrankhutR.jpg' if slug == 'ruckschritt' else 'data/plates/strike_zornhau.jpg'))),
        plateCaption=f'Hans Lecküchner, BSB {src}',
        hud=hud, quoteDe=qde, quoteEn=qen, desc=desc,
    )
    for slug, nm, en, mv, badge, src, hud, qde, qen, desc in FOOTWORK_ITEMS
]

lex = dict(guards=guards, strikes=strikes, parries=parries, footwork=footwork)
(DATA / 'lexicon.js').write_text('window.LEXICON=' + json.dumps(lex, ensure_ascii=False) + ';\n')
print(f"lexicon.js written: {len(guards)} guards, {len(strikes)} strikes, {len(parries)} parries, {len(footwork)} footwork")
