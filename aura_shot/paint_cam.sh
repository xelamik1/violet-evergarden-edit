#!/bin/bash
# redo only the glow/haze/snow pass from the rendered layers: paint_cam.sh frames_dir [frame numbers]; no numbers = all 45
cd "$(dirname "$0")"; B=${BLENDER:-blender}; D=$1; shift; mkdir -p $D; [ $# = 0 ] && set -- $(seq 0 44)
paint() { n=$(printf %03d $1); $B -b --factory-startup --python aura_paint_cam.py -- passes_cam/$n $D/$n.png $(awk "BEGIN{print 1+$1*71/44}") < /dev/null 2>&1 | grep -q painted || echo "paint FAIL $n"; }
while [ $# -gt 0 ]; do for i in "${@:1:3}"; do paint $i & done; wait; shift $(( $# < 3 ? $# : 3 )); done
