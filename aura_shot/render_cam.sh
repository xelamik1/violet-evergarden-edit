#!/bin/bash
# full animation with the moving camera: 45 frames, 1920x816, 15 fps. Frames already rendered in passes_cam are kept; delete a frame's folder there to redo it
cd "$(dirname "$0")"; B=${BLENDER:-blender}; t0=$(date +%s); mkdir -p frames_cam
$B -b --factory-startup ../violet_turn.blend --python aura_render_cam.py -- passes_cam 1920 160 0-44 238 0.005,-.36,1.245 .575 2.352941 < /dev/null > ../log_render_cam.txt 2>&1
for i in $(seq 0 44); do n=$(printf %03d $i); for l in key soft purple; do [ -s passes_cam/$n/$l.exr ] || { echo "MISSING $n $l"; exit 1; }; done; done; echo "rendered $(( $(date +%s)-t0 ))s"
paint() { n=$(printf %03d $1); $B -b --factory-startup --python aura_paint_cam.py -- passes_cam/$n frames_cam/$n.png $(awk "BEGIN{print 1+$1*71/44}") < /dev/null 2>&1 | grep -q painted || echo "paint FAIL $n"; }
for i in $(seq 0 3 42); do paint $i & paint $((i+1)) & paint $((i+2)) & wait; done; echo "painted $(( $(date +%s)-t0 ))s"
$B -b --factory-startup --python encode.py -- frames_cam ../violet_turn_render.mp4 < /dev/null 2>&1 | grep "ENC\|Error"; echo "ALL DONE $(( $(date +%s)-t0 ))s"
