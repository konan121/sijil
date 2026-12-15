#!/usr/bin/env python3
"""Build docs/beta/index.html (the test page at /sijil/beta/) from docs/index.html (the live page).

The live page is read, never written. Every replacement must match exactly once, so a
changed live page fails loudly instead of producing a half-patched beta.

What the beta changes (the look stays the same):
  1. Input guard — a mark above the cell's maximum, a half, or any non-whole number is
     rejected with a message and the cell keeps its previous mark (nothing is truncated:
     typing 15 in a /5 cell never leaves 1 saved). Same logic as the other gradebooks.
  2. Portal bridge «البوابة التعليمية» — two choices only (التقويم المستمر / امتحان نهاية الفصل),
     «بن» removed from names on both sides, match by name only (never by row order), the maximum
     mark checked (grades 5–9: 60/40, grade 10: 40/60), empty totals/exam not sent and listed,
     «غ» = 0 with a note, and the bookmarklet never presses save. Noor keeps its own flow.
  3. Isolation — own storage keys and no manifest, so the beta never touches the live page's
     saved session or its unsaved marks on the same browser.

Usage:  python3 build_beta.py
"""
import pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent
LIVE = ROOT / "docs" / "index.html"
OUT = ROOT / "docs" / "beta" / "index.html"
PART = ROOT / "src" / "beta"
VERSION = "1.5 تجريبي"

part = lambda n: (PART / n).read_text(encoding="utf-8")

# ---- input guard ------------------------------------------------------------------------------
NORM_OLD = '''function normMark(v,max){
  if(v==null||v==="")return null;
  if(typeof v==="number")return (v>=0&&v<=max)?v:null;
  const s=String(v).trim();
  if(/^(ab|a|غ|غائب)$/i.test(s))return "AB";
  const n=parseFloat(s);return isNaN(n)||n<0||n>max?null:n;
}'''
NORM_NEW = '''// whole numbers only: a half or any fraction is refused (loose=true is for files, which round to the nearest whole mark)
function normMark(v,max,loose){
  if(v==null||v==="")return null;
  if(typeof v==="number")return (v>=0&&v<=max)?Math.round(v):null;
  const s=toLatinDigits(v).replace(/[٫,،]/g,".");
  if(/^(ab|a|غ|غائب)$/i.test(s))return "AB";
  if(!(loose?/^\\d*\\.?\\d+/:/^(\\d+\\.?\\d*|\\.\\d+)$/).test(s))return null;
  const n=parseFloat(s);if(isNaN(n)||n<0||n>max)return null;
  return loose?Math.round(n):Number.isInteger(n)?n:null;
}'''

COMMIT_OLD = '''function commit(c,inp){
  const ri=+inp.dataset.r,ci=+inp.dataset.c,max=+inp.dataset.max,raw=inp.value.trim();
  const v=raw===""?null:normMark(raw,max);
  const bad=raw!==""&&v==null;
  inp.classList.toggle("bad",bad);inp.classList.toggle("ab",v==="AB");
  if(bad){toast(`الدرجة القصوى لهذا البند ${max}`);return}
'''
COMMIT_NEW = '''function commit(c,inp,force){
  // force = {v}: put a mark back exactly as it was stored (used only to undo a rejected keystroke; no validation)
  // typing  = the teacher is keying into this very cell (not a paste, fill, undo or photo import)
  const typing=!force&&document.activeElement===inp&&!UNDO.group&&!UNDO.quiet&&inp.dataset.orig!==undefined;
  const ri=+inp.dataset.r,ci=+inp.dataset.c,max=+inp.dataset.max,raw=inp.value.trim();
  if(!force&&/^[.,،٫]$/.test(raw)&&document.activeElement===inp)return;
  const v=force?force.v:(raw===""?null:normMark(raw,max));
  const bad=!force&&raw!==""&&v==null;
  inp.classList.toggle("bad",bad);inp.classList.toggle("ab",v==="AB");
  if(bad){
    toast(`⚠︎ مرفوض: الدرجة من 0 إلى ${max}، أعداد صحيحة فقط (لا أنصاف) — لم تتغيّر الدرجة`,4500);
    if(typing){
      // put back the mark the cell had when it was entered, so nothing (e.g. the "1" of "15") stays saved
      const shown=inp.value,o=inp.dataset.orig;inp.value=o;
      commit(c,inp,{v:o===""?null:o==="غ"?"AB":+o});
      const L=UNDO.stack[UNDO.stack.length-1];
      if(L&&L.items.length===1&&L.items[0].ri===ri&&L.items[0].ci===ci&&String(dispVal(L.items[0].old))===o){UNDO.stack.pop();const ub=$("#btnUndo");if(ub)ub.disabled=!UNDO.stack.length}
      inp.value=shown;inp.classList.add("bad");inp.classList.remove("ab")}
    return}
  if(!force&&v!=null&&v!=="AB"&&String(v)!==toLatinDigits(raw)&&!/[.,،٫]0*$/.test(raw))inp.value=v;
'''

