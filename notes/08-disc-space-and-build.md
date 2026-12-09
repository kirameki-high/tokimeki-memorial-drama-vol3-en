# 08 – Disc space, file size limits, and how a build is made

## Moving the script archive (works)
- The game finds its files through the disc's ISO9660 directory, not a hard-coded table.
- Test: GAME1.DPK was copied to new sectors appended after the end of the data track, the directory record and the volume size were updated, and the old sectors were zeroed. The game booted and played the scene normally.
- tools/relocate.py: `relocate(img, 'NAUTS/GAME1.DPK', new_dpk_bytes)`.
  - Appends proper MODE1 sectors (header, EDC/ECC) and updates the directory record and the PVD volume size.
  - Optionally blanks the old copy.
  - Track 2 (audio) is a separate file in the cue, so growing track 1 is fine for emulators and ODEs.
- tools/dpk.py: `read()` / `write()` for DIRF archives.
  - Rebuilding GAME1.DPK from its parts is byte-identical to the original.
  - `write()` recomputes every CRC.

## How big a script file can be
| GAMExx.SZ size | String table | Result |
|---|---|---|
| 89 KB | 61.6 KB | works |
| 93 KB | 65.4 KB | works |
| 94 KB | 66.4 KB (table-size field wraps past 16 bits) | works |
| 102 KB | 74.4 KB | works |
| 105.5 KB | 78.0 KB | hangs on a black screen when the scene loads |
| 107 KB, 112 KB | | hang |

- **Working limit: keep every GAMExx.SZ at or under 101,900 bytes** (the largest size proven).
  - The real ceiling is somewhere between 101.9 and 105.5 KB, probably a RAM buffer.
- Line positions are 16-bit counts of 2-byte steps, so they can address 128 KB. They are not the limit.
- The header's 16-bit table-size field overflows above 64 KB. The test still ran, but the field probably locates the 4-byte trailer (a number that rises per file, maybe a "line already read" base).
  - Plan: when the table passes 64 KB, the builder will also place a copy of the trailer where the wrapped size points. Not yet implemented.

## Headroom per file (English bytes allowed ÷ Japanese text bytes, under the 101,900-byte cap)
- Tightest: GAME0A ≈ 1.34×, then GAME12, GAME11, GAME0F, GAME03, GAME07 and GAME02 (about 1.35–1.5×).
- Sample translations so far run 1.3–1.8× the Japanese byte count, including wrap breaks.
- So about 6–8 of the largest files may need help:
  - Reuse identical English lines inside a file (one copy, many pointers).
  - Empty out debug-only strings (警告:… "warning" messages).
  - Keep translations concise in those scenes.
- The builder should report each file's size against the cap on every build.

## Discs 1 and 2
Both discs carry the same 60 script files with near-identical text, but only 10 files are byte-identical; the code differs. Translate once per unique Japanese line and apply it to both discs by matching the text.

## Build steps (current)
1. For each GAMExx.SZ: `reinsert.rebuild(sz, {line_index: english})`. This moves lines, rewrites pointers and wraps text.
2. Redraw NAMEIDn.DAT / CHNGIDn.DAT with `nametabs.py`.
3. `dpk.write()` the new GAME1.DPK / GAME2.DPK.
4. Copy the original bin, then `relocate()` the new DPK to the end of track 1.
5. Make an xdelta patch against the original bin for distribution.

## Still open
- A translation sheet → build script that ties these steps together, and reports file sizes.
- The trailer copy for tables over 64 KB.
- Choices, letters and menus (other commands): they need decoding to move freely.
- The teacher's first line comes from another source (not yet found).
- Other graphics (title screen, menus) are not yet surveyed.
