# Release jobs (Dec 9, 2026)

## Graphics (tools/gfx_en.py, run at the end of current/build_all.py and build_disc2.py)
Every file keeps its size and goes back in place with dpkpatch.replace.
- IMAGES.DPK/TELOP.RGB: "制作・著作 コナミ株式会社" -> "Produced by / KONAMI CO., LTD." (old text inpainted). Seen in game.
- IMAGES.DPK/NTITLE.RGB: "~ Song of Departure ~" under the Japanese logo. Seen in game (both discs).
- IMAGES.DPK/CRD00-21.TIM: cast cards in English (role / voice actress), 16bpp grey on transparent. Ending only; not yet seen in game.
- SHOTPAC.DPK/NAME.MSP: name-entry tab buttons (4bpp CLUT TIMs na_bg016/018/019/020/026, 028-031/037) relabelled
  Kanji / ABC / Kana / Sym / Spc with a 5-px pixel font. Seen in game.
- SHOTPAC.DPK/DIC4.TXT: the かな page (!!平) holds full-width A-Z, a-z, 0-9, －, ．. Seen in game.
- MARATHON.MSP and BGTST.MSP: marathon HUD (ma_hi004-009 stats -> Weight/Power/Pace/Guts/Stamina/Health,
  ma_hi039 Energy/Spirit, ma_hi042 vertical 'Race in N days'). Seen in game (output/gfx_en/marathon_ingame.png).
- Not done: the date card overlay (source not found: not SJIS text anywhere, not in SHOTPAC MSP/TTP name lists;
  likely an XDT scene image) (2月13日(土) 自室), disc-change screens (DSKCHG*.PAK) and
  staff roll (ROLLA/B.PAK). The .PAK files use a compression not yet decoded.

## Names
Craig chose to ship 3-letter names. Long names were blocked: the code that draws the player's name could not be found
statically (no cmp #'#', no literal refs to the name struct; the getter is reached through a kernel dispatcher), and
Yabause's read breakpoints do not fire. Storage is 8 bytes per name (7 usable), so a full fix tops out near 7 letters.

## Fixed-position lines
batch5/b5_zz_game06_fixed_lines.py: 9 proofreading-game letters in GAME06 shortened to fit their Japanese byte length
(they had been left in Japanese). Still Japanese: 藤崎 in GAME01 #112 and GAME23 #17 (4-byte slots, use unknown) and
"…" in GAME0D #78 (same meaning as the English).

## Play-test (disc 1, Yabause)
- Tools: /root/tm/autoplay.sh, /root/tm/re2/proof.py + run_proof.py (identifies the article page by correlation,
  clicks each typo, checks that the red correction appears, logs to play/proof/log.tsv), arrow.py (pointer by colour).
- Screen mapping for article pages: screen = (2x + 32, 1.78y + 41); the pointer's hit point is ~13 px below its tip.
- Result: articles 1 and 2 (S0636-S0641, 19 typos) all register and draw their corrections in game; opening days read cleanly.
- Remaining 30 pages: hit polygons dumped from the built XDTs match typos.tsv exactly (same construction as the tested pages).
- Save states: loading in this Yabause build gives a black screen or crashes, so each run starts from boot.
- Disc 2 boots to the English title screen; its story needs a disc 1 save, so it was not played.

## Patches
output/release/: Tabidachi_no_Uta_EN_Disc1.xdelta, ..._Disc2.xdelta (xdelta3 -9, ~44 MB each, round-trip checked),
checksums.txt (CRC32/MD5/SHA-1 of originals, patched tracks and patches), README.txt.
