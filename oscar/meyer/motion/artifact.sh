#!/bin/zsh
# artifact.sh DIR : a copy of the page without the video (third-party footage), for a private artifact
cd "${0:h}"; OUT=${OSCAR_OUT:-$HOME/Desktop/Oscar motions}; D=$1; mkdir -p $D/data
for f in "$OUT"/*.glb; do cp "$OUT/data/${f:t:r}.js" $D/data/; done
cp "$OUT/data/viewer.js" "$OUT/data/list.js" $D/data/
python3 - "$D" <<'P'
import re,sys
s=open('viewer/index.html').read(); n=len(s)
s=s.replace('<video muted playsinline preload="auto"></video>','').replace('<button id="vid" class="on">Video</button>','')
s=re.sub(r'video\{[^}]*\}video\[hidden\]\{[^}]*\}\n','',s)
s=s.replace('<title>Oscar motions</title>','<title>Oscar motions</title><meta name="claude:search" content="A 3D viewer of 31 longsword motions, 30 of them between two jointed wooden figures whose swords collide as simulated steel. Pick a strike such as Zornhau or Zwerchhau, turn the view, scrub through time, jump to an impact, see it slowed down with sparks and hear it. Also a fencing animation gallery or sword technique model viewer.">')
assert 'video' not in s.lower(); open(sys.argv[1]+'/index.html','w').write(s)
P
ls $D/data | wc -l
