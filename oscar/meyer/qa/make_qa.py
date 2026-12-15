"""Build the review page: images into img/, index.html from template.html. Run after the renders exist."""
import os, sys, json, importlib
from PIL import Image
Q=os.path.dirname(os.path.abspath(__file__)); H=os.path.dirname(Q); sys.path.insert(0,H); os.makedirs(Q+'/img',exist_ok=True)
import guards, set_meyer2, set_meyer_action, set_fiore, set_fiore_plays
W='https://wiktenauer.com/images/'; GT={'22v':'a/a1','23v':'5/5f','24r':'3/36','24v':'8/89','25r':'4/40','25v':'d/de','26r':'9/94','27r':'0/0a','32v':'b/bc','33r':'9/93'}
gl=lambda f:f'{W}{GT[f]}/MS_Ludwig_XV_13_{f}.jpg'
ART='https://www.hema101.com/post/meyer-s-longsword-101-chapters-1-4'; WM='https://wiktenauer.com/wiki/Joachim_Meyer'
M='Meyer 1570, plate '
DEPTH='How far the point comes toward you is my inference.'
# id, name, english, source, link, text, quote, doubt
MG=[('Ochs','Ochs','Ox','your image 8',ART,'Left foot leads. Hilt beside the head on the right, point at the opponent\'s face.','',''),
('Pflug','Pflug','Plough','your image 7',ART,'Right foot leads. Hilt beside the forward knee, point turned up into the face.','','Head slightly too upright.'),
('Tag','Tag','Day, or roof','your image 4',ART,'Left foot leads. Sword high over the head.','',''),
('Alber','Alber','Fool','your image 5',ART,'Left foot leads. Point on the ground before the front foot, short edge up.','','Hilt slightly low.'),
('Zornhut','Zornhut','Wrath guard','your image 6',ART,'Left foot leads. Sword on the right shoulder, blade hanging behind the back.','',''),
('Langort','Langort','Long point','your image 3 (plate A)',ART,'Arms stretched long before the face.','','The plate shows the right foot leading, so this does too. Meyer\'s text says left, and the figure captioned "lang ort" in his Munich manuscript (fol. 12v) also seems to lead with the left. Tell me which to follow.'),
('Wechsel','Wechsel','Change','your image 2',ART,'Right foot leads. Point on the ground to the side, short edge toward the opponent.','',''),
('Nebenhut','Nebenhut','Side guard','your image 1',ART,'Left foot leads. Sword at the right side, point on the ground behind.','','This source picture was not found in any Meyer book or manuscript checked. It looks closest to Paulus Hector Mair, another master. Meyer only describes this guard in words.')]
M2=[('Schrankhut','Schrankhut','Barrier guard',M+'F, left figure',WM,'Left foot leads. Hands crossed in front, point on the ground.','mit geschrenckten henden vor dir mit dem ort auff der erden',''),
('Hangetort','Hangetort','Hanging point',M+'F, right figure',WM,'Right foot leads. Weapon held out, blade hanging toward the ground.','das die Klingen etwas undersich gegen der erden hange','Meyer says the plate does not show the arms stretched enough. I followed the plate. Straighter arms would follow his words.'),
('Schluessel','Schlüssel','Key',M+'D, left figure',WM,'Left foot leads. Crossed hands before the chest, short edge resting on the left arm, point to the face.','das die kurtze schneide auff dem Lincken Arm lige',''),
('Einhorn','Einhorn','Unicorn',M+'E, right figure',WM,'Left foot leads, seen from behind. Crossed hands lifted to the right, point high.','fahre mit geschrenckten henden ubersich zu deiner Rechten','His head hides the crossing of the arms. I took it from the text.')]
MA=[('MA_Schielhauw','Schielhauw','Squinting cut',M+'G, large figures',WM,'Pale Oscar strikes with the short edge and inverted hand, stepping right. The point reaches the head behind the opponent\'s blade.','im streich verwende dein kurtze schneid gegen seinem streich','The opponent\'s hilt and hands are partly lost in the background of the plate.'),
('MA_Windthauw','Windthauw','Winding cut',M+'H, large figures',WM,'The end position: the blade comes over the opponent\'s right arm, behind his blade, toward his head.','das deine Langeschneid uber seinem Rechten Arm hinder seine klingen seinen Kopff im schwang rühret','The opponent\'s far hand is hidden in the plate. The men stand about 20 cm closer than drawn so that the blade reaches over his head.'),
('MA_PrellhauwDouble','Doppelter Prellhauw','Double rebounding cut, first blow',M+'I, large figures',WM,'Struck with the inside flat from the right. Meyer wants the pommel to touch the underside of the forearm.','das dir dein Knopff im schlag unden an die spindel rühre','The left hand and pommel are hidden in the plate, and the pommel does not quite touch the forearm here.'),
('MA_PrellhauwSingle','Einfacher Prellhauw','Single rebounding cut',M+'K, large figures',WM,'Struck from the left with the outside flat to the ear, left foot stepping out.','schlag von deiner Lincken mit außwendiger letzer flech, zu seinem Ohr','The opponent\'s second hand is hidden in the plate.'),
('MA_Zwerch','Zwerch under the blade','Crosswise cut to the neck',M+'L, large figures',WM,'Pale Oscar breaks the opponent\'s Zwerch by coming first, under his blade, to the neck.','kome vor mit der zwirch under seiner klingen an sein halß','The striker\'s lead foot is not certain. I read it as the right. The men stand about 40 cm closer than drawn so that the blade reaches the neck. In the plate the hand at the cross is open. Here it is closed.'),
('MA_ZwerchCaught','Zwerch caught on the Schilt','Long edge turned over',M+'N, large figures',WM,'He catches the Zwerch near the cross, pushes the pommel up over his right arm and turns the long edge over the blade to the head.','fange sein Zwirch mit fürschieben, an dein Schilt','In the plate his hands are partly open on the grip. Here they are closed.'),
('MA_HangingCatch','Cut caught on the long edge','Hanging parry',M+'N, small figure upper right',WM,'Pommel pushed up, blade turned through the Rose from below to catch the cut. His opponent is left out because his front foot is hidden in the plate.','fang ihm sein Hauw also auff dein Lange schneid','The front foot is cut off by a foreground figure, so its place is a guess.'),
('MA_ZwerchCircle','Zwerch out of the circle','Crosswise cut to the face','Meyer, Lund MS A.4o.2, fol. 14r','https://wiktenauer.com/images/9/9a/MS_A.4%C2%BA.2_14r.jpg','Pale Oscar is the man on the right: hands high, stepping through with the right foot.','in durchtretten haw ein zwirchhaw von deiner rechten gegen seiner lincken vorn zum gesicht','The name is probable, not certain: the picture follows this text but is not named by it.')]
def f(id,n,e,fo,t,q,d): return (id,n,e,f'Fiore, Getty MS Ludwig XV 13, fol. {fo}',gl(fo),t,q,d)
FG=[f('F_PortaDiFerro','Tutta porta di ferro','Full iron gate','23v','Left foot leads. Arms hang, blade drops between the feet.','La prima si e tutta porta di ferro che sta in grande forteza','Fiore draws the blade almost straight down and it runs into the caption. A blade this long must slope, so here it points forward out of the page. '+DEPTH),
f('F_DonnaDestra','Posta di donna destra','Guard of the lady, right','23v','Seen from behind, weight on the right leg, blade hanging across the back.','Questa si\'e posta di donna che po fare tutti gli setti colpi dela spada','I take the opponent to be on the left. The text does not say. The back foot turns differently from the drawing.'),
f('F_Finestra','Posta di finestra','Guard of the window','23v','Weight on the bent right leg, left shoulder forward, blade level past the forehead.','Questa si e posta di Finestra, che de malicie & inganni sempre la e presta',''),
f('F_DonnaSinistra','Posta di donna la sinistra','Guard of the lady, left','23v','The mirror side: hilt by the left of the head, blade level.','Questa si e posta di donna la senestra','The blade rises a little toward the point. Fiore draws it level.'),
f('F_Longa','Posta longa','Long guard','24r','Left foot leads. Arms straight at shoulder height, point high.','Posta longa si\'e questa piena di falsita','Fiore draws the sword longer than the feder.'),
f('F_PortaMezana','Porta di ferro mezana','Middle iron gate','24r','Right foot leads. Hilt over the front thigh, point just above the ground ahead.','Questa e mezana porta di ferro per che sta in mezo',''),
f('F_Breve','Posta breve','Short guard','24r','Left foot leads. Hands at the belly, point rising.','Questa si e posta breve che vole longa spada','The drawing seems to show finger fronts on the right hand. That bends the wrist hard, so I show the back of the hand.'),
f('F_Dente','Dente di cinghiaro','Boar\'s tusk','24r','Right foot leads. Hilt by the left hip, left elbow out, point low.','Questo si\'e dente di zengiaro','The blade comes forward out of the page. '+DEPTH),
f('F_CodaLonga','Posta di coda longa','Long tail guard','24v','Left foot leads. Blade stretched back and down behind.','Questa si e posta di coda longa ch\'e destesa in terra di dredo','Stands a little lower than the drawing.'),
f('F_Bicorno','Posta di bicorno','Two-horned guard','24v','Left foot leads in the Getty. Arms forward, left hand turned on the grip near the chest.','Questa e posta di bicorno che sta cossi serada','How the left hand turns is an open question, and the manuscripts differ. Here its fingers face you with an ordinary thumb direction. The other manuscripts seem to lead with the right foot.'),
f('F_Frontale','Posta frontale','Frontal guard, called crown','24v','Left foot leads in the Getty. Hands forward at chin height, blade steep.','','The other three manuscripts face the other way and lead with the right foot.'),
f('F_DenteMezano','Dente di cinghiaro mezano','Middle boar\'s tusk','24v','Weight on the bent left leg, hilt before the belt, blade down along the extended right leg.','e ditto mezo, per zo ch\'ello sta in mezo dela persona',''),
f('F_Donna22v','Posta di donna, grip figure','Guard of the lady','22v','Left foot leads. Blade over the right shoulder, past the face.','Guardia e posta di donna son chiamata',''),
('F_DonnaContraDente','Posta di donna against the boar\'s tusk','Guard of the lady','Fiore, Pisani Dossi MS, carta 18b (1902 facsimile)',W+'b/ba/Pisani-Dossi_MS_18b.jpg','Stands nearly square, blade behind the head, point to the right.','Anchora son posta de dona contra dent de zenchiar','The left elbow sits a little higher than drawn, and the original drawing is known only from a retouched 1902 copy.')]
FH=[f('F_HalfSword','Fourth grip','Half-sword','22v','Wide stance, sword level across the thighs, left hand on the middle of the blade.','io tegno la spada cum la man mancha al mezo',''),
f('F_BreveSerpentina','Posta breve la serpentina','Short guard, the serpentine','32v','Left foot leads. Hilt at the right hip, left hand at the middle of the blade.','Io son posta breve la serpentina',''),
f('F_VeraCroce','Posta di vera croce','Guard of the true cross','32v','Sword slants up across the body, hilt low by the right hip.','Posta di vera crose ch\'e contra ti voglio fare','He looks to the left of the page. Where the opponent stands is inferred from that.'),
f('F_SerpentinoSoprano','Serpentino lo soprano','The high serpentine','32v','Sword level over the head, one hand on the grip, one on the blade.','Sompno serpentino son lo soprano',''),
f('F_Sagittaria','Posta sagittaria','Archer\'s guard','33r','Right arm drawn back like a bow, left hand on the blade at the chest.','sagittaria son per nome chiamada','The body is still a little less side-on than drawn.'),
f('F_CroceBastarda','Posta di croce bastarda','Guard of the bastard cross','33r','Hilt forward at the left of the page, blade sloping down by the left hip.','Posta di crose bastarda son di vera crose','')]
FP=[f('FP_CrossPoint','Crossed at the points','Wide play, first master','25r','Pale Oscar is the crowned master. Both have the blade up.','incrosado cum questo zugadore in punta de spada',''),
f('FP_FaceThrust','Thrust to the face','Follows the first crossing','25r','From the bind the scholar drives the point into the face or throat.','Io t\'o posta una punta in lo volto',''),
f('FP_CrossMid','Crossed at mid-sword','Wide play, second master','25v','As before, but the blades meet at the middle.','Anchora me incroso qui per zogho largo a meza spada',''),
f('FP_VillanoCover','Colpo di villano, the cover','The peasant\'s blow','26r','Scholar seen from behind, hilt high, blade hanging to let the heavy blow slide off.','Questo zogho si\'e chiamado colpo di villano','The men stand about 25 cm closer than drawn. His point ends nearer the scholar\'s front leg than in the drawing.'),
f('FP_VillanoThrust','Colpo di villano, the thrust','The answer','26r','The blow has run to the ground and the scholar thrusts to the chest.','ben gl\'o posta la punta in lo petto','The point lands a little short of where it is drawn, and the player\'s own point comes down close to his back foot.'),
f('FP_LegSlip','Slip the leg, cut the head','Fendente','26r','The player cuts at the leg. The scholar draws it back and cuts down on the head.','Quando uno te tra per la gamba, discresse lo pe ch\'e denanzi','The scholar\'s feet are as wide as drawn, though the text speaks of drawing the front foot back.'),
f('FP_CutBehind','Cut to the back of the head','After the push at the elbow','27r','The player has been turned away by the elbow.','dredo de ti la testa ti vegno a taglare','')]
GROUPS=[('Meyer, the first eight guards','The eight you have already seen, so you can note anything here too.',MG,'','de'),
('Meyer, the other four guards','The four remaining guards that Meyer\'s plates show.',M2,'sets/meyer2/','de'),
('Meyer, strikes and handwork','Every one is a figure that Meyer\'s plates or manuscript really show. Pale Oscar does the piece, brown Oscar receives it.',MA,'sets/meyer_action/','de'),
('Fiore, sword in two hands','All twelve guards of the Getty manuscript, the grip figure, and one more from the Pisani Dossi.',FG,'sets/fiore/','it'),
('Fiore, half-sword','The fourth grip and the guards in armour. The left hand holds the blade, which the rig could not do before.',FH,'sets/fiore/','it'),
('Fiore, wide plays','Two men each. Pale Oscar is the master or scholar, brown Oscar the player.',FP,'sets/fiore_plays/','it')]
LEFT=['Fiore\'s four pictures of the blows (fendenti, sottani, mezani, thrusts). They show a standing man with swords drawn over him, not a strike. The fendente is posed from a play instead.',
'Meyer\'s Oberhauw, Zornhauw, Mittelhauw, Glützhauw, Kronhauw, Krumphauw variants and others with no picture that he ties to them. I did not want to invent a pose and call it his.',
'Meyer\'s Eisenport. The only picture is a one-handed rapier figure.',
'Plate A, left figure. The text and the drawing disagree about the side, and the man is drawn left-handed.',
'Fiore\'s sword in one hand. The rig needs a separate left-hand pose for each, so these are next if you want them.',
'Close plays, grips, throws and disarms in both masters. The bodies are tangled and hands are hidden, so a still pose would be mostly guesswork.',
'Fiore\'s other grips, such as throwing the sword and the long thrust with the hand at the pommel.']
def save(im,n,w,q=84): im=im.convert('RGB'); im.thumbnail((w,w),3); im.save(f'{Q}/img/{n}.jpg',quality=q,optimize=True,progressive=True); return f'img/{n}.jpg'
def source(id,G):
    ks=[id] if id in G else [id+'_A',id+'_B']; g=G[ks[0]]; p=f'{H}/{g["img"]}' if isinstance(g['img'],str) else f'{H}/refs/{g["img"]}.jpg'; im=Image.open(p); k=g['k']
    if 'fiore' in p and id!='x': return im
    P=[(u/k,v/k) for q in ks for u,v in G[q]['px'].values()]; m=g['s']/k*.16; x0,x1=min(p[0] for p in P)-m,max(p[0] for p in P)+m; y0,y1=min(p[1] for p in P)-m*1.3,max(p[1] for p in P)+m
    return im.crop((int(max(0,x0)),int(max(0,y0)),int(min(im.width,x1)),int(min(im.height,y1))))
