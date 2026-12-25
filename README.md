# Tokimeki Memorial Drama Series Vol. 3: Tabidachi no Uta — Sega Saturn English patch

Patches the Japanese Sega Saturn version of *Tokimeki Memorial Drama Series Vol. 3: Tabidachi no Uta*
(ときめきメモリアル ドラマシリーズ Vol.3 旅立ちの詩, Konami, 1999, two discs) into English. The game's own
engine draws the English: the patch rewrites every scene's text, the subtitles of the voiced lines, the
speaker name tabs and the proofreading minigame's newspaper articles, and translates the date cards, title,
cast cards, staff roll, name entry, marathon and disc-change screens.

**Version 0.7.4 (beta).** The whole script is translated, but the game hasn't been played through from start
to finish yet: see [Known issues](#known-issues). The translation was made with Claude (Anthropic), scene
by scene, following a glossary and style guide, and edited by Craig. Corrections are very welcome: see
[Helping improve the translation](#helping-improve-the-translation).

The tools were written with Claude.

## Screenshots

<table>
  <tr>
    <td align="center" width="33%"><img src="docs/screenshots/title-screen.png" alt="Title screen: the Japanese logo with &quot;Song of Departure&quot; under it" width="270"><br>Title screen</td>
    <td align="center" width="33%"><img src="docs/screenshots/opening-movie-logo.png" alt="Series logo in English: Tokimeki Memorial Drama Series" width="270"><br>Series logo in the opening movie</td>
    <td align="center" width="33%"><img src="docs/screenshots/name-entry.png" alt="Name entry screen with Kimihito Takami typed on the ABC tab" width="270"><br>Name entry, with up to 8 letters per name</td>
  </tr>
  <tr>
    <td align="center" width="33%"><img src="docs/screenshots/dialogue-yoshio.png" alt="Yoshio says: I nominate this guy! He's super into this kind of thing." width="270"><br>Yoshio</td>
    <td align="center" width="33%"><img src="docs/screenshots/dialogue-shiori.png" alt="Shiori says: I'll do my very best. I look forward to working with everyone." width="270"><br>Shiori</td>
    <td align="center" width="33%"><img src="docs/screenshots/dialogue-goodbye.png" alt="Shiori says: Goodbye... Yoshio-kun's always so full of energy." width="270"><br>Shiori after class</td>
  </tr>
  <tr>
    <td align="center" width="33%"><img src="docs/screenshots/dialogue-classroom.png" alt="Shiori says: Oh, I see. I never knew you were interested in making anthologies, though." width="270"><br>Shiori and Yoshio</td>
    <td align="center" width="33%"><img src="docs/screenshots/dialogue-memories.png" alt="Shiori says: But I'm sure it'll be fun. We can look back on all kinds of memories, too." width="270"><br>The anthology committee</td>
    <td align="center" width="33%"><img src="docs/screenshots/marathon-training.png" alt="Marathon minigame: Which training will you do?" width="270"><br>Marathon minigame</td>
  </tr>
</table>

Screenshots taken from v0.7.4 in an emulator. Game images © Konami.

## Disclaimer

This is an unofficial fan project, not affiliated with, endorsed by or sponsored by Konami.
*Tokimeki Memorial* and all related names, characters and artwork are trademarks and copyrights of
Konami Digital Entertainment.

This repository contains no disc images, BIOS files or game files: you need your own copy of the game.
The translation files carry the Japanese text next to the English, for translators to work from. The
patcher only writes a new copy of your disc images and never changes the originals. Don't distribute
patched images.

## Which discs you need

*Tabidachi no Uta* for Sega Saturn, Japan (T-9532G), both discs, as BIN/CUE images: one `.cue` per disc,
with Track 1 (data) and Track 2 (audio) as separate `.bin` files. The usual names are:

```text
Tokimeki Memorial Drama Series Vol. 3 - Tabidachi no Uta (Japan) (Disc 1).cue
Tokimeki Memorial Drama Series Vol. 3 - Tabidachi no Uta (Japan) (Disc 1) (Track 1).bin
Tokimeki Memorial Drama Series Vol. 3 - Tabidachi no Uta (Japan) (Disc 1) (Track 2).bin
...the same for Disc 2
```

Only Track 1 changes. Its checksums:

| Original Track 1 | Size (bytes) | CRC32 | MD5 |
|---|---|---|---|
| Disc 1 | 656,132,736 | `08A28811` | `12e3df6bbec3bde22714e14a20d0bb02` |
| Disc 2 | 655,838,736 | `DE2E790A` | `688afb6901b1960fe85aa18151592e1b` |

## Quick install: xdelta patches

The easiest way, with no Python and no terminal.

1. **Download the patches** from the
   [Releases](https://github.com/kirameki-high/tokimeki-memorial-drama-vol3-en/releases) page:
   `Tabidachi_no_Uta_EN_v0.7.4_Disc1.xdelta` and `Tabidachi_no_Uta_EN_v0.7.4_Disc2.xdelta`.
2. **Check your discs.** The CRC32 of each disc's `(Track 1).bin` must match the table above (on Windows,
   7-Zip shows it: right-click the file → *7-Zip → CRC SHA → CRC-32*). If it doesn't, use the Python
   patcher below instead.
3. **Apply each patch to its disc's `(Track 1).bin`** with any xdelta tool:
   - [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) on Windows, macOS or Linux;
   - or xdelta3 on the command line:
     `xdelta3 -d -s "original (Track 1).bin" "Tabidachi_no_Uta_EN_v0.7.4_Disc1.xdelta" "English (Track 1).bin"`.
4. **Keep the file names.** Put each patched Track 1 in a new folder under **the same name as the
   original**, and copy the original `.cue` and `(Track 2).bin` next to it: the `.cue` then works as it is.

The patched Track 1 is about 67 MB bigger than the original; that's expected (the English script is added
after the end of the data track). Patched Track 1 CRC32: Disc 1 `FB627379`, Disc 2 `A1DCACB4`.
Full checksums are in [checksums.txt](checksums.txt).

## How to patch the game with Python

For translators, for testing changes to `translations/`, or if your discs don't match the checksums.

1. **Install Python 3.10 or newer** ([python.org](https://www.python.org/downloads/); on Windows tick
   **"Add python.exe to PATH"** in the installer).
2. **Download this project:** on GitHub, **Code → Download ZIP**, and unzip it anywhere (or `git clone` it).
3. **Open a terminal in the project folder** (the one with this README).
4. **Install the packages the patcher uses** (once):

   ```bash
   python -m pip install -r requirements.txt
   ```

   The logo in the opening movie also needs a C compiler on the PATH as `gcc` (on macOS, the Xcode command line
   tools). Without one the patcher still works and leaves that logo in Japanese.

   On Windows you can use `py` wherever this README says `python`; on macOS and Linux, `python3`.
5. **Run the patcher on the folder that holds your discs:**

   ```bash
   python patch.py "path/to/your/Tabidachi no Uta folder"
   ```

   You can also give `.cue` files, to patch one disc. Each disc takes a few minutes.
6. **Wait for `Done`.** Each English disc goes into a new folder next to the original, named after the disc
   with ` [English]` added, holding the `.cue`, the new Track 1 and a copy of Track 2.

| Option | What it does |
|---|---|
| `-o FOLDER` | Write the English discs to `FOLDER` |
| `-f` | Replace English discs that are already there (re-patching after an update) |
| `--tl DIR` | Use other translation files than `translations/` |

The patcher builds the version in [`VERSION`](VERSION), which can be ahead of the latest release. For exactly
the v0.7.4 release, use its xdelta patches, or run the patcher from the `v0.7.4` tag.

## Playing

- Load the English `.cue` in your emulator (Mednafen/Beetle Saturn, Kronos, Yaba Sanshiro, SSF…) or copy
  the disc to an optical drive emulator. The patch was tested in Yabause.
- **Name entry:** switch to the **ABC** tab to type in English (up to 8 letters for each name).
  Enter the first name, press OK!, then the last name.
- Disc 2 continues from a Disc 1 save.

## Known issues

These apply to v0.7.4, the current release.

- **No full play-test yet.** Disc 1 is being played through; Disc 2 hasn't been played from start to finish. An
  8-letter name entered on Disc 1 shows correctly on Disc 2, but continuing the story on Disc 2 from a Disc 1 save
  hasn't been tested. Keep a separate save before you change discs.
- The staff roll, the cast cards and "The End" card in the ending haven't been checked in game.
- 24 staff names in the credits couldn't be confirmed and use the usual reading of the kanji (`NAMES_TO_CHECK` in
  `translations/staff_roll.py`).
- The developers' test menus are partly in Japanese. You shouldn't see them in normal play.

### Fixed since v0.6

- All 90 date and place cards in English on both discs ("Sat, Feb 13 / My Room", "Central Park", "After School").
- The staff roll in English for both endings, with the name readings checked against published credits.
- Name entry asks for the first name first, and the tab buttons have larger labels. The decline button says "NO!".
- The translation version is shown on the title screen, so you can tell builds apart.
- The series logo in the opening movie: "Tokimeki Memorial / Drama Series" (a new TrueMotion 1 encoder in `tools/movie`).
- All six disc-change screens ("Please insert DISC 2"). The one shown when a new game is started from Disc 2 has been
  seen in game, and one other was checked by showing it on the start menu.
- The `1999年 冬` card at the start of a new game is "Winter, 1999", and the closing `終` card is "The End"
  (the closing one hasn't been seen in game yet).
- The backup-memory messages (memory full, erase all data, and so on) are in English, on the title, menu and main programs.
- Five short option labels that had no room for English: `藤崎` ("Fujisaki") in GAME01 #112 and GAME23 #17, and the
  three speed settings in GAME37. The labels around them read like the developers' test menus, so you may never see them.
- Nine voiced lines that only play on Disc 2 (the marathon and sports center scenes) had kept their Japanese subtitles.

## Helping improve the translation

Everything a translator edits is in [`translations/`](translations/): `script.tsv` (all story text, one row per
unique Japanese line), `voice.tsv` (voiced-line subtitles), `names.tsv` (speaker tabs), `articles.py` (the
proofreading minigame), `minigames.tsv` and `system.tsv` (messages inside the programs) and `staff_roll.py` (the staff roll). Edit the `english` column in a spreadsheet or text editor, rebuild with `patch.py`,
and play. [docs/translating.md](docs/translating.md) explains the columns, the formatting rules, the style
guide and how to start a fresh translation (for example a human one) from empty sheets.

Report problems (untranslated text, cut-off lines, hangs) with the disc, the scene and a screenshot if you can.

## Repository layout

| Path | What it is |
|---|---|
| `patch.py` | Builds English discs from your originals |
| `translations/` | The translation: Japanese and English side by side |
| `tools/` | Disc, archive, script, voice-clip and graphics tools that the patcher uses, plus `extract_script.py` and `make_xdelta.py` |
| `docs/` | [Translating](docs/translating.md) and [game internals](docs/game-internals.md) |
| `checksums.txt` | Checksums of the original, patched and patch files for v0.7.4 |

## Credits

- **Project lead, translation direction and editing:** Craig
- **Translation and tools:** Claude (Anthropic)
- **Fonts for the English graphics:** Liberation (Red Hat, SIL OFL 1.1) and DejaVu
- **Original game:** Konami
