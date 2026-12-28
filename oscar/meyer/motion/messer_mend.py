"""messer_mend.py NAME FROM_WORK TO_WORK WHO:a-b[:key=value,...] ... : solves a stretch of a filmed Messer exchange anew, where the film gave a way no arm can go. NAME is read from FROM_WORK (physics.json), frames are clip frames of the film.
again : no stretch, only: both bodies solved anew to the swords the steel has moved (limbs.py), then the steel once more.
turn=-1|0|1 : the blade rolls that many whole turns more on the way, so that a roll through an impossible forearm goes round the other way; without it all three are tried.
swing=-1|0|1 : the right elbow goes the straight way from its first to its last place, or that many whole turns more; arm=1 : the wrist and the forearm go straight from their first to their last angles, and the blade with them; line=1 : between a and b the straight way in all joints instead of the film's; loose=.05 : how far the sword may leave the film, m, and free=.008 : how far where the two are close; body=K : how freely the trunk may leave the film; far=K : weight of the way round the other man; side=1|-1 : the blade stays to the left or right of his own left arm up to clip frame till, both=1 : and of the other man's sword arm and sword; out=1|-1 : his blade passes the other man's left arm on its outer side, or the other man's blade his own left arm, and blade past blade on that same side, till=F : his sword arm and hilt too, up to clip frame F; clear=.02 : more room, m, between either sword and the other man; bent=20 : the right elbow keeps this many degrees, for the turn of an upper arm is not defined in a straight arm; upto=F : the exchange ends at this frame.
own=.01 : more room between the blade and his own left arm; lift=.02 : a foot that travels, and faster than the other, is that far off the floor; firm=K : weight of the balance in motion (flow.floor_point); touch=F : at clip frame F the two blades meet; hit=F : from clip frame F on the blade lies on the other man's head.
edge=2.5 : the most speed, m/s, that the blade has flat first; point=F : from clip frame F on the point rests on one spot of the other man's chest. hold=WHO:F (alone) : he stays as he is at clip frame F. shift=WHO:a-b:foot,body,sword (alone, before the stretches) : from a to b his right foot, his body and his sword move that far along the line between the two, m; for a film where the point goes past the man.
raw=F (alone): from frame F on both men come from the film's first poses (motion.json) again. The other man is a fixed body here. After it the steel (physics.py), human.py, throat()."""
import json,sys,time
from pathlib import Path
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
import messer_flow as F
from messer_flow import *
from human import wrist,test
from grip import beside,MESSER
from limbs import apart
RAW=WORK
def film(src,n,raw=None):
    J=json.load(open(src/n/'motion.json')); x=json.load(open(src/n/'physics.json')); k=round(x['fps']/J['fps']); lo=J['trim'][0]; men=[[{a:b for a,b in r.items() if a!='bend'} for r in m[::k]] for m in x['men']]
    return {**J,'men':[m[:raw-lo]+w[raw-lo:len(m)] for m,w in zip(men,json.load(open(RAW/n/'motion.json'))['men'])] if raw else men}
def taken(M):
    """all frames of a man in the terms of messer_flow, each angle without a jump of 360"""
    P=[pull(p) for p in M]; b={k:torch.stack([T_(p[k]) for p in P]) for k in P[0]}
    for k in b:
        if k=='yaw' or k[:-1] in('eth','fy','kth'): b[k]=T_(np.unwrap(b[k].numpy().astype(float)))
    r={k:T_(np.array([p[k] for p in M],float)) for k in TENSORS}; f,d,p,_=wrist(r,'L',1); b['hLa']=torch.nan_to_num(torch.stack([f,d,p],-1)); return b
def turnto(b,i,j,turn,line):
    T=j-i+1; t=torch.arange(T).float()/(T-1); w=ramp(t,0.,1.); o={k:v[i:j+1].clone() for k,v in b.items()}
    if line:
        for k,v in o.items():
            if v.dim()==3: o[k]=slerp(v[0],v[-1],w)
            elif k not in('ballR','ballL','airR','airL'): o[k]=v[0]+(v[-1]-v[0])*(w if v.dim()==1 else w[:,None])
    if turn: o['Rs']=rv(o['Rs'][...,2]*(turn*2*math.pi*w)[:,None])@o['Rs']
    return o
