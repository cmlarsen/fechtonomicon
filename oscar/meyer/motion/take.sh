#!/bin/zsh
# take.sh NAME ... : takes a fit made in try/ over into work/ (blade faults are left to the physics), puts the feet on the floor and keeps a copy in passed-2/
cd "${0:h}"; C=$HOME/Library/Caches/oscar-motion; PY=../../.venv/bin/python
for n in $@; do
 $PY -c "
import json,re,shutil,sys
C='$C/'; n='$n'; J=json.load(open(C+f'try/{n}/motion.json')); L=[x.strip() for x in open(C+f'try/{n}/fit.log') if re.match('  (ARM|ORDER|SNAP|JUMP|THROUGH) ',x)]; F=[x for x in L if not re.match(r'ORDER .\.blade is not in front of .\.blade|THROUGH .*blade',x)]
if F: print('REFUSED',n,*F,sep='\n  '); sys.exit(1)
print(n,len(L),'blade faults left to the physics'); J['faults']=0
json.dump(J,open(C+f'passed-2/{n}.json','w')); json.dump(J,open(C+f'work/{n}/motion.json','w')); shutil.copy(C+f'try/{n}/fit2d.npz',C+f'work/{n}/fit2d.npz')" || continue
 $PY -W ignore ground.py $C/work/$n/motion.json | head -1; done
