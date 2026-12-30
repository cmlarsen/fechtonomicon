"""gather_fiore.py HERE : what gather.py does, for Fiore's twelve guards (flow_fiore.py): bake/in/fiore.json, and their fingers into bake/in/fingers.json. Run it after gather.py, from oscar/meyer/motion with OSCAR_WORK set."""
import json,sys
from pathlib import Path
sys.path.insert(0,'.')
import flow_fiore
import flow_page as fp
from flow import FLOW,FPS,stations
here=Path(sys.argv[1])/'bake'/'in'; m=fp.moves(); S=stations(); r=fp.routes(m)
json.dump(dict(fps=FPS,guards={k:dict(side=fp.side_name(k),source=fp.source_of(k),data=fp.pack([p,p])) for k,p in S.items()},moves=m,routes=r,tight=json.load(open(FLOW/'tight.json'))),open(here/'fiore.json','w'))
json.dump({**json.load(open(here/'fingers.json')),**json.load(open(FLOW/'man'/'fingers.json'))},open(here/'fingers.json','w'))
print(len(m),'moves,',len(S),'guards after Fiore; routed',list(r))
