cd "${0:h}/.."
: ${WORK:?set WORK to the oscar-motion work folder that holds flow/}
POSES=${POSES:-$PWD/../oscar/meyer/motion}; PYTHON=${PYTHON:-python3}
(cd $POSES && OSCAR_WORK=$WORK $PYTHON -W ignore $OLDPWD/bake/gather.py $OLDPWD && OSCAR_WORK=$WORK $PYTHON -W ignore $OLDPWD/bake/gather_danzig.py $OLDPWD && OSCAR_WORK=$WORK $PYTHON -W ignore $OLDPWD/bake/gather_messer.py $OLDPWD) || exit 1
node bake/moves.mjs || exit 1
rm -rf data/moves; mkdir -p data/moves tex
$PYTHON -W ignore bake/prints.py $PWD || exit 1
run() { godot --headless --path . -s res://bake/bake.gd -- $@ 2>&1 | grep -E 'ERROR|GRIP' }
run &
for guard in Zornhut Tag Ochs Langort Pflug Alber Einhorn Schluessel Hangetort Eisenport Schrankhut Nebenhut Wechsel; do run $guard ${guard}_other & done; wait
for k in 0 1 2 3 4 5; do run acts$k & done
for guard in TagShoulder TagRDL OchsRDL PflugRDL LangortRDL AlberRDL SchrankhutRDL; do run $guard ${guard}_other & done
for k in 0 1 2; do run danzig$k & done
if [[ -f bake/clips/Luginsland.json ]]; then
  for guard in Luginsland Wacht StierR StierL EberR EberL Bastei BasteiL SchrankhutR SchrankhutL LangerOrt Sprechfenster HangenderOrt GewappneteHand; do run $guard & done
  for k in 0 1; do run messer$k & done
fi
wait
godot --headless --path . --import > /dev/null 2>&1
PYTHON=$PYTHON zsh spar/bake/bake.sh || exit 1
godot --path . --resolution 900x900 res://bake/coins.tscn 2>&1 | grep -E 'ERROR|rror:'
godot --headless --path . --import 2>&1 | grep -E 'ERROR'
