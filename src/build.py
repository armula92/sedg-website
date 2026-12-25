#!/usr/bin/env python3
"""python3 src/build.py  →  docs/ 에 정적 페이지를 만든다(GitHub Pages가 docs/를 게시)."""
import json, html, re
from pathlib import Path
from PIL import Image
from programs import PROGRAMS, PICK
from data import ISSUES, CASES, STAGES, MEANS, ISSUE_PHOTO, TAGS

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs"
IMG = OUT / "assets/img"
E = html.escape
ISS = {i["id"]: i for i in ISSUES}
PROG = {l["id"]: l for l in PROGRAMS}
CASE = {c["slug"]: c for c in CASES}
MAIL = "sedgdesigngroup@gmail.com"
NAV = [("index.html", "프로그램"), ("issues.html", "의제"), ("projects.html", "프로젝트"), ("about.html", "소개"), ("contact.html", "문의")]


def lines(t):
    """짧은 문장 묶음은 문장마다 새 줄에서 시작한다."""
    return re.sub(r"(?<=[.?!]) +", "<br>", E(t))


def img(name, alt, base="", cls="", eager=False):
    w, h = Image.open(IMG / name).size
    return (f'<img src="{base}assets/img/{name}" width="{w}" height="{h}" alt="{E(alt)}"'
            f'{f" class={cls}" if cls else ""}{"" if eager else " loading=lazy"} decoding="async">')


def page(path, title, desc, body, cur="", cls=""):
    base = "../" * path.count("/")
    nav = "".join(f'<a href="{base}{h}"{" aria-current=page" if h == cur else ""}>{t}</a>' for h, t in NAV)
    doc = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="{base}assets/img/sedg-symbol.svg" type="image/svg+xml">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="{base}assets/site.css">
