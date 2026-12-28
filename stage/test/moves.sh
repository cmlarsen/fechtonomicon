cd "${0:h}/.."; rm -rf build/moves; mkdir -p build/moves; touch build/.gdignore
python3 - ${1:-0.5} <<'P'
import json,sys
o=['Zornhut','Tag','Ochs','Langort','Pflug','Alber','Einhorn','Schluessel','Hangetort','Eisenport','Schrankhut','Nebenhut','Wechsel']
j=[{'name':f'{a:02}-{b:02}','mode':'guards','from':o[a],'to':o[b],'u':float(sys.argv[1]),'bare':True} for a in range(13) for b in range(13)]
for k in range(4): json.dump(j[k::4],open(f'build/moves/{k}.json','w'))
P
for k in 0 1 2 3; do OUT=$PWD/build/moves JOBS="$(<build/moves/$k.json)" timeout 55 godot --path . --resolution 390x844 res://test/shots.tscn 2>&1 | grep -E 'ERROR|rror:' & done; wait
cd build/moves; montage ??-??.png -crop 390x560+0+130 +repage -resize 190x -tile 13x -geometry +2+2 sheet.jpg; ls ??-??.png | wc -l
