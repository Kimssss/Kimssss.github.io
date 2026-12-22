#!/usr/bin/env python3
"""apps.tsv → index.html · 아이콘(i/<패키지>.png 192px, 스토어 og:image). 쓰기: python3 apps/make.py"""
import html, os, re, subprocess, urllib.request as u
D = os.path.dirname(os.path.abspath(__file__)); e = html.escape
rows = [l.rstrip("\n").split("\t") for l in open(D + "/apps.tsv", encoding="utf-8") if l.strip() and l[0] != "#"]
for r in rows:
    f = f"{D}/i/{r[0]}.png"
    if not os.path.exists(f):
        t = u.urlopen(u.Request(f"https://play.google.com/store/apps/details?id=com.haeoreumzoo.{r[0]}&hl=ko", headers={"User-Agent": "Mozilla/5.0"}), timeout=20).read().decode()
        open(f, "wb").write(u.urlopen(re.search(r'og:image" content="([^"]+)', t)[1], timeout=30).read())
        subprocess.run(["sips", "-s", "format", "png", "-Z", "192", f], check=True, capture_output=True)
def card(r):
    return f'''<a class="app" data-app="{r[0]}" href="https://play.google.com/store/apps/details?id=com.haeoreumzoo.{r[0]}"><img src="i/{r[0]}.png" alt="" width="72" height="72"><span class="t"><b data-en="{e(r[4])}">{e(r[2])}</b><small data-en="{e(r[5])}">{e(r[3])}</small></span><span class="go" data-en="Get">받기</span></a>'''
sec = lambda i, ko, en: f'<section id="{i}"><h2 data-en="{en}">{ko}</h2>' + "\n".join(card(r) for r in rows if r[1] == i.rstrip("s")) + "</section>"
open(D + "/index.html", "w", encoding="utf-8").write(f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>혼자만드는앱 · Solo-Made Apps</title><meta name="description" content="혼자 만드는 게임과 시험 공부 앱 모음">
<meta property="og:title" content="혼자만드는앱"><meta property="og:description" content="혼자 만드는 게임과 시험 공부 앱"><meta property="og:image" content="https://kimssss.github.io/apps/i/me.png">
<style>
:root{{--bg:#1c2748;--card:#273459;--ink:#fff;--sub:#b9c3df;--sun:#ffc845;--on:#1c2748}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font-family:system-ui,-apple-system,"Apple SD Gothic Neo","Noto Sans KR",sans-serif;line-height:1.45;word-break:keep-all}}
main{{max-width:960px;margin:0 auto;padding:28px 18px 56px}}
header{{display:flex;align-items:center;gap:16px;margin-bottom:22px}}header img{{border-radius:50%}}
h1{{font-size:1.6rem;margin:0}}header p{{margin:4px 0 0;color:var(--sub)}}
nav{{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:8px}}nav a{{background:var(--sun);color:var(--on);font-weight:700;text-decoration:none;text-align:center;padding:14px 8px;border-radius:14px}}
h2{{font-size:1.15rem;margin:28px 0 12px;color:var(--sun)}}section{{scroll-margin-top:8px}}
.app{{display:flex;align-items:center;gap:14px;background:var(--card);color:inherit;text-decoration:none;border-radius:18px;padding:12px;margin-bottom:10px}}
.app img{{border-radius:16px;flex:none;box-shadow:0 0 0 1px #ffffff2e}}.t{{flex:1;min-width:0}}.t b{{display:block;font-size:1.08rem;overflow-wrap:anywhere}}.t small{{display:block;color:var(--sub);font-size:.9rem;margin-top:2px}}
.go{{flex:none;border:2px solid var(--sun);color:var(--sun);font-weight:700;border-radius:999px;padding:8px 14px}}
a:focus-visible{{outline:3px solid #fff;outline-offset:3px}}.app:active{{transform:scale(.985)}}
#picked{{grid-column:1/-1}}#picked .app{{background:#33437a;border:2px solid var(--sun);padding:16px}}#picked img{{width:96px;height:96px}}#picked b{{font-size:1.25rem}}#picked .go{{background:var(--sun);color:var(--on)}}
footer{{color:var(--sub);font-size:.88rem;margin-top:30px}}
@media(min-width:760px){{main{{display:grid;grid-template-columns:1fr 1fr;column-gap:22px}}header,nav,footer{{grid-column:1/-1}}}}
@media(prefers-reduced-motion:no-preference){{html{{scroll-behavior:smooth}}}}
</style></head><body><main>
<header><img src="i/me.png" alt="" width="76" height="76"><div><h1 data-en="Solo-Made Apps">혼자만드는앱</h1><p data-en="Try one and tell me what you think. I'll keep improving it.">써 보고 의견 주시면 개선할게요</p></div></header>
<nav><a href="#games" data-en="Games">게임</a><a href="#exams" data-en="Exam prep">시험 공부</a></nav>
<section id="picked" hidden><h2 data-en="From the video">영상에 나온 앱</h2></section>
{sec("games", "게임", "Games")}
{sec("exams", "시험 공부", "Exam prep (Korean)")}
<footer data-en="All apps are free with ads, for Android. The exam apps are not affiliated with any exam organizer.">모두 안드로이드 앱이고, 광고가 있는 무료 앱이에요. 시험 앱은 시험을 주관하는 기관과 관계없어요.</footer>
</main><script>
// 주소 끝 ?app=<앱> → 그 앱을 맨 위로(영상 댓글에서 온 사람). 모르는 이름이면 보통 화면.
(function(){{var k=new URLSearchParams(location.search).get("app"),c=null;document.querySelectorAll(".app").forEach(function(n){{if(n.dataset.app===k)c=n}});if(c){{var p=document.getElementById("picked");p.appendChild(c);p.hidden=false;var m=document.querySelector("main");m.insertBefore(p,m.querySelector("nav"))}}}})();
if(!(navigator.language||"ko").toLowerCase().startsWith("ko")){{document.documentElement.lang="en";document.querySelectorAll("[data-en]").forEach(function(n){{n.textContent=n.dataset.en}})}}
</script></body></html>
''')
print(len(rows), "앱")