AG={}; [AG.update(m.G) for m in(guards,set_meyer2,set_meyer_action,set_fiore,set_fiore_plays)]; out=[]; miss=[]
for name,intro,L,d,lang in GROUPS:
    items=[]
    for id,n,e,s,link,t,q,db in L:
        R=f'{H}/{d}renders/'; hid=id if os.path.exists(R+id+'_hands.png') else id+'_A'; v=[]
        for lab,fn in(('As drawn',id),('From the left',id+'_b'),('From the right',id+'_a'),('Behind',id+'_back'),('Hands',hid+'_hands')):
            if os.path.exists(R+fn+'.png'): v.append((lab,save(Image.open(R+fn+'.png'),id+{'As drawn':'','From the left':'_l','From the right':'_r','Behind':'_k','Hands':'_h'}[lab],1150 if lab=='As drawn' else 850)))
            else: miss.append(fn)
        if not v: continue
        items.append(dict(id=id,name=n,en=e,source=s,link=link,text=t,quote=q,lang=lang,doubt=db,src=save(source(id,AG),id+'_s',1150),views=v))
    out.append(dict(name=name,intro=intro,items=items))
N=sum(len(g['items']) for g in out); D=dict(headline=f'{N} poses from Meyer and Fiore.',groups=out,left=LEFT)
h=open(Q+'/template.html').read().replace('HERO_S','img/MA_Schielhauw_s.jpg').replace('HERO_R','img/MA_Schielhauw.jpg').replace('DATA',json.dumps(D,ensure_ascii=False).replace('<','\\u003c'),1)
open(Q+'/index.html','w').write(h); fs=os.listdir(Q+'/img'); print(N,'poses',len(fs),'images',round(sum(os.path.getsize(Q+'/img/'+x) for x in fs)/1e6,1),'MB; missing',miss)

# the hosted page gets the four extra views of each pose as one file
import base64,glob
V=os.path.join(os.path.dirname(os.path.abspath(__file__)),'views'); os.makedirs(V,exist_ok=True); I=os.path.join(os.path.dirname(V),'img')
for p_ in glob.glob(I+'/*_s.jpg'):
    n_=os.path.basename(p_)[:-6]; json.dump({k:'data:image/jpeg;base64,'+base64.b64encode(open(f'{I}/{n_}_{k}.jpg','rb').read()).decode() for k in 'lrkh' if os.path.exists(f'{I}/{n_}_{k}.jpg')},open(f'{V}/{n_}.json','w'))
