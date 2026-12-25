"""Meyer 1570, the large figures that perform strikes and handworks. Landmarks in px of the coloured plates. _A does the piece, _B is the man it is done to."""
from sets_common import P
R='research/plates/1570_plate_'
def g(pl,s,opp,yaw,lead,text,px,hy,tipy,show='--',**k): return dict(img=R+pl+'_coloured.jpg',k=1,s=s,opp=opp,yaw=yaw,lead=lead,text=text,px=P(px),hy=hy,tipy=tipy,show=show,**k)
G={
'MA_Schielhauw_A':g('G',760,1,(165,150),'R','Schielhauw',
 'head 720 468;shL 585 516;elL 551 406;wrL 702 351;shR 812 585;elR 936 599;wrR 933 392;cross 998 358;pommel 806 317;tip 1754 485;pel 625 911;knL 291 1180;anL 270 1422;toL 121 1479;knR 717 1237;anR 696 1535;toR 809 1599',.2,.1),
'MA_Schielhauw_B':g('G',760,-1,(-30,-45),'R','His opponent, long cut forward',
 'head 1775 520;shL 1775 655;shR 1690 640;elL 1548 605;wrL 1448 556;wrR 1399 499;cross 1280 488;tip 640 90;pel 2016 1067;knR 1562 1166;anR 1747 1479;toR 1619 1535;knL 2300 1237;anL 2457 1507;toL 2556 1635',-.15,-.15),
'MA_Windthauw_A':g('H',690,-1,(-10,-20),'R','Windthauw',
 'head 2017 676;shR 1868 704;shL 2073 768;elR 1698 718;wrR 1571 775;elL 1981 867;wrL 1755 860;cross 1468 768;tip 757 499;pel 1882 1079;knR 1528 1277;anR 1458 1461;toR 1302 1511;knL 2095 1306;anL 2180 1575;toL 2293 1681',-.35,-.3),
'MA_Windthauw_B':g('H',690,1,(105,100),'R','His opponent',
 'head 757 662;shR 793 754;shL 760 725;elR 991 740;wrR 1132 648;cross 1185 600;tip 1795 342;pel 665 1079;knL 326 1320;anL 184 1560;toL 85 1575;knR 906 1263;anR 849 1532;toR 1019 1567',0,0),
'MA_PrellhauwDouble_A':g('I',690,1,(125,115),'R','Double Prellhauw, first blow with the inside flat',
 'head 661 681;shR 710 801;shL 562 737;elR 872 758;wrR 1047 716;cross 1128 702;tip 1947 660;pel 478 1117;knL 127 1328;anL 63 1581;toL 120 1616;knR 759 1314;anR 780 1595;toR 956 1672',.05,.05),
'MA_PrellhauwDouble_B':g('I',690,-1,(-25,-40),'R','His opponent',
 'head 1912 702;shL 1856 808;shR 1814 751;elL 1645 864;wrL 1546 780;wrR 1490 730;cross 1392 667;tip 619 453;pel 1996 1103;knR 1659 1300;anR 1736 1574;toR 1582 1609;knL 2334 1300;anL 2559 1623;toL 2643 1714',-.2,-.2,near='L'),
'MA_PrellhauwSingle_A':g('K',690,-1,(-140,-135),'L','Single Prellhauw with the outside flat',
 'head 1937 732;shL 1866 852;shR 1985 760;elR 1824 669;wrR 1640 683;elL 1732 824;wrL 1718 739;cross 1501 704;tip 848 714;pel 2021 1107;knL 1788 1319;anL 1866 1573;toL 1746 1616;knR 2276 1262;anR 2467 1531;toR 2375 1531',.15,.1),
'MA_PrellhauwSingle_B':g('K',690,1,(110,110),'R','His opponent, long cut forward',
 'head 855 683;shR 919 810;shL 792 782;elR 1088 810;wrR 1223 732;cross 1340 697;tip 1944 449;pel 735 1064;knL 424 1276;anL 269 1531;toL 360 1559;knR 1074 1262;anR 961 1580;toR 1110 1573',.05,.05),
'MA_Zwerch_A':g('L',580,1,(80,75),'R','Zwerch under his blade to the neck',
 'head 561 555;shR 549 651;shL 597 621;elR 728 645;wrR 848 579;wrL 681 579;cross 890 531;tip 1517 579;pel 478 913;knL 227 1128;anL 24 1284;toL 30 1379;knR 681 1128;anR 669 1343;toR 800 1385',-.05,-.05),
'MA_Zwerch_B':g('L',580,-1,(-30,-40),'R','His opponent, whose Zwerch is broken',
 'head 1618 531;shR 1517 627;shL 1660 627;wrR 1409 490;wrL 1552 454;cross 1337 510;tip 764 780;pel 1612 925;knR 1427 1128;anR 1379 1320;toR 1266 1308;knL 1911 1045;anL 2161 1188;toL 2209 1296',-.2,-.2),
'MA_ZwerchCaught_A':g('N',700,-1,(-20,-20),'R','Zwerch caught on the Schilt, long edge turned over',
 'head 2076 726;shR 1927 825;shL 2111 825;elR 1828 846;wrR 1736 683;elL 1998 768;wrL 1877 627;cross 1686 627;pommel 1870 570;tip 1091 811;pel 2083 1193;knR 1743 1392;anR 1750 1604;toR 1615 1576;knL 2437 1378;anL 2621 1633;toL 2671 1732',-.3,-.2),
'MA_ZwerchCaught_B':g('N',700,1,(35,35),'L','His opponent, the Zwerch from below',
 'head 928 775;shR 822 768;shL 935 825;elL 1041 804;wrL 1063 605;wrR 1169 605;cross 1247 648;tip 1891 927;pel 780 1110;knR 340 1307;anR 142 1548;toR 57 1661;knL 999 1363;anL 970 1618;toL 1148 1640',-.2,-.2),
}
_n='research/figures/N_upright_pair_caught_on_long_edge.jpg'; _l='research/figures/Lund_14r_pair_zwerch_circle.jpg'
G['MA_HangingCatch']=dict(G['MA_Zwerch_A'],img=_n,s=410,opp=-1,yaw=(-15,-15),lead='R',text='Cut caught on the hanging long edge',hy=-.2,tipy=-.2,
 px=P('head 1025 183;shR 1054 264;shL 1142 242;elR 974 242;wrR 974 154;elL 1091 161;wrL 1047 95;cross 952 132;tip 681 381;pel 1127 425;knR 937 542;anR 886 688;toR 820 700;knL 1303 549;anL 1413 695;toL 1449 761'))
