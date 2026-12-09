# Tabidachi no Uta: character glossary and style guide (draft 1, Dec 7, 2026)

Status: **draft for Craig's review.** Craig knows the characters well; where his notes differ from
anything here, his notes win. Items marked **[Craig?]** are open questions for him.

Sources: the game's own script (`output/script_unique.tsv`, sampled by keyword), VNDB's character list for
this game (vndb.org/v21131/chars), the Tokimeki Memorial fandom wiki, TV Tropes' Tokimeki Memorial character
pages, and the Japanese "Tokimeki Memorial Drama Series" encyclopedia entry. Speaker per line is not yet
decoded (see note 04), so speech notes come from lines whose speaker is clear from content.

---

## 1. What this game is (for translators)

- Third and last Drama Series title (Konami, KCEJ, released April 1, 1999, Saturn and PS1).
- Setting: **February, the last weeks of third year at Kirameki High**, up to Graduation Day.
- Main story: the player is on the **graduation anthology committee** (卒業文集委員) with Shiori. He
  confesses to her around Valentine's Day and she answers that she wants to stay childhood friends
  (『幼なじみでいよう』). To get his confidence back he trains for a **full marathon**. A girl who keeps
  calling him by a **"wrong number"**, Miharu Tatebayashi, becomes his phone confidante; she says she has a
  worry of her own (she wants to confess to someone before graduation).
- Two routes: **Shiori** and **Miharu**. Album menu: 詩織のアルバム / 館林のアルバム / 放課後のアルバム.
- **After School mode** (放課後モード): side stories for other girls, each with a mini-game
  (see section 6).
- Tone: quiet, bittersweet, end-of-school-days. Light comedy from Yoshio, Yumi, Rei and Mira.
  Keep the melancholy; don't punch up jokes the original plays softly.

## 2. Global conventions

