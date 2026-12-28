"""gather_danzig.py HERE : what gather.py does, for the guards and cuts after Ringeck, Danzig and Lew (flow_rdl.py, acts_rdl.py): bake/in/danzig.json, and their fingers into bake/in/fingers.json. Run it after gather.py, from oscar/meyer/motion with OSCAR_WORK set."""
import json,os,sys
from pathlib import Path
sys.path.insert(0,'.')
os.environ['RDL_JOINS']='1'
import acts_rdl
import flow_page as fp
from flow import FLOW,FPS,stations
from acts_joins import ACTS,strokes
here=Path(sys.argv[1])/'bake'/'in'; m=fp.moves(); S=stations()
json.dump(dict(fps=FPS,guards={k:dict(side=fp.side_name(k),source=fp.source_of(k),data=fp.pack([p,p])) for k,p in S.items()},moves={**m,**strokes()},routes=fp.routes(m),plan=json.load(open(ACTS/'plan.json')),tight={**json.load(open(ACTS/'tight.json')),**acts_rdl.SHORTER}),open(here/'danzig.json','w'))
json.dump({**json.load(open(here/'fingers.json')),**json.load(open(FLOW/'man'/'fingers.json'))},open(here/'fingers.json','w'))
print(len(m),'moves,',len(S),'guards after Danzig; routed',list(fp.routes(m)))
