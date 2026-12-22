"""English staff roll layout for ROLLA.PAK / ROLLB.PAK (tools/roll_en.py draws it into the build).
Each entry keeps the original height (rows) so the scroll stays in time with the ending song.
Items: (kind, y, text[, extra]). y = top row of the original Japanese line in that entry.
  H header (centred)   R role (left column, '\n' = 2 lines)   N name (right column)
  S small note under a name (right-aligned)   C centred line   T song title (left)
  L song credit label (right-aligned to the name column)   P (x-centre, text) small centred at x
Names: given name first, Hepburn without macrons, as in the style guide (docs/translating.md). '?' in NAMES_TO_CHECK marks guessed readings."""

SONG = {  # the only difference between the two files (entry 9): Shiori's ending vs Miharu's ending
    'ROLLA': ('"Image of Happiness"', 'Shiori Fujisaki'),
    'ROLLB': ('"Power of the Starry Sky"', 'Miharu Tatebayashi'),
}

def entries(which):
    title, singer = SONG[which]
    E = {}
    E[0] = [('H', 0, 'STAFF'), ('H', 31, 'Scenario'),
            ('R', 61, 'Original Story'), ('N', 61, 'Yasunori Ide'), ('S', 74, '(Dessin Doll)'),
            ('R', 93, 'Story Script'), ('N', 93, 'Kensuke Yoshitomi'),
            ('R', 126, 'Game Script'), ('N', 126, 'Shinta Nojiri'), ('N', 149, 'Kensuke Yoshitomi'),
            ('R', 182, 'Direction'), ('N', 182, 'Kensuke Yoshitomi'), ('N', 205, 'Shinta Nojiri'), ('N', 228, 'Shuyo Murata'),
            ('R', 259, 'Direction\nSupervisors'), ('N', 259, 'Yasunori Ide'), ('S', 272, '(Dessin Doll)'),
            ('N', 283, 'Hideo Kojima'), ('N', 305, 'Noriaki Okamura')]
    E[1] = [('H', 0, 'Graphics'),
            ('R', 28, 'Character Design /\nAnimation Director'), ('N', 28, 'Hiroyuki Inoue'),
            ('R', 65, 'Art Director'), ('N', 65, 'Yoshiyuki Koido'),
            ('R', 97, 'Layout'), ('N', 97, 'Hiroyuki Inoue'),
            ('R', 129, 'Key Animation'), ('N', 129, 'Makoto Akashi'), ('N', 150, 'Hiroyuki Inoue'),
            ('N', 173, 'Takeshi Nakajima'), ('N', 196, 'Masahiro Yoshinaga'),
            ('R', 229, 'Backgrounds'), ('N', 229, 'Yoshiyuki Koido'), ('N', 251, 'Tetsuko Mitsunaga'), ('N', 274, 'Masahiro Yoshinaga'),
            ('R', 307, 'In-between\nAnimation'), ('N', 307, 'Makoto Akashi'), ('N', 330, 'Takeshi Nakajima'),
            ('R', 363, 'In-between Check'), ('N', 363, 'Takeshi Nakajima'),
            ('R', 394, 'Digitizing /\nInk & Paint'), ('N', 394, 'Takahiro Omori'), ('N', 414, 'Eri Nakade'), ('N', 440, 'Hitomi Terada'),
            ('R', 472, 'Color Reduction /\nPaint Check'), ('N', 476, 'Takahiro Omori'),
            ('R', 510, 'Effects / Digital\nCompositing'), ('N', 514, 'Tsubasa Masao')]
    E[2] = [('H', 0, 'Sound'),
            ('R', 28, 'Music Director'), ('N', 28, 'Maki Kirioka'),
            ('R', 60, 'Sound Director'), ('N', 60, 'Kazuki Muraoka'),
            ('R', 93, 'Music'), ('N', 93, 'Maki Kirioka'), ('N', 115, 'Takanari Ishiyama'),
            ('R', 147, 'Voice Editing'), ('N', 147, 'Hiroe Noguchi'),
            ('R', 180, 'Voice Check /\nCorrection'), ('N', 180, 'Hiroe Noguchi'), ('N', 202, 'Maki Kirioka'),
            ('N', 224, 'Miki Ito'), ('N', 246, 'Masashi Watanabe'), ('S', 259, '(KCE school)'),
            ('R', 279, 'Sound Effects'), ('N', 279, 'Maki Kirioka'), ('N', 302, 'Hiroe Noguchi'),
            ('R', 334, 'Subtitle Editing'), ('N', 334, 'Tadashi Imanari')]
    E[3] = [('H', 0, 'Programming'),
            ('R', 29, 'System Programming'), ('N', 29, 'Yoichi Yui'), ('N', 53, 'Kazumitsu Uehara'), ('N', 76, 'Noriaki Okamura'),
            ('R', 109, 'Sound Programming'), ('N', 109, 'Kazuki Muraoka'), ('N', 132, 'Kazunori Hideya'),
            ('R', 163, 'Programming'), ('N', 163, 'Yoichi Yui'), ('N', 186, 'Fumito Miyauchi')]
    E[4] = [('H', 0, 'Mini-games'),
            ('R', 29, 'Part Director'), ('N', 29, 'Yoichi Yui'),
            ('R', 63, 'Characters'), ('N', 63, 'Makoto Akashi'),
            ('R', 94, 'Graphics'), ('N', 94, 'Hitomi Terada'), ('N', 117, 'Tsubasa Masao'),
            ('R', 148, 'Programming'), ('N', 148, 'Yoichi Yui'), ('N', 171, 'Tadashi Imanari'),
            ('N', 194, 'Kazuya Kubo'), ('S', 207, '(KCE school)')]
    E[5] = []
    E[6] = [('H', 0, 'Package'),
            ('R', 29, 'Package Design'), ('N', 29, 'Takashi Kanehara'),
            ('R', 68, 'Manual'), ('N', 68, 'Takashi Kanehara'), ('N', 95, 'Ryosaku Ueno')]
    E[7] = [('H', 0, 'Voice Recording'),
            ('R', 30, 'Recording Director'), ('N', 30, 'Sumiko Shindo'), ('S', 43, '(KME)'),
            ('N', 56, 'Takashi Sasugano'), ('S', 69, '(KME)'),
            ('R', 87, 'Recording / MA\nStudios'), ('N', 87, 'Studio Echo'), ('N', 107, 'Prosen Studio')]
    E[8] = [('H', 4, 'Opening Animation'),
            ('R', 49, 'Director'), ('N', 49, 'Yasunori Ide'), ('S', 62, '(Dessin Doll)'),
            ('R', 79, 'Storyboard'), ('N', 79, 'Kenichi Hachiya'),
            ('R', 107, 'Character Design /\nAnimation'), ('N', 107, 'Hiroyuki Horiuchi'),
            ('R', 137, 'Art Director'), ('N', 137, 'Junichi Higashi'), ('S', 150, '(Studio Easter)'),
            ('R', 166, 'Color Design'), ('N', 166, 'Keiko Shibuya'),
            ('R', 194, 'In-between Check'), ('N', 194, 'Ikuko Akiyoshi'),
            ('R', 223, 'Director of\nPhotography'), ('N', 223, 'Toshiaki Yamaguchi'), ('S', 236, '(Mushi Production)'),
            ('R', 251, 'Editing'), ('N', 251, 'Kazuhiko Seki'), ('S', 264, '(JAY Film)'),
            ('R', 281, 'In-between\nAnimation'), ('N', 281, 'Takeharu Urata'), ('N', 301, 'Wombat'),
            ('R', 329, 'Ink & Paint'), ('N', 329, 'Studio Gash'), ('N', 349, 'Studio Pocke'), ('N', 369, 'Oscar Kikaku'),
            ('N', 389, 'Mushi Production'), ('N', 407, 'Sachiko Abe'),
            ('R', 437, 'Paint Check'), ('N', 437, 'Yurika Yanagisawa'),
            ('R', 465, 'Special Effects'), ('N', 465, 'Makoto Nishiyama'),
            ('R', 494, 'Backgrounds'), ('N', 494, 'Sadako Minamisawa'), ('N', 512, 'Tomoko Takahashi'),
            ('R', 542, 'Photography'), ('N', 542, 'Masaaki Fujita'), ('N', 561, 'Hiroshi Isagawa'), ('N', 579, 'Hideo Suzuki'),
            ('R', 609, 'Film Lab'), ('N', 609, 'Tokyo Laboratory'),
            ('R', 638, 'Film'), ('N', 638, 'Fujifilm'),
            ('R', 667, 'Production\nAssistant'), ('N', 667, 'Shunichi Anraku'),
            ('R', 697, 'Animation Producer'), ('N', 697, 'Takeshi Anzai'),
            ('R', 727, 'Animation Studio'), ('N', 727, 'Domu')]
    E[9] = [('H', 0, 'Theme Song'), ('T', 29, title),
            ('L', 54, 'Lyrics:'), ('N', 54, 'Natsu Akiyama'), ('L', 74, 'Music:'), ('N', 74, 'Maki Kirioka'),
            ('L', 94, 'Arrangement:'), ('N', 94, 'Motoyoshi Iwasaki'), ('L', 114, 'Vocals:'), ('N', 114, singer),
            ('P', 132, '(Konami / King Records)', 112),
            ('L', 148, 'Directed by'), ('N', 148, 'Takashi Sasugano'), ('S', 161, '(KME)'),
            ('L', 173, 'Assisted by'), ('N', 173, 'Sumiko Shindo'), ('S', 186, '(KME)')]
    E[10] = [('H', 0, 'Insert Songs'), ('T', 30, '"Falling for You Little by Little"'),
             ('L', 54, 'Lyrics:'), ('N', 54, 'Rio Takagi'), ('L', 74, 'Music:'), ('N', 74, 'Masaru Seki'),
             ('L', 94, 'Arrangement:'), ('N', 94, 'Makoto Aoyagi &'), ('N', 106, 'Masaru Seki'),
             ('L', 118, 'Vocals:'), ('N', 118, 'Mie Kuribayashi'), ('P', 134, '(King Records)', 112),
             ('T', 155, '"Tomorrow ~Only You~"'), ('P', 166, '(instrumental)', 112),
             ('L', 179, 'Lyrics:'), ('N', 179, 'Natsu Akiyama'), ('L', 198, 'Music:'), ('N', 198, 'Mari Konishi'),
             ('L', 219, 'Arrangement:'), ('N', 219, 'Motoyoshi Iwasaki'), ('P', 236, '(Konami / King Records)', 112),
             ('L', 252, 'Directed by'), ('N', 252, 'Masahiro Iuchi'), ('S', 265, '(KME)'),
             ('T', 280, '"Glad We Met"'), ('P', 291, '(instrumental)', 112),
             ('L', 304, 'Lyrics:'), ('N', 304, 'Natsu Akiyama'), ('L', 324, 'Music:'), ('N', 324, 'Mari Konishi'),
             ('L', 344, 'Arrangement:'), ('N', 344, 'Masaki Iwamoto'), ('P', 361, '(Konami / King Records)', 112),
             ('L', 377, 'Directed by'), ('N', 377, 'Takashi Sasugano'), ('S', 390, '(KME)'),
             ('T', 404, '"Like Sunday Rain"'), ('P', 415, '(instrumental)', 112),
             ('L', 431, 'Lyrics:'), ('N', 431, 'Sayurin'), ('L', 451, 'Music:'), ('N', 451, 'Maki Kirioka'),
             ('L', 470, 'Arrangement:'), ('N', 470, 'Akira Odakura'), ('P', 489, '(Konami / King Records)', 112),
             ('L', 504, 'Directed by'), ('N', 504, 'Masahiro Iuchi'), ('S', 517, '(KME)'),
             ('T', 531, '"A Love Song Still Far Away"'), ('P', 542, '(instrumental)', 112),
             ('L', 558, 'Words & Music:'), ('N', 558, 'Yuki Matsuura'), ('P', 576, '(Konami / King Records)', 112),
             ('L', 591, 'Directed by'), ('N', 591, 'Michael Maezawa'), ('S', 604, '(KME)'),
             ('L', 617, 'Assisted by'), ('N', 617, 'Fumie Aoyagi'), ('S', 628, '(KME)')]
    essay = [('Kenji Aoki', 'Jun Akiyama'), ('Kiyohiko Arakawa', 'Masataka Ishida'), ('Kensuke Inui', 'Yasuo Kasahara'),
             ('Hiroki Kisara', 'Taro Kitahata'), ('Kaori Shoji', 'Yoshio Sugita'), ('Daisuke Takeda', 'Tsuyoshi Teramoto'),
             ('Akiji Nanmatsu', 'Tomofumi Nihei'), ('Yuko Hatta', 'Takeyuki Furumoto'), ('Takenori Matsunaga', 'Kaori Mitsui'),
             ('Kazumitsu Yokota', 'Yuichiro Watanabe')]
    E[11] = [('H', 0, 'Everyone Who Wrote Essays')]
    for i, (a, b) in enumerate(essay):
        E[11] += [('P', 29 + 20 * i, a, 52, 'name'), ('P', 29 + 20 * i, b, 148, 'name')]
    E[12] = [('H', 0, 'Debugging'), ('C', 29, 'RMC')]
    coop = [('Kazuhisa Sano', '(Ozawa Office)'), ('Akiko Kitazawa', '(Aoni Production)'), ('Masahiro Tsuda', '(Arts Vision)'),
            ('Takashi Saiki', '(81 Produce)'), ('Tomokazu Kubo', '(Mania)')]
    E[13] = [('H', 0, 'Cooperation')]
    for i, (a, b) in enumerate(coop):
        E[13] += [('P', 29 + 20 * i, a, 52, 'name'), ('P', 30 + 20 * i, b, 148, 'small')]
    for i, t in enumerate(['Ozawa Office', 'Aoni Production', 'Arts Vision', '81 Produce', 'Ezaki Production', 'Mania',
                           'Studio Echo', 'Prosen Studio', 'Little Bach', 'MIT']):
        E[13].append(('C', [138, 156, 175, 194, 213, 233, 251, 269, 289, 307][i], t))
    E[14] = [('H', 8, 'Special Thanks to:'), ('C', 53, 'KCE Tokyo'), ('C', 81, 'Shigeru Fukutake (KME)'), ('C', 107, 'Sanae Shintani')]
    E[15] = [('R', 0, 'Director'), ('N', 0, 'Kensuke Yoshitomi'),
             ('R', 32, 'Supervisors'), ('N', 32, 'Hideo Kojima'), ('N', 53, 'Noriaki Okamura'),
             ('R', 86, 'Producer'), ('N', 86, 'Motoyuki Yoshioka')]
    E[16] = [('H', 0, 'Supervision'), ('C', 23, 'KCE Tokyo'), ('H', 64, 'Development'), ('C', 88, 'KCE Japan')]
    E[17] = [('H', 0, 'Produced by'), ('C', 21, 'KONAMI CO., LTD.')]
    return E

