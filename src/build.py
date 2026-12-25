#!/usr/bin/env python3
"""python3 src/build.py  →  docs/ 에 정적 페이지를 만든다(GitHub Pages가 docs/를 게시)."""
import json, html, re
from pathlib import Path
from PIL import Image
from data import ISSUES, LABS, CASES, STAGES, MEANS, ISSUE_PHOTO, TAGS

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs"
IMG = OUT / "assets/img"
E = html.escape
ISS = {i["id"]: i for i in ISSUES}
LAB = {l["id"]: l for l in LABS}
CASE = {c["slug"]: c for c in CASES}
MAIL = "sedgdesigngroup@gmail.com"
NAV = [("issues.html", "의제"), ("approach.html", "방법"), ("labs.html", "실험실"),
       ("projects.html", "프로젝트"), ("about.html", "소개"), ("contact.html", "문의")]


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
<meta name="theme-color" content="#f2f1ec">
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
<p class="copy">© 2026 SEDG Co., Ltd. 새 홈페이지 1차안입니다. 현재 홈페이지는 <a href="https://www.sedesign.kr">www.sedesign.kr</a></p>
</div>
</footer>
<script src="{base}assets/site.js" defer></script>
</body>
</html>
"""
    f = OUT / path
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(doc, encoding="utf-8")


def ask(base="", big=True, value_id="q"):
    ex = ["고령자의 보행안전을 개선하고 싶습니다", "사회공헌을 공공디자인과 연결하고 싶습니다", "골목 흡연 갈등을 줄이고 싶습니다"]
    return f"""<section class="ask"><form class="wrap" action="{base}studio.html" method="get">
<label for="{value_id}">어떤 공공문제를 해결하고 싶으신가요?</label>
<div class="ask-row"><input id="{value_id}" name="q" type="text" autocomplete="off" maxlength="200" placeholder="예: 버스를 기다리는 어르신이 쉴 곳이 없습니다" required><button type="submit">문제 살펴보기</button></div>
<ul class="ex">{"".join(f'<li><a href="{base}studio.html?q={E(x)}">{E(x)}</a></li>' for x in ex)}</ul>
</form></section>"""


def meta(c):
    return f'<p class="meta">{E(ISS[c["issue"]]["ko"])}<span>{STAGES[c["stage"]][0]}</span></p>'


def photo_case(c, base=""):
    n, a = c["imgs"][0]
    return (f'<a class="pc" href="{base}projects/{c["slug"]}.html" data-issues="{" ".join([c["issue"]] + c["also"])}" data-stage="{c["stage"]}">'
            f'<div class="ph">{img(n, a, base)}</div>{meta(c)}<h3>{E(c["title"])}</h3><p>{E(c["p"].split(". ")[0].rstrip("."))}.</p></a>')


def text_case(c, base=""):
    return (f'<a class="tc" href="{base}projects/{c["slug"]}.html" data-issues="{" ".join([c["issue"]] + c["also"])}" data-stage="{c["stage"]}">'
            f'<h3>{E(c["title"])}</h3><p>{E(c["p"].split(". ")[0].rstrip("."))}.</p>{meta(c)}</a>')


def of_issue(i):
    return [c for c in CASES if c["issue"] == i] + [c for c in CASES if i in c["also"]]


# ---------------------------------------------------------------- 첫 화면
def home():
    tabs = "".join(f'<button type="button" role="tab" id="t-{i["id"]}" aria-controls="p-{i["id"]}" aria-selected="{"true" if n == 0 else "false"}"{"" if n == 0 else " tabindex=-1"}>{i["ko"]}</button>' for n, i in enumerate(ISSUES))
    panels = ""
    for n, i in enumerate(ISSUES):
        cs = of_issue(i["id"])
        k, x = ISSUE_PHOTO[i["id"]]; ph = CASE[k]
        pic = f'<a class="ph" href="projects/{ph["slug"]}.html">{img(*ph["imgs"][x])}<span>{E(ph["title"])}</span></a>'
        panels += (f'<div class="panel" role="tabpanel" id="p-{i["id"]}" aria-labelledby="t-{i["id"]}"{"" if n == 0 else " hidden"}>'
                   f'<p class="q">{E(i["q"])}</p>{pic}<p><a class="lk" href="issues.html#{i["id"]}">관련 프로젝트 {len(cs)}건 보기</a></p></div>')
    y = CASE["yongsan-safe-bridge"]
    steps = [("묻고", "보행자와 운전자가 만나는 순간을 살피고 현장에서 의견을 모았습니다.", 1), ("적용하고", "노면의 패턴과 색채, 조명을 결합한 세 가지 안을 이태원 거리에 적용했습니다.", 0),
             ("기록하고", "시선 처리와 양보, 일시정지, 보행자의 머뭇거림을 관찰했습니다.", 2), ("분석합니다", "행태관찰, 설문, 인터뷰를 영상분석과 함께 검토했습니다.", 3)]
    story = "".join(f'<li>{img(*y["imgs"][k])}<h3>{a}</h3><p>{lines(b)}</p></li>' for a, b, k in steps)
    ways = [("디자인", "보행환경과 시인성을 개선합니다"), ("시설·매체", "걸침의자와 휴게시설을 놓습니다"), ("프로그램", "보행환경을 함께 걸으며 점검합니다"),
            ("캠페인", "운전자의 배려 행동을 이끕니다"), ("서비스", "안전한 보행경로를 안내합니다"), ("디지털", "위험한 곳을 제보하고 분석합니다"),
            ("정책·제도", "신호 운영과 설치 기준을 고칩니다"), ("실증", "설치 전후의 행동을 비교합니다")]
    wy = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in ways)
    labs = "".join(f'<li><a href="labs.html#{l["id"]}"><b>{E(l["name"])}</b><span>{E(l["role"])}</span></a></li>' for l in LABS)
    body = f"""<section class="hero wrap">
