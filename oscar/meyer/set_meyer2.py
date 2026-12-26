"""Second set: the remaining longsword guards of Meyer 1570, ch. 3. Same fields as guards.py; img is a file in sets/meyer2/refs.
Schrankhut and Schluessel are the repaired versions, chosen by the user on 25 December 2026. The poses they had made by hand in the editor are kept in edits/replaced/.
Schrankhut: its landmarks, sword and edge were read off the user's own pose, so that only what a body cannot do is changed.
Schluessel: after plate D. The left hand lies open along the hilt, as drawn: with a closed fist on the pommel no wrist lets the blade rest on the left arm, which Meyer asks for."""
R='sets/meyer2/refs/'
G={
'Schrankhut':dict(img=R+'Schrankhut.jpg',k=1,s=1200,opp=1,yaw=(25,35),lead='L',show='--',cross=(.8,0,.5),ground=True,
  text='Hands crossed in front of you, point on the ground.',
  px=dict(head=(1180,260),shR=(1080,420),shL=(1330,470),elR=(1400,430),wrR=(1715,560),elL=(1400,700),wrL=(1690,520),
   cross=(1850,725),tip=(2480,1750),pel=(1050,950),knL=(1480,1290),anL=(1400,1740),toL=(1650,1790),knR=(340,1380),anR=(140,1800),toR=(140,2000)),
  hy=-.25,tipy=-.25),
'Hangetort':dict(img=R+'Hangetort.jpg',k=1,s=250,opp=-1,yaw=(-25,-20),lead='R',show='--',cross=(-.42,0,.9),
  text='Right foot forward, weapon held out before you, blade hanging somewhat toward the ground.',
  px=dict(head=(285,70),shR=(270,115),shL=(335,90),elR=(235,135),wrR=(212,87),elL=(340,45),wrL=(275,28),
   cross=(195,80),tip=(8,215),pel=(305,215),knR=(215,285),anR=(262,385),toR=(210,395),knL=(405,290),anL=(470,395),toL=(515,420)),
  hy=-.25,tipy=-.25),
'Schluessel':dict(img=R+'Schluessel.jpg',k=1,s=350,opp=1,yaw=(20,15),lead='L',show='FB',edge=(0,0,1),ew=8,rest='L',
  text='Left foot forward, hilt before the chest with crossed hands, short edge lying on the left arm, point to the face.',
  px=dict(head=(255,80),shR=(215,150),shL=(295,135),elL=(243,168),wrL=(178,130),wrR=(182,118),
   cross=(226,118),tip=(562,142),pel=(240,245),knL=(365,305),anL=(403,440),toL=(465,437),knR=(110,340),anR=(80,470),toR=(35,505)),
  hy=-.3,tipy=-.3),
'Einhorn':dict(img=R+'Einhorn.jpg',k=1,s=290,opp=-1,yaw=(-135,-145),lead='L',show='--',cross=(0,0,1),
  text='Left foot forward, crossed hands lifted up to the right, point reaching out and upward.',
  px=dict(head=(345,110),shL=(293,147),elL=(258,122),shR=(365,150),wrR=(305,85),wrL=(350,88),
   cross=(268,68),tip=(5,22),pel=(340,275),knL=(205,365),anL=(175,480),toL=(145,505),knR=(425,385),anR=(485,500),toR=(495,528)),
  hy=.1,tipy=.1),
}
# re-measured on the sharper coloured plates after the judge's remarks (trunk lean, hilt height, left elbow)
from sets_common import P,C
F='research/figures/'
G['Schrankhut'].update(img=F+'F_left_schrankhut.jpg',k=1,s=720,aw=1.6,px=P('head 737 84;shR 768 192;shL 791 276;elR 937 192;wrR 1060 322;elL 860 330;wrL 1006 246;cross 1094 369;tip 1452 1006;pel 607 522;knR 284 676;anR 92 937;toR 95 1060;knL 922 653;anL 806 937;toL 960 968'),lean=2)
G['Schluessel'].update(img=F+'D_left_schluessel.jpg',k=1,s=620,hw=2.5,px=P('head 515 100;shR 426 179;shL 588 240;elL 493 330;wrL 359 246;wrR 381 207;cross 465 223;tip 1007 257;pel 482 492;knL 744 626;anL 806 849;toL 940 855;knR 213 715;anR 169 927;toR 68 1000'))
G['Einhorn'].update(img=F+'E_right_einhorn.jpg',k=1,s=680,aw=2,px=P('head 852 238;shL 720 337;shR 885 324;elL 647 258;wrR 740 185;cross 664 152;pommel 911 185;tip 20 30;pel 793 654;knL 495 852;anL 436 1116;toL 343 1209;knR 1004 878;anR 1149 1169;toR 1176 1235'))
# ---- user's review, 15 December 2026
from sets_common import R as RV,HANDS
RV(G,'Schrankhut',elhi=('R',.15),stance=.08,**HANDS)
RV(G,'Hangetort',stance=.08,**HANDS)
RV(G,'Schluessel',rest=None,bicep='L',show='--',tipy=-.40,tw=14,hy=-.32,**HANDS)
RV(G,'Hangetort',aw=2.5)
RV(G,'Einhorn',hw=3.5)
RV(G,'Einhorn',px='head 840 258;cross 650 149;tip 20 30;pommel 897 185;wrR 730 180',hy=.25,hyw=16,tipy=.2,tw=16,hw=9)
for k in('ground','cross','aw','hw','lean','elhi'): G['Schrankhut'].pop(k,None)
G['Schrankhut'].update(px=P('head 773.1 71.1;shR 747.4 207.0;shL 792.0 272.5;elR 920.1 202.8;wrR 1061.7 302.0;elL 807.3 320.7;wrL 977.5 261.4;cross 1139.8 348.6;tip 1518.9 746.3;pel 575.4 558.9;knR 283.6 737.4;anR 97.1 951.0;toR 73.3 1005.2;knL 908.0 688.3;anL 811.4 925.9;toL 914.3 967.8'),tipy=0.5208,tw=10,hy=0.0360,hyw=10,edge=(0.8294, -0.4425, 0.3411),ew=8)
RV(G,'Schluessel',px='elR 223 291',hands=('handshake','loose'),near='L',hy=-.12,hyw=6,tipy=-.25,tw=6,ew=12)
