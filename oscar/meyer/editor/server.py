"""Pose editor: a page on this computer to move Oscar's joints by hand.
.venv/bin/python meyer/editor/server.py [port]      then open http://127.0.0.1:8771
Only this computer can reach it. It writes edits/ID.json and, through edits.py, params*.json, pairs.json and poses.json; nothing else."""
import http.server, importlib, io, contextlib, json, os, re, shutil, subprocess, sys, threading, time, urllib.parse, glob
E=os.path.dirname(os.path.abspath(__file__)); H=os.path.dirname(E); PORT=int(sys.argv[1]) if len(sys.argv)>1 else 8771
sys.argv=sys.argv[:1]; sys.path[:0]=[H,E]; sys.dont_write_bytecode=True; os.chdir(H)
import numpy as np, solve as S, edits, variants as W
from PIL import Image
BL=shutil.which('blender') or '/Applications/Blender.app/Contents/MacOS/Blender'; OUT=H+'/edits/renders'; LOCK=threading.RLock()
G={}; SET={}; NP=sum(S.N.values())
def setup():
    for s in edits.SETS:
        if s=='variants': continue
        g=importlib.import_module('set_'+s if s else 'guards').G; S.gu.assign(g); f=H+(f'/sets/{s}' if s else '')+'/flips.json'; FL=json.load(open(f)) if os.path.exists(f) else {}
        for n in g:
            g[n]['name']=n; SET[n]=s
            if g[n].get('Lz') and n in FL: g[n]['flip']=FL[n]
            g[n].setdefault('air0',dict(g[n].get('air',{})))
        G.update(g)
setup(); S.G=G; VAR={}
def refresh():
    """variations are read again after every change to them"""
    for n in [n for n in G if G[n].get('variant')]: del G[n],SET[n]
    VAR.clear(); VAR.update(W.load()); g=W.build(VAR); S.gu.assign(g)
    for n in g: g[n].update(name=n,air0={}); SET[n]='variants'
    G.update(g)
refresh()
def ext(n): return G[n].get('ext') or (.995 if SET[n] in('','meyer2') else .985)
def men_of(id): return [id] if id in G else [id+'_A',id+'_B']
def info():
    """names and source lines as on the review page"""
    try: t=open(H+'/qa/index.html').read(); D=json.loads(re.search(r'id="data">(.*?)</script>',t,re.S)[1])
    except Exception: D=dict(groups=[dict(name='Poses',items=[dict(id=n[:-2] if n[-2:]=='_A' else n,name=n) for n in G if n[-2:]!='_B' or n[:-2]+'_A' not in G])])
    ed=edits.load(); sub={}
    for i,v in VAR.items(): sub.setdefault(v['base'],[]).append(dict(id=i,name=v['name'],en='',source=v['note'],text='',doubt='',edited=None,base=v['base']))
    return [dict(name=g['name'],items=[x for i in g['items'] if i['id'] not in VAR and all(n in G for n in men_of(i['id'])) for x in[dict(id=i['id'],name=i['name'],en=i.get('en',''),source=i.get('source',''),text=i.get('text',''),doubt=i.get('doubt',''),edited=ed[i['id']]['saved'] if i['id'] in ed else None),*sub.get(i['id'],[])]]) for g in D['groups']]
def man(n,p,m=None):
    g=G[n]; q=S.split(np.r_[p,np.zeros(NP-len(p))]); grip={}; Lz=g.get('Lz')
    for i,s in enumerate('RL'):
        h=g['h'+s]; bl=h=='blade'; Rh,w=S.gu.on_sword(h,q['tau'][i],q['phi'][i],s,bool(bl and Lz and g.get('flip'))); w=w+(np.array([0,0,Lz]) if bl else 0); grip[s]=dict(R=Rh.tolist(),w=w.tolist(),z=Lz if bl else float(S.gu.place(h,q['tau'][i],s)[3]),kind=h)
    return dict(name=n,p=[float(x) for x in np.r_[p,np.zeros(NP-len(p))]],air=m['air'] if m else [g['air0'].get(s,0) for s in 'RL'],bend=m['bend'] if m else [[0,0,0]]*3,headturn=m['headturn'] if m else [0,0,0],
        grip=grip,opp=g['opp'],ext=ext(n),s=g['s'],k=g['k'],px=None if g.get('textonly') else {k:list(v) for k,v in g['px'].items()},lead=g.get('lead'),mesh=list(g.get('mesh') or (n,False)),half=bool(Lz))
