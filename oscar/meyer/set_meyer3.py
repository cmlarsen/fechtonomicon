"""Meyer 1570 and Lund, third set: cuts and handwork from the small background pairs, and one guard posed from the text alone (16 December 2026).
_A does the piece, _B is the man it is done to. Landmarks in px of the crops; crossings and hand order read off the uncoloured Metropolitan Museum plates."""
from sets_common import P,HANDS
F='research/figures/'
def g(img,s,opp,yaw,lead,text,px,hy,tipy,show='--',**k): return dict(img=F+img,k=1,s=s,opp=opp,yaw=yaw,lead=lead,text=text,px=P(px),hy=hy,tipy=tipy,show=show,stance=.08,tipw=.4,tw=4,**HANDS)|k
X_=dict(wst=dict(R=.8,L=.5),near='R'); Y_=dict(tw=8,wst=dict(R=.8,L=.3),xarms='R',aw=1.6)      # crossed hands: right at the cross, the left passes behind the right forearm to the pommel
D,U,I,L,B,K='D_upright_pair_krumphauw.jpg','G_upright_pair_underhauw_and_drop.jpg','I_upright_pair_crossed_on_arms.jpg','L_mid_pair_winden.jpg','B_upleft_pair.jpg','Lund_28r_pair_zwerch_fehler.jpg'
G={
# plate D, upper right. The user (16 Dec 2026) and the text agree: the right man does it. His front foot and most of the other man's legs are hidden: inferred.
'M3_Krumphau_A':g(D,400,-1,(-55,-75),'R','Krumphau: crossed hands, blade across his hands',
 'head 735 125;shR 700 165;shL 765 185;elR 640 148;wrR 535 185;elL 640 210;wrL 560 165;cross 483 205;tip 270 475;pel 880 360;knR 680 480;anR 690 655;toR 630 680;knL 950 490;anL 1055 640;toL 1085 665',-.20,-.58,cross=(.36,0,-.93),crw=14,bw=2,lean=1.6,front=.05,**Y_),
'M3_Krumphau_B':g(D,400,1,(80,85),'R','His opponent, long cut forward',
 'head 240 185;shR 250 232;shL 265 222;elR 335 240;elL 345 262;wrR 418 240;cross 455 212;tip 865 228;pel 235 375;knR 320 500;anR 300 655;toR 365 680;knL 145 520;anL 35 650;toL 5 680',-.1,-.38,cross=(.25,0,-.97),bw=2,tw=6),
# plate G, upper right: Meyer names both men (I.33r.1)
'M3_Unterhau_A':g(U,440,1,(75,80),'R','Unterhau while stepping back',
 'head 545 145;shR 550 215;shL 515 190;elR 690 234;wrR 727 128;wrL 612 98;cross 795 100;pommel 690 88;tip 1273 212;pel 330 400;knR 555 570;anR 555 730;toR 625 748;knL 215 580;anL 85 700;toL 45 738',-.1,-.16,cross=(.2,0,.98),aw=5,elfar=('L',.21)),
'M3_Unterhau_B':g(U,440,-1,(-125,-130),'L','He falls on the sword with crossed hands',
 'head 1255 140;shL 1215 225;shR 1290 190;elL 1140 142;wrL 1172 88;pommel 1200 52;elR 1195 115;wrR 1112 100;cross 1045 95;tip 545 200;pel 1400 410;knL 1135 520;anL 1245 720;toL 1165 735;knR 1560 600;anR 1750 725;toR 1795 742',.08,-.40,cross=(.45,0,-.9),**Y_),
# plate I, far right (I.38r.2)
'M3_Schnitt_A':g(I,620,-1,(-135,-135),'L','Short edge with crossed hands on the front of his arms',
 'head 1060 465;shL 945 560;shR 1095 520;elL 870 490;wrL 925 395;pommel 975 365;elR 960 420;wrR 860 385;cross 735 367;tip 190 382;pel 1160 770;knL 900 900;anL 870 1130;toL 790 1165;knR 1330 940;anR 1455 1180;toR 1500 1215',0,-.1,edge=(0,-.7,.7),ew=40,**X_),
'M3_Schnitt_B':g(I,620,1,(25,20),'L','His opponent, arms still rising',
 'head 545 460;shR 420 470;shL 610 500;elR 402 372;wrR 525 305;elL 670 465;wrL 625 370;cross 510 245;pommel 660 370;tip 12 -80;pel 430 780;knL 590 940;anL 585 1130;toL 640 1185;knR 230 930;anR 95 1170;toR 65 1260',-.2,-.1,cross=(.43,0,.9),hw=6,aw=2),
# plate L, small middle pair (I.34v.2). The user: the LEFT man winds and strikes the right man in the head; the text has him step in with the left foot
'M3_Winden_A':g(L,400,1,(60,85),'L','Winding the short edge in under his sword to the head',
 'head 205 145;shR 213 212;shL 240 190;elR 308 214;wrR 366 156;elL 218 165;wrL 264 116;cross 400 130;tip 720 200;pel 205 390;knL 335 500;anL 280 645;toL 350 652;knR 120 540;anR 40 655;toR 25 690',-.02,.08,cross=(.68,0,.73),aw=2,bw=4,hw=4,tw=6,hyw=14,elfar=('L',.12)),      # the handle is drawn far too long and the blades too short: the hands stay at the brow as drawn, the blade runs on behind the head
'M3_Winden_B':g(L,420,-1,(-45,-45),'R','His opponent, front foot off the floor',
 'head 735 165;shR 738 238;shL 800 190;elR 622 230;wrR 602 136;elL 825 130;wrL 712 80;cross 558 104;tip 340 195;pel 782 370;knR 635 420;anR 555 585;toR 500 550;knL 985 530;anL 1115 700;toL 1155 722',-.10,.60,cross=(.68,0,-.73),air=dict(R=.055),heel='R',heelup=25,tw=6,aw=4,hw=3,erw=4,lean=2,bw=5,wst=dict(R=.3,L=.5)),
# plate B, upper left (I.13r.1). His rear leg is behind the foreground Pflug: inferred
'M3_Kurzhau_A':g(B,400,-1,(-130,-135),'L','Kurzhau: crossed arms, short edge over the right arm to the head',
 'head 800 145;shL 755 205;shR 840 185;elL 705 160;wrL 730 125;elR 770 128;wrR 690 128;cross 620 125;tip 300 148;pel 900 325;knL 745 450;anL 790 590;toL 740 610;knR 985 440;anR 1110 590;toR 1135 605',.05,-.05,edge=(0,-.85,.5),ew=40,**X_),
'M3_Kurzhau_B':g(B,400,1,(50,60),'L','His opponent, cut from above',
 'head 350 140;shR 320 168;shL 378 172;elR 410 180;wrR 485 152;cross 530 130;tip 790 30;pel 330 350;knL 410 440;anL 385 550;toL 430 565;knR 175 470;anR 55 555;toR 15 585',-.1,-.05,cross=(.54,0,-.84),bw=6),
# Lund f. 28r
'M3_Fehlen_A':g(K,1290,-1,(-70,-90),'R','Zwerch with the false step',
 'head 2920 960;shL 2980 1180;shR 2870 1010;elL 2430 1080;wrL 2440 720;pommel 2520 610;elR 2740 810;wrR 2290 730;cross 2180 630;tip 1100 770;pel 3250 1700;knR 2650 1943;anR 2665 2490;toR 2604 2559;knL 3668 2141;anL 3987 2445;toL 4109 2490',-.12,-.45,edge=(-.55,.70,-.40),ew=40,hipz=.70,bw=6,front=.05,**Y_),
'M3_Fehlen_B':g(K,1290,1,(35,30),'L','His opponent, cut from above',
 'head 1745 1075;shR 1490 1215;shL 1920 1215;elR 1475 915;wrR 1755 645;elL 2105 940;wrL 1930 700;cross 1730 480;pommel 2000 610;tip 800 -310;pel 1480 1800;knL 1880 2000;anL 1760 2520;toL 1800 2608;knR 1016 2280;anR 936 2680;toR 872 2800',-.1,-.1,cross=(.55,0,.84),hw=6,aw=2,hipz=.72),
}
# TEXT ONLY, no picture. Meyer I.8r.4: right foot forward, hilt before the knee, arms hanging straight, point up and out at his face, feet wide so that the body sinks.
# The landmarks are ours, 500 px to the metre, floor at y 1000.
G['M3_Eisenport']=g('x',500,-1,(-40,-40),'R','Eisenport, from the text alone',
 'head 455 290;shR 440 400;shL 530 415;elR 395 535;wrR 355 655;elL 480 560;wrL 420 680;cross 325 690;tip -62 407;pel 600 630;knR 385 760;anR 365 955;toR 300 985;knL 770 780;anL 890 945;toL 935 980',-.25,-.25,edge=(-.55,0,-.83),ew=4)
G['M3_Eisenport'].update(img='sets/meyer3/refs/Eisenport_text.png',textonly=True)
