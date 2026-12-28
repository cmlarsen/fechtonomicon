#!/bin/zsh
# messer_page.sh [OUT] : builds the interactive 3D Langes Messer flow lexicon page from work/messer_flow
cd "${0:h}/.."; OUT=${1:-$HOME/Desktop/Oscar motions/messer-guards}; V=$HOME/Library/Caches/oscar-motion/viewer; W=${OSCAR_MESSER_FLOW:-$HOME/Library/Caches/oscar-motion/work/messer_flow}; mkdir -p "$OUT/data"
[[ -d $V/node_modules/three ]] || { mkdir -p $V && npm --prefix $V install --silent three@0.180 esbuild }
[[ $W/man/man.glb -nt $W/stations.json ]] || OSCAR_FLOW_WORK="$W" /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P guards/man.py -- man glb > $W/man.log 2>&1 || { echo "FAILED, see $W/man.log"; exit 1 }
../../.venv/bin/python -W ignore messer_flow_page.py "$OUT" || exit 1
{ printf 'window.MAN={fingers:'; cat $W/man/fingers.json; printf ',glb:"'; base64 -i $W/man/man.glb | tr -d '\n'; printf '"}\n' } > "$OUT/data/man.js"
NODE_PATH=$V/node_modules $V/node_modules/.bin/esbuild guards/main.js --bundle --minify --format=iife --outfile="$OUT/data/page.js" --log-level=warning
cp guards/messer.html "$OUT/index.html"; ls -la "$OUT/data"
