"""flow_page.py OUT : the solved moves of flow.py as data for the guard page (OUT/data/moves.js), 76 numbers a frame: turns as quaternions, places in fifths of a millimetre.
guards/pose.js builds the skeleton from them; it also lets the end of one move run into the beginning of the next."""
import base64,sys
from flow import *
sys.path.insert(0,str(MEY/'editor'))
QUATS=['Rpel','S0','S1','S2','Rhead','Rs','clR','clL','GR','GL']; VECS=['pel','cross','offR','offL','enR','enL','kpR','kpL','anR','anL','ftR','ftL','lf']
ENGLISH=dict(Ochs='Ox',Pflug='Plow',Tag='Day',Alber='Fool',Zornhut='Wrath guard',Langort='Longpoint',Wechsel='Change',Nebenhut='Side guard',Nebenhut2='Side guard, modern',Schrankhut='Crossed guard',Hangetort='Hanging point',Schluessel='Key',Einhorn='Unicorn',Eisenport='Iron gate'); GERMAN=dict(Schluessel='Schlüssel',Nebenhut2='Nebenhut, upright')
SIDE=dict(Tag=('left foot','right foot'),Ochs=('right','left'),Pflug=('right','left'),Alber=('left foot','right foot'),Zornhut=('right','left'),Langort=('right foot','left foot'),Wechsel=('left','right'),Nebenhut=('right','left'),Nebenhut2=('right','left'),Eisenport=('right','left'),Hangetort=('right foot','left foot'),Schluessel=('left foot','right foot'),Einhorn=('right','left'),Schrankhut=('right','left'))
SOURCE=dict(Ochs='Meyer 1570, I.6v',Pflug='Meyer 1570, I.6v',Langort='Meyer 1570, I.7v',Wechsel='Meyer 1570, I.42r and I.55r',Zornhut='Meyer 1570, I.35v',Schrankhut='Meyer 1561, 12r; Danzig 17r',Nebenhut='Meyer 1561, 15r names it, the shape is ours',Hangetort='Meyer 1570, I.63v, as an action',Tag='Mair, plate 8',Alber='Danzig 26r')
side_name=lambda n:SIDE[plain_(n)][flip(n)<0]; source_of=lambda n:'drawn' if flip(n)>0 else SOURCE.get(plain_(n),'our reconstruction')
def pack(M):
    g=lambda k:np.array([r[k] for r in M],float); tr=lambda A,B:np.einsum('tji,tjk->tik',A,B); ty=lambda A,v:np.einsum('tji,tj->ti',A,v); S=[np.array([r['Rsp'][j] for r in M],float) for j in range(3)]; P,C,Rs=g('Rpel'),g('Rch'),g('Rs')
    R=dict(Rpel=P,S0=tr(P,S[0]),S1=tr(S[0],S[1]),S2=tr(S[1],S[2]),Rhead=g('Rhead'),Rs=Rs,clR=tr(C,g('RclR')),clL=tr(C,g('RclL')),GR=tr(Rs,g('RhR')),GL=tr(Rs,g('RhL'))); z=lambda k:np.c_[g(k)[:,:2],0*P[:,0,0]]
    V=dict(pel=g('pel'),cross=g('cross'),offR=ty(Rs,g('wrR')-g('cross')),offL=ty(Rs,g('wrL')-g('cross')),enR=ty(C,g('enR')),enL=ty(C,g('enL')),kpR=g('kpR'),kpL=g('kpL'),anR=g('anR'),anL=g('anL'),ftR=z('ftR'),ftL=z('ftL'),lf=np.c_[g('lf'),0*P[:,0,0]])
    a=np.concatenate([Ro.from_matrix(R[k]).as_quat()*32767 for k in QUATS]+[V[k]*5000 for k in VECS],1); return base64.b64encode(np.round(a).astype('<i2').tobytes()).decode()
def called(k,a,b,p):
    a,b=plain_(a),plain_(b)
    if k=='cut': return 'Zornhau' if a=='Zornhut' and b in('Langort','Wechsel') else 'Oberhau'
    if k=='rise': return 'Unterhau' if a[:8]=='Nebenhut' else 'Strike up, short edge'
    return 'Thrust' if k=='thrust' else 'Change'
def leads(p,M):
    """the edge that goes first in the fast part of a stroke, 0 where the blade comes too flat to say so"""
    if p['kind'] not in('cut','rise'): return 0
    e=EDGE.get(p['from'],1) if p['kind']=='rise' else 1; g=lambda k:np.array([r[k] for r in M],float); c=g('cross')+g('Rs')[...,2]*.7; v=np.diff(c,axis=0); s=np.linalg.norm(v,axis=1); q=(v*(g('Rs')[1:,:,0]+g('Rs')[:-1,:,0])/2).sum(1)/np.maximum(s,1e-4)*e; return e if q[s>.7*s.max()].mean()>.75 else 0
def moves():
    o={}; S=stations()
    for f in sorted(FLOW.glob('*-*.json')):
        x=json.load(open(f)); a,b=x['name'].split('-')[:2]
        if x['faults_text'] or not x.get('judged') or x['key']!=stamp(S[a],S[b]): continue
        p=x['plan']; M=x['men'][0]
        o[x['name']]={'from':p['from'],'to':p['to'],'kind':p['kind'],'name':called(p['kind'],p['from'],p['to'],p),'step':p['step'],'go':p['go'],'stay':p['stay'],'through':p['through'],'hit':p.get('hit'),'length':p['T'],'shift':p['shift'],'edge':leads(p,M),'data':pack(M)}
    return o
def routes(m):
    """a guard that no direct move reaches: the shortest way through one other guard, Meyer's middle guard first"""
    o={}
    for a in SETS:
        for b in SETS:
            if a==b or f'{a}-{b}' in m or f'{a}-{b}-back' in m: continue
            L=[(m[x]['length']+m[y]['length']-(LINES.get((a,b))==g)*9+.2*(m[x]['step']!='none')*(m[y]['step']!='none'),[x,y]) for g in SETS for x in(f'{a}-{g}',f'{a}-{g}-back') for y in(f'{g}-{b}',f'{g}-{b}-back') if x in m and y in m]
            if L: o[f'{a}-{b}']=min(L)[1]
    return o
if __name__=='__main__':
    out=Path(sys.argv[1]); (out/'data').mkdir(parents=True,exist_ok=True); S=stations(); m=moves(); lost=[x for x in ids() if x not in m]; tight=json.load(open(FLOW/'tight.json')) if (FLOW/'tight.json').exists() else {}
    json.dump(dict(fps=FPS,guards={k:dict(name=GERMAN.get(plain_(k),plain_(k)),english=ENGLISH[plain_(k)],side=side_name(k),source=source_of(k),lead=lead(p),data=pack([p,p])) for k,p in S.items()},moves=m,routes=routes(m),tight=tight),open(FLOW/'page.json','w'),ensure_ascii=False); (out/'data'/'moves.js').write_text('window.FLOW='+(FLOW/'page.json').read_text()); print(routes(m)); print(len(m),'moves on the page,',(out/'data'/'moves.js').stat().st_size//1024,'kB; not solved:',lost)
