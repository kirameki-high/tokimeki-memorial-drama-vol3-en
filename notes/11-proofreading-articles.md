# 11. Proofreading mini-game (GAME06) — where the articles live

## Findings
- The article text is **not text**. It is a pre-rendered 16-bit RGB555 bitmap
  (288x144 per paragraph, beige manuscript grid with mincho glyphs), stored compressed.
  Searched the whole data track for article phrases in SZ codes, voice-clip codes,
  Shift-JIS and raw/offset glyph indices: only the GAME06 *comment* lines match.
- Storage: `NAUTS/DATA.DPK`, scene files `S0639.XDT` … `S0671.XDT`
  (about 11 articles x 3 paragraphs = 33 files). GAME06 loads them with
  `c0 21 e4 0000 NNNN`, where NNNN is the file number written as BCD/hex digits
  (`0639` -> S0639.XDT). Paragraph buttons (前の段落 / 次の段落) switch between the three.
- XDT layout (shared by every background scene in the game, 539 files):
  - Header + hit records. Each typo record: `[u32 0][u16 x][u16 y][u16 w][u16 h]...[u16 hit_id][u16 flag]`,
    e.g. S0639 hit 0x0465 -> flag 0x44DB, rect x=250 y=16 w=30 h=14.
    The hit ids (0x1DC, 0x1DD, 0x46C ...) are the same ones GAME06's bytecode switches on
    (`f0 01dc ...`) to pick the comment line and set the "found" flag (`c0 4d e3 44db`).
  - Chunk table at header offset (u32 at 0x00): (offset, size) pairs.
  - Chunk type 0x8001: polygon outlines, plain u16 coordinates (hit polygons; 0x472 = whole page).
  - Chunk type 0x8031 / 0x8030: compressed RGB555 images. The big one is the paragraph;
    the small ones are the "corrected" patches drawn when a typo is clicked.
- Ground truth: a save state taken on the article screen has the decoded paragraph in
  VDP1 VRAM at 0x6BC00 (288x144, big-endian RGB555). Saved as
  output/proofread_S0639_decoded_from_vram.png. Colours in the stream are stored as
  15-bit RGB with red in the high bits (0x7FDA in stream = 0xEBDF on VDP1).
- Test harness: a disc copy with GAME05.SZ replaced by GAME06.SZ starts the
  proofreading scene right after name entry (~15 presses).

## What replacing them needs
1. Decoder + encoder for the 0x8030/0x8031 image codec (not cracked yet; byte-oriented,
   colours as 2-byte literals or 1-byte refs, `c0 e0` repeating for flat areas).
2. Render English articles onto the manuscript grid (one letter per cell, or a
   proportional layout) and the "corrected" patches.
3. Move the hit rectangles/polygons to where the English typos land (plain data, easy).
4. Rebuild DATA.DPK (55 MB) and relocate it like GAME1.DPK.

## Decoder hunt (status)
- Work RAM from the save state: HighWram at state offset 0x2126DF (16-bit byte-swapped).
  The loaded S0639.XDT sits at 0x060F1800; decoded paragraph goes straight to VDP1 VRAM.
- tools/sh2dis.py is a small SH-2 disassembler for reading the engine in RAM.
- Found the engine's other image decoders around 0x0604B2D4 (4bpp nibble RLE),
  0x0604B688 (16bpp RLE: op byte = top 2 bits opcode, low 6 bits count-1, 2-byte colours),
  0x0604DD58 (4bpp). Colour converter (file RGB -> VDP BGR|0x8000) at 0x0604CEC0.
  The 0x8031 paragraph codec itself (it also has 1-byte colour references) is not located yet;
  it is likely a sibling of these.
- Save state for re-testing: re/proofread_article_state.yss (Yabause, load with F1 after copying to
  /usr/bin/T-9532G_001.yss on the test disc that runs GAME06 first).

## UPDATE: codec cracked (decoder + encoder working, tested in game)
Found with Yabause's SH-2 debugger (memory-write breakpoint on the article's VDP1 VRAM).
Game routines: driver 0x0604DBF8, shape decoder 0x0604D8F0, colour reader 0x0604D7D4,
count reader 0x0604D870, 64-slot LRU colour cache 0x0604D724/758/774.

