#!/bin/zsh
# messer_lexicon.sh [OUT] [EXPORT_DIR] : builds the standalone Isolated Messer Lexicon page (isolated.html) alongside index.html
cd "${0:h}/.."
OUT=${1:-$HOME/Desktop/Oscar motions/messer-guards}
EXP=${2:-}
V=$HOME/Library/Caches/oscar-motion/viewer
mkdir -p "$OUT/data"
[[ -d $V/node_modules/three ]] || { mkdir -p $V && npm --prefix $V install --silent three@0.180 esbuild }
../../.venv/bin/python -W ignore messer_lexicon_page.py "$OUT" "$EXP" || exit 1
NODE_PATH=$V/node_modules $V/node_modules/.bin/esbuild guards/messer_isolated.js --bundle --minify --format=iife --outfile="$OUT/data/isolated.js" --log-level=warning
cp guards/messer_isolated.html "$OUT/isolated.html"
ls -lh "$OUT/isolated.html" "$OUT/data/lexicon.js" "$OUT/data/isolated.js"
