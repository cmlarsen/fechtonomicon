cd "${0:h}/../.."
HERE=$PWD; PYTHON=${PYTHON:-$HERE/../oscar/.venv/bin/python}
mkdir -p data
(cd ../oscar/meyer/motion && OMP_NUM_THREADS=1 $PYTHON -W ignore $HERE/duel/bake/gather.py $HERE) || exit 1
node duel/bake/moves.mjs || exit 1
godot --headless --path . -s res://duel/bake/bake.gd 2>&1 | grep -E 'ERROR|BAKED'
