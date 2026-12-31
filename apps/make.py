#!/usr/bin/env python3
"""apps.tsv(ko·en) + names.tsv(pull.py 가 씀) + ui.json(화면 글) → index.html · 아이콘(i/<패키지>.png 192px, 스토어 og:image). 쓰기: python3 apps/make.py"""
import html, json, os, re, subprocess, urllib.request as u
D = os.path.dirname(os.path.abspath(__file__)); e = html.escape
rows = [l.rstrip("\n").split("\t") for l in open(D + "/apps.tsv", encoding="utf-8") if l.strip() and l[0] != "#"]
for r in rows:
    f = f"{D}/i/{r[0]}.png"
    if not os.path.exists(f):
        t = u.urlopen(u.Request(f"https://play.google.com/store/apps/details?id=com.haeoreumzoo.{r[0]}&hl=ko", headers={"User-Agent": "Mozilla/5.0"}), timeout=20).read().decode()
        open(f, "wb").write(u.urlopen(re.search(r'og:image" content="([^"]+)', t)[1], timeout=30).read())
        subprocess.run(["sips", "-s", "format", "png", "-Z", "192", f], check=True, capture_output=True)
NAMES = {}                                      # 언어 → {패키지: [이름, 한 줄]}
for l in open(D + "/names.tsv", encoding="utf-8"):
    if l.strip() and l[0] != "#":
        p, lang, name, line = l.rstrip("\n").split("\t"); NAMES.setdefault(lang, {})[p] = [name, line]
