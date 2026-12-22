# Longer player names

`apply_names.py IMAGE.bin` patches SUBS1.BIN and DISPLAY.BIN inside NAUTS/PROG.DPK (build_disc.py runs it).
It also makes the screen ask for the first name before the surname (`ORDER`, `RANDOM`).
See "Player names longer than 3 characters" in docs/game-internals.md for how it works.

The assembled `.bin` files are committed, so a disc build needs no SH-2 toolchain. To change the code:

    ./build.sh            # needs sh4-linux-gnu-as / ld / objcopy (binutils-sh4-linux-gnu)

Fonts: `python3 mkfont.py ../fonts koi6x13.pil` regenerates field.fnt (name boxes; X11 misc-fixed 6x13,
public domain, converted with PIL's PcfFontFile) and tab.fnt (speaker tab; Liberation Sans Bold, like the other tabs).
apply_names.py copies the ASCII width table from the disc's KPRFONT.MDB into the code (symbol kprw),
used to keep names within the dialogue budget (wrap.NAME_PX, 64 px).