</head>
<body class="{cls}">
<a class="skip" href="#main">본문으로 건너뛰기</a>
<header class="top">
<a class="logo" href="{base}index.html"><img src="{base}assets/img/logo.png" width="640" height="179" alt="SEDG 첫 화면"></a>
<button class="menu" type="button" aria-expanded="false" aria-controls="nav">메뉴</button>
<nav id="nav" aria-label="주요 메뉴">{nav}<a class="go" href="{base}studio.html"{" aria-current=page" if cur == "studio.html" else ""}>문제 제안하기</a></nav>
</header>
<main id="main">
{body}
</main>
<footer class="foot">
<div class="wrap">
<p class="foot-line">Problem first.<br>Methods open.<br>Impact proven.</p>
<div><h2>SEDG Co., Ltd.</h2><p>㈜에스이디자인그룹<br>Socio-Environmental Design Group</p></div>
<div><h2>문의</h2><p><a href="mailto:{MAIL}">{MAIL}</a><br><a href="tel:+8225292870">02-529-2870</a></p></div>
<div><h2>위치</h2><p>서울특별시 마포구 성암로 330<br>DMC첨단산업센터 618호</p></div>
<p class="copy">© 2026 SEDG Co., Ltd. 새 홈페이지 2차안입니다. 현재 홈페이지는 <a href="https://www.sedesign.kr">www.sedesign.kr</a></p>
</div>
</footer>
<script src="{base}assets/site.js" defer></script>
</body>
</html>
"""
    f = OUT / path
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(doc, encoding="utf-8")


def preview(p, base=""):
    k = p.get("preview")
    if "img" in p:
        return f'<div class="pv ph">{img(p["img"][0], p["img"][1], base, eager=True)}</div>'
    if k == "ask":
        return f'''<form class="pv ask" action="{base}studio.html" method="get"><label for="q">어떤 공공문제를 해결하고 싶으신가요?</label><input id="q" name="q" type="text" aria-label="어떤 공공문제를 해결하고 싶으신가요?" maxlength="200" autocomplete="off" placeholder="예: 어르신이 쉴 곳이 없습니다" required><button type="submit">정리해 보기</button></form>'''
    if k == "talk":
        return '<ul class="pv talk"><li>우리 동네에서 가장 불편한 길은 어디인가요?</li><li>먼저 바꾼다면 무엇부터 할까요?</li><li>바뀐 뒤에 정말 나아졌나요?</li></ul>'
    if k == "pick":
        return f'''<dl class="pv mini">{"".join(f"<div><dt>{a}</dt><dd>{o[0]}</dd></div>" for a, o in PICK)}</dl>'''
    return '<p class="pv quote">도시가 더워질수록 그늘은 누구의 몫이 되어야 할까?</p>'


def prog_card(p, base=""):
    return (f'<article class="card {p["tone"]}" id="{p["id"]}"><div class="tx"><h2><a href="{base}programs/{p["id"]}.html">{E(p["name"])}</a></h2>'
            f'<p>{E(p["role"])}</p></div>{preview(p, base)}</article>')


def of_issue(i):
    return [c for c in CASES if c["issue"] == i] + [c for c in CASES if i in c["also"]]


def first(t):
    return t.split(". ")[0].rstrip(".") + "."


def case_card(c, base=""):
    ph = c["imgs"][0] if c["imgs"] else None
    top = f'<p class="tag"><span>{E(ISS[c["issue"]]["ko"])}</span><span>{STAGES[c["stage"]][0]}</span></p><h3><a href="{base}projects/{c["slug"]}.html">{E(c["title"])}</a></h3>'
    low = f'<div class="pv ph">{img(*ph, base=base)}</div>' if ph else f'<p class="pv say2">{E(first(c["p"]))}</p>'
    return f'<article class="card case-c {"photo" if ph else "gray"}" data-issues="{" ".join([c["issue"]] + c["also"])}" data-stage="{c["stage"]}"><div class="tx">{top}</div>{low}</article>'


def issue_card(i, base=""):
    k, x = ISSUE_PHOTO[i["id"]]
    ph = ("g1.jpg", "보행자를 위한 바닥 표시 위에 모인 전동휠체어 이용자들") if i["id"] == "ageing" else CASE[k]["imgs"][x]
    return (f'<article class="card photo iss"><div class="tx"><h3><a href="{base}issues.html#{i["id"]}">{E(i["ko"])}</a></h3><p>{E(i["q"])}</p></div>'
            f'<div class="pv ph">{img(*ph, base=base)}</div></article>')


# ---------------------------------------------------------------- 첫 화면
def home():
    pick = ["mental-care", "seocho-toolkit", "industrial-safety", "sdif-2025"]
    body = f"""<section class="wrap wall-sec"><h1>공공문제를 발견하고, 사회적 변화를 구현합니다</h1>
<div class="wall">{"".join(prog_card(p) for p in PROGRAMS)}</div></section>
<section class="wrap sec"><div class="hd"><h2>우리가 주목하는 의제</h2><a class="lk" href="issues.html">의제 모두 보기</a></div><div class="cards three-up">{"".join(issue_card(i) for i in ISSUES)}</div></section>
<section class="wrap sec"><div class="hd"><h2>문제를 풀어 온 프로젝트</h2><a class="lk" href="projects.html">프로젝트 {len(CASES)}건 보기</a></div><div class="cards">{"".join(case_card(CASE[k]) for k in pick)}</div></section>"""
    page("index.html", "SEDG | 공공문제를 발견하고, 사회적 변화를 구현합니다", "공공디자인 실험실부터 Public AI까지, 공공문제를 해결하는 SEDG의 여덟 가지 프로그램", body, "index.html", "home")


# ---------------------------------------------------------------- 프로그램 8쪽
def programs():
    for n, p in enumerate(PROGRAMS):
        nx = PROGRAMS[(n + 1) % 8]; pr = PROGRAMS[n - 1]
        does = "".join(f'<div class="card gray sm"><h3>{E(a)}</h3><p>{E(b)}</p></div>' for a, b in p["does"])
        flow = "".join(f"<li>{E(x)}</li>" for x in p["flow"])
        gets = "".join(f"<li>{E(x)}</li>" for x in p["gets"])
        cs = f'<section class="wrap sec"><h2>관련 프로젝트</h2><div class="cards">{"".join(case_card(CASE[k], "../") for k in p["cases"])}</div></section>' if p["cases"] else ""
        url = p.get("url")
        ext = f'<a class="btn" href="{url[1]}">{E(url[0])}</a>' if url else ""
        side = preview(p, "../")
        if p.get("preview") == "pick":
            sel = "".join(f'''<div><label for="k{i}">{a}</label><select id="k{i}">{"".join(f"<option>{x}</option>" for x in o)}</select></div>''' for i, (a, o) in enumerate(PICK))
            side = f'<div class="pv picker" id="picker">{sel}<output for="k0 k1 k2 k3"></output></div>'
        note = f'<p class="note">{E(p["note"])}</p>' if p.get("note") else ""
        page(f'programs/{p["id"]}.html', f'{p["name"]} | SEDG', p["role"],
             f"""<div class="wrap"><section class="card big {p["tone"]}"><div class="tx"><p class="tag"><span>{E(p["en"])}</span><span>{p["state"]}</span></p><h1>{E(p["name"])}</h1><p class="role">{E(p["role"])}</p></div>{side}</section></div>
