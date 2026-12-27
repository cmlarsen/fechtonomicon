cd "${0:h}/.."; mkdir -p build/faces outfit/faces; touch build/.gdignore
TURN=0.4 OUT=$PWD/build/faces timeout 60 godot --path . --resolution 400x480 res://test/faces.tscn 2>&1 | grep -E "SCRIPT|DONE"
for f in build/faces/*.png; do magick $f -gravity north -crop 300x360+0+30 +repage -resize 200x240 outfit/faces/${f:t}; done
timeout 60 godot --headless --path . --import 2>&1 | grep -iE "error"
