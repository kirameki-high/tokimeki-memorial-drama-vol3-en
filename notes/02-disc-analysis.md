# Tabidachi no Uta (Saturn): disc analysis

Product: T-9532G, V1.001, 2 discs, volume label TABIDACHI_NO_UTA. Engine is Konami's "NAUTS"
(all game files live under /NAUTS/). Analysis ran read-only on the Track 1 images on Craig's Mac.

## Filesystem (Disc 1; Disc 2 is the same layout, GAME1.DPK -> GAME2.DPK, PN_*1 -> PN_*2)
| File | Size | What it is |
|---|---|---|
| BOOT.BIN, AIPL.BIN | 214 KB, 37 KB | Boot loader / first-read program |
| NAUTS/KERNEL.SC | 1 KB | Plain-text boot script: file list and program load order (display, open, menu, itp, subs1..) |
| NAUTS/PROG.DPK | 1.2 MB | 21 SH-2 overlay programs (DISPLAY, MENU, ITP, SUBS1-2, ISUBS3-F, OPEN, ROLL, MV) |
| NAUTS/GAME1.DPK | 2.2 MB | **60 `GAMExx.SZ` files: compiled event/script bytecode (prime script candidate)** + CHNGID1.DAT / NAMEID1.DAT |
| NAUTS/FONT.DPK | 147 KB | **KPRFONT.MDB (2,435 glyphs), KPRFONT.RB (2,303 glyphs), RUBI.DAT (furigana)** |
| NAUTS/DATA.DPK | 55 MB | 555 `Sxxxx.XDT` scene files + DATATBL (some entries compressed: packed vs unpacked sizes listed) |
| NAUTS/IMAGES.DPK | 2.5 MB | Character portraits (CHRxx.TIM), cards (CRDxx.TIM), title/logo/ending screens (.RGB/.TIM), credits (ROLLA/B.PAK) |
| NAUTS/PAK.DPK | 1.7 MB | 53 animation/scene packs (incl. disc-change screens DSKCHG*) |
| NAUTS/SHOTPAC.DPK | 11 MB | 76 event CG packs (.MSP) |
| NAUTS/PN_VOX1.PAC | 321 MB | Voice clips (the game is fully voiced) |
| NAUTS/PN_BGM1.PAC, PN_SE1.PAC | 145 MB, 8 MB | Music and sound effects |
| NAUTS/MOVIE/*.AVI | 22 MB | Konami logo and opening movie |

## Archive format: DIRF (`.DPK`) - solved
Big-endian. `"DIRF"` magic, entry count (u32) at 0x0C, 24-byte entries from 0x20:
name[12], offset u32, size u32, checksum u32. Data is 2 KB aligned. An unpacker works on every
DPK; a repacker is straightforward (the checksum algorithm still needs identifying, or may be unchecked).

## Text: no Shift-JIS anywhere
Scanned every executable, script and scene file: no readable Shift-JIS dialogue. Only a handful of
format strings. So the text uses a **custom encoding**, almost certainly 16-bit indices into the
2,435-glyph KPRFONT table. The GAMExx.SZ files are uncompressed bytecode (they compress to 43%
with zlib, like code) and are the most likely home of the dialogue; the XDT scene files are the
second candidate.

## Font: proportional, which is good news
KPRFONT.MDB: header (u32 0x188, u32 glyph count = 2435), then one 4-byte entry per glyph:
width byte + 24-bit data offset. Each glyph takes 3 bytes per pixel of width. **The engine already
supports per-glyph widths**, so English can probably use a proper variable-width font without
writing a VWF routine from scratch. The exact pixel layout is not decoded yet (straight 1bpp/2bpp
readings don't give clean glyphs, so it may be packed or compressed).

## Next steps
1. Decode the glyph bitmaps, dump the font to a sheet, and build the index -> character table.
2. Use the table to find the text inside GAMExx.SZ (and XDT if needed), then write an extractor that
   outputs one spreadsheet/JSON row per line with speaker and control codes.
3. If step 1 stalls, trace the text renderer in an emulator with a debugger (Mednafen / Kronos /
   Yaba Sanshiro) to read the encoding directly.
4. Reinsertion: rewrite the .SZ bytecode (fix jump/pointer offsets), repack GAME1/2.DPK, rebuild the ISO.
5. Replace glyphs with an English proportional font. 2,435 slots is plenty.
6. Graphics with Japanese text: title screen (NTITLE.RGB), cards, disc-change screens, credits.
7. Voices stay Japanese; the English goes in the text box.
