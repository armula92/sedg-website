"use strict";
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];

// 모바일 메뉴
const menu = $(".menu"), nav = $("#nav");
menu.onclick = () => { const o = nav.classList.toggle("open"); menu.setAttribute("aria-expanded", o); menu.textContent = o ? "닫기" : "메뉴"; };

// 의제 탭
const tabs = $$("[role=tab]");
const pick = t => tabs.forEach(x => { const on = x === t; x.setAttribute("aria-selected", on); x.tabIndex = on ? 0 : -1; $("#" + x.getAttribute("aria-controls")).hidden = !on; });
tabs.forEach((t, i) => {
  t.onclick = () => pick(t);
  t.onkeydown = e => { const d = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key]; if (!d) return; e.preventDefault(); const n = tabs[(i + d + tabs.length) % tabs.length]; pick(n); n.focus(); };
});

// 프로젝트 필터 (projects.html?issue=safety 로 바로 열 수 있다)
const filters = $(".filters");
if (filters) {
  let f = "", s = "";
  const draw = () => {
    let n = 0;
    $$("[data-issues]").forEach(c => { c.hidden = (f && !c.dataset.issues.split(" ").includes(f)) || (s && c.dataset.stage !== s); n += !c.hidden; });
    $$("[data-f]", filters).forEach(b => b.setAttribute("aria-pressed", b.dataset.f === f));
    $$("[data-s]", filters).forEach(b => b.setAttribute("aria-pressed", b.dataset.s === s));
    $(".grid").hidden = !$(".grid > :not([hidden])");
    $(".tlist").parentElement.hidden = !$(".tlist > :not([hidden])");
    $(".count").textContent = n ? `프로젝트 ${n}건` : "조건에 맞는 프로젝트가 없습니다. 의제나 단계를 바꿔 보세요.";
  };
  filters.onclick = e => { const b = e.target.closest("button"); if (!b) return; if ("f" in b.dataset) f = b.dataset.f; else s = b.dataset.s; draw(); };
  const q = new URLSearchParams(location.search).get("issue"); if ($$("[data-f]", filters).some(b => b.dataset.f === q)) f = q || "";
  draw();
}

