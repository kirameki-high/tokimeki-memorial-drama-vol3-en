Notes and tools for the Tabidachi no Uta translation.

- `translating.md`: how to edit the translation, rebuild the discs and make a release, plus the style guide and character glossary. **Translators: start here.**
- `longer-names.md`: how player names were raised from 3 to 8 Latin letters, written so the same fix can be carried to the other Drama Series games (code in `../tools/names/`).
- `game-internals.md`: everything known about the discs, archives, font, text encoding, script bytecode, voice clips, the proofreading minigame and the graphics.

Tools (`../tools/`, pure Python plus numpy and Pillow):

| Tool | What it does |
|---|---|
| `build_disc.py <original.bin> <English.bin> [--tl DIR]` | Builds one English Track 1 from an original one; `../patch.py` runs it for every disc it finds |
| `extract_script.py <disc1.bin> [<disc2.bin>] [-o work]` | Dumps every script line and voice-clip subtitle into empty translation sheets |
| `make_xdelta.py <orig> <English> ...` | xdelta patches and `checksums.txt` for a release (needs `xdelta3`) |
| `iso.py`, `cdsector.py` | ISO 9660 listing, sector reads, writes with EDC/ECC (MODE1/2352 images) |
| `relocate.py` | Moves a file to the end of the data track and repoints the directory record |
| `dpk.py`, `dpkpatch.py` | DIRF `.DPK` archives: read/write, and in-place replacement on a disc image |
| `sz.py` | The `GAMExx.SZ` script container (bytecode + string table) |
| `textcodec.py`, `jpenc.py`, `glyph_table.tsv` | Game text codes ↔ characters (the 1,909-glyph font table) |
| `reinsert.py`, `wrap.py` | Rebuild a script file with English lines: repointing, packing, word wrap and pages |
| `voicemap.py`, `vox.py` | Which script lines own which voice clips; the subtitle text inside `PN_VOXn.PAC` clips |
| `nametabs.py` | Redraws the speaker name tabs (`NAMEIDn.DAT` / `CHNGIDn.DAT`) |
| `xdtimg.py`, `articles.py`, `draw_articles.py`, `articles_dpk.py` | The proofreading minigame: XDT image codec, page records, drawing the English pages, rebuilding `DATA.DPK` |
| `datecards.py` | English date/place cards: redraws the small date pictures in the scene files of DATA.DPK (run by the build) |
| `titlecards.py` | The "Winter, 1999" and "The End" cards (run by the build) |
| `pak16.py`, `diskchange.py` | The disc-change screens in PAK.DPK: picture codec, and drawing them in English (run by the build; `--preview DIR image.bin` writes PNGs) |
| `movie_logo.py`, `movie/` | The English series logo in the opening movie: drawing, TrueMotion 1 encoder (C, needs `gcc`), AVI rebuild (run by the build) |
| `gfx_en.py` | English graphics: credits, title subtitle and version stamp (from `VERSION`), cast cards, name-entry tabs and letters, marathon HUD (`--preview DIR image.bin` writes PNGs) |
| `rollpak.py`, `roll_en.py` | The staff roll after the ending (`ROLLA.PAK` / `ROLLB.PAK` in IMAGES.DPK): row codec, and drawing `../translations/staff_roll.py` into new PAKs (run by the build; `--preview DIR PAK_FOLDER` writes PNGs) |
| `sh2dis.py` | A small SH-2 disassembler used for research |
| `fonts/` | Liberation and DejaVu fonts (free licences, see the LICENSE files) used to draw the English graphics, bundled so every build is identical |
