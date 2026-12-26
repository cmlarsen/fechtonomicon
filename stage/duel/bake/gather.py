"""gather.py HERE : the strokes of duel.py and the guard moves of flow.py that the exchange needs, as HERE/bake/in/duel.json. Run it from oscar/meyer/motion."""
import json,os,sys
from pathlib import Path
sys.path.insert(0,'.')
from duel import OUT,S,places,MOVES
from flow import FPS
from flow_page import pack
here=Path(sys.argv[1])/'bake'/'in'; P=places(json.load(open(OUT/'positions.json')))
GRIP=dict(Fall='Alber',Bar='Schrankhut',Flick='Schrankhut',Cut='Langort',Long='Langort',Through='Langort'); o={}
for n,m in MOVES.items():
    x=json.load(open(OUT/f'{n}.json')); bad=x['faults_text']; assert not bad or 'DRAFT' in os.environ,(n,bad); o[n]=dict(a=GRIP.get(m['a'],m['a'] if m['a'] in S else 'Langort'),b=GRIP.get(m['b'],m['b'] if m['b'] in S else 'Langort'),length=x['plan']['T'],data=pack(x['men'][0]))
for n,p,g in(('Ready',P['Tag'],'Tag'),('Wait',P['Alber'],'Alber')): o[n]=dict(a=g,b=g,length=1/FPS,data=pack([p,p]))
json.dump(dict(fps=FPS,moves=o),open(here/'duel.json','w')); print(list(o))