Format (tools/xdtimg.py):
- Stream = [count: initial skip] then items until width*height pixels are covered.
- Item = colour token, then either a run or a "shape".
  - Colour token: byte >= 0x80 -> cache slot (b&0x7f)>>1, bit0 = mode flag; else 2-byte literal
    RGB555 (red high), inserted into the LRU cache. File bit0 (VDP blue LSB) is the mode flag,
    so blue's lowest bit is never stored.
  - Mode flag set: run = count, then count of pixels to skip.
  - Otherwise shape: first span, then per-row steps (start moves 0/±1/±2, span length changes),
    op 0x80 repeats the last step, op 0x0x/0x1x ends and gives the horizontal advance.
- count: <0x80 one byte; 0x80|hi,lo; 0xC0|b2,b1,b0.
- 0x8031 chunk = [8031 0002][u32 8][u32 len(stream padded)+4][stream][0x30-byte region trailer];
  0x8030 chunk = [8030 0002][u32 8][stream].
- Paragraph = 288x144. Correction patches (red ink) use the w x h of the header record with the
  same id (records at 0x18, 24 bytes: ptr, id, flag, kind, x, y, w, h, 0) and are drawn at x,y.
- DATATBL (first file of DATA.DPK) holds each file's size twice: entry id = 0x639 for S0639 etc.
  (file names are hex). Must be updated when a file changes size.

Verification: decoder output equals the VRAM capture 100%; all 33 files / 210 pictures decode to
exact chunk ends and re-encode losslessly (encoder output 1.87 MB vs 1.88 MB original).
In-game test: S0639 with an English title re-encoded, DATA.DPK rebuilt and moved to the end of the
disc -> output/proofread_english_test.png.

Tools:
- tools/xdtimg.py: decode(), encode(), replace_image().
- tools/articles.py export DATA_DIR OUT_DIR -> output/articles/S06xx_main.png, S06xx_pNNNN.png
- tools/articles.py rebuild DATA_DIR PNG_DIR OUT_DIR -> re-encodes edited PNGs into new XDTs.
Still to do for real English pages: draw the English articles (with typos) on the grid, red-ink
patches, move hit polygons (0x8001 chunks) / rects, add DATA.DPK rebuild to build.py.

## English articles (drawn and tested)

- `tools/draw_articles.py DATA_DIR articles_en/articles_en.py OUT_XDT_DIR PNG_DIR` draws every page as
  proportional English (Liberation Serif 11 px, one line per grid row, over the grid lines), using a blank
  grid row from S0641 to clear the Japanese. All 36 pages fit at 11 px (most use 6-9 of 10 rows).
- Correction patches: the typo is replaced by the fix in red with a red underline. A longer fix is squeezed
  to fit, and the typo gets a slot at least 0.8 times the fix's width. A deletion ("and Hanako", the stray
  "m") is struck through in red. The ink blots are drawn blots, and the A10 gap is a blank slot.
- The game moves a patch only if its width is even (odd widths draw sheared), so widths are rounded up.
- Hit areas: the 0x8001 polygon per typo is set to the word's rect, taking the whole 14 px grid row
  (min 16 px wide). The 0x472 polygon (the page outside the text) is retraced around the English text block.
- Polygon chunk layout: id at +20, 0006 at +22, bbox at +24, u32 count at +32, points from +36.
- `tools/articles_dpk.py` puts the XDTs into DATA.DPK, fixes DATATBL sizes and relocates it.
  `current/build_all.py` and `current/build_disc2.py` now run it when `output/articles_en_xdt/` holds XDTs.
  Disc 2's DATA.DPK is byte-identical to disc 1's.
- Tested in game (S0639): the English page shows, clicking "tournemant", "50 kg" and "they s" registers
  each typo, and the red corrections draw in place. The spoken comments are still the Japanese lines.
- Previews: `output/articles_en_png/contact_solved.png` (every page with all fixes), `*_main.png`, `typos.tsv`.
