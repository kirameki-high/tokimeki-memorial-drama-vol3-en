# Longer player names on Saturn NAUTS-engine games (Konami Tokimeki Memorial Drama Series)

Reusable write-up of the fix that took Vol. 3 (Tabidachi no Uta) from a 3-character to an 8-letter
player name. Repo: kirameki-high/tokimeki-memorial-drama-vol3-en, branch `longer-names`
(tools/names/). The code is in tools/names/.

## Why the limit can't just be raised

1. Name entry (overlay SUBS1.BIN) stores each name (surname, given name) as up to 3 Shift-JIS
   characters inside a "name struct" (game resource 3, 0x230 bytes, saved with the game).
2. When the player presses OK, the game pre-renders those characters into small 12x12 2bpp glyph
   blocks inside the same struct (one block per name: u32 count + count x 36-byte glyphs), and draws
   the player's speaker tab (a 40x15 4bpp image) into the struct too.
3. Dialogue (overlay DISPLAY.BIN) never reads the name as text. `#高見#` / `#公人#` in the script
   become private glyph codes (8e01.., 8f01..) that point into those glyph blocks.

So the name is pictures, sized for 3 characters, in fixed-size save data. A debugger read
breakpoint on the name text never fires during dialogue, which is what stopped the first attempt.

## The technique

Add a second block format and keep every old path working:

| block offset | contents |
|---|---|
| +0 | u32 count = min(len, 3) (keeps old code that reads the count sane) |
| +4 | u32 magic 0xA54E4D21 (can't occur at the top row of a real glyph) |
| +8 | ASCII name, NUL terminated, up to 8 letters |

- **Dialogue (DISPLAY):** the routine that builds the substitution strings (one table entry per name
  variable, each a pointer to a string) points the entry straight at block+8 when the magic is there.
  The renderer already draws bytes < 0x80 with the proportional English font, so nothing else changes.
  This was proven first by poking a pointer at an ASCII string in RAM.
- **Name entry (SUBS1):** new code appended past the end of the overlay; the game's literal pools are
  edited so calls to these routines go to wrappers (no code relocation needed):
  - insert a character: Latin letters/digits switch the field to ASCII mode, appended up to 8 letters
    and up to a pixel budget in the dialogue font (64 px), so dialogue wrapping stays safe;
  - delete; when it empties, the field goes back to normal;
  - "draw a string into a sprite" (the name boxes): ASCII fields are drawn with a pre-rendered pixel
    font into the same VDP1 sprite buffer;
  - render-glyph-block (skipped for ASCII blocks), tab frame (then draw the ASCII given name),
    tab glyph copy (skipped);
  - the pencil-marker position.
  The first 3 letters are mirrored into the SJIS field so "is this field empty" checks keep working.
- **Japanese names and old saves** have no magic, so they take the original code unchanged.
- **Build:** the bigger SUBS1 means PROG.DPK is rebuilt and moved to the end of the image
  (relocate.py); the DPK checksum is recomputed (dpk.write). Raise the wrap budget per name
  placeholder (wrap.NAME_PX) to the same pixel budget the entry screen enforces.

## First name first

The first box edits the given name and the second the surname. Only the entry screen changes: the name struct
keeps the game's layout (+16 surname, +24 given), so dialogue, speaker tabs, saves and remembered names
are unaffected. `ORDER` in apply_names.py lists every instruction that picks a field (insert, delete, draw,
lengths, confirm) with its swapped version. Pressing OK! on an empty box picks a random Japanese name; that code
is replaced by `my_rand0` / `my_rand1` so each box draws from the right list.

## Vol. 3 addresses (overlays load at 0x06038340, file offset = address - 0x06038340)

SUBS1.BIN (0xb670 bytes; new code at 0x06043a00):
| What | Address |
|---|---|
| pointer to name struct | [0x060435b8] |
| field mode (box 0 / box 1; originally surname / given, now given / surname) / cursor slot 0-7 | 0x06043578 / 0x0604357c |
| character under the hand (hi byte at +1) | 0x06043570 |
| insert / delete | 0x060399b0 / 0x06039a88 |
| draw string into sprite (name boxes) | 0x0603cde8 (sprite obj: +20 width, +22 height, +36 VRAM/8) |
| confirm: render glyph block / tab frame / tab glyph | 0x0603d374 / 0x06039848 / 0x06039890 (confirm itself 0x06039758) |
| pencil x from cursor | code at 0x0603c8ec, writes 0x060421c0 |
| helpers: px->words, alloc, memset, copy to VRAM, free, sound | 0x060250c4 (r5=2 for 4bpp), 0x0603d56c, 0x0601e458, 0x0601e50c, 0x0603d750, 0x0600ebe0 |
| struct blocks | +0x14c surname, +0x1bc given; tab image at +0x20 (40x15 4bpp, 20 bytes/row) |

DISPLAY.BIN: substitution-string builder 0x0603b2c8 (0xb0-byte slot); string-pointer slots
0x0604e5f8 (surname) / 0x0604e5fc (given); glyph pointers 0x060503bc / 0x060503c0.

## Adapting it to another game in the series

1. Find the name struct: the routine that returns game resources (0x0600a804 in Vol. 3, called with 3).
   Look for SJIS spaces 0x8140 next to the entered name in a RAM dump after name entry.
2. Find the confirm routine (it renders glyphs into the struct) and the dialogue routine that fills the
   `#name#` substitution table. A memory watch on the struct during confirm and at scene start finds both.
3. Find insert, delete and the field-drawing call from the entry screen's button handlers; they are
   usually called through literal pools, so redirect the pool words instead of patching code.
4. Check free RAM past the overlay while it runs (a memory watch showed nothing touches it in Vol. 3).
5. Reassemble with sh4 binutils (`sh4-linux-gnu-as --isa=sh2 -big`), link at the new address, and
   update the symbol and address tables in apply_names.py. Keep the asserts: they stop the build if
   the overlay bytes differ (e.g. on another disc or game).
6. Test: type a long name, check the boxes, confirm screen, speaker tab, the first `#name#` line, a
   Japanese name (old-save path), and the width cap with a wide name ("MMMMMMMM" stops at 6).

## Emulator tips (Yabause 0.9.15, interpreter core)
- A tiny patch to sh2int.c that logs memory accesses in a watched range (with PC/PR) and polls a
  command file for `dump`, `watch`, `poke` and `pcs` made all of this practical.
- RAM dumps are byte-swapped per 16-bit word.
- In the name grid the selection is one row above the hand's drawn position.