LISTEN_OLD = '''  g.addEventListener("focusin",e=>{if(e.target.tagName==="INPUT"){e.target.select();UI.col=+e.target.dataset.c;$("#colSel").value=UI.col}});'''
LISTEN_NEW = '''  g.addEventListener("focusout",e=>{const i=e.target;if(i.tagName==="INPUT"&&i.classList.contains("bad")&&i.dataset.orig!==undefined){i.value=i.dataset.orig;i.classList.remove("bad");i.classList.toggle("ab",i.value==="غ")}});
  g.addEventListener("focusin",e=>{if(e.target.tagName==="INPUT"){if(!e.target.classList.contains("bad"))e.target.dataset.orig=e.target.value;e.target.select();UI.col=+e.target.dataset.c;$("#colSel").value=UI.col}});'''

# ---- bridge cleanup (the beta never fills by row order) -----------------------------------------
def drop_order_ui(core):
    a = core.index("    '<div style=\"display:flex;gap:8px;flex-wrap:wrap\"><label>تخطَّ صفوفًا")
    b = core.index("\n", a) + 1
    core = core[:a] + core[b:]
    a = core.index('  if(document.getElementById("gradeEntry"))box.querySelector(\'[data-a="r"]\')')
    b = core.index("\n", a) + 1
    core = core[:a] + core[b:]
    a = core.index("  function rows(){")
    b = core.index("\n", a) + 1
    core = core[:a] + core[b:]
    return core

BM_NAME = "جسر الإنجليزي"   # a different name from the live «جسر الرصد», so the two bookmarks never get mixed up