<h1>공공문제를 발견하고,<br>사회적 변화를 구현합니다.</h1>
<p>SEDG는 사회과학과 AI로 문제를 진단하고, 디자인을 비롯한 여러 수단으로 해결하며, 현장에서 효과를 확인하는 공공문제 해결 전략 그룹입니다.</p>
</section>
{ask()}
<figure class="full">{img("g1.jpg", "보행자를 위한 바닥 표시 위에 전동휠체어 이용자들이 모여 있고 옆에서 어르신들이 쉬고 있는 거리", eager=True)}</figure>

<section class="wrap sec issues-home">
<p class="kick">CURRENT ISSUES</p><h2>우리가 주목하는 사회적 의제</h2>
<div class="tabs"><div role="tablist" aria-label="사회적 의제" aria-orientation="vertical">{tabs}</div><div class="panels">{panels}</div></div>
</section>

<section class="dark"><div class="wrap sec">
<p class="kick">OUR APPROACH</p><h2>하나의 문제, 여러 가지 해결 수단</h2>
<p class="lead">고령자의 보행안전을 예로 들면, 답은 시설 하나로 끝나지 않습니다. 문제를 먼저 진단하고 필요한 수단을 골라 엮습니다.</p>
<dl class="ways">{wy}</dl>
<p><a class="lk" href="approach.html">SEDG의 해결 방법</a></p>
</div></section>

<section class="white"><div class="wrap sec">
<p class="kick">FROM PROBLEM TO EVIDENCE</p><h2>용산 세이프 브릿지는<br>이렇게 진행했습니다</h2><p class="lead">가설: {E(y["h"])}</p>
<ol class="story">{story}</ol>
<p><a class="lk" href="projects/yongsan-safe-bridge.html">프로젝트 자세히 보기</a></p>
</div></section>

