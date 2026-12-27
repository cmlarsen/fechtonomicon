cd "${0:h}/.."; mkdir -p build/people; touch build/.gdignore
export OUT=$PWD/build/people WHO=$1 JOBS=${JOBS:-'[{"name":"1","guard":"Tag","yaw":0.2,"far":5.2,"up":0.1},{"name":"2","guard":"Ochs","yaw":0.6,"far":4.6},{"name":"3","guard":"Pflug","yaw":-0.4,"far":4.0},{"name":"4","guard":"Pflug","yaw":-0.2,"far":1.5,"bone":"head","up":0.05},{"name":"5","guard":"Tag","yaw":2.6,"far":2.4,"bone":"chest","up":0.15},{"name":"6","guard":"Pflug","yaw":-0.2,"far":1.4,"bone":"hand.R"}]'}
timeout 60 godot --path . --resolution 700x900 res://test/people.tscn 2>&1 | grep -E "SCRIPT|DONE|ERROR|at:" | grep -vE "never freed|still in use|servers/|core/" | head
cd build/people; for w in ${(s:,:)1}; do magick montage $w-*.png -resize 560x -tile 3x -geometry +3+3 $w.jpg; rm $w-*.png; done