REPLACEMENTS = [
    # ---- head / paths / identity ----
    ("version comment", "<!-- السجل التفاعلي 1.4 —", f"<!-- السجل التفاعلي {VERSION} (نسخة اختبار) —"),
    ("no manifest", '<link rel="manifest" href="manifest.json">\n', '<meta name="robots" content="noindex,nofollow">\n'),
    ("icon", 'href="icon-192.png"', 'href="../icon-192.png"'),
    ("touch icon", 'href="apple-touch-icon.png"', 'href="../apple-touch-icon.png"'),
    ("signature", "url(signature.png)", "url(../signature.png)", 2),
    ("title", "<title>السجل التفاعلي</title>", "<title>السجل التفاعلي — تجريبي</title>"),
    # ---- isolation from the live page's browser storage ----
    ("session key", 'const TK="sijil.session"', 'const TK="sijil.beta.session"'),
    ("store key", 'const STORE_KEY="gradebook.gas";', 'const STORE_KEY="gradebook.gas.beta";'),
    ("pending key", 'const PEND_KEY="gradebook.gas.pending";', 'const PEND_KEY="gradebook.gas.beta.pending";'),
    # ---- 1. input guard ----
    ("normMark", NORM_OLD, NORM_NEW),
    ("excel read rounds", "comps.forEach(k=>{const v=get(r,k.col);st.m[k.key]=normMark(v,k.max)});",
                          "comps.forEach(k=>{const v=get(r,k.col);st.m[k.key]=normMark(v,k.max,true)});"),
    ("excel read test", "st.test=normMark(get(r,testCol),testMax);", "st.test=normMark(get(r,testCol),testMax,true);"),
    ("commit guard", COMMIT_OLD, COMMIT_NEW),
    ("focus listeners", LISTEN_OLD, LISTEN_NEW),
    ("hint", "اكتب «غ» للغياب ·", "اكتب «غ» للغياب · الدرجات أعداد صحيحة فقط ولا تتجاوز حدّ الخانة ·"),
    ("fill hint", "toast(`اكتب درجة من 0 إلى ${max} أو «غ»`)", "toast(`اكتب عددًا صحيحًا من 0 إلى ${max} أو «غ»`)"),
    # ---- 3. red flag for low results (grades 5-9: continuous assessment below 43 of 60, exam below 30 of 40; grade 10: continuous assessment below 30 of 40, no exam limit) ----
    ("low css", ".grid td.test{background:color-mix(in srgb,var(--k-test) var(--mix2),var(--surface))}",
     ".grid td.test{background:color-mix(in srgb,var(--k-test) var(--mix2),var(--surface))}\n"
     ".grid td.k-ca.low,.grid td.test.low{background:#d93025!important;color:#fff!important;font-weight:800}\n"
     ".grid td.test.low input{color:#fff!important;font-weight:800}"),
    ("low helpers", "function renderGrid(c){",
     "// red flag: grades 5-9 only (grade 10: CA only). CA counts once every item is entered.\n"
     "const lowLim=c=>parseInt(toLatinDigits(c.grade),10)<=9?{ca:43,test:30}:{ca:30,test:null};\n"
     "const caLow=(c,s,st)=>{const L=lowLim(c);return !!L&&c.comps.every(k=>s.m[k.key]!=null&&s.m[k.key]!==\"\")&&st.ca<L.ca};\n"
     "const testLow=(c,s)=>{const L=lowLim(c);return !!L&&L.test!=null&&typeof s.test===\"number\"&&s.test<L.test};\n"
     "function renderGrid(c){"),
    ("low render", '}<td class="calc k-ca" id="ca${ri}">${fmt(st.ca,st.any)}</td>${cellInput(s.test,ri,c.comps.length,c.testMax,"test")}',
     '}<td class="calc k-ca${caLow(c,s,st)?" low":""}" id="ca${ri}">${fmt(st.ca,st.any)}</td>${cellInput(s.test,ri,c.comps.length,c.testMax,"test"+(testLow(c,s)?" low":""))}'),
    ("low live", '  $("#ca"+ri).textContent=fmt(st.ca,st.any);',
     '  $("#ca"+ri).textContent=fmt(st.ca,st.any);$("#ca"+ri).classList.toggle("low",caLow(c,s,st));\n'
     '  {const ti=document.querySelector(`#grid input[data-r="${ri}"][data-c="${c.comps.length}"]`);if(ti)ti.closest("td").classList.toggle("low",testLow(c,s))}'),
    # ---- 2. portal bridge ----
    ("UI state", 'portalPreset:"ca",portalTarget:"noor",portalCols:null};', 'portalPreset:"ca",portalTarget:"sms",portalCols:null,smsKind:"ca"};'),
]

def main():
    live = LIVE.read_text(encoding="utf-8")
    html = live
    for item in REPLACEMENTS:
        name, old, new = item[:3]
        want = item[3] if len(item) > 3 else 1
        n = html.count(old)
        if n != want:
            sys.exit(f"build_beta: '{name}' matched {n} times (expected {want})")
        html = html.replace(old, new)

    def swap(name, start, end, new):
        nonlocal html
        if html.count(start) != 1 or html.count(end) != 1:
            sys.exit(f"build_beta: markers of '{name}' not unique")
        a = html.index(start); b = html.index(end, a)
        html = html[:a] + new + html[b:]

    swap("bridge card", '  <div class="card bridge">', '  $("#xThis")', part("card.html"))
    swap("bridge handlers", '  $("#segTarget").onclick=', '  const bm=$("#bm");', part("handlers.js"))
    swap("bridge options", "function pickOptions(c){", "function nameTokens(", part("pick.js"))
    core = drop_order_ui(part("core.js"))
    swap("bridge core", "function payload(c){", "async function exportExcel(", core)

    # the bookmarklet's name (button label, the title inside the box, the steps)
    html = html.replace("⇪ جسر الرصد</a>", f"⇪ {BM_NAME}</a>")
    html = html.replace("ثم اضغط «جسر الرصد»", f"ثم اضغط «{BM_NAME}»").replace("اضغط «جسر الرصد» من", f"اضغط «{BM_NAME}» من")
    html = html.replace('<b style="font-size:15px">جسر الرصد</b>', f'<b style="font-size:15px">{BM_NAME}</b>')

    for must in ("gb-bridge3", "smsRows", "arTok", "focusout"):
        if must not in html:
            sys.exit(f"build_beta: '{must}' missing from the beta")
    if "تخطَّ" in html:
        sys.exit("build_beta: the order-based fill is still in the bridge")
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(html.encode('utf-8')):,} bytes)")

if __name__ == "__main__":
    main()
