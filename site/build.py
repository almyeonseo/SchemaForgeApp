"""소개 사이트와 설명서, 릴리스 노트, 사용 조건을 _site에 만든다: python site/build.py

설명서 원문은 docs/*.md 그대로다. 목차와 절 설명은 docs/README.md의 표에서, 위 메뉴·색·테마는 index.html에서 가져온다.
릴리스 노트는 GitHub 릴리스 글에서 가져온다. 읽지 못하면 실패해 지금 배포된 사이트가 남는다.
깨진 링크, 목차에 없는 쪽, 없는 그림이 있으면 실패한다.
"""
# shortcut: 설명서가 쓰는 마크다운만 읽는다. 각주·HTML·중첩 인용처럼 새 문법이 필요해지면 markdown-it-py로 바꾼다.
import html, json, os, re, shutil, struct, sys
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import unquote, urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"
REPO = "https://github.com/almyeonseo/SchemaForgeApp"

def read(p): return (ROOT / p).read_text(encoding="utf-8")

# ---- 마크다운 -> HTML ----

KEY = r"(?:Ctrl|Cmd|Shift|Alt|Option|Control|F\d{1,2}|Esc|Tab|Space|Enter|Home|End|PageUp|PageDown|Delete|[A-Z]|[←→↑↓.,/'\[\]])"
KEYS = re.compile(rf"(?!.$|Table)(?:{KEY}\+)*{KEY}(?:, (?:{KEY}\+)*{KEY})?|[←→↑↓]")
ITEM = re.compile(r"^(\s*)([-*]|\d+\.)\s+(.*)")
ALERTS = {"NOTE": "참고", "IMPORTANT": "중요", "WARNING": "주의"}

def plain(t):
    return re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t).replace("`", "").replace("**", "")

def slug(t):  # GitHub가 제목에 붙이는 앵커와 같아야 원문의 링크가 두 곳에서 모두 열린다
    return re.sub(r"[^\w\- ]", "", plain(t).lower()).replace(" ", "-")

def href(u):
    if u.startswith("http"): return u
    if u.startswith("../README.md"): return "../index.html#scope"
    return re.sub(r"\.md(?=#|$)", ".html", re.sub(r"^README\.md", "index.md", u))

def code(t):
    if KEYS.fullmatch(t): return ", ".join('<span class="keys">' + "+".join(f"<kbd>{html.escape(k)}</kbd>" for k in chord.split("+")) + "</span>" for chord in t.split(", "))
    ui = ' class="ui"' if re.search("[가-힣]", t) else ""  # 화면 문구는 본문 글꼴로 보인다
    return f"<code{ui}>{html.escape(t)}</code>"

