"""flow_store.py save | restore : the solved moves between guards, small enough for git, since work/flow lies in a cache folder that the system may empty.
save: writes solved/flow.jsonl (a move that has not changed keeps its line, for packing it again would shift the last digit), one line for the stations, one for the overlaps of the joins (tight.json), one for every move without a fault: how it was found, its plan, 76 numbers a frame as on the page (flow_page.pack: places to a fifth of a millimetre) and the point about which each hand turns on the hilt. Run it after new moves have passed everything.
restore: writes them back to work/flow. Files that are there already stay as they are. The moves keep their stamps, so flow.py goes on using them as long as its solver text and the stations are the same; otherwise it says how many no longer fit."""
import base64,subprocess,tempfile
from flow import *
from flow_page import moves,pack
STORE=HERE/'solved'/'flow.jsonl'; HOLD=('hR','hL','tau','phi','ovR','ovL','kovR','kovL')
g=lambda M,k:np.array([p[k] for p in M],float)
line=lambda x:json.dumps(x,separators=(',',':'),ensure_ascii=False)
def save():
    m=moves(); L=[line(dict(stations=json.load(open(FLOW/'stations.json')))),line(dict(tight=json.load(open(FLOW/'tight.json')) if (FLOW/'tight.json').exists() else {}))]
    for k in sorted(m):
        x=json.load(open(FLOW/f'{k}.json')); M=x['men'][0]; assert all(p[h]==M[0][h] for p in M for h in HOLD),k; L.append(line(dict(name=k,key=x['key'],way=x['way'],plan=x['plan'],cost=x['cost'],hold={h:M[0][h] for h in HOLD},hands=base64.b64encode(np.round(np.concatenate([np.einsum('tji,tj->ti',g(M,'Rs'),g(M,'ha'+s)-g(M,'cross')) for s in 'RL'],1)*5000).astype('<i2').tobytes()).decode(),data=m[k]['data'])))
    SAME=('name','key','way','plan','cost','hold'); had={x['name']:x for x in map(json.loads,STORE.read_text().splitlines()[2:])} if STORE.exists() else {}; kept=lambda l:(y:=json.loads(l),x:=had.get(y.get('name')))[1] and all(x[k]==y[k] for k in SAME); L=L[:2]+[line(had[json.loads(l)['name']]) if kept(l) else l for l in L[2:]]
    STORE.parent.mkdir(exist_ok=True); STORE.write_text('\n'.join(L)+'\n'); lost=[x for x in ids() if x not in m]; print(len(m),'moves saved,',STORE.stat().st_size//1024,'kB'+('; not saved: '+' '.join(lost) if lost else ''))
def restore():
    L=[json.loads(x) for x in STORE.read_text().splitlines()]; FLOW.mkdir(parents=True,exist_ok=True); n=0
    for k,x in(('stations',L[0]),('tight',L[1])):
        if not(FLOW/f'{k}.json').exists(): json.dump(x[k],open(FLOW/f'{k}.json','w'))
    S=stations(); Z=[x for x in L[2:] if not(FLOW/f"{x['name']}.json").exists()]
    with tempfile.NamedTemporaryFile('w',suffix='.json') as f:
        json.dump(dict(fps=FPS,guards={k:dict(data=pack([v['pose']]*2)) for k,v in L[0]['stations'].items()},moves={x['name']:{'from':x['plan']['from'],'to':x['plan']['to'],'length':x['plan']['T'],'shift':x['plan']['shift'],'data':x['data']} for x in Z},tight={}),f); f.flush(); r=subprocess.run(['node',str(HERE/'guards'/'run.js'),f.name,str(FPS)],input=json.dumps([dict(ids=[x['name']]) for x in Z]),capture_output=True,text=True)
    if r.returncode: raise RuntimeError(r.stderr[-800:])
    for x,y in zip(Z,map(json.loads,r.stdout.splitlines())):
        i=round(y['start']*FPS); M=[{**p,**x['hold']} for p in y['men'][0][i:i+x['plan']['n']]]; assert len(M)==x['plan']['n'],x['name']; h=np.frombuffer(base64.b64decode(x['hands']),'<i2').reshape(-1,2,3)/5000
        for j,s in enumerate('RL'):
            for p,v in zip(M,np.round(g(M,'cross')+np.einsum('tij,tj->ti',g(M,'Rs'),h[:,j]),5).tolist()): p['ha'+s]=v
        json.dump(dict(key=x['key'],judged=True,name=x['name'],way=x['way'],plan=x['plan'],cost=x['cost'],faults_text=[],fps=FPS,trim=[0,len(M)-1],men=[M]),open(FLOW/f"{x['name']}.json",'w'))
    for x in L[2:]: a,b=x['name'].split('-')[:2]; n+=x['key']==stamp(S[a],S[b])
    print(len(Z),'moves written,',len(L)-2-len(Z),'were there;',n,'of',len(L)-2,'fit the present solver and stations')
if __name__=='__main__':
    {'save':save,'restore':restore}[sys.argv[1]]()
