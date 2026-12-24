cd ${0:A:h}; B=(/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build.py --)
as() { python3 -c "import json;print('\n'.join(k for k in json.load(open('sets/$1/poses.json')) if k.endswith('_A')))" }
( $B set:meyer_action pairs > sets/meyer_action.build.log 2>&1
  $B set:meyer_action nohit hands MA_HangingCatch > sets/mh.log 2>&1
  $B set:meyer_action nohit norender hands ${(f)"$(as meyer_action)"} > sets/mah.log 2>&1
  $B set:meyer3 pairs > sets/meyer3.build.log 2>&1
  $B set:meyer3 nohit hands M3_Eisenport > sets/m3e.log 2>&1
  $B set:meyer3 nohit norender hands ${(f)"$(as meyer3)"} > sets/m3h.log 2>&1
  $B set:meyer2 hands > sets/meyer2.build.log 2>&1 ) &
( $B set:fiore_plays pairs > sets/fiore_plays.build.log 2>&1
  $B set:fiore_plays nohit norender hands ${(f)"$(as fiore_plays)"} > sets/fph.log 2>&1
  $B set:fiore hands > sets/fiore.build.log 2>&1 ) &
wait
$B mesh3d nohit hands Ochs Pflug Tag Alber Zornhut Langort Wechsel Nebenhut > sets/all.build.log 2>&1      # first eight (renders/), every figure in Oscar_all.blend, light meshes for the 3D view
