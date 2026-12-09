# Tabidachi no Uta (Saturn): initial findings

## What was uploaded
- Disc 1 and Disc 2 `.cue` sheets, plus each disc's **Track 2** `.bin` only.
- Both cue sheets list two tracks: Track 1 (MODE1/2352, the **data track**) and Track 2 (AUDIO).
- Inspected Track 2 bytes: 16-bit stereo PCM audio (no strings, no ISO9660 header).
  Disc 1 Track 2 is 6.4 MB (~36 s of audio); Disc 2 Track 2 is 5.3 MB (~30 s).
- **The Track 1 files (filesystem, executable, script, font, graphics) are missing.** Nothing can be
  analyzed for translation until they are uploaded.

## Existing community work (as of Dec 2026)
- No translation patch or project found for Drama Series Vol. 3 (Saturn or PS1).
- Related work: Tokimeki Memorial: Forever With You (Saturn) in progress, patch by hitomi2500
  (segasaturnshiro.com translations list); SNES Tokimeki Memorial translated by Translated.Games;
  a Saturn dating sim (Sentimental Graffiti) translation write-up on dev.to describes a very similar
  workflow (Shift-JIS script in bytecode, headerless font, half-width cursor patch, disc rebuild).
- The game also had a PS1 release (SLPM-86224, PSone Books SLPM-87304); scripts are likely shared,
  which could help cross-reference.

## Plan once Track 1 is available
1. Convert Track 1 (2352-byte sectors) to a 2048-byte ISO and list the ISO9660 filesystem.
2. Identify the script containers: scan for Shift-JIS runs, check for compression (LZ variants
   common in Konami titles), and locate the main executable (0.BIN / 1ST_READ.BIN).
3. Locate the font (likely a 16x16 Kanji bitmap) and the text-render routine in the SH-2 executable.
4. Build an extract -> translation spreadsheet -> reinsert pipeline, with pointer fix-ups.
5. Font/VWF work: replace full-width glyph advance with half-width or a variable-width font so
   English fits the boxes.
6. Graphics with baked-in Japanese text (titles, menus) are edited separately.
7. Rebuild the disc image and test in an emulator (e.g. Mednafen/Yabause/Kronos).