# 화면 글 — 열쇠는 영어 글(data-en). 새 언어는 여기 한 칸 + pull.py 의 LANGS + 아래 pick()
UI = {
 "ja": {"For kids": "小さい子向け", "Solo-Made Apps": "ひとりでつくるアプリ", "Try one and tell me what you think. I'll keep improving it.": "遊んでみて、感想を聞かせてください。改善に役立てます", "Games": "ゲーム", "Exam prep": "試験対策", "From the video": "動画のアプリ",
        "Exam prep (Korean)": "試験対策（韓国語のみ）", "Get": "入手", "All apps are free with ads, for Android. The exam apps are not affiliated with any exam organizer.": "すべてAndroid向けの、広告つき無料アプリです。試験対策アプリは試験の主催団体とは関係ありません。"},
 "es": {"For kids": "Para niños pequeños", "Solo-Made Apps": "Apps hechas en solitario", "Try one and tell me what you think. I'll keep improving it.": "Prueba una y cuéntame qué opinas: con eso las voy mejorando", "Games": "Juegos", "Exam prep": "Exámenes", "From the video": "La app del video",
        "Exam prep (Korean)": "Exámenes (en coreano)", "Get": "Obtener", "All apps are free with ads, for Android. The exam apps are not affiliated with any exam organizer.": "Todas las apps son gratis, con anuncios, para Android. Las de exámenes no tienen relación con ningún organizador de exámenes."},
 "zh_TW": {"For kids": "給小小孩", "Solo-Made Apps": "一個人做的 App", "Try one and tell me what you think. I'll keep improving it.": "歡迎試玩並告訴我你的意見，我會繼續改進", "Games": "遊戲", "Exam prep": "考試練習", "From the video": "影片中的 App",
        "Exam prep (Korean)": "考試練習（僅韓文）", "Get": "取得", "All apps are free with ads, for Android. The exam apps are not affiliated with any exam organizer.": "全部都是含廣告的免費 Android App。考試類 App 與任何考試主辦單位無關。"},
 "zh_CN": {"For kids": "给小小孩", "Solo-Made Apps": "一个人做的 App", "Try one and tell me what you think. I'll keep improving it.": "欢迎试玩并告诉我你的意见，我会继续改进", "Games": "游戏", "Exam prep": "考试练习", "From the video": "视频中的 App",
        "Exam prep (Korean)": "考试练习（仅韩文）", "Get": "获取", "All apps are free with ads, for Android. The exam apps are not affiliated with any exam organizer.": "全部都是含广告的免费 Android App。考试类 App 与任何考试主办方无关。"},
}
UI.update(json.load(open(D + "/ui.json", encoding="utf-8")))      # 나머지 언어(12-24 사용자 "이것도 다국어 필요해 os언어에 맞는걸로")
WORDS = json.dumps({k: {"ui": UI[k], "apps": NAMES.get(k, {})} for k in UI}, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
def card(r):
    return f'''<a class="app" data-app="{r[0]}" href="https://play.google.com/store/apps/details?id=com.haeoreumzoo.{r[0]}&referrer=utm_source%3Dyoutube%26utm_medium%3Dapps_page"><img src="i/{r[0]}.png" alt="" width="72" height="72"><span class="t"><b data-en="{e(r[4])}">{e(r[2])}</b><small data-en="{e(r[5])}">{e(r[3])}</small></span><span class="go" data-en="Get">받기</span></a>'''
sec = lambda i, ko, en: f'<section id="{i}"><h2 data-en="{en}">{ko}</h2>' + "\n".join(card(r) for r in rows if r[1] == i.rstrip("s")) + "</section>"
open(D + "/index.html", "w", encoding="utf-8").write(f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>혼자만드는앱 · Solo-Made Apps</title><meta name="description" content="혼자 만드는 게임·유아·시험 공부 앱 모음">
<meta property="og:title" content="혼자만드는앱"><meta property="og:description" content="혼자 만드는 게임·유아·시험 공부 앱"><meta property="og:image" content="https://kimssss.github.io/apps/i/me.png">
<style>
:root{{--bg:#1c2748;--card:#273459;--ink:#fff;--sub:#b9c3df;--sun:#ffc845;--on:#1c2748}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font-family:system-ui,-apple-system,"Apple SD Gothic Neo","Noto Sans KR",sans-serif;line-height:1.45}}:lang(ko){{word-break:keep-all}}
main{{max-width:960px;margin:0 auto;padding:28px 18px 56px}}
header{{display:flex;align-items:center;gap:16px;margin-bottom:22px}}header img{{border-radius:50%}}
h1{{font-size:1.6rem;margin:0}}header p{{margin:4px 0 0;color:var(--sub)}}
nav{{display:flex;flex-wrap:wrap;gap:10px;margin-bottom:8px}}nav a{{flex:1 1 28%;min-width:max-content;max-width:100%;background:var(--sun);color:var(--on);font-weight:700;text-decoration:none;text-align:center;padding:14px 8px;border-radius:14px}}
h2{{font-size:1.15rem;margin:28px 0 12px;color:var(--sun)}}section{{scroll-margin-top:8px}}
.app{{display:flex;align-items:center;gap:14px;background:var(--card);color:inherit;text-decoration:none;border-radius:18px;padding:12px;margin-bottom:10px}}
.app img{{border-radius:16px;flex:none;box-shadow:0 0 0 1px #ffffff2e}}.t{{flex:1;min-width:0}}.t b{{display:block;font-size:1.08rem;overflow-wrap:anywhere}}.t small{{display:block;color:var(--sub);font-size:.9rem;margin-top:2px}}
.go{{flex:none;border:2px solid var(--sun);color:var(--sun);font-weight:700;border-radius:999px;padding:8px 14px}}
a:focus-visible{{outline:3px solid #fff;outline-offset:3px}}.app:active{{transform:scale(.985)}}
#picked{{grid-column:1/-1}}#picked .app{{background:#33437a;border:2px solid var(--sun);padding:16px}}#picked img{{width:96px;height:96px}}#picked b{{font-size:1.25rem}}#picked .go{{background:var(--sun);color:var(--on)}}
footer{{color:var(--sub);font-size:.88rem;margin-top:30px}}
@media(max-width:379px){{.app,#picked .app{{flex-wrap:wrap;row-gap:8px}}.app img,#picked img{{width:52px;height:52px}}.t{{flex:1 1 calc(100% - 66px)}}.go{{margin-inline-start:66px}}}}
@media(min-width:760px){{main{{display:grid;grid-template-columns:1fr 1fr;column-gap:22px}}header,nav,footer{{grid-column:1/-1}}}}
@media(prefers-reduced-motion:no-preference){{html{{scroll-behavior:smooth}}}}
</style></head><body><main>
<header><img src="i/me.png" alt="" width="76" height="76"><div><h1 data-en="Solo-Made Apps">혼자만드는앱</h1><p data-en="Try one and tell me what you think. I'll keep improving it.">써 보고 의견 주시면 개선할게요</p></div></header>
<nav><a href="#games" data-en="Games">게임</a><a href="#kids" data-en="For kids">유아</a><a href="#exams" data-en="Exam prep">시험 공부</a></nav>
<section id="picked" hidden><h2 data-en="From the video">영상에 나온 앱</h2></section>
{sec("games", "게임", "Games")}
{sec("kids", "유아", "For kids")}
{sec("exams", "시험 공부", "Exam prep (Korean)")}
<footer data-en="All apps are free with ads, for Android. The exam apps are not affiliated with any exam organizer.">모두 안드로이드 앱이고, 광고가 있는 무료 앱이에요. 시험 앱은 시험을 주관하는 기관과 관계없어요.</footer>
</main><script>
// 주소 끝 ?app=<앱> → 그 앱을 맨 위로(영상 댓글에서 온 사람). 모르는 이름이면 보통 화면.
(function(){{var k=new URLSearchParams(location.search).get("app"),c=null;document.querySelectorAll(".app").forEach(function(n){{if(n.dataset.app===k)c=n}});if(c){{var p=document.getElementById("picked");p.appendChild(c);p.hidden=false;var m=document.querySelector("main");m.insertBefore(p,m.querySelector("nav"))}}}})();
// 어디서 왔나: 주소의 utm_source(아는 이름만) → Play 링크의 referrer. 없거나 모르면 지금처럼 youtube. 인스타 소개 링크용(사용자 12-31)
(function(){{var s=new URLSearchParams(location.search).get("utm_source");if(["instagram"].indexOf(s)<0)return;document.querySelectorAll(".app").forEach(function(n){{n.href=n.href.replace("utm_source%3Dyoutube","utm_source%3D"+s)+"%26utm_campaign%3D"+n.dataset.app}})}})();
// 보는 사람 말로: 주소의 ?lang= → 폰·브라우저 언어. 그 말로 된 앱을 먼저 보이고, 그 말이 없는 앱은 영어로.
var W={WORDS};
function pick(langs){{for(var i=0;i<langs.length;i++){{var l=String(langs[i]).replace(/_/g,"-").toLowerCase(),a=l.split("-")[0];
if(a==="zh")return /hant|-(tw|hk|mo)\\b/.test(l)&&!/hans/.test(l)?"zh_TW":"zh_CN";a={{iw:"he",pt:"pt_BR",tl:"fil","in":"id"}}[a]||a;if(a==="ko"||a==="en"||W[a])return a}}return "en"}}
(function(){{var q=new URLSearchParams(location.search).get("lang"),n=navigator.languages&&navigator.languages.length?navigator.languages:[navigator.language||"ko"],l=pick(q?[q]:n);
if(l==="ko")return;var w=W[l]||{{ui:{{}},apps:{{}}}};document.documentElement.lang={{zh_TW:"zh-Hant",zh_CN:"zh-Hans",pt_BR:"pt-BR"}}[l]||l;if(["ar","he","ur"].indexOf(l)>=0)document.documentElement.dir="rtl";
document.querySelectorAll("[data-en]").forEach(function(x){{x.textContent=w.ui[x.dataset.en]||x.dataset.en}});document.title=document.querySelector("h1").textContent;
document.querySelectorAll(".app").forEach(function(c){{var a=w.apps[c.dataset.app],t=c.querySelector(".t");if(a){{t.children[0].textContent=a[0];t.children[1].textContent=a[1]}}else{{t.lang="en";t.dir="ltr"}}}});
document.querySelectorAll("section").forEach(function(s){{var last=s.querySelector("h2");s.querySelectorAll(".app").forEach(function(c){{if(w.apps[c.dataset.app]){{last.after(c);last=c}}}})}})}})();
</script></body></html>
''')
print(len(rows), "앱")