<section class="wrap sec duo"><h2>{E(p["problem"])}</h2><div><p class="lead">{E(p["intro"])}</p>{note}<p class="btns"><a class="btn{" sub" if url else ""}" href="mailto:{MAIL}?subject={E("[" + p["name"] + " 문의] ")}">함께하기 문의</a>{ext}</p></div></section>
<section class="wrap"><h2 class="mb">하는 일</h2><div class="cards three-up">{does}</div></section>
<section class="wrap sec"><div class="cards half"><div class="card tint sm"><h3>진행 순서</h3><ol class="flow">{flow}</ol></div><div class="card gray sm"><h3>받아 보는 것</h3><ul class="dots">{gets}</ul><p class="who">함께하는 곳: {E(p["who"])}</p></div></div></section>{cs}
<nav class="wrap pn" aria-label="다른 프로그램"><a href="{pr["id"]}.html"><span>이전 프로그램</span><b>{E(pr["name"])}</b></a><a href="{nx["id"]}.html"><span>다음 프로그램</span><b>{E(nx["name"])}</b></a></nav>""", "index.html")


# ---------------------------------------------------------------- 의제
def issues():
    s = ""
    for i in ISSUES:
        cs = of_issue(i["id"])
        s += f"""<section id="{i["id"]}" class="wrap sec"><div class="duo"><div><h2>{E(i["ko"])}</h2><p class="q">{E(i["q"])}</p></div><div><p class="lead">{E(i["body"])}</p><p class="btns"><a class="btn sub" href="studio.html?issue={i["id"]}">이 의제로 문제 제안하기</a></p></div></div>
<div class="cards">{"".join(case_card(c) for c in cs[:4])}</div>{f'<p><a class="lk" href="projects.html?issue={i["id"]}">관련 프로젝트 {len(cs)}건 모두 보기</a></p>' if len(cs) > 4 else ""}</section>"""
    jump = "".join(f'<a href="#{i["id"]}">{i["ko"]}</a>' for i in ISSUES)
    page("issues.html", "의제 | SEDG", "SEDG가 주목하는 여섯 가지 공공문제와 관련 프로젝트",
         f"""<section class="phead wrap"><h1>무엇을 해결해야 하는가</h1><p>프로젝트를 디자인의 종류가 아니라 사회의 문제로 나눴습니다. 한 프로젝트가 여러 의제에 걸치기도 합니다.</p><nav class="jump" aria-label="의제 바로가기">{jump}</nav></section>{s}""", "issues.html")


# ---------------------------------------------------------------- 프로젝트
def projects():
    f1 = "".join(f'<button type="button" data-f="{i["id"]}" aria-pressed="false">{i["ko"]}</button>' for i in ISSUES)
    f2 = "".join(f'<button type="button" data-s="{k}" aria-pressed="false">{v[0]}</button>' for k, v in STAGES.items())
    page("projects.html", "프로젝트 | SEDG", "의제와 진행 단계로 찾아보는 SEDG 프로젝트",
         f"""<section class="phead wrap"><h1>문제와 변화의 기록</h1><p>어떤 문제를 어떻게 다뤘는지, 계획과 도구, 실증, 조성 가운데 어디까지 진행했는지 함께 적었습니다.</p></section>
