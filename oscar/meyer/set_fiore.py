"""Fiore dei Liberi, sword in two hands and sword in armour, posed from the Getty MS Ludwig XV 13 (one from Pisani Dossi).
Landmarks in px of the crops in ../fiore/research/figures. Lz = left hand on the blade, metres from the cross; flip None = the solver tries both ways of taking the blade."""
from sets_common import P
F='../fiore/research/figures/'
def g(img,s,opp,yaw,lead,text,px,hy=-.2,tipy=-.2,show='--',**k): return dict(img=F+img+'.jpg',k=1,s=s,opp=opp,yaw=yaw,lead=lead,text=text,px=P(px),hy=hy,tipy=tipy,show=show,**k)
G={
'F_PortaDiFerro':g('getty_23v_tutta_porta_di_ferro',510,1,(45,35),'L','Tutta porta di ferro',
 'head 350 110;shR 298 245;shL 475 225;elR 303 439;wrR 402 601;elL 512 407;wrL 475 512;cross 430 632;tip 373 930;pel 386 512;knR 261 695;anR 68 836;toR 63 898;knL 580 653;anL 580 836;toL 674 862',-.3,-.6,'FB',near='R'),
'F_DonnaDestra':g('getty_23v_posta_di_donna_destra',480,-1,(170,165),'L','Posta di donna destra',
 'head 510 73;shL 395 115;elL 510 25;wrL 605 73;shR 545 172;elR 686 202;wrR 588 146;cross 557 155;tip 205 490;pel 373 378;knL 201 550;anL 94 713;toL 171 728;knR 562 550;anR 553 765;toR 643 803',-.1,-.25,'--',behind=True),
'F_Finestra':g('getty_23v_posta_di_finestra_destra',475,1,(-40,-50),'L','Posta di finestra destra',
 'head 330 150;shL 336 243;shR 263 209;elL 132 292;wrL 93 145;wrR 195 150;cross 244 116;tip 780 121;pel 361 452;knR 175 565;anR 180 774;toR 83 838;knL 473 638;anL 575 813;toL 619 886',-.25,-.15,'FF',near='L'),
'F_DonnaSinistra':g('getty_23v_posta_di_donna_sinistra',480,-1,(40,50),'R','Posta di donna la sinistra',
 'head 457 150;shR 482 257;shL 530 225;elR 608 311;wrR 589 189;wrL 706 194;cross 557 160;tip 87 140;pel 365 452;knR 209 638;anR 92 803;toR 179 872;knL 530 560;anL 540 774;toL 633 828',0,.1,'FF',near='R'),
'F_Longa':g('getty_24r_posta_longa',500,1,(70,70),'L','Posta longa',
 'head 522 163;shR 530 257;shL 575 250;elR 693 284;wrR 846 291;elL 623 327;wrL 714 350;cross 904 288;tip 1480 23;pel 452 514;knR 257 678;anR 101 834;toR 94 896;knL 600 631;anL 615 857;toL 748 888',-.1,-.1,'BF',near='R'),
'F_PortaMezana':g('getty_24r_mezana_porta_di_ferro',530,-1,(-30,-25),'R','Porta di ferro mezana',
 'head 588 105;shR 520 241;shL 693 231;elR 472 388;wrR 499 535;elL 693 388;wrL 588 514;cross 457 604;pommel 577 530;tip 34 856;pel 630 462;knR 388 620;anR 399 830;toR 273 877;knL 777 630;anL 955 830;toL 950 892',-.35,-.35,'F-'),
'F_Breve':g('getty_24r_posta_breve',490,1,(70,65),'L','Posta breve',
 'head 427 160;shR 378 290;shL 416 284;elR 389 490;wrR 540 484;wrL 475 527;cross 589 495;tip 1003 335;pel 362 544;knR 238 716;anR 43 846;toR 59 927;knL 562 662;anL 562 862;toL 675 898',-.15,-.15,'FF',near='R'),
'F_Dente':g('getty_24r_dente_di_cinghiaro',480,-1,(-10,-5),'R','Dente di cinghiaro',
 'head 337 172;shR 247 266;shL 437 266;elR 269 435;wrR 405 530;elL 569 340;wrL 458 445;cross 416 545;tip 253 940;pel 384 540;knR 179 624;anR 195 835;toR 84 875;knL 495 698;anL 674 830;toL 658 919',-.3,-.5,'F-'),
'F_CodaLonga':g('getty_24v_posta_di_coda_longa',450,1,(15,5),'L','Posta di coda longa',
 'head 660 134;shR 547 248;shL 712 258;elR 459 397;wrR 402 552;elL 681 413;wrL 506 526;cross 374 596;tip 57 810;pel 645 516;knR 506 660;anR 325 784;toR 330 862;knL 826 609;anL 826 795;toL 939 826',-.3,-.3,'F-',near='L'),
'F_Bicorno':g('getty_24v_posta_di_bicorno',480,-1,(-80,-75),'L','Posta di bicorno',
 'head 718 285;shL 707 384;shR 652 373;elL 542 472;wrL 564 406;wrR 498 329;cross 432 288;tip 32 27;pel 718 615;knL 520 757;anL 520 955;toL 394 982;knR 871 812;anR 992 955;toR 888 938',-.1,-.1,'-F'),
'F_Frontale':g('getty_24v_posta_frontale_corona',465,1,(70,65),'L','Posta frontale, called crown',
 'head 453 467;shR 389 559;shL 439 552;elR 545 630;wrR 630 531;wrL 602 623;cross 656 482;tip 783 64;pel 340 864;knR 283 1048;anR 120 1190;toR 177 1303;knL 524 963;anL 496 1175;toL 581 1218',-.1,-.1,'--',near='R'),
'F_DenteMezano':g('getty_24v_dente_di_cinghiaro_mezano',480,-1,(0,-10),'R','Dente di cinghiaro mezano',
 'head 234 158;shR 229 235;elR 219 347;wrR 357 424;shL 413 174;elL 479 194;wrL 474 327;cross 377 465;pommel 484 358;tip 60 777;pel 392 490;knR 239 674;anR 76 858;toR 65 920;knL 546 582;anL 525 787;toL 617 853',-.3,-.4,'FF'),
'F_Donna22v':g('getty_22v_grip_posta_di_donna',500,1,(30,15),'L','Posta di donna (fifth grip)',
 'head 359 135;shL 450 240;shR 305 230;elL 330 345;wrL 170 325;elR 214 385;wrR 234 290;cross 271 235;tip 665 33;pel 384 480;knR 263 690;anR 73 830;toR 98 930;knL 553 620;anL 543 830;toL 660 857',-.15,.1,'FF',near='L'),
'F_DonnaContraDente':g('pisani_dossi_18b_posta_di_donna_contra_dente',500,1,(0,-10),'L','Posta di donna, against the boar\'s tusk',
 'head 383 261;shL 468 328;shR 298 316;elR 200 419;wrL 200 304;wrR 261 292;cross 306 249;tip 860 94;pel 395 595;knR 243 778;anR 273 1008;toR 200 1087;knL 529 802;anL 577 1015;toL 735 1047',-.05,.15,'FF',near='L'),
'F_HalfSword':g('getty_22v_grip_half_sword',460,0,(0,0),'R','Fourth grip: half-sword',
 'head 402 168;shR 296 280;shL 542 280;elR 245 454;wrR 271 581;elL 547 464;wrL 485 588;cross 301 622;tip 751 600;pel 404 546;knR 220 699;anR 169 852;toR 61 888;knL 582 750;anL 695 888;toL 664 954',-.28,-.28,'--',Lz=.39,flip=None),
'F_BreveSerpentina':g('getty_32v_armour_posta_breve_serpentina',450,1,(30,20),'L','Posta breve la serpentina',
 'head 409 143;shR 296 245;shL 480 245;elR 209 337;wrR 194 434;elL 485 383;wrL 419 450;cross 240 475;tip 654 462;pel 378 511;knR 230 654;anR 102 807;toR 118 894;knL 557 623;anL 542 817;toL 644 838',-.25,-.25,'--',Lz=.38,flip=None,free=True),
'F_VeraCroce':g('getty_32v_armour_posta_di_vera_croce',450,-1,(0,0),'R','Posta di vera croce',
 'head 365 213;shR 278 335;shL 482 315;elR 182 447;wrR 172 559;elL 532 447;wrL 573 401;cross 202 584;tip 705 330;pel 385 559;knR 273 732;anR 182 874;toR 207 940;knL 568 661;anL 563 843;toL 670 864',-.28,-.28,'--',Lz=.77,flip=None,free=True),
'F_SerpentinoSoprano':g('getty_32v_armour_serpentino_soprano',440,1,(10,0),'L','Serpentino lo soprano',
 'head 399 189;shR 348 273;shL 515 268;elR 214 301;wrR 167 185;elL 641 278;wrL 631 162;cross 207 143;tip 743 121;pel 436 449;knR 409 635;anR 292 765;toR 325 839;knL 631 533;anL 613 737;toL 706 788',-.12,-.12,'--',Lz=.75,flip=None,free=True),
'F_Sagittaria':g('getty_33r_armour_posta_sagittaria',460,1,(45,40),'L','Posta sagittaria',
 'head 519 188;shR 433 274;shL 575 254;elR 280 331;wrR 167 377;elL 611 366;wrL 514 300;cross 186 390;tip 693 213;pel 504 524;knR 341 708;anR 203 810;toR 254 907;knL 672 616;anL 678 820;toL 780 856',-.25,-.25,'--',Lz=.57,flip=None,free=True),
'F_CroceBastarda':g('getty_33r_armour_posta_di_croce_bastarda',450,-1,(0,-5),'R','Posta di croce bastarda',
 'head 328 166;shR 292 292;shL 464 252;elR 257 393;wrR 186 444;elL 524 363;wrL 509 509;cross 179 494;tip 612 593;pel 413 504;knR 242 655;anR 227 847;toR 121 902;knL 534 696;anL 665 817;toL 580 857',-.28,-.28,'--',Lz=.66,flip=None,free=True),
}
from sets_common import C
C(G,'F_PortaDiFerro 1 -.3;F_Finestra 0 1;F_DonnaSinistra 0 1;F_Longa .4 -.9;F_PortaMezana .5 -.87;F_Breve .1 -1;F_Dente 1 -.33;F_CodaLonga .33 -.95;F_Bicorno .5 .87;F_Frontale .97 .24;F_Donna22v .46 -.89;F_DonnaContraDente .3 -.95;F_HalfSword 0 1;F_BreveSerpentina 0 1;F_VeraCroce .1 -1;F_SerpentinoSoprano 0 1;F_Sagittaria .15 -1;F_CroceBastarda .6 .8',tipw=.15,tw=6)
for n in('F_Breve','F_DenteMezano','F_Longa'): G[n]['show']='--'
G['F_HalfSword']['flip']=True
for n in('F_BreveSerpentina','F_VeraCroce','F_SerpentinoSoprano','F_Sagittaria','F_CroceBastarda'): G[n]['free']='R'
G['F_Donna22v'].update(tipw=.4,tw=2,show='--')
# after the judge: blade behind the neck and over the shoulder; rear legs not sitting; left elbow down in the Pisani Dossi donna
G['F_DonnaSinistra'].update(over=True,hy=.02,tipy=.15); G['F_Donna22v'].update(over=True,hy=-.05,tipy=.2)
G['F_DonnaContraDente']['px'].update(elL=(285,435),wrL=(195,300)); G['F_DonnaContraDente'].update(aw=2.5,over=True)
for n in('F_VeraCroce','F_SerpentinoSoprano','F_Sagittaria'): G[n]['straight']='R'
G['F_Finestra']['bw']=2.5; G['F_CroceBastarda']['bw']=2
G['F_Sagittaria']['yaw']=(60,62)

