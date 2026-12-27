#!/bin/zsh
# zsh run.sh PERSON OUTFIT   how deep hands, arms and sword go into mask, hair and clothes over every move (about half a minute)
cd "${0:h}"; D=~/Library/Caches/oscar-motion/people-check/$1-$2; mkdir -p $D; export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
WEAR=$1:$2 OUT=$D timeout 60 godot --headless --path ../../../stage -s $PWD/poses.gd 2>&1 | grep -E "POSES|ERROR"
timeout 60 ~/Library/Caches/oscar-motion/venv/bin/python -W ignore press.py $D ../../../stage/people/$1.glb