<section class="wrap filters" aria-label="프로젝트 찾기"><div role="group" aria-label="의제"><b>의제</b><button type="button" data-f="" aria-pressed="true">전체</button>{f1}</div><div role="group" aria-label="진행 단계"><b>단계</b><button type="button" data-s="" aria-pressed="true">전체</button>{f2}</div><p class="count" role="status"></p></section>
<section class="wrap cards list">{"".join(case_card(c) for c in CASES)}</section>
<p class="wrap sec">2006년부터의 전체 이력은 <a class="in" href="https://www.sedesign.kr/history.html">연혁 페이지</a>에서 볼 수 있습니다.</p>""", "projects.html")
    for c in CASES:
        i = ISS[c["issue"]]
        rows = [("문제", c["p"], "gray"), ("가설", c["h"], "or"), ("전략", c["s"], "gray"), ("개입", c["i"], "gray"),
                ("실험", c["e"], "gray"), ("근거", c["v"], "tint"), ("정책 연결", c["c"], "gray")]
        ims = c["imgs"]
        rw = "".join(f'<section class="card sm step {k}"><h2>{a}</h2><p>{lines(t)}</p></section>' for a, t, k in rows if t)
        more = f'<section class="wrap more">{"".join(f"<figure>{img(*x, base="../")}<figcaption>{E(x[1])}</figcaption></figure>" for x in ims[1:])}</section>' if len(ims) > 1 else ""
        info = [("대상지", c["place"]), ("시기", c["when"]), ("발주·협력", c["client"]), ("의제", ", ".join(ISS[x]["ko"] for x in [c["issue"]] + c["also"])), ("개입 수단", ", ".join(c["means"])), ("진행 단계", STAGES[c["stage"]][0])]
        inf = "".join(f"<div><dt>{a}</dt><dd>{E(b)}</dd></div>" for a, b in info if b)
        hero = f'<figure class="lead-img">{img(*ims[0], base="../", eager=True)}<figcaption>{E(ims[0][1])}</figcaption></figure>' if ims else ""
        rel = [x for x in of_issue(c["issue"]) if x is not c][:4]
        progs = [p for p in PROGRAMS if c["slug"] in p["cases"]]
        pl = "".join(f'<a class="lk" href="../programs/{p["id"]}.html">{E(p["name"])}</a>' for p in progs)
        note = '<p class="note wrap">가설은 프로젝트의 방향을 문제 해결의 관점에서 다시 정리한 문장입니다.</p>' if c["h"] else ""
        page(f'projects/{c["slug"]}.html', f'{c["title"]} | SEDG', c["p"],
             f"""<section class="phead wrap"><p class="tag"><a href="../issues.html#{i["id"]}">{E(i["ko"])}</a></p><h1>{E(c["title"])}</h1></section>
<div class="wrap chead{" pic" if hero else ""}">{hero}<div><dl class="info">{inf}</dl>{f'<p class="pl"><span>프로그램</span>{pl}</p>' if pl else ""}</div></div>
<div class="wrap steps">{rw}</div>{note}{more}
<section class="wrap sec"><h2 class="mb">같은 의제의 다른 프로젝트</h2><div class="cards">{"".join(case_card(x, "../") for x in rel)}</div></section>""", "projects.html")


# ---------------------------------------------------------------- 문제 제안(스튜디오)
def studio():
    d = dict(issues=[{k: i[k] for k in ("id", "ko", "q", "kw", "causes", "means", "test", "measure", "check", "lab")} for i in ISSUES],
             labs={l["id"]: dict(name=l["name"], role=l["role"], state=l["state"]) for l in PROGRAMS},
             cases=[dict(slug=c["slug"], title=c["title"], issues=[c["issue"]] + c["also"], stage=STAGES[c["stage"]][0], text=" ".join([c["title"], c["p"], c["s"], c["i"], c["place"], TAGS.get(c["slug"], "")]), v=c["v"]) for c in CASES], mail=MAIL)
    data = json.dumps(d, ensure_ascii=False).replace("</", "<\\/")
    roles = "".join(f'<label><input type="radio" name="role" value="{r}"{" checked" if r == "공공기관" else ""}><span>{r}</span></label>' for r in ("공공기관", "기업", "시민", "연구자"))
    iss = "".join(f'<option value="{i["id"]}">{i["ko"]}</option>' for i in ISSUES)
    page("studio.html", "문제 제안하기 | SEDG", "해결하고 싶은 공공문제를 적으면 관련 사례와 실험의 초안을 정리합니다",
         f"""<section class="phead wrap"><p class="tag"><a href="programs/publicai.html">Public AI 시범 기능</a></p><h1>해결하고 싶은 문제를<br>들려주세요</h1><p>문제를 적으면 가까운 의제와 SEDG의 사례, 작은 실험의 초안을 정리해 드립니다.</p></section>