G['F_Donna22v'].update(guardclear=True)
# ---- user's review, 15 December 2026. Fiore draws the rear heel almost straight above the toes, and the toes toward the opponent.
from sets_common import R,HANDS
R(G,'F_Finestra F_DonnaSinistra',wst={'R':2,'L':2},stance=.06,gR='shake',gL='pommel',kn=(4,3),fixL=True)
R(G,'F_Longa F_Breve F_CodaLonga F_Frontale F_Donna22v',toe='R',lift=52,stance=.08,**HANDS)
R(G,'F_PortaMezana F_Dente',toe='L',lift=48,stance=.08,show='--',**HANDS)
R(G,'F_Longa',yaw=(80,75),px='anR 80 822;toR 106 900')
R(G,'F_Breve',yaw=(78,70),px='anR 34 838;toR 62 918')
R(G,'F_CodaLonga',yaw=(25,10),px='anR 312 808;toR 350 862')
R(G,'F_PortaMezana',yaw=(-40,-32))
R(G,'F_Dente',yaw=(-20,-10))
R(G,'F_Bicorno',toe='R',lift=28,stance=.08,between=True,cline=8,bw=3,show='--',px='elL 545 485;wrL 566 402;elR 545 455;wrR 505 335',**HANDS)
R(G,'F_DenteMezano',yaw=(-30,-25),stance=.10,straight='R',show='--',px='shR 235 230;elR 208 365;wrR 340 440;shL 455 185;wrL 488 332;cross 385 480;pommel 505 345;pel 400 490;knR 225 680;anR 95 860;toR 62 925;knL 560 600;anL 528 800;toL 610 855',**HANDS)
R(G,'F_DenteMezano',px='elL 495 285',aw=2,armL=1.5,yaw=(-15,-10)); G['F_DenteMezano']['cross']=(.8,0,-.57)
R(G,'F_DonnaContraDente',show='--',**HANDS)
R(G,'F_SerpentinoSoprano',toe='R',lift=38,behindhead=.125,front=-.30,hy=.10,tipy=.10,wst={'R':1.5},gR='shake',kn=(3,0))
R(G,'F_DenteMezano',tipw=.6,tw=10,hy=-.30,tipy=-.32,bw=1.6)        # blade down along the extended right leg
R(G,'F_DonnaSinistra',bw=3)
R(G,'F_CodaLonga',yaw=(44,12),foot={'R':54}); R(G,'F_Donna22v',yaw=(38,13),foot={'R':46},show='F-',near='L')
# ---- new hands, 15 December 2026 (solve.py hold)
R(G,'F_DonnaDestra',guardclear=True,wst=dict(L=1))      # a straight right wrist pushes the hilt into the shoulder
# feet.py: the rear leg is drawn nearly straight, so the man rises more and the rear foot may go further back than in the first fit
R(G,'F_SerpentinoSoprano',feetx=24,feetup=6)
R(G,'F_PortaDiFerro',toe='R',lift=50)
R(G,'F_BreveSerpentina F_VeraCroce F_Sagittaria',toe='R',lift=42)
R(G,'F_Finestra F_HalfSword',toe='L',lift=35)
R(G,'F_DonnaSinistra',toe='R',lift=25,px='elL 628 305',armL=2)
R(G,'F_DonnaDestra',cross=(.8,0,-.6),crw=24)
R(G,'F_CodaLonga F_Donna22v F_PortaDiFerro',straight='R')
R(G,'F_Bicorno',px='elL 562 482',aw=2.5)
R(G,'F_DonnaContraDente',px='elL 235 428',yaw=(0,-30)); G['F_DonnaContraDente']['px'].pop('elR')
R(G,'F_SerpentinoSoprano',straight='R')
R(G,'F_Sagittaria',crw=16)
for n in('F_HalfSword','F_BreveSerpentina','F_SerpentinoSoprano','F_Sagittaria','F_CroceBastarda'): G[n]['flip']=True