<section class="wrap sec split">
<div><p class="kick">LABS &amp; PROGRAMS</p><h2>변화를 만들어가는 실험실</h2>
<p class="lead">프로그램마다 다루는 문제와 함께하는 사람이 다릅니다. 발견한 지식과 실험의 기록은 서로 나눕니다.</p>
<p><a class="lk" href="labs.html">실험실 모두 보기</a></p></div>
<ul class="lablist">{labs}</ul>
</section>

<section class="tint"><div class="wrap sec">
<h2>25년의 현장 경험이<br>새로운 전략의 근거입니다</h2>
<dl class="nums"><div><dt>25년</dt><dd>2001년부터 쌓아 온 공공디자인 전문성</dd></div><div><dt>269건</dt><dd>연구, 용역, 사업을 포함한 수행 프로젝트</dd></div><div><dt>26건</dt><dd>국내외 디자인상과 정부, 지자체 표창</dd></div></dl>
<p><a class="lk" href="about.html">SEDG 소개</a></p>
</div></section>"""
    page("index.html", "SEDG | 공공문제를 발견하고, 사회적 변화를 구현합니다", "사회과학과 AI, 디자인으로 공공문제를 진단하고 현장에서 해결을 확인하는 SEDG", body, "index.html")


# ---------------------------------------------------------------- 의제
def issues():
    s = ""
    for n, i in enumerate(ISSUES):
        cs = of_issue(i["id"])
        k, x = ISSUE_PHOTO[i["id"]]
        rest = "".join(f'<li><a href="projects/{c["slug"]}.html"><b>{E(c["title"])}</b><span>{STAGES[c["stage"]][0]}</span></a></li>' for c in cs)
        s += f"""<section id="{i["id"]}" class="{["", "white"][n % 2]} issue"><div class="wrap sec">
<div class="ih"><p class="kick">{E(i["en"])}</p><h2>{E(i["ko"])}</h2><p class="q">{E(i["q"])}</p><p>{E(i["body"])}</p>
<p><a class="lk" href="studio.html?issue={i["id"]}">이 의제로 문제 제안하기</a></p></div>
<div class="ic"><a class="ph" href="projects/{k}.html">{img(*CASE[k]["imgs"][x])}</a><h3>관련 프로젝트</h3><ul class="plain">{rest}</ul></div>
</div></section>"""
    jump = "".join(f'<a href="#{i["id"]}">{i["ko"]}</a>' for i in ISSUES)
    page("issues.html", "의제 | SEDG", "SEDG가 주목하는 여섯 가지 공공문제와 관련 프로젝트",
         f"""<section class="phead wrap"><p class="kick">ISSUES</p><h1>무엇을 해결해야 하는가</h1>
<p>프로젝트를 디자인의 종류가 아니라 사회의 문제로 다시 나눴습니다. 한 프로젝트가 여러 의제에 걸치기도 합니다.</p><nav class="jump" aria-label="의제 바로가기">{jump}</nav></section>{s}""", "issues.html")


# ---------------------------------------------------------------- 방법
def approach():
    steps = [("문제 발견", "현장 관찰, 시민의 제보, 공공데이터와 정책 의제에서 문제를 찾습니다."),
             ("문제 정의", "누가, 언제, 왜 불편한지 살피고 원인과 제도의 제약을 구분합니다."),
             ("대안 생성", "AI로 가능성을 넓게 살피고, 전문가와 당사자가 함께 좁혀 갑니다."),
             ("현장 실험", "작게 만들어 실제 장소에서 써 보고 빠르게 고칩니다."),
             ("효과 검증", "적용 전후의 행동과 만족을 비교하고, 한계도 함께 적습니다."),
             ("정책 연결", "담당 부서, 예산, 제도와 이어 실험이 사업으로 남게 합니다."),
             ("확산과 학습", "다른 지역에 적용할 조건을 정리하고 다음 문제의 근거로 씁니다.")]
    st = "".join(f"<li><h3>{a}</h3><p>{b}</p></li>" for a, b in steps)
    use = {m: [c for c in CASES if m in c["means"]] for m in MEANS}
    desc = {"디자인": "공간, 시각, 정보를 바꿔 행동의 조건을 만듭니다.", "시설·매체": "거리에서 바로 만나는 시설과 공공매체를 개발합니다.",
            "프로그램": "참여하고 운영하는 활동으로 변화를 이어 갑니다.", "캠페인": "금지 대신 공감으로 행동을 이끕니다.",
            "서비스": "절차와 접점을 고쳐 이용의 어려움을 줄입니다.", "디지털": "기록하고 분석하고 제보하는 도구를 만듭니다.",
            "참여·협력": "당사자와 기관이 함께 결정하는 구조를 짭니다.", "정책·제도": "기준과 계획, 운영 방식을 고칩니다."}
    mt = "".join(f'<tr><th scope="row">{m}</th><td>{desc[m]}</td><td>{" / ".join(f"""<a href="projects/{c["slug"]}.html">{E(c["title"])}</a>""" for c in use[m][:2])}</td></tr>' for m in MEANS)
    page("approach.html", "방법 | SEDG", "문제를 먼저 정의하고 수단을 열어 두며 효과를 확인하는 SEDG의 방법",
         f"""<section class="phead wrap"><p class="kick">APPROACH</p><h1>문제를 먼저,<br>수단은 열어 두고</h1>
