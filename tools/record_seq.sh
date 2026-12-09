#!/bin/bash
# From OK on name entry: confirm, record the scene at 2 fps while pressing z every 6 s, then grid the distinct text box states to /tmp/vg.png
export DISPLAY=:9; N=${1:-8}
rm -rf /tmp/vid; mkdir /tmp/vid
(ffmpeg -loglevel error -f x11grab -framerate 2 -video_size 640x420 -i :9.0+0,40 -vf fps=2 /tmp/vid/f_%04d.png &)
/root/tm/press.sh z 1 4; /root/tm/press.sh z 1 1; sleep 20
for i in $(seq $N); do /root/tm/press.sh z 1 6; done
pkill ffmpeg; sleep 1
cd /tmp/vid && python3 -c "
from PIL import Image
import glob, hashlib
fs=sorted(glob.glob('f_*.png'))
def h(f): return hashlib.md5(Image.open(f).convert('L').crop((80,322,520,410)).tobytes()).hexdigest()
H=[h(f) for f in fs]; keep=[];last=None
for i in range(len(fs)-1):
    if H[i]==H[i+1] and H[i]!=last: keep.append(fs[i]); last=H[i]
open('k.txt','w').write(' '.join(keep))
"
montage $(cat /tmp/vid/k.txt | tr ' ' '\n' | sed 's|^|/tmp/vid/|') -crop 560x80+40+320 +repage -tile 2x -geometry +2+2 /tmp/vg.png
