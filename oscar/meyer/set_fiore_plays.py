"""Fiore, wide plays (zogho largo), two figures each, Getty MS. _A = page left, _B = page right. Both share one image and one scale."""
from set_fiore import g
G={
'FP_CrossPoint_A':g('getty_25r_largo_master_cross_at_point',455,1,(70,65),'L','Master crossed at the points',
 'head 307 348;shR 266 477;shL 300 471;elR 416 525;wrR 546 477;elL 423 573;wrL 525 552;cross 576 450;tip 829 41;pel 273 737;knR 164 928;anR 55 1078;toR 109 1143;knL 450 866;anL 443 1078;toL 552 1112',-.1,-.1),
'FP_CrossPoint_B':g('getty_25r_largo_master_cross_at_point',455,-1,(-65,-55),'R','Player',
 'head 1050 361;shL 1119 518;shR 1037 505;elL 1105 614;wrL 969 573;wrR 941 505;cross 884 475;tip 630 61;pel 1091 723;knR 914 805;anR 914 1010;toR 805 1044;knL 1187 900;anL 1282 1078;toL 1187 1153',-.1,-.1),
'FP_CrossMid_A':g('getty_25v_largo_master_cross_mid_sword',460,1,(70,65),'L','Master crossed at mid-sword',
 'head 356 425;shR 322 534;shL 363 527;elR 438 603;wrR 582 555;elL 425 657;wrL 500 651;cross 610 548;tip 979 137;pel 322 740;knR 226 973;anR 103 1123;toR 151 1185;knL 438 863;anL 432 1089;toL 521 1123',-.1,-.1),
'FP_CrossMid_B':g('getty_25v_largo_master_cross_mid_sword',460,-1,(-60,-50),'R','Player',
 'head 1062 445;shL 1110 575;shR 1014 562;wrR 890 582;elL 1103 671;wrL 945 664;cross 845 564;tip 568 130;pel 1082 753;knR 918 877;anR 904 1082;toR 795 1110;knL 1158 932;anL 1240 1110;toL 1185 1185',-.1,-.1),
'FP_FaceThrust_A':g('getty_25r_largo_thrust_to_face',500,1,(70,65),'L','Scholar: thrust to the face',
 'head 248 147;shR 248 315;shL 288 268;elR 389 328;wrR 550 306;elL 416 288;wrL 489 335;cross 610 298;tip 1039 190;pel 228 469;knR 134 684;anR 40 871;toR 87 936;knL 422 590;anL 409 831;toL 489 878',-.1,-.1),
'FP_FaceThrust_B':g('getty_25r_largo_thrust_to_face',500,-1,(-60,-45),'R','Player',
 'head 1059 147;shR 1019 248;shL 1113 255;wrR 912 288;elL 1059 416;wrL 938 335;cross 827 248;tip 560 43;pel 1079 496;knR 885 610;anR 831 845;toR 704 885;knL 1166 684;anL 1273 871;toL 1220 958',-.1,-.1),
'FP_VillanoCover_A':g('getty_26r_colpo_di_villano_cover',400,1,(150,150),'R','Scholar: covers the peasant\'s blow',
 'head 205 147;shL 135 223;elL 152 82;wrL 334 88;shR 252 246;elR 334 299;wrR 387 205;cross 422 234;tip 592 574;pel 164 375;knL 94 551;anL 100 692;toL 152 651;knR 287 557;anR 363 692;toR 469 701',.1,.05),
'FP_VillanoCover_B':g('getty_26r_colpo_di_villano_cover',400,-1,(-30,-25),'R','Player: the peasant\'s blow',
 'head 844 129;shR 797 246;shL 938 234;elR 715 363;wrR 645 387;elL 950 363;wrL 774 363;cross 606 404;tip 343 578;pel 891 457;knR 715 539;anR 698 703;toR 598 733;knL 950 598;anL 1067 715;toL 1043 785',-.25,-.25,'F-'),
'FP_VillanoThrust_A':g('getty_26r_colpo_di_villano_thrust',430,1,(70,65),'L','Scholar: thrust to the chest in answer',
 'head 365 256;shR 372 365;shL 410 346;elR 500 410;wrR 628 429;wrL 532 442;cross 682 436;tip 1062 381;pel 282 564;knR 192 756;anR 77 885;toR 128 959;knL 468 654;anL 468 846;toL 558 897',-.1,-.1),
'FP_VillanoThrust_B':g('getty_26r_colpo_di_villano_thrust',430,-.4,(15,5),'L','Player: his blow run to the ground',
 'head 1000 244;shR 923 346;shL 1103 321;elR 936 474;wrR 1019 564;elL 1186 397;wrL 1090 500;cross 1026 577;tip 805 917;pel 987 551;knR 853 756;anR 744 885;toR 756 964;knL 1154 641;anL 1141 846;toL 1250 856',-.3,-.4,'F-'),
'FP_LegSlip_A':g('getty_26r_largo_leg_slip_fendente',465,1,(70,65),'L','Scholar: slips the leg, fendente to the head',
 'head 342 134;shR 342 292;shL 390 264;elR 493 312;wrR 623 299;wrL 541 340;cross 671 292;tip 1093 118;pel 295 490;knR 219 662;anR 82 819;toR 123 901;knL 479 573;anL 432 819;toL 527 874',-.1,-.1),
'FP_LegSlip_B':g('getty_26r_largo_leg_slip_fendente',465,-1,(-50,-40),'R','Player: cuts at the leg',
 'head 1034 182;shL 1068 312;shR 986 326;elL 1055 408;wrL 904 504;elR 890 422;wrR 849 504;cross 811 548;tip 521 758;pel 1055 477;knR 945 668;anR 884 819;toR 760 858;knL 1130 682;anL 1274 805;toL 1274 915',-.15,-.15),
'FP_CutBehind_A':g('getty_27r_largo_elbow_push_cut_behind',430,1,(75,70),'R','Scholar: cut to the back of the head',
 'head 295 478;shR 295 574;shL 320 549;elR 462 600;wrR 596 594;wrL 545 632;cross 654 587;tip 1079 363;pel 250 767;knL 186 933;anL 77 1074;toL 147 1068;knR 436 908;anR 417 1087;toR 526 1097',-.1,-.1),
'FP_CutBehind_B':g('getty_27r_largo_elbow_push_cut_behind',430,1,(70,70),'L','Player, pushed round by the elbow',
 'head 955 465;shR 936 574;shL 974 561;elR 1038 638;wrR 1147 549;wrL 1128 600;cross 1173 500;tip 1259 59;pel 872 792;knR 795 1010;anR 673 1126;toR 731 1190;knL 1038 908;anL 1000 1113;toL 1096 1123',-.1,-.1),
}
from sets_common import C
C(G,'FP_CrossPoint_A 1 -.1;FP_CrossPoint_B .7 .7;FP_CrossMid_A .65 -.75;FP_CrossMid_B .85 .5;FP_FaceThrust_A .2 -1;FP_FaceThrust_B .8 .6;FP_VillanoCover_A .87 .47;FP_VillanoCover_B .7 -.7;FP_VillanoThrust_A 0 1;FP_VillanoThrust_B .87 -.5;FP_LegSlip_A .2 -1;FP_LegSlip_B .4 -.9;FP_CutBehind_A .5 -.85;FP_CutBehind_B 1 0',tipw=.2,tw=6)
for n in('FP_VillanoCover_A','FP_VillanoCover_B'): G[n].update(bw=3,aw=2)
# ---- user's review, 15 December 2026
from sets_common import R,HANDS
R(G,'FP_FaceThrust_A FP_CrossMid_A FP_LegSlip_A FP_CutBehind_B',toe='R',lift=48,stance=.08,**HANDS)
R(G,'FP_FaceThrust_B FP_CrossMid_B FP_VillanoCover_B FP_LegSlip_B',toe='L',lift=45,stance=.08,show='--',**HANDS)
R(G,'FP_VillanoCover_A FP_CutBehind_A',stance=.08,**HANDS)
R(G,'FP_LegSlip_A',px='knL 405 590;anL 338 838;toL 440 872')      # the front foot drawn back, as the text says, so that the cut at the leg misses
R(G,'FP_CrossPoint_A FP_VillanoThrust_A FP_VillanoThrust_B',toe='R',lift=45)
R(G,'FP_CrossPoint_B',toe='L',lift=22)
R(G,'FP_VillanoCover_A',straight='L')
R(G,'FP_VillanoThrust_A',tipy=.14,px='wrR 598 427;wrL 504 440;cross 652 434;tip 1032 379')
R(G,'FP_VillanoThrust_B',yaw=(8,-45),elback='R',hy=-.14,tipy=-.24,hyw=10)