<p>공간이 필요할 수도, 캠페인이나 행정 절차의 개선이 필요할 수도 있습니다. SEDG는 결과물을 정해 두지 않고 문제에서 출발합니다.</p></section>
<section class="orange"><div class="wrap sec three"><div><h2>Problem first</h2><p>문제를 먼저 정의합니다</p></div><div><h2>Methods open</h2><p>해결 수단을 열어 둡니다</p></div><div><h2>Impact proven</h2><p>변화의 효과를 확인합니다</p></div></div></section>
<section class="white"><div class="wrap sec"><h2>문제에서 정책까지<br>일곱 단계로 잇습니다</h2><p class="lead">연구보고서는 끝이 아니라 출발점이고, 디자인 시안은 현장에서 확인할 가설입니다.</p><ol class="steps">{st}</ol></div></section>
<section class="wrap sec"><h2>여덟 가지 개입 수단</h2><div class="tw"><table class="means"><thead><tr><th scope="col">수단</th><th scope="col">하는 일</th><th scope="col">적용한 프로젝트</th></tr></thead><tbody>{mt}</tbody></table></div></section>
<section class="dark"><div class="wrap sec"><p class="kick">AI &amp; PEOPLE</p><p class="say">AI는 가능성을 생성하고,<br>사람은 공공의 가치를 판단하며,<br>현장은 그 가능성을 확인합니다.</p>
<p class="lead">AI가 만든 제안과 현장에서 확인한 결과를 구분해 표시합니다. 근거와 검토한 사람을 남기고, 정책의 결정은 권한을 가진 사람이 합니다.</p></div></section>
<section class="white"><div class="wrap sec split"><div><h2>현장에서 다듬은 도구</h2></div><dl class="defs"><div><dt>4단계 11모듈 프로세스</dt><dd>탐색, 정의, 개발, 실행을 잇는 SEDG의 기본 과정입니다.</dd></div><div><dt>Tactical Urbanism + Public Space Acupuncture</dt><dd>작고 빠른 실험을 꼭 필요한 지점에 놓습니다.</dd></div><div><dt>캔디 다이어그램</dt><dd>이해관계자가 함께 결정하는 공동디자인 5단계입니다.</dd></div><div><dt>Key Book</dt><dd>주요 결정을 기록해 담당자가 바뀌어도 기준을 이어 갑니다.</dd></div></dl></div></section>""", "approach.html")


# ---------------------------------------------------------------- 실험실
def labs():
    s = ""
    for l in LABS:
        cs = "".join(f'<li><a href="projects/{k}.html">{E(CASE[k]["title"])}</a></li>' for k in l["cases"])
        s += f"""<article id="{l["id"]}" class="lab"><div><h2>{E(l["name"])}</h2><p class="state{' on' if l["state"] != "준비 중" else ''}">{l["state"]}</p></div>