def figure(id):
    if id in VAR:
        v=VAR[id]; ns=list(v['men']); st=v['start']; im=image(ns[0]); since=time.mktime(time.strptime(v['saved'],'%Y-%m-%dT%H:%M:%S'))
        return dict(id=id,men=[man(n,v['men'][n]['p'],v['men'][n]) for n in ns],pair=v['pair'],saved=v['saved'],before=dict(men=[man(n,st['men'][n]['p'],st['men'][n]) for n in ns],pair=st['pair']),
            variant={k:v[k] for k in('base','name','note','mirrored','lefty')},plate=None if G[ns[0]].get('textonly') or not im else Image.open(im).size,shots=shots(id,since))
    ns=men_of(id); s=SET[ns[0]]; f=edits.files(s); get=lambda k:json.load(open(f[k])) if os.path.exists(f[k]) else {}
    P=get('params_pairs') or get('params'); J=get('pairs'); e=edits.load().get(id); o=dict(id=id,men=[man(n,P[n],e and e['men'][n]) for n in ns],pair=J.get(id) if len(ns)>1 else None,saved=e and e['saved'])
    if e: b=e['before']; B=b['params_pairs'] or b['params']; o['before']=dict(men=[man(n,B[n]) for n in ns],pair=b['pairs'].get(id))
    im=image(ns[0]); o['plate']=None if G[ns[0]].get('textonly') or not im else Image.open(im).size; o['shots']=shots(id,time.mktime(time.strptime(e['saved'],'%Y-%m-%dT%H:%M:%S'))) if e else []; return o      # no pictures of an older state
def image(n): g=G[n]; s=SET[n]; p=H+'/'+g['img'] if isinstance(g['img'],str) else f"{H}/{f'sets/{s}/' if s else ''}refs/{g['img']}.jpg"; return p if os.path.exists(p) else None
def shots(id,since=0): return [dict(label=l,url=f'/shot/{id}{k}.png?{int(os.path.getmtime(p))}') for l,k in(('As drawn',''),('From the left','_b'),('From the right','_a'),('Behind','_back'),('Hands','_hands')) for p in[f'{OUT}/{id}{k}.png'] if os.path.exists(p) and os.path.getmtime(p)>=since]
def solved(n,m):
    g=dict(G[n],air=dict(zip('RL',m['air'])),bend=m['bend'],headturn=m['headturn']); S.EXT=ext(n); G[n],old=g,G[n]
    try:
        with contextlib.redirect_stdout(io.StringIO()): r,q=S.report(n,np.array(m['p'],float))
        return S.dump(n,r,q)
    finally: G[n]=old
def clean(d):
    ns=men_of(d['id']); out={}
    for n,m in zip(ns,d['men']):
        c=dict(p=[float(x) for x in m['p']],air=[float(x) for x in m['air']],bend=[[float(x) for x in b] for b in m['bend']],headturn=[float(x) for x in m['headturn']])
        assert len(c['p'])==NP and len(c['air'])==2 and [len(b) for b in c['bend']]==[3]*3 and len(c['headturn'])==3 and np.isfinite(np.concatenate([c['p'],c['air'],*c['bend'],c['headturn']])).all(); out[n]=c
    pr=[float(x) for x in d['pair']] if len(ns)>1 else None; assert pr is None or len(pr)==3 and np.isfinite(pr).all(); return ns,out,pr
def save(d):
    ns,m,pr=clean(d)
    if d['id'] in VAR:
        with LOCK:
            v=VAR[d['id']]; v.update(pair=pr,saved=W.now(),men={n:dict(m[n],flip=v['men'][n]['flip']) for n in ns}); keep(v,{n:solved(n,m[n]) for n in ns})
        return
    with LOCK: edits.store(d['id'],SET[ns[0]],m,pr,{n:solved(n,m[n]) for n in ns})
