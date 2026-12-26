cd "${0:h}"; rm -rf build/shots; mkdir -p build/shots; touch build/.gdignore
OUT=$PWD/build/shots JOBS="$1" timeout 100 godot --path . --resolution 780x1688 res://test/shots.tscn 2>&1 | grep -E 'ERROR|rror:'
cd build/shots; montage *.png -resize ${3:-390}x -tile ${2:-4}x -geometry +4+4 sheet.jpg