<div><p class="role">{E(l["role"])}</p><p>{E(l["body"])}</p><p class="who">함께하는 곳: {E(l["who"])}</p>
{f'<p><a class="lk" href="{l["url"]}">웹사이트 열기</a></p>' if l["url"] else ""}</div>
<div>{f'<h3>관련 프로젝트</h3><ul class="plain">{cs}</ul>' if cs else ""}</div></article>"""
    page("labs.html", "실험실 | SEDG", "공공문제를 실행으로 옮기는 SEDG의 실험실과 프로그램",
         f"""<section class="phead wrap"><p class="kick">LABS &amp; PROGRAMS</p><h1>실험실과 실행 프로그램</h1><p>각 프로그램은 고유한 문제와 협력자를 갖고 독립적으로 움직입니다. 아직 준비 중인 프로그램도 함께 소개합니다.</p></section>
<figure class="full">{img("g4.jpg", "고층 건물 사이 잔디 위에 파라솔과 텐트를 놓고 시민들이 쉬는 모습", eager=True)}</figure>
<section class="wrap sec labs">{s}</section>{ask()}""", "labs.html")


# ---------------------------------------------------------------- 프로젝트
def projects():
    f1 = "".join(f'<button type="button" data-f="{i["id"]}" aria-pressed="false">{i["ko"]}</button>' for i in ISSUES)
    f2 = "".join(f'<button type="button" data-s="{k}" aria-pressed="false">{v[0]}</button>' for k, v in STAGES.items())
    page("projects.html", "프로젝트 | SEDG", "의제와 진행 단계로 찾아보는 SEDG 프로젝트",
         f"""<section class="phead wrap"><p class="kick">PROJECTS</p><h1>문제와 변화의 기록</h1><p>무엇을 만들었는지보다 어떤 문제를 어떻게 다뤘는지 적었습니다. 계획, 도구, 실증, 조성 가운데 어디까지 진행했는지도 표시합니다.</p></section>
<section class="wrap filters" aria-label="프로젝트 찾기"><div role="group" aria-label="의제"><b>의제</b><button type="button" data-f="" aria-pressed="true">전체</button>{f1}</div><div role="group" aria-label="진행 단계"><b>단계</b><button type="button" data-s="" aria-pressed="true">전체</button>{f2}</div><p class="count" role="status"></p></section>
<section class="wrap grid">{"".join(photo_case(c) for c in CASES if c["imgs"])}</section>
<section class="white"><div class="wrap sec tlist">{"".join(text_case(c) for c in CASES if not c["imgs"])}</div></section>
<section class="wrap sec"><p>여기에는 공개 자료가 있는 프로젝트 {len(CASES)}건을 담았습니다. 2006년부터의 전체 이력은 <a class="in" href="https://www.sedesign.kr/history.html">연혁 페이지</a>에서 볼 수 있습니다.</p></section>""", "projects.html")
    for n, c in enumerate(CASES):
        i = ISS[c["issue"]]
        rows = [("문제", "Problem", c["p"]), ("가설", "Hypothesis", c["h"]), ("전략", "Strategy", c["s"]), ("개입", "Intervention", c["i"]),
                ("실험", "Experiment", c["e"]), ("근거", "Evidence", c["v"]), ("정책 연결", "Policy", c["c"])]
        ims = c["imgs"]
        rw = "".join(f'<section class="{"hyp" if a == "가설" else ""}"><h2>{a}<span lang="en">{b}</span></h2><p>{lines(t)}</p></section>' for a, b, t in rows if t)
        hero = f'<figure class="lead-img">{img(*ims[0], base="../", eager=True)}<figcaption>{E(ims[0][1])}</figcaption></figure>' if ims else ""
        more = f'<section class="wrap more">{"".join(f"<figure>{img(*x, base="../")}<figcaption>{E(x[1])}</figcaption></figure>" for x in ims[1:])}</section>' if len(ims) > 1 else ""
        info = [("대상지", c["place"]), ("시기", c["when"]), ("발주·협력", c["client"]), ("의제", ", ".join(ISS[x]["ko"] for x in [c["issue"]] + c["also"])), ("개입 수단", ", ".join(c["means"])), ("진행 단계", STAGES[c["stage"]][0])]
        inf = "".join(f"<div><dt>{a}</dt><dd>{E(b)}</dd></div>" for a, b in info if b)
        rel = [x for x in of_issue(c["issue"]) if x is not c][:3]
        note = '<p class="note">가설은 프로젝트의 방향을 문제 해결의 관점에서 다시 정리한 문장입니다.</p>' if c["h"] else ""
        page(f'projects/{c["slug"]}.html', f'{c["title"]} | SEDG', c["p"],
             f"""<section class="phead wrap"><p class="kick"><a href="../issues.html#{i["id"]}">{E(i["ko"])}</a></p><h1>{E(c["title"])}</h1></section>