// 문제 스튜디오: 낱말 기준 분류. 뒤에 생성형 AI를 붙일 때는 analyse()만 바꾼다.
const form = $("#studio");
if (form) {
  const D = JSON.parse($("#data").textContent), out = $("#out"), P = new URLSearchParams(location.search);
  const el = (tag, text, cls) => { const e = document.createElement(tag); if (text) e.textContent = text; if (cls) e.className = cls; return e; };
  const words = t => (t.toLowerCase().match(/[가-힣a-z0-9]{2,}/g) || []);

  function analyse(text, forced) {
    const t = text.toLowerCase();
    const ranked = D.issues.map(i => ({ i, hit: i.kw.split(" ").filter(k => t.includes(k)) })).sort((a, b) => b.hit.length - a.hit.length);
    const top = forced ? ranked.find(r => r.i.id === forced) : ranked[0];
    if (!forced && !top.hit.length) return null;
    const keys = [...top.hit, ...words(text).filter(w => w.length > 2 && !w.startsWith("공공")).map(w => w.slice(0, 3))];
    const cases = D.cases.filter(c => c.issues.includes(top.i.id))
      .map(c => ({ c, n: keys.filter(k => c.text.toLowerCase().includes(k)).length * 2 + (c.issues[0] === top.i.id) + (/실증|조성/.test(c.stage)) * 0.5 }))
      .sort((a, b) => b.n - a.n).slice(0, 3).map(x => x.c);
    return { issue: top.i, hit: top.hit, cases, second: forced ? null : (ranked[1].hit.length ? ranked[1].i : null) };
  }

  function block(title, node) { const s = el("section"); s.append(el("h3", title), node); return s; }
  function list(items) { const u = el("ul", "", "dots"); items.forEach(x => u.append(el("li", x))); return u; }

  function show(text, role, region) {
    out.replaceChildren();
    const r = analyse(text, $("#pick").value);
    if (!r) {
      out.append(el("h2", "가까운 의제를 찾지 못했습니다"), el("p", "누가, 어디에서, 어떤 불편을 겪는지 조금 더 적거나 위에서 의제를 직접 골라 주세요.", "lead"));
      return;
    }
    const I = r.issue, lab = D.labs[role === "기업" ? (I.id === "safety" ? "safety" : "publicin") : I.lab];
    const h = el("div", "", "res-h"), h2 = el("h2"); h2.append(el("small", "가까운 의제"), I.ko);
    h.append(h2, el("p", I.q, "q"));
    const why = el("p", (r.hit.length ? `「${r.hit.slice(0, 4).join("」, 「")}」을 기준으로 찾았습니다.` : "직접 고른 의제입니다.") + (r.second ? ` 「${r.second.ko}」과도 이어질 수 있습니다.` : ""), "lead");
    const g = el("div", "", "res");
    g.append(block("먼저 확인할 원인 가설", list(I.causes)));
    const dl = el("dl", "", "kv"); I.means.forEach(([a, b]) => { const d = el("div"); d.append(el("dt", a), el("dd", b)); dl.append(d); });
    g.append(block("살펴볼 해결 수단", dl));
    const cs = el("ul", "", "plain"); r.cases.forEach(c => { const li = el("li"), a = el("a"); a.href = `projects/${c.slug}.html`; a.append(el("b", `${c.title} (${c.stage})`), el("span", c.v)); li.append(a); cs.append(li); });
    g.append(block("SEDG의 관련 사례와 근거", cs));
    const t = el("div"); t.append(el("p", I.test)); const m = list(I.measure); m.style.marginTop = ".9rem"; t.append(m);
    g.append(block("작은 실험의 초안", t));
    g.append(block("시작하기 전 확인할 것", list(I.check)));
    const l = el("div"); l.append(el("p", lab.name, "role"), el("p", `${lab.role}. ${lab.state === "준비 중" ? "아직 준비 중인 프로그램이라 문의로 먼저 상의해 주세요." : ""}`));
    g.append(block("어울리는 프로그램", l));
    const memo = [`[문제] ${text}`, region && `[지역] ${region}`, `[제안자] ${role}`, `[가까운 의제] ${I.ko}`, "", "[원인 가설]", ...I.causes.map(x => "- " + x), "", "[해결 수단]", ...I.means.map(x => `- ${x[0]}: ${x[1]}`), "", "[실험 초안]", I.test, ...I.measure.map(x => "- " + x), "", "[관련 사례]", ...r.cases.map(c => "- " + c.title), "", "SEDG 문제 스튜디오에서 낱말 기준으로 정리한 초안이며, 전문가 검토 전입니다."].filter(x => x !== undefined && x !== "" || x === "").filter(Boolean).join("\n");
    const act = el("div", "", "act"), mail = el("a", "SEDG에 메일로 상의하기"), copy = el("button", "내용 복사");
    mail.href = `mailto:${D.mail}?subject=${encodeURIComponent("[문제 제안] " + (region ? region + " " : "") + I.ko)}&body=${encodeURIComponent(memo)}`;
    copy.type = "button"; copy.onclick = async () => { try { await navigator.clipboard.writeText(memo); copy.textContent = "복사했습니다"; } catch { copy.textContent = "복사하지 못했습니다"; } };
    act.append(mail, copy);
    out.append(h, why, g, act, el("p", "생성형 AI가 아닌 낱말 기준의 시범 정리입니다. 원인과 실험은 검증된 결과가 아니라 논의를 시작하기 위한 초안입니다. 입력한 내용은 저장되거나 전송되지 않습니다.", "note"));
  }

  const run = () => { const t = $("#problem").value.trim(); if (!t && !$("#pick").value) { $("#problem").focus(); return; } show(t || $("#pick").selectedOptions[0].text, form.role.value, $("#region").value.trim()); out.scrollIntoView(); out.focus({ preventScroll: true }); };
  form.onsubmit = e => { e.preventDefault(); run(); };
  if (P.get("issue") && D.issues.some(i => i.id === P.get("issue"))) { $("#pick").value = P.get("issue"); $("#problem").focus({ preventScroll: true }); }
  if (P.get("q")) { $("#problem").value = P.get("q").slice(0, 600); run(); }
}
