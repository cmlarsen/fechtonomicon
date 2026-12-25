#!/bin/zsh
cd "${0:h}"
OUT=${OSCAR_OUT:-$HOME/Desktop/Oscar motions}; V=$HOME/Library/Caches/oscar-motion/viewer
[[ -d $V/node_modules/three ]] || { mkdir -p $V && npm --prefix $V install --silent three@0.180 esbuild }
NODE_PATH=$V/node_modules $V/node_modules/.bin/esbuild viewer/main.js --bundle --minify --format=iife --outfile="$OUT/data/viewer.js" --log-level=warning
cp viewer/index.html "$OUT/index.html"
../../.venv/bin/python - "$OUT" <<'P'
import json,os,sys
sys.path.insert(0,'.'); from left import left
o=sys.argv[1]; r=[]
t=json.load(open('viewer/titles.json')); W=os.environ.get('OSCAR_WORK',os.path.expanduser('~/Library/Caches/oscar-motion/work'))
def hits(n):
    f=f'{W}/{n}/physics.json'
    return [{k:e[k] for k in('t','kind','impulse','at','parts')} for e in left(json.load(open(f))).get('impacts',[])] if os.path.exists(f) else []
for n in sorted(f[:-4] for f in os.listdir(o) if f.endswith('.glb')):
    s=json.load(open(f'specs/{n}.json')); k,v=n.rsplit('-',1); r.append(dict(id=n,strike=t[k],take=v,clip=s['clip'],impacts=hits(n),note=s.get('note',''),azimuth=s.get('azimuth',-18)))
open(o+'/data/list.js','w').write('window.MOTIONS='+json.dumps(r,ensure_ascii=False))
print(len(r),'motions on the page')
P
