# 07 – How the game finds lines, text box rules, and the reinsertion tool

## Correction to note 06
Lines are **not** read in order. Each text command in the bytecode stores the line's position.
My first length-changing test looked fine only because I happened to view pages that still lined up.

## Line addressing (solved)
- GAMExx.SZ = [u16 H code length][u16 S string-table length][code][strings, NUL-terminated][u32 trailer].
  The trailer is a number that rises from file to file (left unchanged).
- Text commands in the bytecode: `c0 6a|6b|6e  e3 <u16 arg>  <u16 W>`.
  - The arg looks like the speaker: 0x01 = the player (no voice); 6a/6b are followed by `e4 <u32>`, which is probably a voice clip id.
  - W = (offset in string table + 1) // 2, i.e. the position in 2-byte steps. The game reads from table_start - 1 + 2W and skips a leading NUL.
  - Across all 120 files, every 6a/6b/6e operand lands exactly on a line start (63,580 references, 0 misses).
- Other commands also take a line position (these lines stay pinned in place for now):
  - `c0 00 W`: letters / notes
  - `c0 51 W`: file names
  - `c0 71 W W W`: choice menus
  - About 22,700 strings aren't reached by text commands. Most are voice ids (v180127…) and file names; choices and letters are the ones that matter.

## Text box (measured in emulator)
- 3 lines per page; extra lines flow to a new page automatically.
- `|` (byte 0x83) forces a line break.
- Single-byte ASCII uses a proportional font. Per-character widths are in the KPRFONT.MDB header (4-byte entries from 0x08: width, 3-byte offset).
- The auto-wrap breaks mid-word and misbehaves with long ASCII runs, so the tool always inserts its own `|` breaks.
  - Width limits used: first line of a page 170 px, other lines 185 px.
  - Each name placeholder is budgeted at 52 px (4 full-width characters).
- Player names in English: `{SURNAME}` → `#高見#` codes, `{NAME}` → `#公人#` codes; the game substitutes the entered name.

## Reinsertion tool (tools/reinsert.py)
- `rebuild(sz_bytes, {line_index: english})` → new SZ.
  - Lines reached only by text commands are moved: their old slot is freed, and the English is packed first-fit into freed space (odd offsets so 2W is exact) or appended.
  - Every W reference is rewritten.
  - Pinned lines are written in place if the English fits.
  - A no-change rebuild is byte-identical to the original.
- `dpkpatch.replace(img, dpk_lba, name, data)` writes a file into its archive slot on a disc copy and updates the size and the CRC-32/BZIP2. EDC/ECC are fixed via cdsector.py.
- `wrap.py` does pixel-width word wrapping.

## Verified in emulator (output/poc_reinsert_sequence.png)
- 8 English lines in GAME05 display correctly, including multi-page lines and the player's name.
- The untouched Japanese lines around them still display correctly.

## Open items
1. **Teacher's very first line** ("えー、卒業を目前に控え…") is not taken from the script: it still shows in Japanese, and its text differs slightly ("…。"). It's probably pre-rendered (image or movie) and needs a graphics edit.
2. **Speaker name tabs** (先生, girls' names) are drawn from the speaker id: probably graphics (NAMEID1.DAT in GAME1.DPK). They need decoding and redrawing in English.
3. **Archive space:** each SZ sits in a fixed slot with about 1.5 KB of slack, and GAME1.DPK is followed directly by other files on disc.
   - Full English will need GAME1.DPK rebuilt and moved to the end of the data track, with the ISO directory updated.
   - We also need to test the game's maximum SZ size in RAM, and whether the u16 table-size field caps a file at 64 KB of strings.
4. **Choices, letters and file names** use the other commands above. Decode those so they can move too, rather than having to fit in place.

## Speaker name tabs (done for Disc 1)
- Text commands `c0 6a|6b|6e e3 <S> <W>`: S = speaker id. The tab drawn is tile S-1.
  - S = 1 is the player, whose tab shows the entered name.
- NAMEID1.DAT / CHNGID1.DAT (in GAME1.DPK): a 32-byte grey palette, then 34 tiles of 40x15 px at 4bpp.
  - CHNGID is an alternate set; tiles 1, 13, 18, 20 and 24 differ (Announcer, Sotoi, Clerk, Doctor, Starter).
- Craig chose **given names** (Dec 7). The list is in tools/nametabs.tsv; tools/nametabs.py redraws the tiles.
- Verified in game: "Teacher" and "Shiori" tabs (output/poc_name_tabs_ingame.png).
- Disc 2 (GAME2.DPK) presumably has its own NAMEID2/CHNGID2; not yet checked.
- The teacher's first line still shows Japanese even with an English tab, so its text isn't a picture. It comes from somewhere other than GAME05's text commands (still to find).