| Topic | Rule |
|---|---|
| Name order | **Given name first** in English (Shiori Fujisaki), as English fan wikis, VNDB-in-English and the 2022 SNES fan translation do. |
| Romanization | Hepburn, **no macrons, no doubled vowels**: Ijuin (not Ijuuin), Yuko (not Yuuko), Kirameki. Exception: established spelling **Himoo** (紐緒) keeps its "oo". |
| Player name | `#高見##公人#` is the player's family + given name variables (default 高見公人, read **たかみ なおと, Naoto Takami**: confirmed by Japanese Wikipedia's Tokimeki Memorial character list and Niconico Pedia; TV Tropes also gives "Naoto Takami"). Never hard-code the default. In English write given name only where a Japanese line uses the given name (`#公人#`), family name where it uses `#高見#`. Keep the `#...#` markers exactly. |
| Nickname variable | `#館林さん#` (164 lines) is **whatever the player chose to call Miharu**. Treat it as a name slot: never add an honorific or article around it. See 3.2. |
| Honorifics | **Decided (Craig, Dec 7): keep them.** Use -san / -kun / -chan / senpai as in the Japanese, lowercase and hyphenated (Fujisaki-san, Yumi-chan, Nijino-senpai, bare "senpai" when 先輩 stands alone). Characters who use bare names keep bare names. No "Mr./Miss" substitutes. |
| Narration and thoughts | Lines wrapped in （ ） are the protagonist's inner voice. Keep the parentheses; translate in first person, present tense, casual: `（卒業式も晴れるといいな）` → `(Hope it's sunny for the graduation ceremony too.)` |
| Trailing `{n}` | `{n}` at the end of a line is the game's trailing pause/ellipsis feel (…). Render as "..." in English when the Japanese clearly trails off; keep the `{n}` code itself where the reinsertion tool needs it. |
| Quotes | 「」 → "double quotes"; 『』 → 'single quotes' inside dialogue, *or* double quotes for titles. Article and book titles in the anthology: double quotes. |
| Stage directions | Some lines carry voice-recording notes: （照れ） (embarrassed), （回想） (flashback), （OFF）, （渋々） (reluctantly), （耳元でささやく）, （ガチャSE）. **[Tech thread?]** check in the emulator whether these show on screen. If they do not, leave them as-is; if they do, translate as short italic-style asides or drop per a decision. |
| Button names | Lines exist for both Saturn (A/B/C, L/R) and PS1 (○ △ □, L1/R1). Translate both; keep the button names exactly as each platform labels them. |
| Typos on purpose | The **proofreading mini-game** (校正ゲーム) contains deliberate wrong kanji (e.g. 綺術部, 美行部 for 美術部). These must become deliberate **English typos** of the same kind, not "fixed". |
| Length | Target about 40-45 Latin characters per box line (see note 04). Prefer short, natural phrasing over literal. |

## 3. Main characters

### 3.1 Shiori Fujisaki (藤崎 詩織, Fujisaki Shiori) — heroine
- Voice: Mami Kingetsu. Childhood friend and next-door neighbor of the protagonist. Top student, athletic,
  beautiful, the most popular girl at Kirameki ("the school's idol"). Trademark **yellow hairband**
  (ヘアバンド; there is a whole conversation topic about it). Best friend of Megumi, whom she calls **Meg** (メグ).
- In this game: co-member of the anthology committee; gently turns down his confession, then waits outside
  every morning **with a towel** for his marathon training and tells him how, as a little girl, she always
  cheered him on (the tree-climbing story).
- Speech: warm, poised, natural feminine Japanese (〜わよね, 〜なの, ふふ). Calls him **あなた**, which
  is intimate-neutral here, not cold: render as "you", never "dear". He calls her **詩織** by default.
- English: articulate, gentle, a little teasing; complete sentences; never gushy, never slangy.
  "Fufu" → a soft "Heh" or describe nothing; prefer cutting the giggle to writing "fufu".
- Nickname menu (GAME07): 藤崎さん / 詩織ちゃん / シオリン / 詩織. Proposed: "Fujisaki-san" /
  "Shiori-chan" / "Shiorin" / "Shiori". She always talks him back into plain "Shiori".

### 3.2 Miharu Tatebayashi (館林 見晴, Tatebayashi Miharu) — heroine
- Voice: Shiho Kikuchi. Class **3-J**, birthday **March 3**. The franchise's famous "hidden" girl: fell for
  the protagonist on the entrance-ceremony day, never confessed, keeps "bumping into" him by accident.
  Loves koalas; her hair is styled in two buns like koala ears, which she calls her **"koala hair"**
  (コアラヘアー). In earlier games the player rarely learns her name; here she finally gets a route.
- In this game: makes "wrong number" calls (間違い電話) that turn into regular talks; becomes his
  confidante and cheers on his marathon; she has her own worry about confessing before graduation.
  The irony that she is the one she is describing should stay readable.
- Speech: soft, a bit shy, friendly; casual with him (〜だよ, 〜かな, 照れちゃう). Calls him **あなた**.
  Stutters when flustered (わ、私も…). Not as polished as Shiori, more girlish and earnest.
- English: shy-cheerful, short sentences, keep the stammers ("I-I didn't think..."), light hedging
  ("kind of", "I guess"). Avoid making her sound like a stalker; the game frames her as sweet.
- Nickname menu (GAME1C): 館林さん / 館林 / ミハリン / 見晴. Proposed: "Tatebayashi-san" /
  "Tatebayashi" / "Miharin" / "Miharu". The chosen one fills `#館林さん#`, so whichever form wins must also
  read well mid-sentence ("Hi, Miharin.").
- **Not Miharu: 栗林みえ, Mie Kuribayashi (settled, high confidence).** The dump shows "館林みえ", but that is a
  glyph misread: Japanese Wikipedia lists **栗林みえ** as a separate idol character from the Drama Series,
  and her show titles are puns on "Kuri": 「栗林みえのクリクリトーク!!（仮題）」 → "Mie Kuribayashi's
  Kuri-Kuri Talk!! (Working Title)", and 「栗林みえのクーリーメイククラブ」 → "Mie Kuribayashi's Cooly Make
  Club" (exact pun **to settle in the pilot**). She is a radio idol the boys meet at the ski lodge, and Shiori teases him
  about being a fan. Glyph 1524 in `glyph_table.tsv` (mapped 館, 20 uses) is really **栗**; see section 8.

### 3.3 The protagonist (default 高見 公人, Naoto Takami)
- Unvoiced. Third-year, class **3-A** (A組). Gentle, a bit self-deprecating, stubborn ("I won't give up").
  First person **俺**: casual male voice in English ("Guess I'll...", "Man, ..."), no heavy slang.
- Inner monologue in （ ） is frequent (1,174 lines start with （): keep it wry and brief.

### 3.4 Yoshio Saotome (早乙女 好雄, Saotome Yoshio) — best friend
- Voice: Yuji Ueda. Loud, nosy, girl-crazy information broker with data on every girl (including the
  running gag of **three sizes**, スリーサイズ). Older brother of Yumi. Calls the protagonist **お前**.