<div class="wrap case{" pic" if hero else ""}">{hero}<dl class="info">{inf}</dl><div class="rows">{rw}{note}</div></div>{more}
<section class="white"><div class="wrap sec"><h2>같은 의제의 다른 프로젝트</h2><div class="tlist">{"".join(text_case(x, "../") for x in rel)}</div></div></section>""", "projects.html")


# ---------------------------------------------------------------- 문제 제안(스튜디오)
def studio():
    d = dict(issues=[{k: i[k] for k in ("id", "ko", "q", "kw", "causes", "means", "test", "measure", "check", "lab")} for i in ISSUES],
             labs={l["id"]: dict(name=l["name"], role=l["role"], state=l["state"]) for l in LABS},
             cases=[dict(slug=c["slug"], title=c["title"], issues=[c["issue"]] + c["also"], stage=STAGES[c["stage"]][0], text=" ".join([c["title"], c["p"], c["s"], c["i"], c["place"], TAGS.get(c["slug"], "")]), v=c["v"]) for c in CASES], mail=MAIL)
    data = json.dumps(d, ensure_ascii=False).replace("</", "<\\/")
    roles = "".join(f'<label><input type="radio" name="role" value="{r}"{" checked" if r == "공공기관" else ""}><span>{r}</span></label>' for r in ("공공기관", "기업", "시민", "연구자"))
    iss = "".join(f'<option value="{i["id"]}">{i["ko"]}</option>' for i in ISSUES)
    page("studio.html", "문제 제안하기 | SEDG", "해결하고 싶은 공공문제를 적으면 관련 사례와 실험의 초안을 정리합니다",
         f"""<section class="phead wrap"><p class="kick">PUBLIC PROBLEM STUDIO</p><h1>해결하고 싶은 문제를<br>들려주세요</h1><p>문제를 적으면 가까운 의제와 SEDG의 사례, 작은 실험의 초안을 정리해 드립니다.</p></section>
