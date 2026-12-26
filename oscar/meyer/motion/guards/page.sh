#!/bin/zsh
# page.sh [OUT] : builds the guard page from work/flow (moves, figure, fingers)
cd "${0:h}/.."; OUT=${1:-$HOME/Desktop/Oscar motions/guards}; V=$HOME/Library/Caches/oscar-motion/viewer; W=${OSCAR_WORK:-$HOME/Library/Caches/oscar-motion/work}/flow; mkdir -p "$OUT/data"
[[ -d $V/node_modules/three ]] || { mkdir -p $V && npm --prefix $V install --silent three@0.180 esbuild }
[[ $W/man/man.glb -nt $W/stations.json ]] || /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P guards/man.py -- man glb > $W/man.log 2>&1 || { echo "FAILED, see $W/man.log"; exit 1 }
../../.venv/bin/python -W ignore flow_page.py "$OUT" || exit 1
{ printf 'window.MAN={fingers:'; cat $W/man/fingers.json; printf ',glb:"'; base64 -i $W/man/man.glb | tr -d '\n'; printf '"}\n' } > "$OUT/data/man.js"
NODE_PATH=$V/node_modules $V/node_modules/.bin/esbuild guards/main.js --bundle --minify --format=iife --outfile="$OUT/data/page.js" --log-level=warning
cp guards/index.html "$OUT/index.html"; ls -la "$OUT/data"