- English: brash, fast, jokey best-friend voice ("Dude", "C'mon", "Listen up"); his series catchphrase
  is 「チェックだ、チェック!!」 ("Gotta check it out!" / "Check it, check it!!") if it appears.

## 4. After School mode and supporting cast

| Character | English name | Notes for voice |
|---|---|---|
| 鏡 魅羅 | **Mira Kagami** | Haughty "queen" act with the **ほーほほほ** noblewoman laugh ("Oh-ho-ho-ho!"); secretly poor and caring for many little brothers. Mixes 〜ですわ with plain speech. Side story: modeling **audition**, aerobics mini-game. Has a trio of devoted followers. |
| 清川 望 | **Nozomi Kiyokawa** | Swim team ace and **Japanese national record holder** (水泳の日本記録保持者); birthday Dec 3, 163 cm. Tomboyish: first person 私 but boyish endings (〜ぜ, 〜だろ, 何だよ, よせよ, じゃないか); calls him **君**. Secretly likes flowers and ribbons but brushes off compliments ("Me, cute? Cut it out.") and gets flustered when stared at (何ジロジロ見てるんだよ). Practical coach-like pep talk ("Relax, you'll be fine!"). English: casual, sporty, blunt, contractions, "C'mon", "Quit it"; she still says "I", never crude. Side story: apology, backstroke challenge, slump, swimming mini-game. Profile per Craig's wiki link + GAME09 lines. |
| 早乙女 優美 | **Yumi Saotome** | Yoshio's little sister, 2nd year. Refers to herself **in the third person** ("Yumi thinks..." keep it!), calls him **先輩**, calls Yoshio **お兄ちゃん** ("big bro"). Gamer (wants "Gradius VII" for her birthday, Taurus), basketball club. Pouty ("Boo!"). Side story: learning to cook for her brother; cooking mini-game. |
| 秋穂 みのり | **Minori Akiho** | 2nd-year soccer club manager, worships Saki ("legendary manager"); calls him 先輩. Bubbly, earnest. Side story: fight with **Tomomi** (ともみ), bento-packing mini-game. |
| 美樹原 愛 | **Megumi Mikihara** | Shiori's very shy best friend ("Meg" to Shiori); birthday Sep 5, 150 cm; no club. Afraid to talk to boys ("I-I haven't really talked to boys much..."). Loves animals: Yorkshire terrier **Muku** (ムク, keep "Muku"; bites the player out of jealousy). Speech: soft polite です/ます, nearly every line opens with **あの…** and trails off with **…**, frequent stammers (わ、私, す、すみません), apologizes a lot. English: "Um...", ellipses, polite and tentative ("I think... it's going really well."); keep one stammer at most per line. Side story (GAME0B): nursing an injured crow she names **Kuro** (クロ), "talk to the crow" mini-game (人語ゲーム, "Human Speech Game" **[Craig?]**). |
| 虹野 沙希 | **Saki Nijino** | Soccer club manager, kind and encouraging (がんばって → "You can do it!"), great cook. Here mostly seen through Minori. |
| 伊集院 レイ | **Rei Ijuin** | Rich heir of the **Ijuin zaibatsu** (伊集院財閥), poses as a boy. First person **僕**, calls others **庶民** → "commoner(s)". Laugh はーははは → "Ha-ha-ha-ha!". Pompous, theatrical English ("I daresay"). Butler **Sotoi** (外井). Leaving to study abroad after graduation. |
| 紐緒 結奈 | **Yuina Himoo** | Science-club genius plotting world domination (世界征服ロボ = "world-conquest robot"). Cold, clipped, superior. |
| 如月 未緒 | **Mio Kisaragi** | Frail, bookish, polite. |
| 古式 ゆかり / 朝日奈 夕子 | **Yukari Koshiki / Yuko Asahina** | Comedy duo 「夕子とゆかり」 ("Yuko & Yukari") at the **manzai contest** (漫才大会). Yukari: very slow, ultra-polite (boke). Yuko: trendy slang, the straight man. Class: Yuko 3-I, Yukari 3-F. |
| 片桐 彩子 | **Ayako Katagiri** | Artist and singer; sprinkles English words into Japanese. Her English loanwords can't stand out in an English script (and the font has no italics), so give her a flamboyant, artsy voice instead, with the odd French or Italian word **[Craig?]**. |
| ツヨシ | **Tsuyoshi** | Neighborhood kid / childhood bully in the protagonist's memories. |

