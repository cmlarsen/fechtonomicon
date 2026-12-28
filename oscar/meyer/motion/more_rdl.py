"""The rest of what one man does alone after Ringeck, Danzig and Lew, for acts_rdl.py. Text for each: ../../liechtenauer/research/rdl/CUTS.md, GUARDS.md 3.13 (Krone) and PLAYS.md 3.16, 3.19. NAME: from his right, NAME_other: from his left.
zwerch_low: to the lower opening. fehler: a false Oberhau, pulled, then the low Zwerchhau. verkehrer: the half cut with the long edge turned up, then the point hung in. slice_over, slice_under: the long edge on his arms from above, or below his hands. press: from the slice below to the one above. krone: hilt in front of the head and above it, point up, then down into the long point; the hands stand to his left, so that no arm covers the face.
How far the sword goes back, how low the hands sink and most of the steps are ours: the texts name the opening, the edge and the side."""
from flow import turned
flip=lambda k:[(u,l,e,(x,-y,z),-w,*n) for u,l,e,(x,y,z),w,*n in k]
MORE=[]
def bent(name,like,hit,knots,edge=1,**k): MORE.append((name,'bent',False,dict(like=like,hit=hit,edge=edge,knots=knots,**k)))
bent('zwerch_low','zwerchhau',.80,[(.40,0,0,(0,0,0),0),(.64,-40,0,(.03,0,-.15),0),(.80,-50,0,(.08,.02,-.22),0),(.92,-17,0,(.02,.01,-.07),0)],edge=-1,slow=1.25,hold=5)
for drop in(-.12,-.22): bent('zwerch_low_other','zwerchhau_other',.76,[(.34,0,0,(0,0,0),0),(.60,-40,0,(.03,0,drop*.7),0),(.76,-50,0,(.08,-.02,drop),0),(.90,-17,0,(.02,-.01,drop*.3),0)],slow=1.05)
for up,low in((70,45),(70,55),(90,50)): bent('fehler','zwerchhau',.84,[(.11,up*.45,0,(.10,.04,.03),0),(.23,up,0,(.30,.12,.03),0),(.31,up*.8,0,(.26,.10,.05),0),(.48,0,0,(.02,0,.05),0),(.72,-low*.8,0,(.03,0,-.15),0),(.84,-low,0,(.08,.02,-.22),0),(.94,-low*.33,0,(.02,.01,-.07),0)],edge=-1,slow=1.6,hold=5)
for up,low in((65,42),(65,50),(85,46)): bent('fehler_other','zwerchhau_other',.80,[(.08,up*.45,0,(.10,-.04,.03),0),(.17,up,0,(.30,-.14,.03),0),(.23,up*.8,0,(.26,-.10,.05),0),(.38,0,0,(.02,0,.02),0),(.66,-low*.8,0,(.03,0,-.12),0),(.80,-low,0,(.08,-.02,-.16),0),(.92,-low*.33,0,(.02,-.01,-.05),0)],slow=1.3)
for turn in(35,60,80): bent('verkehrer','PflugRDL-OchsRDL',.62,[(.16,6,0,(-.10,-.05,.02),-22),(.30,6,0,(-.06,-.06,.0),-34),(.46,6,-turn*.4,(.05,.0,-.02),-10),(.62,6,-turn,(.09,.03,-.05),12),(.78,4,-turn*.5,(.05,.02,-.02),4)],slow=2.)
for turn in(35,60): bent('verkehrer_other','PflugRDL_other-OchsRDL_other',.55,[(.16,6,0,(-.10,.05,.04),40),(.30,8,-turn*.4,(-.06,.06,.0),62),(.45,8,-turn,(.06,-.02,-.02),10),(.55,4,-turn,(.10,-.04,-.04),-12),(.72,0,-turn*.6,(.06,-.02,-.02),-4)],slow=2.4)
OVER=[(.25,22,0,(-.14,.03,.10),16),(.48,4,0,(-.12,.06,.12),-10),(.62,-24,0,(-.06,.07,.05),-28),(.80,-30,0,(.04,.06,-.02),-30),(.92,-12,0,(.01,.02,-.03),-12)]
UNDER=[(.25,6,0,(-.10,0,.06),-24),(.48,26,0,(-.08,0,.14),-48),(.68,22,0,(.02,0,.18),-50),(.82,14,0,(.07,0,.15),-42),(.93,4,0,(.03,0,.05),-16)]
PRESS=[(.14,14,0,(.02,0,.09),-34),(.30,24,0,(-.04,0,.12),-40),(.46,24,0,(-.12,0,.13),-20),(.62,4,0,(-.10,.02,.10),-4),(.78,-16,0,(-.02,.03,.02),-4),(.90,-8,0,(.01,.01,-.02),0)]
OVER_R=[(.25,24,0,(-.04,-.02,.10),-8),(.48,12,0,(-.05,-.05,.12),8),(.64,-12,0,(-.04,-.06,.06),20),(.80,-20,0,(.0,-.06,-.03),24),(.92,-9,0,(0,-.02,-.03),10)]
PRESS_R=[(.12,8,0,(.02,.04,.04),3),(.26,15,0,(.03,.08,.06),5),(.44,15,0,(.01,.06,.07),1),(.62,5,0,(-.02,.02,.07),2),(.78,-11,0,(-.02,-.02,.03),2),(.90,-5,0,(0,0,-.01),0)]
part=lambda k,s,w=None:[(u,l*(s if w is None else w),r,(x*s,y*s,z*s),a*s) for u,l,r,(x,y,z),a in k]
UNDER_R=[(.25,6,0,(-.03,-.02,.02),10),(.50,20,0,(.02,-.04,.05),22),(.70,16,0,(.07,-.05,.09),26),(.82,10,0,(.10,-.05,.12),22),(.93,4,0,(.04,-.02,.05),9)]
for slow in(1.3,1.6): bent('slice_over','LangortRDL_other-LangortRDL',.78,OVER,slow=slow); bent('slice_under','LangortRDL_other-OchsRDL_other',.70,UNDER,slow=slow*1.4); bent('press','OchsRDL_other-LangortRDL',.78,PRESS,slow=slow*1.1)
bent('slice_over_other','LangortRDL-LangortRDL_other',.78,part(OVER_R,.55,.7),slow=1.4); bent('press_other','OchsRDL-LangortRDL_other',.78,PRESS_R,slow=1.2)
for roll in(30,55,80): bent('slice_under_other','LangortRDL-OchsRDL',.70,[(u,l,roll*(0,.4,1,1,.4)[i],x,w) for i,(u,l,_,x,w) in enumerate(part(UNDER_R,.55,.7))],edge=-1,slow=2.)
for name,a,b,T,at,lean,edge in(('krone','PflugRDL','LangortRDL',2.3,[.30,.18,.42],(.35,0,.88),(.9,-.1,-.4)),('krone_other','AlberRDL','LangortRDL_other',2.,[.27,.05,.42],(.35,-.30,.88),(.9,.2,-.3)),('krone_other','AlberRDL','LangortRDL_other',2.1,[.27,.05,.48],(.35,-.30,.88),(.9,.2,-.3))):
    hold=lambda t:(t,at,turned(lean,edge).numpy()); MORE.append((name,'keys',True,dict(a=a,b=b,T=T,foot=[.30,.80],hit=.85,slow=1.1,keys=[hold(.85),hold(1.30)])))
