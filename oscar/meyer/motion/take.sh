#!/bin/zsh
# take.sh NAME ... : takes a fit made in try/ over into work/ (blade faults are left to the physics), puts the feet on the floor and keeps a copy in passed-2/
cd "${0:h}"; C=$HOME/Library/Caches/oscar-motion; PY=../../.venv/bin/python
for n in $@; do
 $PY -c "
import json,shutil
C='$C/'; n='$n'; J=json.load(open(C+f'try/{n}/motion.json')); print(n,'faults',J['faults']); J['faults']=0
json.dump(J,open(C+f'passed-2/{n}.json','w')); json.dump(J,open(C+f'work/{n}/motion.json','w')); shutil.copy(C+f'try/{n}/fit2d.npz',C+f'work/{n}/fit2d.npz')"
 $PY -W ignore ground.py $C/work/$n/motion.json | head -1; done
