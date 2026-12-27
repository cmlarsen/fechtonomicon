"""Guards after Ringeck, Danzig and Lew. Text and picture for each: ../liechtenauer/research/rdl/GUARDS.md. NAME: sword on the right side of the body; NAME_other: on the left.
LangortRDL_other: the long point with the right foot in front, where a cut from the right ends. The two on the left shoulder are ours: the glosses describe the guard once and say only to do everything on both sides. Alber: right foot in front after Ringeck and Danzig, AlberRDL_other left foot in front after Lew (29r).
One stance for all: the glosses say nothing about its width or height, Kal (Cgm 1507, 58r) and the Glasgow Ringeck (9v, 10r) draw the men taller than Meyer's.
AT: front foot, then place of the crossguard, way of the blade and long edge as (towards the opponent, to his own left, up), metres from the hips, heights from the floor. No point touches the ground."""
import numpy as np
from sets_common import R, HANDS
HIPS,FRONT,REAR,APART,TURN=.77,.42,-.38,.115,(45,58)
UP,DOWN,OUT=(0,0,1),(0,0,-1),(0,-1,0)
AT=dict(
 TagShoulder=('L',(.05,-.21,1.35),(-.44,-.05,.90),(1,0,0)),
 TagRDL=('L',(-.04,-.12,1.83),(-.62,-.08,.78),(1,0,0)),
 TagShoulder_other=('R',(.05,.21,1.35),(-.44,.05,.90),(1,0,0)),
 TagRDL_other=('R',(-.05,.17,1.87),(-.70,.06,.71),(1,0,0)),
 OchsRDL=('L',(.28,-.23,1.57),(.98,.10,-.08),(0,-.80,.60)),
 OchsRDL_other=('R',(.42,.13,1.57),(.97,-.10,-.19),OUT),
 PflugRDL=('L',(.36,-.15,.95),(.89,.17,.42),DOWN),
 PflugRDL_other=('R',(.33,.18,.96),(.90,-.08,.42),UP),
 AlberRDL=('R',(.46,.0,.78),(.72,.0,-.69),DOWN),
 AlberRDL_other=('L',(.46,.0,.78),(.72,.0,-.69),DOWN),
 LangortRDL=('L',(.56,-.03,1.22),(.98,.02,.14),DOWN),
 LangortRDL_other=('R',(.55,.0,1.22),(.96,-.10,.24),DOWN),
 SchrankhutRDL=('L',(.34,-.30,.76),(.52,-.48,-.69),UP),
 SchrankhutRDL_other=('R',(.38,.22,.76),(.56,.46,-.69),DOWN),
)
PLATE=dict(OchsRDL='MS_E.1939.65.341_009v',OchsRDL_other='Cod.icon._393_I',PflugRDL='MS_E.1939.65.341_009v',PflugRDL_other='Cgm_1507_58r',TagShoulder='MS_E.1939.65.341_010r',TagRDL='Cod.icon._393_I_021v',AlberRDL='MS_E.1939.65.341_010r')
side=lambda n:1 if AT[n][0]=='L' else -1
def world(n,v): s=side(n); return np.array([v[0]*s,v[1]*s,v[2]],float)
def sword(n):
    """crossguard from the hips, way of the blade, long edge square to it"""
    _,c,w,e=AT[n]; w=world(n,w); w/=np.linalg.norm(w); e=world(n,e); e=e-w*(e@w); return world(n,c),w,e/np.linalg.norm(e)
def fields(n):
    s=side(n); c,w,e=sword(n); f,b=('L','R') if s>0 else ('R','L')
    return dict(img=f'sets/rdl/refs/{PLATE.get(n,n)}.jpg',k=1,s=300,opp=s,yaw=tuple(s*a for a in TURN),lead=f,text='',textonly=n not in PLATE,px={},show='--',ext=.985,stance=.18,hipz=HIPS,foot={f:s*80,b:s*20},hy=float(c[1]),hyw=10,tipy=float(c[1]+w[1]*.92),tw=8,edge=e.tolist(),ew=8,bw=2,**HANDS)
G={n:fields(n) for n in AT}
R(G,'TagShoulder',front=.0,clear=.005)
R(G,'TagRDL',front=-.1,yaw=(42,58),hyw=20,bare=.01,crook=dict(R=45),wound=dict(R=1,L=1))
R(G,'TagShoulder_other',front=.0,clear=.005)
R(G,'TagRDL_other',front=-.1,yaw=(-42,-58),hyw=20,bare=.01,crook=dict(L=45))
R(G,'OchsRDL OchsRDL_other',front=.05,hands=('thumb','pommel'))
R(G,'OchsRDL',front=.0,yaw=(50,75),hyw=20,ew=8,elow=dict(R=-.12,L=-.02),crook=dict(R=60),bare=.0,wound=dict(R=-1,L=1))
R(G,'PflugRDL',front=.0,clear=.012,tw=14,hyw=14)
R(G,'PflugRDL_other',front=.0,clear=.005,hands=('thumb','pommel'))
R(G,'AlberRDL AlberRDL_other LangortRDL LangortRDL_other',front=.05,clear=.012)
R(G,'SchrankhutRDL SchrankhutRDL_other',front=.0,clear=.005)
R(G,'OchsRDL_other',yaw=(-48,-62),ew=8,elow=dict(L=-.10))
R(G,'SchrankhutRDL_other',elback='R')
