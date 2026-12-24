# 앱 모음 페이지 https://kimssss.github.io/apps/
- `?app=<패키지 끝 이름>`(예 `?app=comhwal`) → 그 앱이 맨 위 「영상에 나온 앱」. 모르는 이름이면 보통 화면. 유튜브 댓글이 이 주소를 쓴다(kit/yt).
- 말: 한국어·영어 + 37개(12-24 사용자 "이것도 다국어 필요해 os언어에 맞는걸로"). 폰·브라우저 언어를 따르고 `?lang=ja` 로 정할 수도 있다. 그 말로 된 앱을 먼저 보이고, 그 말이 없는 앱은 영어로. 아랍어·히브리어·우르두어는 오른쪽부터.
- 화면 글 여덟 줄은 `ui.json`(ja·es·zh 는 make.py). 새 언어 = ui.json 한 줄 + pull.py 의 LANGS 한 칸 — 빠지면 시험이 ✗.
- 앱 이름과 한 줄은 `names.tsv` — `pull.py` 가 각 저장소의 스토어 글에서 가져오고, **스토어에 그 이름으로 공개된 언어만** 넣는다. 손으로 고치지 않는다.
- 새 앱 공개: `apps.tsv` 한 줄. 새 앱이나 새 언어 판 공개: `python3 apps/pull.py && python3 apps/make.py && python3 apps/test_apps.py` → push.
