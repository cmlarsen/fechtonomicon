"""Poses changed by hand in the pose editor (editor/). One file per figure or play: edits/ID.json.
The file is the authority for that pose: solve.py, solvepairs.py and feet.py leave it alone, and its numbers are also written into params*.json, pairs.json and poses.json,
so that everything after the solver works as before. 'before' in the file holds what the solver had made of it; revert() puts that back.
Three things the solver has no number for are kept as options of the pose: air (a foot off the floor, metres), bend (an extra turn at each of the three spine joints) and headturn."""
import json, os, glob, datetime
H=os.path.dirname(os.path.abspath(__file__)); D_=H+'/edits'
SETS=['']+sorted(os.path.basename(f)[4:-3] for f in glob.glob(H+'/set_*.py'))
def load(): return {os.path.basename(f)[:-5]:json.load(open(f)) for f in sorted(glob.glob(D_+'/*.json'))}
def overlay(G,E=None):
    """Put the hand-made options into the poses of one set; returns the names that must not be solved again (poses and plays)."""
    held={x for n,g in G.items() if g.get('variant') for x in(n,g['variant'])}      # variations are only ever changed in the editor
    for id,e in (load() if E is None else E).items():
        if not any(n in G for n in e['men']): continue
        held|={id,*e['men']}
        for n,m in e['men'].items(): G[n].setdefault('air0',dict(G[n].get('air',{}))); G[n].update({k:m[k] for k in('bend','headturn')}); G[n]['air']=dict(zip('RL',m['air']))
    return held
def put(path,data):      # all or nothing, so that a program reading it meanwhile never sees half a file
    t=path+'.tmp'; json.dump(data,open(t,'w')); os.replace(t,path)
def put_into(path,values):
    if not os.path.exists(path): return
    d=json.load(open(path)); d.update(values); put(path,d)
def files(s): d=H+(f'/sets/{s}/' if s else '/'); return {k:d+k+'.json' for k in('params','params_pairs','pairs','poses')}
def store(id,s,men,pair,poses):
    """men: name -> dict(p,air,bend,headturn); poses: name -> the solved pose in the form of poses.json"""
    os.makedirs(D_,exist_ok=True); f=files(s); path=f'{D_}/{id}.json'; get=lambda k:json.load(open(f[k])) if os.path.exists(f[k]) else {}
    if os.path.exists(path): before=json.load(open(path))['before']
    else: P,Q,J=get('params'),get('params_pairs'),get('pairs'); before=dict(params={n:P[n] for n in men if n in P},params_pairs={n:Q[n] for n in men if n in Q},pairs={id:J[id]} if id in J else {},poses={n:get('poses')[n] for n in men})
    put(path,dict(id=id,set=s,saved=datetime.datetime.now().isoformat(timespec='seconds'),men=men,pair=pair,before=before))
    for k in('params','params_pairs'): put_into(f[k],{n:m['p'] for n,m in men.items()})
    if pair: put_into(f['pairs'],{id:pair})
    put_into(f['poses'],poses)
def revert(id):
    path=f'{D_}/{id}.json'; e=json.load(open(path)); f=files(e['set'])
    for k,v in e['before'].items(): put_into(f[k],v)
    os.remove(path); [os.remove(p) for k in('','_a','_b','_back','_hands') for p in[f'{D_}/renders/{id}{k}.png'] if os.path.exists(p)]
