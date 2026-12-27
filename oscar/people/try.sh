#!/bin/zsh
# zsh try.sh PERSON:OUTFIT...   builds each person with all clothes and renders stage/build/people/PERSON-OUTFIT.jpg
cd "${0:h}"; export BLENDER_USER_RESOURCES=~/Library/Caches/oscar-motion/makehuman/bl
for n in ${(u)@%%:*}; do (timeout 100 blender -b -P make.py -- $n $PWD/../../stage/people/$n.glb 2>&1 | grep -E "MADE|Error|NOT CC0|line [0-9]+" | sed "s/^/$n: /") & done; wait
cd ../../stage; timeout 60 godot --headless --path . --import 2>&1 | grep -iE "error" | head -3
for n in $@; do zsh test/people.sh $n 2>&1 | grep SCRIPT & done; wait