def keep(v,poses): os.makedirs(W.D_,exist_ok=True); W.put(f"{W.D_}/{v['id']}.json",v); W.files(poses); refresh()
def words(s,n): return re.sub(r'\s+',' ',str(s or '')).strip()[:n]
def create(d):
    """kind: copy (as it is on the screen), lefty (the mirror image), side (the other side, hands as before)"""
    ns,men,pr=clean(d); p=VAR.get(d['id']); kind=d['kind']; assert kind in('copy','lefty','side'); base=p['base'] if p else d['id']; name=words(d.get('name'),60); assert name,'The variation needs a name.'
    if kind=='side' and any(G[n].get('Lz') for n in ns): raise ValueError('The other side does not work at the half-sword. Use the mirror image.')
    B=W.bases(); v=dict(base=base,name=name,note=words(d.get('note'),300),mirrored=(p['mirrored'] if p else False)^(kind!='copy'),lefty=(p['lefty'] if p else False)^(kind=='lefty'),created=W.now(),saved=W.now())
    for n in ns: men[n]['flip']=bool(G[n].get('flip'))
    new=[men[n] for n in ns]
    if kind!='copy': new=[W.mirror(S,m) for m in new]; pr=pr and [-pr[0],pr[1],-pr[2]]
    if kind=='side':
        E_=[W.entry(b,*B[b],dict(v,id='t'),False) for b in W.names(base,ns)]; jobs=[(e,m,men[n],len(ns)>1) for e,m,n in zip(E_,new,ns)]; o=subprocess.run([sys.executable,H+'/variants.py'],input=json.dumps(jobs),capture_output=True,text=True,cwd=H)
        if o.returncode: raise RuntimeError(o.stderr[-400:])
        new=json.loads(o.stdout.splitlines()[-1])
    with LOCK:
        id=v['id']=W.new_id(base); nn=W.names(id,ns); v.update(men=dict(zip(nn,new)),pair=pr); v['start']=dict(men=v['men'],pair=pr); g=W.build({id:v}); S.gu.assign(g)
        for n in nn: G[n]=dict(g[n],name=n,air0={}); SET[n]='variants'
        keep(v,{n:solved(n,v['men'][n]) for n in nn})
    return id
def drop(id):
    """out of the list, but the file is kept in variants/deleted"""
    with LOCK:
        os.makedirs(W.D_+'/deleted',exist_ok=True); os.replace(f'{W.D_}/{id}.json',f'{W.D_}/deleted/{id}.json'); b=VAR[id]['base']; refresh(); W.files({}); return b
def restore(id):
    with LOCK: assert re.fullmatch(r'\w+',id); os.replace(f'{W.D_}/deleted/{id}.json',f'{W.D_}/{id}.json'); refresh(); v=VAR[id]; W.files({n:solved(n,m) for n,m in v['men'].items()})
JOB=dict(id=None,state='idle'); PROC=None
def parse(t):
    """(check in mm, set of overlaps {text: mm}) from the output of build.py"""
    ch=[float(x) for x in re.findall(r'^CHECK (?!Rest)\S+\s+worst position ([\d.]+)',t,re.M)]; h={}
    for n,l in re.findall(r'^(?:PAIR)?HITS (\S+) (\[.*\])',t,re.M):
        for a,b,mm in re.findall(r"'([^']+) x ([^']+?) (\d+)mm'",l): h[f'{n}|{a}|{b}']=int(mm)
    return max(ch,default=0),h
def baseline(id):
    v=VAR.get(id)
    if v:      # what overlapped in the pose it comes from, left and right exchanged if he is mirrored
        of=dict(zip([id,*v['men']],[v['base'],*W.names(v['base'],v['men'])])); sw=lambda s:re.sub(r'\.([RL])\b',lambda m:'.'+W.SW[m[1]],s) if v['mirrored'] else s; b=baseline(v['base']); return {f"{n}|{sw(x)}|{sw(y)}":mm for k,mm in b.items() for q,x,y in[k.split('|')] for n in of if of[n]==q}
    h={}
    for f in sorted(glob.glob(H+'/sets/*.log'),key=os.path.getmtime): h.update({k:v for k,v in parse(open(f,errors='replace').read())[1].items() if k.split('|')[0] in(id,*men_of(id))})
    return h