<section class="orange"><form id="studio" class="wrap sec">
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
    ch = [("무엇을 디자인하는가", "어떤 문제를 해결하는가"), ("디자인 유형별 포트폴리오", "사회 의제별 프로젝트"), ("완성된 이미지", "문제, 가설, 실험, 변화의 기록"), ("한 번의 용역과 보고서", "이어서 운영하는 프로그램"), ("클라이언트 소개", "협력과 참여")]
    t = "".join(f"<tr><td>{a}</td><td><b>{b}</b></td></tr>" for a, b in ch)
    page("about.html", "소개 | SEDG", "2001년부터 공공디자인을 실천해 온 SEDG의 정체성과 연혁",
         f"""<section class="phead wrap"><p class="kick">ABOUT SEDG</p><h1>디자인 회사에서<br>공공문제 해결 그룹으로</h1><p>㈜에스이디자인그룹은 사회와 공공의 가치를 위한 디자인을 실천해 온 공공디자인 전문기업입니다. 이제 디자인을 중요한 전문성으로 지니면서, 문제에 맞는 더 넓은 수단을 함께 씁니다.</p></section>
<figure class="full about">{img("about.jpg", "SEDG 로고 조형물이 놓인 사무실 입구", eager=True)}</figure>
<section class="white"><div class="wrap sec split"><div><h2>무엇이 달라지나</h2></div><div class="tw"><table class="chg"><thead><tr><th scope="col">지금까지</th><th scope="col">앞으로</th></tr></thead><tbody>{t}</tbody></table></div></div></section>
<section class="tint"><div class="wrap sec"><h2>경험과 전문성</h2><dl class="nums six"><div><dt>25년</dt><dd>공공디자인 전문성</dd></div><div><dt>269건</dt><dd>수행 프로젝트</dd></div><div><dt>26건</dt><dd>디자인상과 표창</dd></div><div><dt>10권</dt><dd>전문 저서</dd></div><div><dt>21명</dt><dd>전문인력</dd></div><div><dt>50여 곳</dt><dd>함께한 기초지자체</dd></div></dl><p class="note">자료: SEDG 홈페이지(2026)</p></div></section>
<section class="wrap sec split"><div><h2>걸어온 길</h2><p><a class="lk" href="https://www.sedesign.kr/history.html">전체 연혁과 수상 보기</a></p></div><dl class="hist">{h}</dl></section>{ask()}""", "about.html")


def contact():
    ty = [("지방자치단체·공공기관", "공공문제 진단, 진흥계획의 실행, 현장 실증", "사업 개요, 대상지, 예상 일정", "공공기관 협업 문의"),
          ("기업", "사회공헌과 공공디자인의 연결, 산업현장 안전디자인", "관심 분야, 대상 장소, 협력 범위", "기업 협업 문의"),
          ("연구자·전문가", "공동 연구, 실험 설계와 평가, 포럼과 강연", "연구 주제, 기간, 소속", "연구 협력 문의"),
          ("시민", "생활 속 불편의 제안, 실험 참여", "장소와 상황, 겪은 불편", "시민 제안"),
          ("채용", "공공디자인 기획, 공간, 그래픽, 연구 직군", "이력서, 포트폴리오(PDF)", "채용 문의")]
    r = "".join(f'<article><h2>{a}</h2><p>{b}</p><p class="need">보내 주실 것: {c}</p><p><a class="lk" href="mailto:{MAIL}?subject={E(f"[{d}] ")}">메일 쓰기</a></p></article>' for a, b, c, d in ty)
    page("contact.html", "문의 | SEDG", "지자체, 기업, 연구자, 시민의 협업 문의",
         f"""<section class="phead wrap"><p class="kick">PARTNER WITH US</p><h1>함께 풀 문제가<br>있으신가요?</h1><p>누구와 함께하는 일인지 알려 주시면 맞는 담당자가 회신드립니다.</p></section>
<section class="wrap ctypes">{r}</section>
<section class="white"><div class="wrap sec"><dl class="nums addr"><div><dt><a href="mailto:{MAIL}">{MAIL}</a></dt><dd>메일</dd></div><div><dt><a href="tel:+8225292870">02-529-2870</a></dt><dd>평일 09:00–18:00</dd></div><div><dt>마포구 성암로 330</dt><dd>DMC첨단산업센터 618호</dd></div></dl></div></section>{ask()}""", "contact.html")


if __name__ == "__main__":
    for f in (OUT / "projects").glob("*.html"):
        f.unlink()
    home(); issues(); approach(); labs(); projects(); studio(); about(); contact()
    (OUT / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
    (OUT / ".nojekyll").touch()
    print(len(list(OUT.rglob("*.html"))), "pages")