def inline(t):
    codes = []
    def keep(m): codes.append(code(m[2].strip())); return f"\0{len(codes) - 1}\0"
    t = html.escape(re.sub(r"(`+)(.+?)\1", keep, t), quote=False)
    t = re.sub(r"\[((?:[^\[\]]|\[[^\]]*\])*)\]\(([^)]+)\)", lambda m: f'<a href="{href(m[2])}">{m[1]}</a>', t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    return re.sub(r"\0(\d+)\0", lambda m: codes[int(m[1])], t)

def figure(alt, src):
    w, h = struct.unpack(">II", (ROOT / "docs" / src).read_bytes()[16:24])
    return (f'<figure><a href="{src}"><img src="{src}" width="{w}" height="{h}" loading="lazy" alt="{html.escape(alt)}"></a>'
            f'<figcaption aria-hidden="true">{inline(alt)}</figcaption></figure>')

def blocks(L, ids):
    o, i = [], 0
    while i < len(L):
        l = L[i]
        if not l.strip(): i += 1; continue
        if l.lstrip().startswith("```"):
            j, ind = i + 1, len(l) - len(l.lstrip())
            while not L[j].lstrip().startswith("```"): j += 1
            o.append('<pre tabindex="0"><code>' + html.escape("\n".join(x[ind:] for x in L[i + 1:j])) + "</code></pre>"); i = j + 1; continue
        if m := re.match(r"(#+) (.*)", l):
            s = slug(m[2]); n = ids.get(s, 0); ids[s] = n + 1
            if n: s += f"-{n}"
            o.append(f'<h{len(m[1])} id="{s}">{inline(m[2])}</h{len(m[1])}>'); i += 1; continue
        if m := re.fullmatch(r"!\[(.*)\]\(([^)]+)\)", l.strip()):
            o.append(figure(m[1], m[2])); i += 1; continue
        if l.startswith("|"):
            rows = []
            while i < len(L) and L[i].startswith("|"):
                rows.append([c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", L[i].strip()[1:-1])]); i += 1
            row = lambda tag, r: "<tr>" + "".join(f"<{tag}>{inline(c)}</{tag}>" for c in r) + "</tr>"
            o.append('<div class="roll" tabindex="0" role="region" aria-label="표"><table><thead>' + row('th scope="col"', rows[0]).replace('</th scope="col">', "</th>")
                     + "</thead><tbody>" + "".join(row("td", r) for r in rows[2:]) + "</tbody></table></div>"); continue
        if l.startswith(">"):
            q = []
            while i < len(L) and L[i].startswith(">"): q.append(L[i][1:].strip()); i += 1
            kind = re.fullmatch(r"\[!(\w+)\]", q[0])[1]
            o.append(f'<div class="alert {kind.lower()}" role="note"><b>{ALERTS[kind]}</b>{blocks(q[1:], ids)}</div>'); continue
        if m := ITEM.match(l):
            base, tag, items = len(m[1]), "ol" if m[2][0].isdigit() else "ul", []
            while i < len(L):
                m = ITEM.match(L[i])
                nxt = ITEM.match(L[i + 1]) if i + 1 < len(L) else None
                if m and len(m[1]) == base: items.append([m[3]]); i += 1
                elif L[i].startswith(" " * (base + 2)) and L[i].strip(): items[-1].append(L[i][base + 2:]); i += 1
                elif not L[i].strip() and i + 1 < len(L) and (L[i + 1].startswith(" " * (base + 2)) or nxt and len(nxt[1]) == base): items[-1].append(""); i += 1
                else: break
            def li(x):
                k = 1
                while k < len(x) and x[k].strip() and not ITEM.match(x[k]) and not x[k].lstrip().startswith("```"): k += 1
                return "<li>" + inline(" ".join(y.strip() for y in x[:k])) + blocks(x[k:], ids) + "</li>"
            o.append(f"<{tag}>" + "".join(map(li, items)) + f"</{tag}>"); continue
        p = []
        while i < len(L) and L[i].strip() and not re.match(r"#+ |\||>|\s*```", L[i]) and not (p and ITEM.match(L[i])): p.append(L[i].strip()); i += 1
        o.append("<p>" + inline(" ".join(p)) + "</p>")
    return "\n".join(o)

# ---- 목차와 소개 사이트에서 가져오는 것 ----

home_md = read("docs/README.md")
chapters = []
for ch, no, name, f, desc in re.findall(r"^\|([^|]*)\| \[(\S+) ([^\]]+)\]\(([^)]+)\.md\) \| (.*) \|$", home_md, re.M):
    if ch.strip(): chapters.append((ch.strip(), []))
    chapters[-1][1].append((no, name, f, desc))
flat = [(ch, *x) for ch, xs in chapters for x in xs]
version = re.search(r"이 설명서는 ([\d.]+) 기준", home_md)[1]

index = read("index.html")
def cut(pattern): return re.search(pattern, index, re.S)[0]
css = re.search(r"<style>(.*?)</style>", index, re.S)[1]
base_css = css[:css.index("/* 첫 화면: 화면 전체가")] + "\n".join(l for l in css.split("\n") if l.startswith("footer"))
up = lambda s: s.replace('src="images/', 'src="../images/').replace('srcset="images/', 'srcset="../images/').replace('href="#main"', 'href="../index.html"').replace('href="#', 'href="../index.html#').replace('href="releases/"', 'href="../releases/"')
fonts = cut(r'<link rel="preconnect".*?display=swap">')
dark = cut(r"<style data-dark.*?</script>")
site = re.search(r'<link rel="canonical" href="([^"]+)">', index)[1]
share = cut(r'<meta property="og:image" .*?<meta name="twitter:card"[^>]*>')
colors = cut(r'<meta name="theme-color".*?content="#ffffff">')
header = up(cut(r'<header class="top">.*?</header>\n<script>.*?</script>')).replace('<a href="docs/">', '<a href="index.html" aria-current="true">')
footer = up(cut(r"<footer>.*?</footer>")).replace('href="docs/"', 'href="index.html"')
assert 'aria-current="true"' in header, "index.html 위 메뉴에 docs/ 링크가 없다"

# ---- 쪽 ----

def sidebar(cur):
    o = [f'<a class="home" href="index.html"{"" if cur else " aria-current=page"}>설명서 처음</a>']
    for ch, xs in chapters:
        o.append(f'<details{" open" if any(x[2] == cur for x in xs) else ""}><summary>{ch.split(". ", 1)[1]}</summary><ul>' + "".join(
            f'<li><a href="{f}.html"{" aria-current=page" if f == cur else ""}><i>{no}</i>{name}</a></li>' for no, name, f, _ in xs) + "</ul></details>")
    return "".join(o)

def url(name): return site + "docs/" + ("" if name == "index.html" else name)

def shell(cur, title, desc, main, onpage=""):
    here = url(f"{cur}.html" if cur else "index.html")
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{here}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{here}">
{share}
<link rel="icon" type="image/svg+xml" href="../images/logo-small.svg">
{colors}
{fonts}
<style>{base_css}</style>
<link rel="stylesheet" href="docs.css">
{dark}
</head>
<body>
<a class="skip" href="#main">본문으로 건너뛰기</a>
{header}
<div class="wrap">
<div class="side">
<div class="tools">
<button class="find" id="find" type="button" hidden><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M10.5 4a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13zm5 11.5L21 21" fill="none" stroke="currentColor" stroke-width="2"/></svg><span>설명서 검색</span><kbd>Ctrl K</kbd></button>
<input type="checkbox" id="menu" class="sr"><label for="menu">목차</label>
<nav class="toc" aria-label="설명서 목차">{sidebar(cur)}</nav>
</div>
</div>
<main id="main" class="{'doc' if cur else 'start'}">
{main}
</main>
{onpage}
</div>
{footer}
<dialog id="search" aria-label="설명서 검색"><form method="dialog"><input id="q" type="search" placeholder="검색어를 입력하세요" aria-label="검색어" autocomplete="off"><button>닫기</button></form><div id="hits" aria-live="polite"></div></dialog>
<dialog id="zoom" aria-label="그림 크게 보기"><form method="dialog"><button>닫기</button></form><img alt=""></dialog>
<script src="docs.js"></script>
</body>
</html>
"""

def split(f):
    """원문을 위쪽 안내와 본문으로 나눈다. 이전·다음 줄과 장 안 목록은 목차와 겹쳐 버린다."""
    head, no, name, body = re.fullmatch(r"# [^\n]*\n(.*?)\n## (\S+) ([^\n]*)\n(.*)", read(f"docs/{f}.md"), re.S).groups()
    paras = [p.strip() for p in head.split("\n\n")]
    paras = [p for p in paras if p and not p.startswith(("[목차]", "- ["))]
    note = [re.sub(r"^이 장은 SchemaForge [\d.]+ 기준입니다\. ?", "", p) for p in paras if p.startswith("이 장")]
    return no, name, "\n\n".join(p for p in paras if not p.startswith("이 장")) + "\n\n" + body, [n for n in note if n]

def section(k):
    ch, no, name, f, desc = flat[k]
    mno, mname, md, note = split(f)
    assert (mno, mname) == (no, name), f"{f}.md 제목이 목차와 다르다: {mno} {mname}"
    body = blocks(md.split("\n"), {slug(f"{no} {name}"): 1})
    body = re.sub(r"(</?h)([34])\b", lambda m: m[1] + str(int(m[2]) - 1), body)
    heads = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body)
    onpage = '<nav class="here" aria-label="이 페이지에서"><b>이 페이지에서</b>' + "".join(f'<a href="#{i}">{re.sub("<[^>]+>", "", t)}</a>' for i, t in heads) + "</nav>" if len(heads) > 1 else ""
    link = lambda j, cls, word: f'<a class="{cls}" href="{flat[j][3]}.html"><small>{word}</small>{flat[j][2]}</a>' if 0 <= j < len(flat) else ""
    main = f"""<p class="crumb"><a href="index.html">설명서</a><span aria-hidden="true">/</span>{ch.split(". ", 1)[1]}</p>
<h1 id="{slug(f"{no} {name}")}"><span>{no}</span> {name}</h1>
<p class="lead">{inline(desc)}</p>
{body}
{"".join(f'<p class="side-note">{inline(n)}</p>' for n in note)}
<nav class="pn" aria-label="이전과 다음">{link(k - 1, "prev", "이전")}{link(k + 1, "next", "다음")}</nav>
<p class="fix"><span>SchemaForge {version} 기준</span><a href="{REPO}/blob/main/docs/{f}.md">GitHub에서 원문 보기</a><a href="{REPO}/issues">문서 오류 알리기</a></p>"""
    return shell(f, f"{name} | SchemaForge 설명서", plain(desc), main, onpage), body

def start():
    title, intro, guide = re.search(r"^# (.+?)\n\n(.+?)\n\n(.+?)\n\n\|", home_md, re.S).groups()
    quick, steps, tail = re.search(r"\n## ([^\n]+)\n\n(.*?)\n\n(> .*)", home_md, re.S).groups()
    para = lambda s: blocks(s.split("\n"), {})
    chs = "".join(f'<section><h2 id="ch{k + 1}">{ch.split(". ", 1)[1]}</h2><ul>' + "".join(
        f'<li><a href="{f}.html">{name}</a><span>{inline(desc)}</span></li>' for _, name, f, desc in xs) + "</ul></section>" for k, (ch, xs) in enumerate(chapters))
    return shell(None, "SchemaForge 사용 설명서", plain(" ".join(intro.split())), f"""<div class="hero"><p class="crumb">SchemaForge {version} 기준</p>
<h1>{title.replace("SchemaForge ", "")}</h1><div class="lead">{para(intro)}</div></div>
<section class="quick"><h2 id="{slug(quick)}">{quick}</h2>{para(steps)}</section>
<div class="chapters"><div class="guide">{para(guide)}</div>{chs}</div>
<div class="tail">{para(tail)}</div>""")

def missing():
    """404.html. 어떤 깊이의 주소에서도 열리므로 링크를 사이트 맨 위부터 적는다."""
    root = urlparse(site).path
    absolute = lambda s: re.sub(r'\b(src|srcset|href)="(?!https?:)(?:#main(?="))?', rf'\1="{root}', s)
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>페이지를 찾을 수 없습니다 | SchemaForge</title>
<link rel="icon" type="image/svg+xml" href="{root}images/logo-small.svg">
{colors}
{fonts}
<style>{base_css}
body {{ min-height: 100vh; display: flex; flex-direction: column; }}
main {{ flex: 1; display: grid; align-items: center; }}
main .in {{ width: 100%; }}
h1 {{ font-size: clamp(2rem, 4.4vw, 3.5rem); margin: 12px 0 20px; }}
.acts {{ display: flex; flex-wrap: wrap; gap: 12px; margin-top: 36px; }}
@media (max-width: 960px) {{ .top nav {{ display: none; }} .top .logo {{ margin-right: auto; }} }}
</style>
{dark}
</head>
<body>
<a class="skip" href="#main">본문으로 건너뛰기</a>
{absolute(cut(r'<header class="top">.*?</header>\n<script>.*?</script>'))}
<main id="main" class="band"><div class="in">
<p class="text"><code>404</code></p>
<h1>찾는 페이지가 없습니다.</h1>
<p class="text">주소가 바뀌었거나 잘못 적혔을 수 있습니다. 설명서를 찾고 있었다면 목차에서 다시 찾아보세요.</p>
<div class="acts"><a class="btn" href="{root}docs/">설명서 목차 보기</a><a class="btn line" href="{root}">소개 화면으로</a></div>
</div></main>
{absolute(cut(r"<footer>.*?</footer>"))}
</body>
</html>
"""

def page(path, title, desc, main):
    """설명서 밖의 쪽(릴리스 노트, 사용 조건) 하나."""
    title += " | SchemaForge"
    head = up(cut(r'<header class="top">.*?</header>\n<script>.*?</script>')).replace('href="docs/"', 'href="../docs/"').replace(f'<a href="../{path}/">', f'<a href="../{path}/" aria-current="true">')
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{site}{path}/">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{site}{path}/">
{share}
<link rel="icon" type="image/svg+xml" href="../images/logo-small.svg">
{colors}
{fonts}
<style>{base_css}</style>
<link rel="stylesheet" href="../docs/docs.css">
{dark}
</head>
<body>
<a class="skip" href="#main">본문으로 건너뛰기</a>
{head}
<main id="main" class="news">
{main}
</main>
{up(cut(r"<footer>.*?</footer>")).replace('href="docs/"', 'href="../docs/"')}
</body>
</html>
"""

def releases(pages):
    """releases/index.html. 최근 다섯 버전의 바뀐 점을 보인다."""
    token = os.environ.get("GITHUB_TOKEN")  # 배포 서버는 주소를 함께 써서 토큰 없이는 조회 한도에 걸릴 수 있다
    ask = Request(REPO.replace("github.com", "api.github.com/repos") + "/releases?per_page=20", headers={"Authorization": f"Bearer {token}"} if token else {})
    with urlopen(ask, timeout=20) as r: rels = json.load(r)
    rels = [r for r in rels if not r["draft"] and not r["prerelease"]][:5]
    ids = {n: set(re.findall(r'\bid="([^"]+)"', p)) for n, p in pages.items()}
    def local(m):  # 설명서 링크는 사이트로 돌린다. 그사이 없어진 제목이면 쪽만, 없어진 쪽이면 원래 주소를 연다
        page = m[1] + ".html"
        if page not in pages: return m[0]
        return f"../docs/{page}" + (m[2] if m[2] and unquote(m[2][1:]) in ids[page] else "")
    used, items = {}, []
    for k, rel in enumerate(rels):
        body, ver = rel["body"].replace("\r\n", "\n"), rel["tag_name"].lstrip("v")
        intro = body.split("\n\n")[0].split("앱이다. ", 1)[-1].split("앱입니다. ", 1)[-1]
        md = re.search(r"^## 바뀐 점\n(.*?)(?=^## |\Z)", body, re.S | re.M)[1]
        md = re.sub(r"https://github\.com/almyeonseo/SchemaForge(?:App|-releases)/blob/main/docs/([\w-]+)\.md(#[^)]*)?", local, md)
        day = datetime.fromisoformat(rel["published_at"].rstrip("Z")) + timedelta(hours=9)
        items.append(f"""<details{"" if k else " open"}><summary><h2 id="{ver}">{ver}</h2><time datetime="{day:%Y-%m-%d}">{day:%Y년} {day.month}월 {day.day}일</time><span>{inline(intro)}</span></summary>
<div class="doc">{blocks(md.split(chr(10)), used)}
<p><a href="{rel["html_url"]}">알려진 제약과 전체 글 보기(GitHub)</a></p></div></details>""")
    return page("releases", "릴리스 노트", "SchemaForge의 새 버전에서 바뀐 점을 버전마다 모았습니다.", f"""<h1>릴리스 노트</h1>
<p class="lead">버전마다 새로워진 점을 소개합니다. 새 버전은 <a href="../index.html#get">내려받기</a>에서 받으세요.</p>
{"".join(items)}
<p class="more"><a href="{REPO}/releases">이전 버전 모두 보기(GitHub)</a></p>""")

def terms():
    """terms/index.html. 원문은 TERMS.md다."""
    head, rest = read("TERMS.md").split("\n\n", 2)[1:]
    return page("terms", "사용 조건", "SchemaForge를 쓰거나 나눠 줄 때의 조건입니다.", f"""<h1>사용 조건</h1>
<p class="lead">{inline(head)}</p>
<div class="doc">{blocks(rest.split(chr(10)), {})}</div>""")

def entries(k, body):
    """검색 자료: 제목마다 하나씩."""
    _, no, name, f, desc = flat[k]
    text = lambda h: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"</?(?:a|code|kbd|span|strong)\b[^>]*>", "", h)))).strip()
    parts = re.split(r'<h([23]) id="([^"]+)">(.*?)</h\1>', body)
    out = [[f"{f}.html", name, "", plain(desc) + " " + text(parts[0])]]
    for j in range(1, len(parts), 4): out.append([f"{f}.html#{parts[j + 1]}", name, text(parts[j + 2]), text(parts[j + 3])])
    return out

def check(pages):
    ids = {n: set(re.findall(r'\bid="([^"]+)"', p)) for n, p in pages.items()}
    bad = [f"목차에 없는 쪽: {f.name}" for f in (ROOT / "docs").glob("*.md") if f.stem != "README" and f.stem + ".html" not in pages]
    for n, p in pages.items():
        for h in re.findall(r'<a [^>]*href="([^"]+)"', p):
            t, _, a = h.partition("#")
            if h.startswith("http") or h == "../releases/": continue
            if t.startswith("../"):
                if not (ROOT / t[3:]).exists() or a and f'id="{a}"' not in index: bad.append(f"{n}: {h}")
            elif (t or n) not in pages or a and unquote(a) not in ids[t or n]: bad.append(f"{n}: {h}")
    return bad

def main():
    pages, found = {"index.html": start()}, []
    for k in range(len(flat)):
        page, body = section(k)
        pages[flat[k][3] + ".html"] = page
        found += entries(k, body)
    if bad := check(pages): sys.exit("\n".join(bad))
    news = releases(pages)
    shutil.rmtree(OUT, ignore_errors=True)
    (OUT / "docs").mkdir(parents=True)
    (OUT / "releases").mkdir()
    (OUT / "terms").mkdir()
    (OUT / "releases" / "index.html").write_text(news, encoding="utf-8", newline="\n")
    (OUT / "terms" / "index.html").write_text(terms(), encoding="utf-8", newline="\n")
    shutil.copy(ROOT / "index.html", OUT)
    shutil.copytree(ROOT / "images", OUT / "images")
    (OUT / "404.html").write_text(missing(), encoding="utf-8", newline="\n")
    for f in ("docs.css", "docs.js"): shutil.copy(ROOT / "site" / f, OUT / "docs")
    for n, p in pages.items(): (OUT / "docs" / n).write_text(p, encoding="utf-8", newline="\n")
    (OUT / "docs" / "search.json").write_text(json.dumps(found, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    urls = "".join(f"<url><loc>{u}</loc></url>\n" for u in [site, site + "releases/", site + "terms/", *map(url, pages)])
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n', encoding="utf-8", newline="\n")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {site}sitemap.xml\n", encoding="utf-8", newline="\n")
    print(f"_site에 설명서 {len(pages)}쪽, 검색 항목 {len(found)}개를 만들었다")

if __name__ == "__main__": main()