# Readings that could not be confirmed from an English source (for Craig's review).
NAMES_TO_CHECK = {
    '中島健志': 'Takeshi Nakajima', '光永哲子': 'Tetsuko Mitsunaga', '大森崇博': 'Takahiro Omori', '中出絵里': 'Eri Nakade',
    '野口洋江': 'Hiroe Noguchi', '今成匡志': 'Tadashi Imanari', '植原一充': 'Kazumitsu Uehara', '秀谷和則': 'Kazunori Hideya',
    '宮内文人': 'Fumito Miyauchi', '久保一也': 'Kazuya Kubo', '金原貴史': 'Takashi Kanehara', '上野亮作': 'Ryosaku Ueno',
    '進藤澄子': 'Sumiko Shindo', '流石野孝': 'Takashi Sasugano', '八谷賢一': 'Kenichi Hachiya', '東潤一': 'Junichi Higashi',
    '秋吉育子': 'Ikuko Akiyoshi', '浦田武治': 'Takeharu Urata', '諫川弘': 'Hiroshi Isagawa', '安楽春一': 'Shunichi Anraku',
    '安西武': 'Takeshi Anzai', '童夢': 'Domu', '秋山奈津': 'Natsu Akiyama', '高樹リオ': 'Rio Takagi', '関将': 'Masaru Seki',
    '小西真理': 'Mari Konishi', '井内正博': 'Masahiro Iuchi', 'さゆ鈴': 'Sayurin', '青柳文恵': 'Fumie Aoyagi',
    '青木健志': 'Kenji Aoki', '木皿拓紀': 'Hiroki Kisara', '椙田佳生': 'Yoshio Sugita', '古本剛之': 'Takeyuki Furumoto',
    '松永丈典': 'Takenori Matsunaga', '横田和光': 'Kazumitsu Yokota', '二瓶朋史': 'Tomofumi Nihei', '佐野和久': 'Kazuhisa Sano',
    '津田昌宏': 'Masahiro Tsuda', '斉木隆': 'Takashi Saiki', '久保智和': 'Tomokazu Kubo', '福武茂': 'Shigeru Fukutake',
    '新谷早苗': 'Sanae Shintani', 'リトルバッハ': 'Little Bach', 'すたじおガッシュ': 'Studio Gash', 'スタジオポッケ': 'Studio Pocke',
}