## 5. Places, groups and terms

| Japanese | English | Note |
|---|---|---|
| きらめき高校 | **Kirameki High (School)** | Never translate "kirameki". |
| 伝説の樹 | **the Legendary Tree** | A girl's confession beneath it on Graduation Day brings eternal love. Always capitalized, as a proper noun. |
| 卒業文集 / 文集委員 | **graduation anthology** / **anthology committee** | Collection of student essays; "yearbook" is wrong (no photos). |
| 校正ゲーム | **Proofreading game** | Deliberate typos, see section 2. |
| マラソン / フルマラソン | **marathon / full marathon** | |
| 実業団 | **corporate team** | Company-sponsored athletics team (a runner's post-graduation plan). |
| 末賀高校 | **Suega High** | Rival school with a strong soccer club (Japanese Wikipedia). No source found that prints the furigana; "Suega" follows TV Tropes' English character pages (medium confidence). Also 大門高校 **Daimon High**. |
| 中央公園 | **Central Park** (or "the central park") | |
| スポーツセンター | **Sports Center** | |
| 情報誌「メモリアルスポット」 | **"Memorial Spot" magazine** | Town info magazine. |
| 放課後モード | **After School mode** | Menu. |
| 文化祭 / 体育祭 / 修学旅行 | **school festival / sports festival / school trip** | |
| サッカー部 / 水泳部 / 演劇部 / 科学部 / 美術部 / 文芸部 | **soccer club / swim team / drama club / science club / art club / literature club** | "club" for culture, "team" for sports where natural. |
| マネージャー | **(team) manager** | |
| 親衛隊 | **fan club** / "guard" | Mira's followers. |
| バンドコンテスト | **band contest** | |
| シールプリント | **photo sticker booth** (purikura) | |
| 3年A組 | **Class 3-A** | Keep letter classes. |

Mini-game names (GAME00): Marathon Game, Aerobics Game, Cooking Game, Human Speech Game, Bento Packing
Game, Swimming Game, Ski Game, Soccer Game, Guitar Game (song 「日曜の雨のように」 "Like Sunday Rain"
**[Craig?]**), Star Crusher (スタークラッシャー, keep). "Konami Code entered" stays as is.

## 6. Speech-style cheat sheet

| Japanese feature | English rendering |
|---|---|
| Female sentence endings (〜わ, 〜の, 〜よね) | No special markers; carry femininity through word choice and tone, not "~" or "desu". |
| Self-reference by name (Yumi) | Keep third person: "Yumi made this for you, senpai!" |
| Male rough speech (Yoshio, Nozomi's boyishness) | Contractions, clipped phrasing, light slang; no profanity unless the Japanese has it. |
| Ojou-sama speech (Yukari, Mira's ですわ) | Formal, elaborate English ("Oh my, how dreadful."). |
| Stammer 「わ、私」 | "I-I". Keep at most one per line. |
| Laughs ほーほほ / はーはは / ふふ | "Oh-ho-ho-ho!" / "Ha-ha-ha!" / usually omit or "Heh." |
| がんばって | "Do your best", "You can do it", "Hang in there", by context; don't always use the same one. |
| Sound effects in text (ガチャ, ジロジロ) | Translate the meaning ("staring at me"), not the sound. |

## 7. Open questions for Craig
1. ~~Honorifics~~: decided, keep them.
2. ~~Reading of 公人 and 末賀高校~~: settled as Naoto (high confidence) and Suega (medium), sources above.
3. ~~館林みえ~~: settled. She is the idol 栗林みえ (Mie Kuribayashi), shown wrongly because of a glyph misread.
4. ~~Nozomi's and Megumi's verbal habits~~: filled in from Craig's wiki links and their side-story lines.
5. Any fan-standard English terms you want (e.g. "Legendary Tree" vs "Tree of Legend").

## 8. Script-data issues noticed while sampling (for the tech thread)
- Glyph misreading: 朝日奈 (Asahina) appears as **朝日豪**, and 結奈 as 結豪: one of the two 豪 glyphs
  in `glyph_table.tsv` (657 or 1231) is really **奈**.
- Glyph **1524** is mapped to 館 but is really **栗** (栗林みえ, the idol; Miharu's 館林 uses glyph 240).
- 「自転公置き場」 should be 自転車置き場: a 車 glyph may be mapped to 公 in some contexts.
- Some short strings are debug scene labels (〜の巻, 「金月さんフリートークノイズ付き」); they need no
  translation unless they show to players.
