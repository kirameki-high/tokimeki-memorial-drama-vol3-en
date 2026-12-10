set -e
cd "$(dirname "$0")"
AS="sh4-linux-gnu-as --isa=sh2 -big"
$AS --defsym NAME_BUDGET=${NAME_BUDGET:-64} --defsym FIELD_Y0=${FIELD_Y0:-1} --defsym TAB_Y0=${TAB_Y0:-1} -o subs1_names.o subs1_names.s
sh4-linux-gnu-ld -EB -Ttext=0x06043a00 -o subs1_names.elf subs1_names.o
sh4-linux-gnu-objcopy -O binary subs1_names.elf subs1_names.bin
sh4-linux-gnu-nm subs1_names.elf | awk '$3 ~ /^(my_|kprw)/{print}' > subs1_names.sym
P=$(sh4-linux-gnu-nm subs1_names.elf | awk '$3=="my_pencil"{print $1}')
$AS --defsym my_pencil=0x$P -o pencil.o pencil.s
sh4-linux-gnu-ld -EB -Ttext=0x0603c8ec -o pencil.elf pencil.o
sh4-linux-gnu-objcopy -O binary pencil.elf pencil.bin
$AS -o disp_names.o disp_names.s
sh4-linux-gnu-objcopy -O binary disp_names.o disp_names.bin
python3 -c "import sys;d=open('pencil.bin','rb').read();open('pencil.bin','wb').write(d[:20])"
ls -l *.bin
