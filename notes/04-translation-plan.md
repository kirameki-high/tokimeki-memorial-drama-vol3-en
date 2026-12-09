# Tabidachi no Uta: translation plan (Dec 7, 2026)

## Where we are
- Disc layout, DIRF archives, font and text encoding are all decoded (notes 02 and 03).
- `output/script_dump.tsv`: 58,752 script lines from both discs (disc, file, offset, byte length, Japanese).
- `output/script_unique.tsv`: the same de-duplicated to **15,433 unique lines, about 325,000 Japanese
  characters**, with an empty `english` column ready for translation.

## Inline codes (worked out today)
| Code | Meaning |
|---|---|
| `7Fxx` / `7Exx` / `6Axx`-`70xx` | Hiragana / katakana / kanji+symbols from the 12x12 font |
| same with bit 14 or bit 13 clear (`2Axx`-`3Fxx`, `4Axx`-`5Fxx`) | Same character with a display flag (e.g. `50F7` = （ opening a narration line, `30FD` = 。) |
| `80xx`, `40xx` | ASCII character from the **proportional font**, char = 0x100 - xx (`40C1` ?, `40DF` !, `80CF` 1) |
| single byte `82`-`E0` | Half-width ASCII, same formula (`CD` = 3, `CF D0 CA` = 106) |
| `80DD` (#) | Brackets the player's name: `#高見##公人#` = family name + given name (default 高見公人) |
| `2BA3` | Line break inside a text box (`{n}` in the dump) |

Narration and inner thoughts are lines wrapped in （ ）. The script also contains PlayStation button
text (L1/R1), so the Saturn and PS1 versions share one script.

Still unknown: which bytecode opcode starts a string and who is speaking. That has to be decoded
before translation, because the translator needs the speaker for each line.

## The workflow advice, checked against our findings
| Advice | Verdict | Notes for this game |
|---|---|---|
| Glossary and style guide first | **Agree** | Names (藤崎詩織, 虹野沙希, 館林見晴...), places (きらめき高校, 伝説の樹), club names, the proofreading mini-game, and each girl's speech style. The player name `#...#` must stay a variable. |
| Translate scene by scene with context | **Agree, needs work first** | Each GAMExx.SZ is roughly one scene file. Before translating we need the speaker per line from the bytecode; voice-clip IDs may also give it. |
| Human review | **Agree** | Plan a fluent reviewer pass per scene; publish credits honestly (AI-assisted) to avoid backlash. |
| Line-length checks in an emulator | **Agree, and it is the biggest technical risk** | See "Reinsertion" below. Build a text-box preview tool first, then test in an emulator early with one scene. |
| Menus and in-image text | **Agree** | Title (NTITLE.RGB), disc-change screens (DSKCHG*.PAK), cards (CRDxx.TIM), credits (ROLLA/B.PAK), mini-game instructions. Many menu strings are already in the script files as text, which helps. |
| Voice acting: subtitle timing | **Partly disagree** | This is not a movie with subtitles: every voiced line is already shown in the text box. We only replace the box text; no timing work, except possibly the opening movie (TKOPEN.AVI) if it has a vocal song. |
| Release as xdelta patch, never disc images | **Agree** | Ship an xdelta (or similar) patch per disc track, plus a checksum of the expected Japanese image. |

### Gaps the advice did not cover
1. **English font.** The game already has a 96-character proportional (variable-width) ASCII font and
   text codes that draw from it (`80xx` and single bytes). If the engine handles a whole line in that
   font, English needs no new font routine, which would save the hardest part of a Saturn translation.
   This needs a test with one patched line.
2. **Script reinsertion.** English is longer than Japanese. Strings sit inside script bytecode, so
   longer text shifts every later address. We need to find the jump/offset format in the bytecode and
   rewrite it, then repack GAME1.DPK/GAME2.DPK and rebuild the disc (file sizes and LBAs change).
3. **Speaker tagging** (above) and voice-clip mapping, which also helps the reviewer.
4. **Line-break and box limits.** The box fits about 20 full-width characters per line today; with the
   proportional font that is roughly 40-45 Latin characters. Exact limits need measuring in the emulator.
5. **Name entry.** The player can type a name in kana; English needs a Latin name-entry screen.
6. **Size of the job.** About 325,000 Japanese characters is roughly 200,000+ English words. A glossary,
   batch workflow and review tracking (spreadsheet) are essential.

## Proposed order of work
1. **Bytecode**: decode string opcodes, speakers and jump offsets in GAMExx.SZ (needed for 2, 3, 4).
2. **Proof of concept**: replace one line with English using the proportional font, rebuild Disc 1,
   boot it in an emulator (Mednafen or Kronos) and screenshot it. This settles the font question early.
3. **Tools**: extractor with speaker column, reinserter, DPK repacker, disc rebuilder, xdelta builder,
   text-box preview that flags overflow.
4. **Glossary and style guide**, then a pilot translation of one scene with review.
5. Full translation in batches, review, emulator playtest.
6. Graphics and menus, name entry, credits.
7. Patch release.
