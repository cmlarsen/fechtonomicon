#!/bin/zsh
# look.sh NAME frame,frame,... : render the fitted motion from four sides beside the video -> look.jpg. Frames count from the first fitted frame.
cd "${0:h}"; W=${OSCAR_WORK:-$HOME/Library/Caches/oscar-motion/work}; mkdir -p $W/$1/look; rm -f $W/$1/look/*.jpg(N)
blender -b --factory-startup -P anim.py -- $1 look ${2:+frames:$2} 2>&1 | grep -E 'KEYED|Error|error|DONE|line' ; ../../.venv/bin/python looks.py $1; echo $W/$1/look.jpg
