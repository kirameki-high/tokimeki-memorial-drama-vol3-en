# 10 – Pilot scene: opening homeroom (Dec 8)

## What was done
- Translated GAME05.SZ (Disc 1) lines 1–91, the opening scene (homeroom, Yoshio, Shiori): 89 lines.
  - English: `pilot/pilot_en.py` (line index → English). Sheet copy with those rows filled: `pilot/translation_sheet_pilot.tsv`.
  - The master `output/translation_sheet.tsv` is untouched.
- Built with `pilot/pilot_build.py ORIG.bin OUT.bin` (fills the sheet copy, runs tools/build.py, then applies per-clip voice overrides).
  - GAME05.SZ 72,184 → 73,587 bytes (cap 101,900). 83 voice clips rewritten, 0 failed.
- Played through in Yabause: every page of the scene shows English, including voiced teacher/Yoshio/Shiori lines. Review page with screenshots: https://claude.ai/artifact/GQa2xc5JfipN1imqXJS5Xj

## Findings for the tooling side
1. **Voice subtitles differ from the script copy** in places (lines 54, 58, 69, 72, 74; stage notes like （小声で） are absent from the voice text). The voice text is what shows, so voiced lines should be translated from it. The sheet only carries the script copy: worth adding a `voice_text` column (decoded clip subtitles) to the sheet.
2. **One voice clip can span several script lines.** Follow-on lines use `c0 6a e3 <spk> <W> e4 00 01 00 01` and are not displayed on their own; the clip shows all the text. So the first line's English must carry the whole speech (36+37, 39+40, 42–44, 48+49, 54+55, 58+59, 83+84 in this scene). The sheet should mark these.
3. **One script line can drive two clips.** Line 11 is referenced by two voice clips (0x014595 "はい。/お。" and 0x017dd3). build.py maps both to the same English; pilot_build.py overrides 0x014595. A per-clip override column (or keying voice jobs by clip) would fix this generally.
4. **Voice pages break mid-sentence.** vox.english_entries packs 3 lines per page by width only ("a lot on your / minds."). Prefer page breaks at sentence ends when a page would otherwise split one, and honour `|` from the sheet.
5. Emulator: a fresh container's Yabause needs pad keys in ~/.config/yabause/qt/yabause.ini (Input\Port\1\Id\1\Type=2 and Controller\2\Key\0..12 as Qt key codes; do not set Input\PerCore). Name entry: z types a kanji, Return opens the confirm screen, z confirms.

## Batch 1: all of GAME05 (Dec 8)
- English: `pilot/pilot_en.py` (lines 1–91) + `batch1/b1_*.py` (92–1166). 1,132 lines; left untranslated: the 11 警告 debug strings. Line 886 now keeps its 0xF7 control byte via the {f7} escape (built; not yet seen in the emulator, it is deep in the Miharu route).
- Build: `batch1/batch1_build.py ORIG.bin OUT.bin` → `batch1/translation_sheet_b1.tsv` + `batch1/voice_sheet_b1.tsv` (copies), then tools/build.py with --voice-sheet.
  - Voiced English is keyed by clip subtitle text. Head lines carry the whole speech; CLIP_EN gives per-clip English where one line drives clips with different text (はい。/お。, ふ、ふわぁ…, えぐ…).
  - GAME05.SZ 72,184 → 76,604 bytes (cap 101,900). 411 clips rewritten disc-wide, 0 failed. All fixed lines fit their byte limits.
- Emulator: opening (new sentence paging), first night in the bedroom with the Bed menu, and Yoshio's marathon call all show English. Review page: https://claude.ai/artifact/DmhzBPQ4gN9d4ePNtnWgve
- Side effect to expect: short lines shared with other files ("Oh...", "Phew...", "...") already show English inside otherwise Japanese scenes.
