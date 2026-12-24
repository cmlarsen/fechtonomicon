#!/bin/zsh
cd "${0:h}"
W=${OSCAR_WORK:-$HOME/Library/Caches/oscar-motion/work}; OUT=${OSCAR_OUT:-$HOME/Desktop/Oscar motions}; CL="${OSCAR_CLIPS:-$HOME/Desktop/Meyer Class clips}"; BL=/Applications/Blender.app/Contents/MacOS/Blender
mkdir -p "$OUT/data"
if (( $# > 1 )); then printf '%s\n' $@ | OSCAR_NOPAGE=1 xargs -P 3 -n 1 ./export.sh; ./page.sh; exit; fi
for n in $@; do
  ../../.venv/bin/python -c "import json,sys;sys.exit(json.load(open('$W/$n/motion.json')).get('faults',1)!=0)" || { echo "REFUSED $n: arm faults, or fitted by an older solver; run ./m fit $n"; continue }
  ../../.venv/bin/python ground.py $W/$n/motion.json || { echo "FAILED $n ground"; continue }
  $BL -b --factory-startup -P anim.py -- $n film blend > $W/$n/film.log 2>&1 && $BL -b --factory-startup -P anim.py -- $n glb > $W/$n/glb.log 2>&1 || { echo "FAILED $n, see $W/$n/*.log"; continue }
  ffmpeg -v error -y -framerate 30 -i $W/$n/film/%04d.jpg -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart "$OUT/$n.mp4" || { echo "FAILED $n mp4"; continue }
  a=$(../../.venv/bin/python -c "import json;print(json.load(open('$W/$n/motion.json'))['trim'][0])")
  ffmpeg -v error -y -framerate 30 -start_number $a -i $W/$n/frames/%04d.jpg -frames:v $(ls $W/$n/film | wc -l) -vf scale=960:-2 -c:v libx264 -crf 22 -g 6 -pix_fmt yuv420p -movflags +faststart "$OUT/data/$n-video.mp4"
  cp $W/$n/Oscar_$n.blend "$OUT/$n.blend"; cp $W/$n/$n.glb "$OUT/$n.glb"
  { printf 'GLB("%s","' $n; base64 -i $W/$n/$n.glb | tr -d '\n'; printf '")\n' } > "$OUT/data/$n.js"
  echo "exported $n"
done
[[ -n $OSCAR_NOPAGE ]] || ./page.sh
