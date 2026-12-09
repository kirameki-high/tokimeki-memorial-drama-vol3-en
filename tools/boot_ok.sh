#!/bin/bash
# Boot to name entry and land the hand cursor on OK; retries nudges until OK turns pink.
export DISPLAY=:9
ok(){ import -window root -crop 640x420+0+40 /tmp/ok.png; python3 -c "
from PIL import Image; p=Image.open('/tmp/ok.png').convert('RGB').getpixel((548,72)); import sys; sys.exit(0 if p[0]>180 and p[1]<150 else 1)"; }
k(){ xdotool keydown $1; sleep $2; xdotool keyup $1; sleep 0.3; }
for attempt in 1 2; do
  /root/tm/boot_to_name.sh >/dev/null 2>&1
  ok && exit 0
  for m in "Down 0.04" "Up 0.04" "Down 0.08" "Left 0.05" "Right 0.1" "Up 0.1" "Left 0.1" "Down 0.06" "Right 0.05"; do
    k $m; ok && exit 0
  done
done
exit 1
