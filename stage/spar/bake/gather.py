"""gather.py HERE : the work at the sword from oscar/meyer/motion/solved/winds.jsonl as HERE/bake/in/winds.json. Run it from oscar/meyer/motion."""
import json,sys
from pathlib import Path
sys.path.insert(0,'.')
from flow_page import pack
L=[json.loads(x) for x in open('solved/winds.jsonl')]; o={}
for x in L[1:]:
    assert not x['faults_text'],(x['name'],x['faults_text']); p=x['plan']; o[x['name']]=dict(grip='Langort' if x['name'][-1]=='R' else 'Langort_other',to=p['to'],length=p['T'],hit=p['hit'],kind=p['kind'],shift=p['shift_end'],data=pack(x['men'][0]))
json.dump(dict(fps=60,room=L[0]['room'],moves=o),open(Path(sys.argv[1])/'bake'/'in'/'winds.json','w')); print(list(o))
