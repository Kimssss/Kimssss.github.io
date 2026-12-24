#!/usr/bin/env python3
"""앱 모음 페이지 시험 — 네트워크 없음(node 로 고르는 함수를 돌림).  python3 apps/test_apps.py"""
import contextlib, io, json, os, re, subprocess, sys, tempfile, unittest
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import pull
PAGE = open(D + "/index.html", encoding="utf-8").read()
WORDS = json.loads(re.search(r"var W=(\{.*\});\n", PAGE)[1])
FREE = {"ja": "無料", "es": "gratis", "zh_TW": "免費", "zh_CN": "免费", "pt_BR": "grátis", "id": "gratis", "hi": "मुफ़्त", "vi": "miễn phí", "th": "ฟรี", "tr": "ücretsiz", "fil": "libre", "ar": "مجانية",
        "bn": "বিনামূল্যে", "ms": "percuma", "ta": "இலவசம்", "te": "ఉచితం", "mr": "मोफत", "ur": "مفت", "uk": "безкоштовні", "kk": "тегін", "am": "ነፃ", "az": "pulsuz", "gu": "મફત", "he": "חינמיות",
        "km": "ឥតគិតថ្លៃ", "kn": "ಉಚಿತ", "ky": "акысыз", "lo": "ຟຣີ", "ml": "സൗജന്യ", "mn": "үнэгүй", "my": "အခမဲ့", "ne": "निःशुल्क", "pa": "ਮੁਫ਼ਤ", "si": "නොමිලේ", "sw": "bila malipo", "uz": "bepul", "zu": "mahhala"}


class T(unittest.TestCase):
    def test_pick(self):
        cases = {"ko-KR": "ko", "en-US": "en", "ja": "ja", "es-419": "es", "es-MX": "es", "zh-TW": "zh_TW", "zh-HK": "zh_TW", "zh-Hant-HK": "zh_TW", "zh-CN": "zh_CN", "zh-SG": "zh_CN",
                 "zh-Hans-TW": "zh_CN", "zh": "zh_CN", "zh_TW": "zh_TW", "fr-FR": "en", "pt-BR": "pt_BR", "pt-PT": "pt_BR", "iw-IL": "he", "he": "he", "in-ID": "id", "id-ID": "id", "tl-PH": "fil", "fil-PH": "fil", "ar-EG": "ar", "ur-PK": "ur", "sw-KE": "sw", "my-MM": "my", "it-IT,vi-VN": "vi", "fr-FR,ja-JP": "ja", "de,ko": "ko"}
        fn = PAGE[PAGE.index("function pick"):PAGE.index("(function(){var q=")]
        got = subprocess.run(["node", "-e", "var W=" + json.dumps(WORDS) + ";" + fn + f"console.log(JSON.stringify({json.dumps([k.split(',') for k in cases])}.map(pick)))"], capture_output=True, text=True, check=True).stdout
        self.assertEqual(dict(zip(cases, json.loads(got))), cases)

    def test_every_word_in_every_language(self):
        keys = {k.replace("&#x27;", "'") for k in re.findall(r'data-en="([^"]+)"', re.sub(r'<b data-en=.*?</small>', "", PAGE))}
        self.assertEqual(set(WORDS), set(pull.LANGS))
        for lang, w in WORDS.items():
            self.assertEqual(set(w["ui"]), keys, lang)
            self.assertIn(FREE[lang], w["ui"][next(k for k in keys if k.startswith("All apps"))].lower())
            self.assertFalse(re.search("[가-힣]", json.dumps(w, ensure_ascii=False)), lang)

    def test_names_are_known_apps(self):
        cards = set(re.findall(r'data-app="(\w+)"', PAGE))
        self.assertEqual([g for g, w in WORDS.items() if not w["apps"]], ["uz"])  # 스토어가 우즈베크어를 받지 않음 — 화면 글만
        for lang, w in WORDS.items():
            self.assertTrue(set(w["apps"]) <= cards, lang)
            for name, line in w["apps"].values():
                self.assertTrue(0 < len(name) <= 30 and 0 < len(line) <= 80)

    def test_page_is_fresh(self):
        self.assertEqual({(l.split("\t")[1], l.split("\t")[0]) for l in open(D + "/names.tsv", encoding="utf-8") if l[0] != "#"}, {(k, a) for k, w in WORDS.items() for a in w["apps"]})

    def test_entry(self):
        one = "# 글\n\n**앱 이름**\n\n```\n가：나\n```\n\n**간단한 설명**\n\n```\nあ！　い\n```\n"
        self.assertEqual(pull.entry(one), ("가：나", "あ！　い"))                          # 글자 그대로(전각 빈칸도)
        many = "## 日本語 (ja-JP)\n" + one + "## Español (es-ES / es-419)\n" + one.replace("가：나", "Zoo")
        self.assertEqual(pull.entry(many, "es-419")[0], "Zoo")
        self.assertIsNone(pull.entry(many, "zh-TW"))

    def test_only_public_languages(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            old = pull.D, pull.repos, pull.candidates
            try:
                with open(d + "/apps.tsv", "w") as f:
                    f.write("tiltpond\tgame\n")
                pull.D, pull.repos, pull.candidates = d, lambda: {"tiltpond": ("r", "")}, lambda r, s, lang: [("池", "줄")] if lang == "ja" else [("Pond nuevo", "x")]
                pull.main(live=lambda pkg, hl, gl: "池" if gl == "jp" else "Tilt Pond")
                self.assertEqual([l for l in open(d + "/names.tsv") if l[0] != "#"], ["tiltpond\tja\t池\t줄\n"])
            finally:
                pull.D, pull.repos, pull.candidates = old


if __name__ == "__main__":
    unittest.main()