<section class="wrap"><form id="studio" class="card or">
<label class="big" for="problem">어떤 문제인가요?</label><textarea id="problem" rows="3" maxlength="600" required placeholder="예: 시장 앞 횡단보도에서 어르신들이 신호를 기다리다 차도로 내려섭니다"></textarea>
<div class="opts"><fieldset><legend>어디에 속해 계신가요?</legend><div class="radios">{roles}</div></fieldset>
<div><label for="region">지역</label><input id="region" type="text" maxlength="40" placeholder="예: 서울 광진구"></div>
<div><label for="pick">의제</label><select id="pick"><option value="">자동으로 찾기</option>{iss}</select></div></div>
<button type="submit">정리해 보기</button>
</form></section>
<section id="out" class="wrap sec" tabindex="-1" aria-live="polite"><p class="lead">시범 기능입니다. 지금은 생성형 AI가 아니라 낱말을 기준으로 SEDG의 의제와 사례를 찾아 줍니다. 입력한 내용은 이 화면 안에서만 쓰이고 저장되거나 전송되지 않습니다.</p></section>
<script type="application/json" id="data">{data}</script>""", "studio.html")


# ---------------------------------------------------------------- 소개·문의
def about():
    hist = [("2001", "디자인스튜디오 SE2로 시작했습니다."), ("2003", "법인으로 전환하고 산업디자인전문회사로 등록했습니다."), ("2009", "국제공공디자인대상 Best of the Best를 수상했습니다."),
            ("2012", "기업부설 공공디자인연구소로 인정받았습니다."), ("2016", "수원시 안전한 골목만들기 10원칙 연구로 대한민국 공공디자인대상 학술부문 대상을 받았습니다."), ("2018", "파장초등학교 안전통학로 프로젝트로 대한민국 국토대전 국무총리상을 받았습니다."),
            ("2020", "㈜에스이디자인그룹으로 이름을 바꿨습니다."), ("2022", "시흥 re:wave로 iF Design Award를 수상했습니다."), ("2023", "원자력발전소 안전디자인으로 더나은도시디자인대상 최우수상을 받았습니다."),
            ("2025", "Seoul Design X로 iF Design Award를 수상하고, 대한민국디자인대상 산업통상자원부 장관 표창을 받았습니다."), ("지금", "공공디자인에서 쌓은 경험을 공공문제 해결 전략으로 넓히고 있습니다.")]
    h = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in hist)
    steps = [("문제 발견", "현장 관찰, 시민의 제보, 공공데이터에서 문제를 찾습니다."), ("문제 정의", "누가, 언제, 왜 불편한지 살피고 원인을 구분합니다."), ("대안 생성", "AI로 넓게 살피고 전문가와 당사자가 함께 좁힙니다."), ("현장 실험", "작게 만들어 실제 장소에서 써 보고 고칩니다."),
             ("효과 검증", "적용 전후를 비교하고 한계도 함께 적습니다."), ("정책 연결", "부서, 예산, 제도와 이어 사업으로 남게 합니다."), ("확산과 학습", "다른 지역에 적용할 조건을 정리합니다.")]
    st = "".join(f'<div class="card gray sm"><h3>{a}</h3><p>{b}</p></div>' for a, b in steps)
    pr = "".join(f'<div class="card {k} sm"><h2>{a}</h2><p>{b}</p></div>' for a, b, k in [("Problem first", "문제를 먼저 정의합니다", "or"), ("Methods open", "해결 수단을 열어 둡니다", "ink"), ("Impact proven", "변화의 효과를 확인합니다", "tint")])
    nums = "".join(f'<div class="card gray sm num"><p>{a}</p><h3>{b}</h3></div>' for a, b in [("25년", "공공디자인 전문성"), ("269건", "수행 프로젝트"), ("26건", "디자인상과 표창"), ("10권", "전문 저서")])
    page("about.html", "소개 | SEDG", "문제를 먼저 정의하고 수단을 열어 두는 SEDG의 정체성과 방법, 연혁",
         f"""<section class="phead wrap"><h1>디자인 회사에서<br>공공문제 해결 그룹으로</h1><p>㈜에스이디자인그룹은 사회와 공공의 가치를 위한 디자인을 실천해 온 전문기업입니다. 디자인을 중요한 전문성으로 지니면서, 문제에 맞는 더 넓은 수단을 함께 씁니다.</p></section>