G['MA_ZwerchCircle_A']=dict(G['MA_Zwerch_A'],img=_l,s=1290,opp=-1,yaw=(-15,-10),lead='R',text='Zwerch out of the circle',hy=-.2,tipy=-.2,
 px=P('head 2923 1263;shR 2806 1450;shL 3204 1450;elR 2689 1169;wrR 2713 935;elL 3297 1169;wrL 3087 935;cross 2675 865;tip 1768 739;pel 3040 1918;knR 2432 2385;anR 2362 2806;toR 2315 2923;knL 3695 2385;anL 3906 2736;toL 3952 2783'))
G['MA_ZwerchCircle_B']=dict(G['MA_Zwerch_A'],img=_l,s=1290,opp=1,yaw=(125,120),lead='R',text='His opponent',hy=.05,tipy=.05,
 px=P('head 1848 935;shR 1918 1122;elR 2245 865;wrR 2479 702;shL 1637 1122;cross 2629 571;tip 3520 -284;pel 1450 1684;knL 795 2292;anL 468 2713;toL 608 2783;knR 1894 2292;anR 1941 2736;toR 2105 2806'))
from sets_common import C
C(G,'MA_Schielhauw_A 0 1;MA_Schielhauw_B .7 .75;MA_Windthauw_A .33 .94;MA_Windthauw_B .5 -.86;MA_PrellhauwDouble_A .15 -1;MA_PrellhauwDouble_B .33 .94;MA_PrellhauwSingle_A 0 1;MA_PrellhauwSingle_B .63 -.77;MA_Zwerch_A .75 .65;MA_Zwerch_B .75 -.65;MA_ZwerchCaught_A .05 1;MA_ZwerchCaught_B .43 .9;MA_HangingCatch .1 1;MA_ZwerchCircle_A .7 -.72;MA_ZwerchCircle_B .8 -.6',tipw=.4,tw=4)
for n in('MA_ZwerchCircle_A','MA_ZwerchCircle_B'): G[n].update(hw=3,aw=1.6)
G['MA_Windthauw_A'].update(lean=2)
# ---- user's review, 15 December 2026. Plates L and N measured again; who is in front at each crossing is in solvepairs.py
from sets_common import R as RV,HANDS
RV(G,'MA_Windthauw_A MA_Windthauw_B MA_PrellhauwDouble_A MA_PrellhauwSingle_A MA_PrellhauwSingle_B MA_Zwerch_A MA_Zwerch_B MA_ZwerchCaught_A MA_ZwerchCaught_B MA_ZwerchCircle_A MA_ZwerchCircle_B',stance=.08,**HANDS)
RV(G,'MA_PrellhauwDouble_B',stance=.08,gR='shake',kn=(4,2))
RV(G,'MA_Zwerch_A',yaw=(70,65),turn='R',kn=(0,0),hw=2.5,lean=1.8,px='head 555 550;shR 580 645;shL 560 615;elR 728 640;wrR 845 577;wrL 690 575;cross 900 535;pommel 700 515;tip 1500 585;pel 450 920;knR 690 1100;anR 685 1345;toR 800 1375;knL 230 1115;anL 25 1290;toL 32 1385',cross=(0,.8,.6))
RV(G,'MA_Zwerch_B',turn='R',kn=(0,0),hw=2,lean=1.5,px='head 1608 535;shR 1520 628;elR 1442 608;wrR 1418 495;wrL 1552 454;cross 1337 510;tip 764 780')
RV(G,'MA_ZwerchCaught_A',px='head 2050 715;elR 1850 890;wrR 1745 685;elL 1970 770;wrL 1885 635;cross 1686 627;pommel 1880 565;tip 1060 812')
RV(G,'MA_ZwerchCaught_B',px='elL 1042 806;wrL 1060 612;cross 1247 648;tip 1855 912')
RV(G,'MA_Schielhauw_B',near='L',edge=(-.5,0,-.85),ew=6,bw=3,show='FB',px='elL 1630 645;wrL 1479 566;elR 1625 598;wrR 1390 505;pommel 1475 568;shL 1768 657;shR 1700 630')
RV(G,'MA_Windthauw_A',show='FB',px='pommel 1695 848')
RV(G,'MA_Windthauw_B',show='B-',near='R',edge=(.35,0,-.93),ew=8,bw=2,px='pommel 1000 680;elL 950 750;wrL 1050 690')
RV(G,'MA_PrellhauwDouble_A',px='elL 695 748;wrL 862 708',foot=dict(L=150),hipz=.61,edge=(.15,0,-1),ew=8)
RV(G,'MA_PrellhauwDouble_B',px='elL 1738 785;wrL 1562 742;elR 1650 860;pommel 1585 802',show='-B',hipz=.64)
RV(G,'MA_PrellhauwSingle_A',px='elL 1750 858;wrL 1713 746;wrR 1632 693;elR 1794 681;cross 1503 712;pommel 1680 722;shL 1845 865',foot=dict(R=-125),show='BB',hipz=.66,edge=(-.1,0,1),ew=8)
RV(G,'MA_Zwerch_A',toe='L',lift=55,foot=dict(L=100),px='elL 600 612',show='-F',cross=None,edge=(.1,.95,.2),ew=10)
RV(G,'MA_Zwerch_B',toe='L',lift=48)
RV(G,'MA_ZwerchCircle_A',hipz=.60,px='knR 2420 2270;knL 3640 2290')
RV(G,'MA_ZwerchCircle_B',foot=dict(L=115))
