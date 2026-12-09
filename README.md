# Tokimeki Memorial Drama Series Vol. 3: Tabidachi no Uta — English Translation

An English fan translation patch for **Tokimeki Memorial Drama Series Vol. 3: Tabidachi no Uta**
(ときめきメモリアル ドラマシリーズ Vol.3 旅立ちの詩, Konami, Sega Saturn, 2 discs).

**Version 0.5 (beta).** All script text is translated. Some things are not done yet, and the game
has not been played through from start to finish (see [Known issues](#known-issues)).

This repository holds only the patches, the translation and the tools. It holds no game data.
You need your own copies of both original discs.

## What's translated
- All dialogue and narration on both discs, including the voiced lines' subtitles and the disc 2 clips.
- The school newspaper proofreading minigame: articles, typos and corrections.
- Graphics: the Konami credit card, the title subtitle ("~ Song of Departure ~"), the cast cards,
  the name-entry tabs (Kanji / ABC / Kana / Sym / Spc) and the marathon HUD.
- Name entry: an ABC page with full-width A–Z, a–z and 0–9.

## Patching

### What you need
- The **Japanese** release of both discs, as a BIN/CUE dump (Redump-style: one `.cue`, a Track 1 `.bin`
  for data and a Track 2 `.bin` for audio).
- The two patches from the [v0.5 release](../../releases/tag/v0.5):
  `Tabidachi_no_Uta_EN_Disc1.xdelta` and `Tabidachi_no_Uta_EN_Disc2.xdelta`.
- [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) (Windows / macOS / Linux, with a GUI)
  or `xdelta3` on the command line.

### Check your discs first
Each patch applies to the **Track 1 (data) .bin** only. Check that your Track 1 files match:

| File | Size (bytes) | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| Disc 1, Track 1 (original) | 656,132,736 | `08A28811` | `12e3df6bbec3bde22714e14a20d0bb02` | `5cfad446802a926cc8cccb74c422128c43d62dee` |
| Disc 2, Track 1 (original) | 655,838,736 | `DE2E790A` | `688afb6901b1960fe85aa18151592e1b` | `c9d78e8f80ca45708098f6b552794c4986720d10` |

If a checksum doesn't match, the patch will fail or produce a broken image. The full list, including the
patched files and the patches, is in [checksums.txt](checksums.txt).

### Delta Patcher
1. Open Delta Patcher.
2. **Original file:** Disc 1's `(Track 1).bin`. **XDelta patch:** `Tabidachi_no_Uta_EN_Disc1.xdelta`.
3. Click **Apply patch**. Patch a copy, or untick backup only if you have kept your original elsewhere.
4. Do the same for Disc 2 with `Tabidachi_no_Uta_EN_Disc2.xdelta`.

### xdelta3
```sh
xdelta3 -d -s "Disc 1 (Track 1).bin" Tabidachi_no_Uta_EN_Disc1.xdelta "Disc 1 (Track 1) EN.bin"
xdelta3 -d -s "Disc 2 (Track 1).bin" Tabidachi_no_Uta_EN_Disc2.xdelta "Disc 2 (Track 1) EN.bin"
```

### After patching
- **Keep the `.cue` and the Track 2 (audio) `.bin` as they are.** If the patched Track 1 has a new file
  name, edit the `FILE "..."` line for Track 1 in the `.cue` to match.
- The patched Track 1 is about 66 MB bigger than the original. That's expected: the English script
  archive is added after the end of the data track.
- Patched Track 1 checksums: Disc 1 CRC32 `313BAFF0`, Disc 2 CRC32 `CF6F9CD5`.
- Load the `.cue` in your emulator (Mednafen, Kronos, Yaba Sanshiro, SSF…) or copy it to an ODE.

### Playing
- On the name-entry screen, switch to the **ABC** tab to type in English.
- Disc 2 continues from a Disc 1 save.

## Known issues
- **The date card is still in Japanese** (for example `2月13日(土) 自室`, "Sat. Feb 13, My room").
  Its graphic source has not been found yet.
- **Names are limited to 3 letters.** The game stores each name in a few full-width characters, and the
  code that draws the name has not been found yet, so longer names can't be supported in this version.
- **No full play-test yet.** The opening days and the first two proofreading articles were tested in an
  emulator, and Disc 2 boots to the English title screen. The rest of the game has not been played
  through. Report anything odd: untranslated text, cut-off lines, hangs or crashes.
- Still in Japanese: the disc-change screens and the staff roll (compressed `.PAK` graphics not yet
  decoded), and two short name strings (`藤崎` in GAME01 #112 and GAME23 #17).
- The cast cards in the ending have not been checked in game.

## Repository layout
| Path | What it is |
|---|---|
| `current/` | The build scripts (`build_all.py` for Disc 1, `build_disc2.py` for Disc 2) and the latest translation and voice sheets. |
| `pilot/`, `batch1/`–`batch5/` | The English script, one Python module per script file (`EN = {line_index: text}`), in the order it was translated. |
| `articles_en/` | The proofreading-minigame articles in English. |
| `tools/` | Disc, archive, script and graphics tools: ISO9660 and sector I/O, DPK archives, the GAMExx.SZ script format, text reinsertion and wrapping, font/glyph encoding, graphics patching, a small SH-2 disassembler. |
| `output/` | The script dump (`script_lines.tsv`), the glyph table and the sheets the build reads. |
| `notes/` | Research notes: disc layout, text encoding, bytecode, reinsertion, disc space, glossary and style guide. |

### Building the patches yourself
The scripts were written for one working machine and still contain absolute paths (`/root/tm/…`,
`/mnt/project-files/…`, `/home/user/tm/scripts`). Adjust those, extract your own discs, then:

```sh
python current/build_all.py   "Disc 1 (Track 1).bin" "Disc 1 (Track 1) EN.bin"
python current/build_disc2.py "Disc 2 (Track 1).bin" "Disc 2 (Track 1) EN.bin"
xdelta3 -e -9 -s "Disc 1 (Track 1).bin" "Disc 1 (Track 1) EN.bin" Tabidachi_no_Uta_EN_Disc1.xdelta
xdelta3 -e -9 -s "Disc 2 (Track 1).bin" "Disc 2 (Track 1) EN.bin" Tabidachi_no_Uta_EN_Disc2.xdelta
```
See `notes/08-disc-space-and-build.md` and `notes/09-build-script-and-voiced-lines.md` for how a build works.

## Credits
- **Project lead, translation direction and editing:** Craig (kirameki-high)
- **Translation, hacking and tools:** made with Claude (Anthropic)
- **Original game:** © Konami. *Tokimeki Memorial* is a trademark of Konami.

This is an unofficial fan project, not affiliated with or endorsed by Konami. It contains no game data.
Please buy the original game.
