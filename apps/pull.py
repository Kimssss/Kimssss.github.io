#!/usr/bin/env python3
"""앱마다 스토어 글(이름·한 줄)을 저장소에서 가져와 names.tsv 로. 쓰기: python3 apps/pull.py 뒤 python3 apps/make.py

글은 저장소의 store/listing 그대로 쓴다. 스토어에 지금 그 이름으로 떠 있는 언어만 넣는다(검토 중인 언어는 빠지고, 공개된 뒤 다시 돌리면 들어간다).
작업 폴더는 옛 가지일 수 있어 release 가지·main·develop 을 차례로 보고, 스토어에 뜬 이름과 같은 글을 고른다. 스토어를 못 읽으면 names.tsv 를 건드리지 않고 멈춘다."""
import html, os, re, subprocess, sys, time, urllib.request as u
from concurrent.futures import ThreadPoolExecutor
D = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.environ.get("STUDIO_DIR") or os.path.expanduser("~/studio")
# 표 이름 → 글 언어 태그 · 스토어 hl(빈칸으로 여럿) · 보는 나라
LANGS = {"ja": ("ja-JP", "ja", "jp"), "es": ("es-419", "es-419 es", "mx"), "zh_TW": ("zh-TW", "zh-TW", "tw"), "zh_CN": ("zh-CN", "zh-CN", "sg"),
         "pt_BR": ("pt-BR", "pt-BR", "br"), "he": ("iw-IL", "iw he", "il"), "ms": ("ms-MY", "ms ms-MY", "my"), "fil": ("fil", "fil", "ph"),
         **{c: (c, f"{c} {tag}".strip(), gl) for c, tag, gl in (x.split(",") for x in (
             "id,,id hi,hi-IN,in vi,,vn th,,th tr,tr-TR,tr ar,,eg bn,bn-BD,bd ta,ta-IN,in te,te-IN,in mr,mr-IN,in ur,,pk uk,,ua kk,,kz "
             "am,,et az,az-AZ,az gu,,in km,km-KH,kh kn,kn-IN,in ky,ky-KG,kg lo,lo-LA,la ml,ml-IN,in mn,mn-MN,mn my,my-MM,mm ne,ne-NP,np "
             "pa,,in si,si-LK,lk sw,,ke uz,,uz zu,,za").split())}}


def repos():
    """{패키지 끝 이름: 저장소 안 앱 폴더의 (저장소, 폴더)} — 스튜디오 등록부."""
    out = {}
    with open(os.path.join(STUDIO, "apps.tsv"), encoding="utf-8") as f:
        for c in (ln.rstrip("\n").split("\t") for ln in f if ln.strip() and ln[0] != "#"):
            if len(c) > 5 and c[5].startswith("com.haeoreumzoo."):
                out[c[5].rsplit(".", 1)[-1]] = (os.path.expanduser(c[2]), "" if c[3] in ("-", ".") else c[3] + "/")
    return out


def entry(text, tag=None):
    """스토어 글에서 (이름, 한 줄). 여러 언어가 든 파일이면 tag 로 그 언어 절만."""
    if tag:
        heads = [m for m in re.finditer(r"(?m)^## .*$", text)]
        at = next((i for i, m in enumerate(heads) if re.search(rf"\(.*\b{re.escape(tag)}\b.*\)", m[0])), None)
        if at is None:
            return None
        text = text[heads[at].end():heads[at + 1].start() if at + 1 < len(heads) else None]
    got = [re.search(rf"(?s)\*\*{k}\*\*[^\n]*\n+```\n(.+?)\n```", text) for k in ("앱 이름", "간단한 설명")]
    return tuple(re.sub(r" *\n *", " ", m[1].strip()) for m in got) if all(got) else None


def candidates(repo, sub, lang):
    """가지마다 그 언어의 (이름, 한 줄) — 새 release 가지부터."""
    git = lambda *a: subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True).stdout
    refs = git("for-each-ref", "--sort=-committerdate", "--format=%(refname)", "refs/remotes/origin/release").split() + ["refs/remotes/origin/main", "refs/remotes/origin/develop"]
    for ref in refs:
        for path, tag in ((f"{sub}store/listing/{lang}.md", None), (f"{sub}store/listing.md", LANGS[lang][0]), (f"store/listing/{lang}.md", None)):      # 셋째 = Kotlin 앱, 스토어 글이 앱 폴더 밖
            got = entry(git("show", f"{ref}:{path}"), tag)
            if got:
                yield got


def live(pkg, hl, gl):
    """스토어 화면의 앱 이름."""
    for k in range(3):
        try:
            t = u.urlopen(u.Request(f"https://play.google.com/store/apps/details?id=com.haeoreumzoo.{pkg}&hl={hl}&gl={gl}", headers={"User-Agent": "Mozilla/5.0"}), timeout=20).read().decode()
            m = re.search(r'<h1[^>]*>(?:<span[^>]*>)?([^<]+)', t)
            if m:
                return html.unescape(m[1]).strip()
        except OSError:
            pass
        time.sleep(2)
    sys.exit(f"스토어를 못 읽음: {pkg} {hl} — names.tsv 는 그대로")


def main(live=live):
    with open(D + "/apps.tsv", encoding="utf-8") as f:
        pkgs = [ln.split("\t")[0] for ln in f if ln.strip() and ln[0] != "#"]
    where = repos()

    def one(job):
        pkg, lang = job
        have = list(candidates(*where[pkg], lang)) if pkg in where else []
        hit, now = None, ""
        for hl in LANGS[lang][1].split() if have else ():
            now = live(pkg, hl, LANGS[lang][2])
            hit = next((h for h in have if h[0] == now), None)
            if hit:
                break
        return pkg, lang, bool(have), hit, now
    out = []
    with ThreadPoolExecutor(6) as pool:                      # 앱 × 언어가 이백 넘음 — 여섯씩
        for pkg, lang, have, hit, now in pool.map(one, [(p, g) for p in pkgs for g in LANGS]):
            if have:
                print(f"{'✓' if hit else '· 아직 공개 전'} {pkg} {lang}\t{hit[0] if hit else f'스토어에는 「{now}」'}")
            if hit:
                out.append("\t".join((pkg, lang, *hit)))
    with open(D + "/names.tsv", "w", encoding="utf-8") as f:
        f.write("# pull.py 가 쓴다 — 손으로 고치지 않음(원본은 각 저장소의 store/listing)\n# 패키지\t언어\t이름\t한 줄\n" + "\n".join(out) + "\n")


if __name__ == "__main__":
    main()