<section class="wrap"><div class="cards three-up">{pr}</div></section>
<section class="wrap sec"><h2 class="mb">문제에서 정책까지 잇는 과정</h2><div class="cards">{st}<div class="card ink sm"><p class="quote">AI는 가능성을 생성하고, 사람은 가치를 판단하며, 현장은 확인합니다.</p></div></div></section>
<section class="wrap"><h2 class="mb">경험과 전문성</h2><div class="cards">{nums}</div><p class="note">자료: SEDG 홈페이지(2026)</p></section>
<section class="wrap sec duo"><div><h2>걸어온 길</h2><p><a class="lk" href="https://www.sedesign.kr/history.html">전체 연혁과 수상 보기</a></p></div><dl class="hist">{h}</dl></section>""", "about.html")


def contact():
    ty = [("지방자치단체·공공기관", "공공문제 진단, 진흥계획의 실행, 현장 실증", "사업 개요, 대상지, 예상 일정", "공공기관 협업 문의"),
          ("기업", "사회공헌과 공공디자인의 연결, 산업현장 안전디자인", "관심 분야, 대상 장소, 협력 범위", "기업 협업 문의"),
          ("연구자·전문가", "공동 연구, 실험 설계와 평가, 포럼과 강연", "연구 주제, 기간, 소속", "연구 협력 문의"),
          ("시민", "생활 속 불편의 제안, 실험 참여", "장소와 상황, 겪은 불편", "시민 제안"),
          ("채용", "공공디자인 기획, 공간, 그래픽, 연구 직군", "이력서, 포트폴리오(PDF)", "채용 문의")]
    r = "".join(f'<article class="card gray sm"><h2>{a}</h2><p>{b}</p><p class="need">보내 주실 것: {c}</p><p><a class="lk" href="mailto:{MAIL}?subject={E(f"[{d}] ")}">메일 쓰기</a></p></article>' for a, b, c, d in ty)
    page("contact.html", "문의 | SEDG", "지자체, 기업, 연구자, 시민의 협업 문의",
         f"""<section class="phead wrap"><h1>함께 풀 문제가<br>있으신가요?</h1><p>누구와 함께하는 일인지 알려 주시면 맞는 담당자가 회신드립니다.</p></section>
<section class="wrap"><div class="cards three-up ctypes">{r}<article class="card ink sm"><h2>연락처</h2><p><a class="in" href="mailto:{MAIL}">{MAIL}</a><br><a href="tel:+8225292870">02-529-2870</a><br>평일 09:00–18:00</p><p>서울특별시 마포구 성암로 330<br>DMC첨단산업센터 618호</p></article></div></section><div class="sec"></div>""", "contact.html")


if __name__ == "__main__":
    for f in OUT.rglob("*.html"):
        f.unlink()
    home(); programs(); issues(); projects(); studio(); about(); contact()
    (OUT / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
    (OUT / ".nojekyll").touch()
    print(len(list(OUT.rglob("*.html"))), "pages")
