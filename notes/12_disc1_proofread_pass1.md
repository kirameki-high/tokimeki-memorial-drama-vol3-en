# Disc 1 proofread, pass 1 (Dec 8, 2026)

Scope: all 14,975 translated Disc 1 lines, through automated checks plus spot reads (GAME13 read in full).
Build after the fixes: 5,168 voice clips subtitled, 0 failed.

## Fixed
- Yumi talks about herself in the third person ("Yumi thinks...") and calls Yoshio "big bro" (style guide).
  GAME2E and GAME30 had slipped into "I" and "my brother": 34 lines fixed (2E, 30, 31).
- Mid-sentence "Senpai" lowercased to "senpai" (24 lines, 2E and 30). Sentence-initial stays capitalized.
- Same Japanese text gets one English everywhere (the sheet is keyed by text), so context-specific
  wordings were clashing. Made these neutral: あ、そうだった? "Oh, really?", そうなの? (06) "...Really?",
  進路について "Future plans", クラスについて "Your class", そんなことないよ。 "No, not at all.", and Yumi's
  GAME01 line 14 now matches GAME08 line 133.
- GAME06 790-793 (Megumi leaving): the text boxes and voice clips are offset by one. The English now follows
  each box's text, and CLIP_EN carries the voice subtitles. 793 is now "Well then...", which also fixes
  GAME07 113, where Shiori's "それじゃあ…" was showing Megumi's whole apology.
- GAME04 thoughts split across boxes now have their own parentheses in each box (127-128, 134-135, 173-176,
  190-191, 268-269).
- Stage direction "(whispering)" dropped (GAME2D, 5 lines).
- Names and terms: Kouji -> Koji (no doubled vowels), Megu -> Meg (7), Sueka -> Suega (style guide),
  Daro -> Taro Okamoto (matches GAME1F), "company team" -> "corporate team", となり初 (となり町) ->
  "the next town over", GAME0B 563 みーきーはーらーさん was "Mi-ha-ru" -> "Mi-ki-ha-ra-saaan".
- Narration with the full name: GAME01 222 and GAME05 1014 now use "#公人# #高見#" (222 reworded to fit 64 bytes).
- GAME05 599 text 行動か… now "Taking action, huh..."; its clip (そうなんだ…) stays "I see..." via CLIP_EN.
- GAME35 180 article sentence reworded.

- Giggles cut (Craig, Dec 8): every "Hee hee" (ふふ) removed, 116 lines. A line that was only a giggle is now "Heh." (8 lines).

## Checked, no change needed
- Placeholders: every #高見#/#公人# kept, except where Miharu's nickname is turned into "you" on purpose.
- Rei's "Ha-ha-ha-ha!" and "commoner", Mira's "Oh-ho-ho-ho!": consistent.
- Unbalanced quotes/parens: all are sentences the Japanese itself spreads across boxes.
- Fixed-position lines still in Japanese: 藤崎 (GAME01 112, GAME23 17; debug labels, never shown) and the
  lone "…" menu line in GAME0D 78 (displays fine as the Japanese glyph).

## Still open
- On-screen check: the GAME35 anthology articles are long; confirm they wrap inside the page.
