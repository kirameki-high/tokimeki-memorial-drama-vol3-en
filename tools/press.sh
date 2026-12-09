#!/bin/bash
export DISPLAY=:9
xdotool mousemove 320 250 click 1 2>/dev/null
n=${2:-1}; dl=${3:-1}
for i in $(seq $n); do xdotool keydown $1; sleep 0.2; xdotool keyup $1; sleep $dl; done
import -window root -crop 640x420+0+40 /tmp/s.png
