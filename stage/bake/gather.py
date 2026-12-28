"""gather.py HERE : the moves, stations and fingers of flow.py, both sides, as bake/in/moves.json and bake/in/fingers.json; the strokes and steps of acts.py go into the same list, bake/in/acts.json says what can be done from which guard. Run it from oscar/meyer/motion with OSCAR_WORK set."""
import json,sys
from pathlib import Path
sys.path.insert(0,'.')
import flow_page as fp
from flow import FLOW,FPS,stations
from acts_joins import ACTS,strokes
here=Path(sys.argv[1])/'bake'/'in'; m=fp.moves(); S=stations(); tight=json.load(open(FLOW/'tight.json'))
g={k:dict(side=fp.side_name(k),source=fp.source_of(k),data=fp.pack([p,p])) for k,p in S.items()}; r=fp.routes(m)
json.dump(dict(fps=FPS,guards=g,moves={**m,**strokes()},routes=r,tight=tight),open(here/'moves.json','w'))
json.dump({k:json.load(open(ACTS/f'{k}.json')) for k in('plan','tight','quick')},open(here/'acts.json','w'))
old=json.load(open(here/'fingers.json')); new=json.load(open(FLOW/'man'/'fingers.json')); json.dump({**old,**new},open(here/'fingers.json','w'))
print(len(m),'moves,',len(g),'guards; routed',[k for k in r if '_other' not in k or k.count('_other')==2])
