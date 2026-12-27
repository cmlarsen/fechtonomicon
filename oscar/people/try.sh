#!/bin/zsh
# zsh try.sh OUTFIT PERSON...   builds each person in that outfit and renders stage/build/people/PERSON-OUTFIT.jpg
cd "${0:h}"; o=$1; shift; export BLENDER_USER_RESOURCES=~/Library/Caches/oscar-motion/makehuman/bl
for n in $@; do (timeout 100 blender -b -P make.py -- $n $PWD/../../stage/people/$n-$o.glb $o 2>&1 | grep -E "MADE|Error|NOT CC0|SEWN|line [0-9]+" | sed "s/^/$n: /") & done; wait
cd ../../stage; timeout 60 godot --headless --path . --import 2>&1 | grep -iE "error" | head -3
for n in $@; do zsh test/people.sh $n-$o 2>&1 | grep SCRIPT & done; wait
