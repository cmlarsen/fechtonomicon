cd "${0:h}/.."
OURS=~/Library/Caches/oscar-motion/venv/bin/python; [[ -x $OURS ]] || OURS=python3
PYTHON=${PYTHON:-$OURS}
zsh bake/lexicon.sh > /dev/null
[[ -d .godot/imported ]] || godot --headless --path . --import > /dev/null 2>&1
if [[ -n $WORK ]]; then
  POSES=${POSES:-$PWD/../oscar/meyer/motion}
  (cd $POSES && OSCAR_WORK=$WORK $PYTHON -W ignore $OLDPWD/bake/gather.py $OLDPWD && OSCAR_WORK=$WORK $PYTHON -W ignore $OLDPWD/bake/gather_danzig.py $OLDPWD && OSCAR_WORK=$WORK $PYTHON -W ignore $OLDPWD/bake/gather_messer.py $OLDPWD && OSCAR_WORK=$WORK $PYTHON -W ignore $OLDPWD/bake/gather_fiore.py $OLDPWD) || exit 1
fi
node bake/moves.mjs || exit 1
rm -rf data/moves; mkdir -p data/moves tex
[[ $1 == data ]] || $PYTHON -W ignore bake/prints.py $PWD || exit 1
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
if [[ -f bake/clips/F_Longa.json ]]; then
  for guard in F_DonnaDestra F_DonnaSinistra F_Finestra F_Longa F_Breve F_PortaDiFerro F_PortaMezana F_Dente F_DenteMezano F_CodaLonga F_Bicorno F_Frontale; do run $guard & done
fi
wait
godot --headless --path . --import > /dev/null 2>&1
PYTHON=$PYTHON zsh spar/bake/bake.sh || exit 1
if [[ -n $WORK ]]; then
  find data -name '*.dat' ! -name duel.dat | sort | xargs shasum -a 256 > bake/data.sha256
elif shasum -a 256 -c bake/data.sha256 2> /dev/null | grep -v ': OK$'; then
  echo "bake.sh: the files above differ from bake/data.sha256"
fi
[[ $1 == data ]] && exit 0
$PYTHON test/quiet.py res://bake/coins.tscn 600 --resolution 900x900 2>&1 | grep -E 'ERROR|rror:'
godot --headless --path . --import 2>&1 | grep -E 'ERROR'
