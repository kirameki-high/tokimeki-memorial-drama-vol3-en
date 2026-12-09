#!/bin/bash
export DISPLAY=:9 XDG_RUNTIME_DIR=/tmp/rt
pkill -9 yabause; sleep 1
(yabause -a -nb -ns -i /root/tm/disc/one.cue > /tmp/yab.log 2>&1 &)
sleep 25; /root/tm/press.sh Return 1 3; sleep 20; /root/tm/press.sh Return 6 2
/root/tm/press.sh z 1 8; /root/tm/press.sh Return 1 2
k(){ xdotool keydown $1; sleep $2; xdotool keyup $1; }
k Up 0.35; k Right 0.8; sleep 0.3; k Down 0.06; k Left 0.1; k Right 0.04; sleep 0.3
import -window root -crop 640x420+0+40 /tmp/ok.png
/root/tm/press.sh z 1 4; /root/tm/press.sh z 1 1
for i in 1 2 3 4 5 6 7 8 9 10 11 12; do sleep 2.5; import -window root -crop 640x420+0+40 /tmp/seq_$i.png; done