def shifted(M,a,b,foot,body,sword):
    P=[]
    for i,p in enumerate(M):
        s=min(max((i-a)/(b-a),0.),1.); s=s**3*(10-15*s+6*s*s); p=dict(p)
        for k,v in p.items():
            d=foot if k in('anR','toR') else sword if k in('cross','tip','pommel','wrR','haR') else body if k in('pel','neck','head','headj','clR','clL','shR','shL','elR','elL','wrL','haL') else 0
            if k=='Jsp': p[k]=[[x[0]+s*body,*x[1:]] for x in v]
            elif d: p[k]=[v[0]+s*d,*v[1:]]
        P.append(p)
    return P
def whole(q): return {**parts(q),**{'arm'+s:seg(q['sh'+s],q['el'+s],6) for s in 'RL'}}
thick=lambda x:torch.full((6,),.047) if x[:3]=='arm' else RT[x[:-1]]
def mend(a):
    n,M,O,who,i,j,w,turn=a; t0=time.time(); T=j-i+1; last=j==len(M)-1; b=turnto(taken(M),i,j,turn,w.get('line')); k=torch.arange(T).float(); mask=ramp(k,0,4) if i else torch.ones(T); mask=(mask if last else mask*ramp((T-1)-k,0,4))[:,None]
    r={x:T_(np.array([p[x] for p in M[i:j+1]],float)) for x in TENSORS}; o={x:T_(np.array([p[x] for p in O[i:j+1]],float)) for x in TENSORS}; o['Rsp']=[T_(np.array([p['Rsp'][x] for p in O[i:j+1]],float)) for x in range(3)]; o['Jsp']=[T_(np.array([p['Jsp'][x] for p in O[i:j+1]],float)) for x in range(3)]
    away=apart([M,O],0)[i:j+1].float(); room=w.get('free',.008)+w.get('loose',.05)*away; PO=whole(o); still={s:((r['an'+s][1:]-r['an'+s][:-1]).norm(dim=-1)<.006).float() for s in 'RL'}; far=w.get('far',1.)
    d0=None
    if 'swing' in w: b['ethR']=b['ethR'][0]+(b['ethR'][-1]+w['swing']*2*math.pi-b['ethR'][0])*ramp(torch.arange(T).float()/(T-1),0.,1.)
    if 'arm' in w:
        zero={k:torch.zeros(T,n_) for k,n_ in VEC.items()}; rel=None; g=ramp(torch.arange(T).float()/(T-1),0.,1.)
        for _ in range(20):
            q=push(b,zero); z=unit(q['wrR']-q['elR']); x=q['enR']; x=unit(x-z*(x*z).sum(-1,keepdim=True)); G=torch.stack([x,torch.linalg.cross(z,x),z],-1)
            if rel is None: rel=slerp(G[0].T@b['Rs'][0],G[-1].T@b['Rs'][-1],g)
            b['Rs']=G@rel
    elif turn and 'swing' not in w: d0,_=search(b,T); b['ethR']=b['ethR']+d0['eth'][:,0]; d0['eth'][:,0]=0
    pace={s:torch.cat([v_,v_[-1:]]) for s in 'RL' for v_ in [(r['an'+s][1:]-r['an'+s][:-1])[:,:2].norm(dim=-1)]}; going={s:((pace[s]>.008)&(pace[s]>=pace[t_])).float() for s,t_ in('RL','LR')}; going={s:torch.stack([v,torch.cat([v[:1],v[:-1]])]).amax(0) for s,v in going.items()}
    def cost(q,d,add):
        possible(q,add); dd=lambda x:x[2:]-2*x[1:-1]+x[:-2]; d3=lambda x:x[3:]-3*x[2:-1]+3*x[1:-2]-x[:-3]
        if 'bent' in w: a_=angles(q); u_=(q['wrR']-q['shR']).norm(dim=-1)-(UARM**2+FARM**2+2*UARM*FARM*math.cos(rad(w['bent'])))**.5; add('bent',(pos(torch.cat([u_,(u_[1:]+u_[:-1])/2]))/.004)**2,3.); add('bent',(pos(torch.nan_to_num(a_['shoulder_turn.R'],nan=0.)-6)/2)**2,3.); add('bent',(pos(a_['wrist_bend.R'].abs()-66)/3)**2,2.)
        if 'touch' in w: f_=int(w['touch']); g_=(seg(q['cross'],q['tip'],40)[f_][:,None]-seg(o['cross'],o['tip'],40)[f_][None]).norm(dim=-1).amin(); add('touch',((g_-w.get('at',.010))/.003)**2,5.)
        for v in beside(q,True,hilt=MESSER): add('through',(v/.006)**2+v/.006,1.5)
        neck=(q['shR']+q['shL'])/2+q['Rch'][...,2]*.09
        for s in 'RL':
            for x,y in((q['sh'+s]*.6+q['el'+s]*.4,q['el'+s]),(q['el'+s],q['wr'+s])): v=pos(.118-(seg(x,y,9)-neck[:,None]).norm(dim=-1)); add('through',(v/.006)**2+v/.006)
        add('smooth',(d3(q['cross'])/.010)**2); add('smooth',(d3(q['tip'])/.03)**2)
        for x,u in(('elR',.012),('elL',.012),('knR',.009),('knL',.009),('wrL',.012),('pel',.005),('neck',.006)): add('smooth',(dd(q[x])/u)**2,.6)
        for x,u in(('roll',.02),('tiltR',.012),('hLa',.03),('eth',.06),('kth',.03),('clR',.012),('clL',.012),('fy',.03),('lf',.03),('hd',.015)): add('smooth',(dd(d[x])/u)**2,.5)
        add('sword',rho((q['cross']-r['cross'])/room),1.5); add('sword',rho((q['tip']-r['tip'])/(room*1.6)),1.5); add('sword',rho((d['sr']*b['Rs'][...,2]).sum(-1)/rad(35)),1.)
        for x,u in(('head',.025),('pel',.03),('neck',.025),('elR',.07),('elL',.06),('wrL',.05),('knR',.04),('knL',.04),('anR',.012),('anL',.012)): add('film',rho((q[x]-r[x])/(u*(w.get('body',1.) if x in('head','pel','neck','knR','knL') else 1.))),.5 if x[:2]=='el' and (turn or w.get('line') or 'swing' in w) else 1.)
        for x,u in(('roll',rad(12)),('tiltR',rad(6)),('hLa',rad(25)),('lf',rad(12)),('air',.01)): add('film',(d[x]/u)**2,.35)
        for s in 'RL': add('stand',((q['an'+s][1:]-q['an'+s][:-1])/.0025).pow(2).sum(-1)*still[s],.6)
        if 'side' in w:
            l=q['Rch'][...,0].detach()
            for u_,x,y in((q,'elL','wrL'),(q,'wrL','haL'),(o,'elR','wrR'),(o,'wrR','haR'),(o,'cross','tip')):
                a_=seg(q['cross'],q['tip'],16); c_=seg(u_[x],u_[y],8); g_=(a_[:,:,None]-c_[:,None]).norm(dim=-1).flatten(1); k_=g_.argmin(1); t_=torch.arange(T); e_=((a_[t_,k_//8]-c_[t_,k_%8])*l).sum(-1)*w['side']; near_=(g_[t_,k_]<.25).float()*(t_<w.get('till',1e9)).float()*(1. if u_ is q or 'both' in w else 0.); v=pos((.03 if x=='cross' else .06)-e_)*near_; add('through',(v/.01)**2+v/.01)
        if 'out' in w:
            u_,m_=(o,q) if w['out']>0 else (q,o); l=(m_['pel']-u_['pel']).detach(); l=torch.stack([-l[:,1],l[:,0],0*l[:,0]],-1); l=l/l.norm(dim=-1,keepdim=True)
            for z_ in(0.,.5):
                g3=lambda x:x if z_==0 else (x[1:]+x[:-1])/2; bl=seg(g3(m_['cross']),g3(m_['tip']),20); l_=g3(l)
                for x,y in(('shL','elL'),('elL','wrL')):
                    v=bl[:,:,None]-seg(g3(u_[x]),g3(u_[y]),10)[:,None]; g_=v.norm(dim=-1); s_=(v*l_[:,None,None]).sum(-1); e_=pos(.055-s_)*(g_<.14).float(); add('through',((e_/.012)**2+e_/.012).flatten(1).amax(1),2.)
                if 'till' in w:
                    ar=torch.cat([seg(g3(m_['elR']),g3(m_['wrR']),8)[:,3:],seg(g3(m_['wrR']),g3(m_['haR']),4),seg(g3(m_['pommel']),g3(m_['cross']),6)],1); v=ar[:,:,None]-torch.cat([seg(g3(u_['elL']),g3(u_['wrL']),10),seg(g3(u_['wrL']),g3(u_['haL']),5)],1)[:,None]; g_=v.norm(dim=-1); s_=(v*l_[:,None,None]).sum(-1)
                    e_=pos(.085-s_)*(g_<.16).float()*(torch.arange(len(v))<w['till'])[:,None,None]; add('through',((e_/.012)**2+e_/.012).flatten(1).amax(1),2.)
                v=bl[:,:,None]-seg(g3(u_['pommel']),g3(u_['tip']),20)[:,None]; g_=v.norm(dim=-1).flatten(1); k_=g_.argmin(1); t_=torch.arange(len(g_)); e_=pos(.016-(v.flatten(1,2)[t_,k_]*l_).sum(-1))*(g_[t_,k_]<.12).float(); add('through',(e_/.006)**2+e_/.006,2.)
        add('balance',(pos(sway(q)-.04)/.025)**2*.5)
        if 'firm' in w: from flow import standing,floor_point,under; P_,on_=standing(q,[(b['air'+s]+d['air'][:,j_]).detach() for j_,s in enumerate('RL')]); z_=floor_point(q); add('carried',rho((z_-under(P_,z_.detach())).norm(dim=-1)/.02)*on_,w['firm']); c_=(q['pel']+q['neck'])/2; add('smooth',(d3(c_)/.0012)**2)
        if 'lift' in w:
            for j_,s in enumerate('RL'): add('lift',(pos(w['lift']*going[s]-(b['air'+s]+d['air'][...,j_]))/.003)**2,2.)
        H=whole(q)
        if 'hit' in w: v=inside(H['blade'][int(w['hit']):],'head',o['Rhead'][int(w['hit']):],o['headj'][int(w['hit']):]).amin(-1); add('hit',((v-.001)/.004)**2,3.)
        if 'edge' in w: c_=q['cross']+q['Rs'][...,2]*.41; v_=(c_[2:]-c_[:-2])*15; add('edge',(pos((v_*q['Rs'][1:-1,:,1]).sum(-1).abs()-w['edge'])/.4)**2)
        if 'point' in w: k_=int(w['point']); v=inside(q['tip'][k_:,None],'chest',o['Rch'][k_:],o['Jsp'][2][k_:]).reshape(-1); add('hit',((v-.001)/.004)**2,3.); mid_=o['Jsp'][2]+o['Rch'][...,2]*.12; u_=(q['shR'][k_]-mid_[k_]).detach(); u_=unit(o['Rch'][k_].T@torch.stack([u_[0],u_[1],0*u_[0]])); y_=((q['tip'][k_:]-mid_[k_:])[:,None]@o['Rch'][k_:])[:,0]; add('hit',((y_-(y_@u_)[:,None]*u_).norm(dim=-1)/.03)**2)
        for h,g in((H,PO),({x:(v[1:]+v[:-1])/2 for x,v in H.items()},{x:(v[1:]+v[:-1])/2 for x,v in PO.items()})):
            for x in('armL','foreL','handL'):
                for y in('blade','guard'): v=gap(h[x],h[y],thick(x),RT[y]+w.get('own',0.)); add('through',(v/.008)**2+v/.008)
            for x in('armR','foreR','handR','armL','foreL','handL'):
                for y in('armR','foreR','handR','armL','foreL','handL'): v=gap(h[x],g[y],thick(x),thick(y)); add('other',(v/.008)**2+v/.008,far)
                for y,m in(('blade',far*.5),('guard',far)): v=gap(h[x],g[y],thick(x),RT[y]+w.get('clear',0.)); add('other',(v/.008)**2+v/.008,m)
                v=gap(h['guard'],g[x],RT['guard'],thick(x)); add('other',(v/.008)**2+v/.008,far)
            for y in('armR','foreR','handR','armL','foreL','handL'): v=gap(h['blade'],g[y],RT['blade'],thick(y)-.014+w.get('clear',0.)); add('other',(v/.008)**2+v/.008,far)
            v=gap(h['blade'],g['blade'],RT['blade']-.002,RT['blade']-.002+w.get('clear',0.)*.5); add('other',(v/.006)**2+v/.006,far)
        for b_,R_,p_ in(('chest',o['Rch'],o['Jsp'][2]),('ribs',o['Rsp'][1],o['Jsp'][1]),('waist',o['Rsp'][0],o['Jsp'][0]),('head',o['Rhead'],o['headj']),('neck',o['Rch'],o['neck'])):
            for x in('foreR','handR','foreL','handL'): v=pos(RT[x[:-1]]-inside(H[x],b_,R_,p_)); add('other',(v/.008)**2+v/.008,far)
            v=pos(torch.cat([torch.full((24,),-.004+(0. if 'hit' in w or 'point' in w else w.get('clear',0.))),RT['guard']])-inside(torch.cat([H['blade'],H['guard']],1),b_,R_,p_)); add('other',(v/.008)**2+v/.008,far)
    q,d,E=descend(b,cost,T,int(w.get('iters',420)),d0,mask); N=M[:i]+[{x:y for x,y in p.items() if x in M[i]} for p in poses(q,M[i])]+M[j+1:]; J=dict(name=n,trim=[0,T+3],fps=30,men=[N[max(0,i-2):j+3]]); f=test(J)[0]; return who,i,j,turn,f,sum(E.values()),N[i:j+1],{x:round(v) for x,v in E.items() if v>=2},time.time()-t0
def steel(J,to,n,solve=None):
    import physics as P,limbs as L; from film_other import throat; (to/n).mkdir(parents=True,exist_ok=True); json.dump(J,open(to/n/'motion.json','w')); P.WORK=L.WORK=to; P.apply=lambda men,spec,lo:men
    if not solve: P.solve=lambda name,men,spec,lo:men
    P.run(n); y=json.load(open(to/n/'physics.json')); f=test(y)[0]+throat(y['men'],y['fps']); print(n,len(f),'faults',''.join('\n     '+x for x in f))
if __name__=='__main__':
    n,src,to,*L=sys.argv[1:]; raw=[int(x[4:]) for x in L if x[:4]=='raw=']; L=[x for x in L if x[:4]!='raw=']; J=film(Path(src),n,*raw); lo=J['trim'][0]; W=[]
    for x in [x for x in L if x[:6]=='shift=']: who,s,d=x[6:].split(':'); a,b=(int(y)-lo for y in s.split('-')); J['men']['AB'.index(who)]=shifted(J['men']['AB'.index(who)],a,b,*(float(y) for y in d.split(',')))
    for x in [x for x in L if x[:5]=='hold=']: who,f=x[5:].split(':'); k='AB'.index(who); f=int(f)-lo; J['men'][k]=J['men'][k][:f]+[J['men'][k][f]]*(len(J['men'][k])-f)
    for x in L:
        if x=='again' or x[:6]=='shift=' or x[:5]=='hold=': continue
        who,s,*o=x.split(':'); a,b=(int(y) for y in s.split('-')); o=dict(y.split('=') for y in o[0].split(',')) if o else {}; W.append(('AB'.index(who),a-lo,min(b-lo,len(J['men'][0])-1),{k:float(v) for k,v in o.items()}))
    for w in W:
        for k in('till','hit','touch','point'):
            if k in w[3]: w[3][k]-=lo+w[1]
    up=[w[3].pop('upto') for w in W if 'upto' in w[3]]
    if up: J['men']=[m[:int(up[0])-lo+1] for m in J['men']]; J['trim']=[lo,int(up[0])]; W=[(w,a,min(b,len(J['men'][0])-1),o) for w,a,b,o in W]
    for who,a,b,o in W:
        ways=[int(o['turn'])] if 'turn' in o else [0,-1,1]
        with ProcessPoolExecutor(len(ways),mp_context=mp.get_context('spawn')) as P: R=sorted(P.map(mend,[(n,J['men'][who],J['men'][1-who],who,a,b,o,t) for t in ways]),key=lambda x:(len(x[4]),x[5]))
        for x in R: print('AB'[who],a+lo,b+lo,'turn',x[3],len(x[4]),'faults',round(x[5]),x[7],f'{x[8]:.0f} s',''.join('\n     '+y[:140] for y in x[4][:8]))
        J['men'][who]=J['men'][who][:a]+R[0][6]+J['men'][who][b+1:]
    steel(J,Path(to),n,'again' in L)
