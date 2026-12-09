# 09 – One-step build, new translation sheet, and the voiced-line discovery

## New translation sheet (supersedes script_unique.tsv / script_dump.tsv)
- `output/translation_sheet.tsv`: one row per unique Japanese line. Built straight from the string tables, so the line boundaries are exact; the old scan-based dump sometimes cut lines short.
  - 15,977 unique lines: 14,645 dialogue and 1,332 fixed (menus, choices, letters).
  - Columns: id, japanese, **english** (fill this in), speaker (English tab name), kind, max_bytes (fixed lines only: the English must fit in this many bytes, i.e. letters), occurrences, first_seen.
  - Voice ids and other code labels are excluded.
- `output/script_lines.tsv`: every occurrence (disc, file, line index, kind, speaker, bytes, japanese). The build uses it to apply one translation everywhere a line appears, on both discs.
- Name variables: write `#高見#` / `#公人#` (or `{SURNAME}` / `{NAME}`), and other variables like `#館林さん#` exactly as in the Japanese. The game substitutes them.
- Regenerate with `tools/sheet2.py`. It refuses to overwrite a sheet that already has English.

## One-step build (tools/build.py)
```
python3 build.py --disc 1 --orig <original track 1 .bin> --out <new .bin> [--sheet translation_sheet.tsv] [--xdelta out.xdelta]
```
1. Reads the original image; it is never written to.
2. Rebuilds each GAMExx.SZ with the English (moves lines, rewrites pointers, wraps, reuses repeated lines).
3. Redraws the name tabs.
4. Writes a new GAME1.DPK, copies the image, and relocates the DPK to the end of track 1.
5. Optionally writes an xdelta3 patch.
- It prints a size report per file and flags files over the 101,900-byte cap, plus fixed lines whose English is too long.
- Tested: the xdelta patch applies to the original and reproduces the built image exactly. The title menu shows "New Game" and the scene's player lines are English (output/build_test_*.png).
- Disc 2 needs its track 1 .bin in the container (only Disc 1 is here now).

## Discovery: voiced lines carry their own subtitle text
The teacher's and Shiori's lines stayed Japanese even though their script lines were replaced. Reason:
- Voiced lines use `c0 6a|6b e3 <speaker> <W> e4 f0 <voice offset>`.
  - The 24-bit value after f0 is a sector offset into NAUTS/PN_VOX1.PAC; e.g. 0x017e4e → LBA 103218 + 0x17e4e.
- Each voice clip starts with an "SX9"" header block that contains **the subtitle text in a different, compact encoding**, and the game shows that text, not the script's copy:
  - `81 xx` = kana, `9x xx` = kanji (e.g. 卒 = 92 8a, 業 = 91 41), `d0 02` = 、 , `d0 03` = 。 , `d5 5d` = …
  - Pages are separate blocks (length, speaker 0x1b, text).
- So about a third of dialogue references (6a/6b: about 5,400 voice clips per disc) must be translated **inside PN_VOX1.PAC / PN_VOX2.PAC**. Only the header sectors change; the audio does not.
- Player lines (6e) and menus come from the script files and already work.

## Next
1. Decode the voice-clip header format: block layout, the full character mapping (derive it automatically by aligning with the script's copy of each line), and how to write ASCII.
2. Add voice-header rewriting to build.py; PN_VOX1.PAC is patched in place on the copy.
3. Then the remaining open items from notes 07–08 (teacher-line mystery is now explained).

## Voiced lines: solved (Dec 8)
- The clip header subtitle format is decoded (tools/vox.py):
  - Entries of [u32 next][u32 start][u32 length][u32 speaker][text NUL, padded to 4], one entry per page.
  - Codes: 80 xx = ASCII, 81 xx = hiragana (xx-1), 82 xx = katakana, 90–9f xx = kanji ((hi-0x90)*255 + xx + 168). The 0x40 bit on the high byte is a flag.
  - Decoding sample clips reproduces the Japanese exactly.
- **English works:** 80 xx renders in the same proportional font. Verified in the emulator: the teacher's and Shiori's voiced lines show English, timed with the voice (output/build_voiced_test.png).
- build.py now finds the voice clip for every voiced line with English:
  - It rewraps the English into 3-line pages, spreads them over the clip's original time span, and rewrites the clip header on the copy.
  - Only header sectors change; the audio is untouched.
- Limits:
  - Subtitles must fit in the 2 KB clip header (about 1.9 KB of text at 2 bytes per letter, so roughly 900 letters per clip).
  - Name variables (#高見# etc.) in voiced lines are reported and not written yet. They're rare in voiced lines.

## Voice tooling fixes after the pilot scene (Dec 8, from note 10)
1. **Voice text in the sheet.**
   - translation_sheet.tsv has new columns `voice_text` (the clip's decoded subtitle, pages joined by " / ", several clips joined by " + ") and `voice_note`.
   - The note marks lines whose clip also speaks the next line(s), and follow-on lines "spoken inside the clip of: …".
   - Disc 1 clips only, until the Disc 2 image is staged.
2. **New output/voice_sheet.tsv**: one row per unique clip subtitle (4,743).
   - Columns: id, voice_text, english, speaker, clips, script_text, first_seen.
   - **Voiced lines should be translated here**, from what actually shows and is spoken.
   - The build matches each clip by its own decoded text, so one script line driving two clips gets separate English (GAME05 line 11).
3. **Follow-on lines** (`e4 00 01 00 01`) are attached to the preceding clip (tools/voicemap.py, which matches the pilot's list exactly).
   - Fallback when a clip has no voice-sheet English: the head line's English plus its follow-on lines' English, in order.
4. **Page breaks** (vox.paginate, used for both voice subtitles and script lines):
   - Up to 3 lines a page, breaking at sentence ends.
   - A sentence longer than a page is split at the most balanced clause break (comma, semicolon, "...", "--").
   - `||` forces a page break; `|` inside a page is kept as the author's line break.
   - Script lines get the same pages by padding short pages with empty lines (verified to render cleanly).
   - Verified in the emulator on the pilot build: output/pilot_pages_fixed.png.
- About 30 clip pointers don't land on an "SX9" header (mostly in other scenes). They're reported and skipped; to investigate.
