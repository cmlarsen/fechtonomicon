cd "${0:h}/.."
: ${WORK:?set WORK to the oscar-motion work folder that holds flow/}
POSES=${POSES:-$PWD/../oscar/meyer/motion}; PYTHON=${PYTHON:-python3}
(cd $POSES && OSCAR_WORK=$WORK $PYTHON -W ignore $OLDPWD/bake/gather.py $OLDPWD) || exit 1
node bake/moves.mjs || exit 1
rm -rf data/moves; mkdir -p data/moves tex
$PYTHON -W ignore bake/prints.py $PWD || exit 1
run() { godot --headless --path . -s res://bake/bake.gd -- $@ 2>&1 | grep -E 'ERROR|GRIP' }
run &
for guard in Zornhut Tag Ochs Langort Pflug Alber Einhorn Schluessel Hangetort Eisenport Schrankhut Nebenhut Wechsel; do run $guard ${guard}_other & done; wait
for k in 0 1 2 3 4 5; do run acts$k & done
wait
godot --headless --path . --import > /dev/null 2>&1
godot --headless --path . -s res://spar/bake.gd 2>&1 | grep -E 'ERROR'
godot --path . --resolution 900x900 res://bake/coins.tscn 2>&1 | grep -E 'ERROR|rror:'
godot --headless --path . --import 2>&1 | grep -E 'ERROR'