def render(id):
    global PROC; ns=men_of(id); s=SET[ns[0]]; t0=time.time(); logs=''; base=[BL,'-b','--factory-startup','-P','build.py','--',*([f'set:{s}'] if s else []),'just:'+','.join(ns),'out:'+H+'/edits','nosave']
    try:
        runs=[base+['hands',ns[0]]] if len(ns)==1 else [base+['pairs',*ns],base+['norender','nohit','hands',ns[0]]]
        for r in runs:
            PROC=subprocess.Popen(r,cwd=H,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace'); o=PROC.communicate()[0]; logs+=o
            if PROC.returncode or 'Traceback' in o: raise RuntimeError(o[-1500:])
        if len(ns)>1 and os.path.exists(f'{OUT}/{ns[0]}_hands.png'): os.replace(f'{OUT}/{ns[0]}_hands.png',f'{OUT}/{id}_hands.png')
        ch,h=parse(logs); b=baseline(id); JOB.update(state='done',check=ch,hits=[dict(man=k.split('|')[0],a=k.split('|')[1],b=k.split('|')[2],mm=v,was=b.get(k,0)) for k,v in sorted(h.items(),key=lambda x:-x[1])],seconds=round(time.time()-t0),shots=shots(id))
    except Exception as e: JOB.update(state='failed',error=str(e)); print(e)
    finally: open(H+'/edits/render.log','w').write(logs)
class Srv(http.server.BaseHTTPRequestHandler):
    def log_message(s,*a): pass
    def ok(s): h=(s.headers.get('Host') or ''); return h in(f'127.0.0.1:{PORT}',f'localhost:{PORT}')      # no other website can talk to this page
    def send(s,b,t='application/json',c=200):
        b=b if isinstance(b,bytes) else json.dumps(b,ensure_ascii=False).encode(); s.send_response(c); s.send_header('Content-Type',t); s.send_header('Content-Length',str(len(b))); s.send_header('Cache-Control','no-store'); s.end_headers(); s.wfile.write(b)
    def file(s,p,t): s.send(open(p,'rb').read(),t) if os.path.isfile(p) else s.send({'error':'not found'},c=404)
    def do_GET(s):
        if not s.ok(): return s.send({'error':'wrong host'},c=403)
        u=urllib.parse.unquote(urllib.parse.urlparse(s.path).path); a=u.split('/')
        try:
            if u=='/': s.file(E+'/index.html','text/html; charset=utf-8')
            elif u in('/kin.js','/app.js'): s.file(E+u,'text/javascript; charset=utf-8')
            elif u=='/rig.json': s.file(E+'/rig.json','application/json')
            elif u=='/list': s.send(info())
            elif u=='/job': s.send(JOB)
            elif a[1]=='fig' and men_of(a[2])[0] in G:
                with LOCK: s.send(figure(a[2]))
            elif a[1]=='plate' and men_of(a[2])[0] in G: p=image(men_of(a[2])[0]); s.file(p,'image/png' if p.endswith('png') else 'image/jpeg')
            elif a[1]=='shot' and re.fullmatch(r'\w+\.png',a[2]): s.file(f'{OUT}/{a[2]}','image/png')
            else: s.send({'error':'not found'},c=404)
        except BrokenPipeError: pass
        except Exception as e: print(type(e).__name__,e); s.send({'error':str(e)},c=500)
    def do_POST(s):
        if not s.ok() or s.headers.get('X-Oscar')!='1': return s.send({'error':'refused'},c=403)
        try:
            n=int(s.headers.get('Content-Length') or 0); assert n<200000; d=json.loads(s.rfile.read(n))
            if s.path=='/restore': restore(d['id']); return s.send({'id':d['id']})
            assert men_of(d['id'])[0] in G
            if s.path=='/variant': return s.send({'id':create(d),'list':info()})
            if s.path in('/rename','/delete'): assert d['id'] in VAR
            if s.path=='/delete': return s.send({'id':drop(d['id']),'list':info()})
            if s.path=='/rename':
                with LOCK: v=VAR[d['id']]; nm=words(d.get('name'),60); assert nm,'The variation needs a name.'; v.update(name=nm,note=words(d.get('note'),300)); W.put(f"{W.D_}/{v['id']}.json",v); refresh()
                return s.send({'id':d['id'],'list':info()})
            if s.path=='/save': save(d); s.send(figure(d['id']))
            elif s.path=='/revert' and d['id'] not in VAR:
                with LOCK: edits.revert(d['id']); s.send(figure(d['id']))
            elif s.path=='/render':
                if JOB['state']=='running': return s.send({'error':'Blender is still busy with '+JOB['id']},c=409)
                save(d); JOB.clear(); JOB.update(id=d['id'],state='running',started=time.time()); threading.Thread(target=render,args=(d['id'],),daemon=True).start(); s.send(figure(d['id']))
            else: s.send({'error':'not found'},c=404)
        except Exception as e: print(type(e).__name__,e); s.send({'error':str(e) if isinstance(e,(AssertionError,ValueError)) and str(e) else f'{type(e).__name__}: {e}'},c=500)
if __name__=='__main__':
    print(f'Oscar pose editor: http://127.0.0.1:{PORT}   (stop with Ctrl-C)',flush=True)
    try: http.server.ThreadingHTTPServer(('127.0.0.1',PORT),Srv).serve_forever()
    except KeyboardInterrupt: pass
    finally: PROC and PROC.poll() is None and PROC.terminate()
