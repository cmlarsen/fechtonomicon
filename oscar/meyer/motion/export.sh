#!/bin/zsh
cd "${0:h}"
W=${OSCAR_WORK:-$HOME/Library/Caches/oscar-motion/work}; OUT=${OSCAR_OUT:-$HOME/Desktop/Oscar motions}; CL="${OSCAR_CLIPS:-$HOME/Desktop/Meyer Class clips}"; BL=/Applications/Blender.app/Contents/MacOS/Blender
mkdir -p "$OUT/data"
if (( $# > 1 )); then printf '%s\n' $@ | OSCAR_NOPAGE=1 xargs -P 3 -n 1 ./export.sh; ./page.sh; exit; fi
for n in $@; do
  ../../.venv/bin/python -c "import json,sys;sys.exit(json.load(open('$W/$n/motion.json')).get('faults',1)!=0)" || { echo "REFUSED $n: arm faults, or fitted by an older solver; run ./m fit $n"; continue }
  ../../.venv/bin/python ground.py $W/$n/motion.json || { echo "FAILED $n ground"; continue }
  if [[ $W/$n/motion.json -nt $W/$n/physics.json || specs/$n.json -nt $W/$n/physics.json ]]; then ../../.venv/bin/python -W ignore physics.py $n || { echo "FAILED $n physics"; continue }; fi
  $BL -b --factory-startup -P anim.py -- $n film blend > $W/$n/film.log 2>&1 && $BL -b --factory-startup -P anim.py -- $n glb > $W/$n/glb.log 2>&1 || { echo "FAILED $n, see $W/$n/*.log"; continue }
  ../../.venv/bin/python sound.py $n $W/$n/sound.wav && ffmpeg -v error -y -framerate $([[ -f $W/$n/physics.json ]] && echo 60 || echo 30) -i $W/$n/film/%04d.jpg -i $W/$n/sound.wav -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -b:a 128k -shortest -movflags +faststart "$OUT/$n.mp4" || { echo "FAILED $n mp4"; continue }
  read a b <<< $(../../.venv/bin/python -c "import json;a,b=json.load(open('$W/$n/motion.json'))['trim'];print(a,b-a+1)")
  ffmpeg -v error -y -framerate 30 -start_number $a -i $W/$n/frames/%04d.jpg -frames:v $b -vf scale=960:-2 -c:v libx264 -crf 22 -g 6 -pix_fmt yuv420p -movflags +faststart "$OUT/data/$n-video.mp4"
  cp $W/$n/Oscar_$n.blend "$OUT/$n.blend"; cp $W/$n/$n.glb "$OUT/$n.glb"
  { printf 'GLB("%s","' $n; base64 -i $W/$n/$n.glb | tr -d '\n'; printf '")\n' } > "$OUT/data/$n.js"
  echo "exported $n"
done
[[ -n $OSCAR_NOPAGE ]] || ./page.sh
