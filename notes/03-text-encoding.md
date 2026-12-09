# Tabidachi no Uta: font and text encoding (cracked)

## Font: FONT.DPK/KPRFONT.MDB
- Header: u32 0x188 (end of a 96-entry proportional-font table), u32 0x983 (its data size).
- Main font starts at file offset **0x980**: **1,909 glyphs, 12x12 pixels, 2 bits per pixel** (4 shades),
  36 bytes per glyph, row-major, MSB first.
- Order: hiragana ぁ..ん (0-82), katakana ァ..ヶ (83-168), then symbols and kanji (169+).
- Kanji are in a custom order (roughly first-appearance), not JIS order.

## Text encoding in GAMExx.SZ
16-bit big-endian codes mixed into the script bytecode.
- `7Fxx` hiragana: glyph = 0xFF - xx
- `7Exx` katakana: glyph = 83 + (0xFF - xx)
- `6Axx`..`70xx` kanji/symbols: glyph = 169 + (0x70FF - code) - (0x70 - high byte)
  (each "row" holds 255 codes, xx = 01..FF)
- Punctuation in a separate range (from context): `30FE` 、 `30FD` 。 `30FA` ー `3FDD` っ, `30F6` probably …
- `2BA3` line break / end of line,
  `80DD` brackets furigana on names (e.g. {80dd}高見{80dd}{80dd}公人{80dd}).

Verified by rendering the opening of GAME05.SZ with the game's own font:
「卒業を目前に控え みんなそれぞれに胸に思うこともあると思う そこでだ 卒業する前に
俺の名前は高見公人 きらめき高校3年生だ 長く辛かった大学受験もなんとか無事に終え
あとは卒業式を待つばかりののんびりとした毎日を送っている」

## Character table
Kana are exact. Kanji were matched automatically against reference Japanese fonts
(output/glyph_table_ocr_draft.tsv): roughly 80% right; the wrong ones are usually look-alikes
(卒薫 for 卒業, 億 for 俺). A review pass using sentence context is the next step.

## Draft dump
output/script_dump_draft.tsv: every text run found in both discs' GAMExx.SZ (75,622 runs, about 18,000 unique;
some are duplicated across discs or are noise). Columns: file, offset, Japanese, low-confidence kanji.

## Update: character table reviewed (Dec 7)
- Bug fix: glyphs start at **0x983**, not 0x980 (each glyph was shifted down a row before).
- Codes `2Axx`-`3Fxx` are the same characters as `6Axx`-`7Fxx` with bit 14 cleared (a per-character
  flag, maybe a typing pause). So 30FE = 、 30FD = 。 30FA = ー 3FDD = っ, and so on.
- output/glyph_table.tsv: all 1,909 glyphs -> characters. 1,434 glyphs are used by the script;
  1,405 of them were checked by hand against sentence context (98.8% of all character uses).
  Status column: kana / reviewed / auto / unused.
- output/script_dump.tsv: 65,298 text runs from both discs (disc, file, offset, byte length, Japanese).
  `{n}` = line break (2BA3). The two discs share many of the same files, so a lot of lines appear twice.
- Known gaps: some lines are split where a non-text code sits in the middle (likely player-name or place
  variables, or the furigana marker 80DD); about 30 rare glyphs are still guesses; the proofreading
  mini-game deliberately uses wrong kanji, so odd characters there are intended.
- Tools: tools/ocr4.py (visual candidates), lm_fix.py (context re-ranking with SudachiPy),
  sheet.py / ctx.py / fix.py (review helpers), dump2.py (extractor), manual_fixes.tsv.
