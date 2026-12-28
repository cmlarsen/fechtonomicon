cd "${0:h}/../.."
HERE=$PWD; PYTHON=${PYTHON:-$HERE/../oscar/.venv/bin/python}
(cd ../oscar/meyer/motion && OMP_NUM_THREADS=1 $PYTHON -W ignore $HERE/spar/bake/gather.py $HERE) || exit 1
node spar/bake/winds.mjs || exit 1
godot --headless --path . -s res://bake/bake.gd -- winds 2>&1 | grep -E 'ERROR|GRIP'
godot --headless --path . -s res://spar/bake.gd 2>&1 | grep -E 'ERROR|SPAR'
