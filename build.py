#!/usr/bin/env python3
"""Build docs/index.html (the static site) from source/gb-app-beta.html (1.2.1).

1.3 — the page leaves Apps Script hosting:
  head (viewport, colours, manifest, icons), window.GAS over fetch() instead of
  google.script.run, and the WhatsApp reminder link points at the new site.
1.4 — «دفتر المعلم»:
  the ledger theme (src/ledger.css), drawn icons instead of emoji (src/icons.svg),
  a stamp mark, the designer credit and signature, and the session remembered on the device.

Every replacement must match exactly (once, unless stated), so a changed source
fails loudly instead of producing a half-converted page.

Usage:  python3 build.py
"""
import pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT / "source" / "gb-app-beta.html"
OUT = ROOT / "docs" / "index.html"
VERSION = "1.4"

API_URL = "https://script.google.com/macros/s/AKfycbw1teaJAIh3yTue17qDwzBPDFU_TEYdE9pS1EZDUZIN7RVJ_wDD_JGuiZ0MVOzxYM4n/exec"
SITE_URL = "https://konan121.github.io/sijil/"
AUTHOR = "أ. أحمد بن علي البلوشي"
RIGHTS = f"تصميم وتنفيذ: {AUTHOR} — جميع الحقوق محفوظة © 2026"

CSS = (ROOT / "src" / "ledger.css").read_text(encoding="utf-8")
ICONS = (ROOT / "src" / "icons.svg").read_text(encoding="utf-8").strip()


def ic(name):
    return f'<svg class="ic" aria-hidden="true"><use href="#i-{name}"/></svg>'


STAMP = ('<svg class="stamp" viewBox="0 0 64 64" aria-hidden="true">'
         '<circle cx="32" cy="32" r="29" fill="none" stroke="currentColor" stroke-width="2"/>'
         '<circle cx="32" cy="32" r="24.5" fill="none" stroke="currentColor" stroke-width="1"/>'
         '<text x="32" y="41" text-anchor="middle" font-family="Amiri,serif" font-weight="700" font-size="22" fill="currentColor">سجل</text>'
         '</svg>')

SCHOOL = "مدرسة صحار بن العباس للبنين (٥–١٠)"
PRINCIPAL = "أ. محمد بن سالمين المزروعي"
PRINCIPAL_SHORT = "أ. محمد المزروعي"   # the sign-off uses the short form so it stays on one line (full name on hover)

# the school's own heading, as on its short-test analysis form (text only: no state emblem on a public page)
LOGIN_HEAD = ('    <div class="login-head"><div class="dibaja">'
              '<span>سلطنة عُمان</span><span>وزارة التعليم</span>'
              '<span>المديرية العامة للتعليم بمحافظة شمال الباطنة</span>'
              '<b>مدرسة صحار بن العباس للبنين <span class="nw">(٥–١٠)</span></b></div></div>\n'
              f'    <div class="login-title">{STAMP}\n'
              '      <h1 style="font-size:24px">سجل الدرجات التفاعلي</h1>\n'
              '      <div class="muted small">مادة اللغة الإنجليزية · أدخل رقمك السري لفتح صفوفك</div>\n'
              '    </div>\n')

# sign-off at the foot of the page, laid out like the form: the designer on one side, the principal on the other
CREDIT = ('    <div class="credit">'
          f'<div class="sign me"><small>تصميم وتنفيذ</small><b>{AUTHOR}</b></div>'
          f'<span class="sig" role="img" aria-label="توقيع {AUTHOR}"></span>'
          f'<div class="sign pr"><small>مدير المدرسة</small><b title="{PRINCIPAL}">{PRINCIPAL_SHORT}</b></div>'
          '<div class="rights">جميع الحقوق محفوظة © 2026</div></div>\n')

REPLACEMENTS = [
    # ---------------- 1.3 ----------------
    ("head",
     '<!doctype html>\n<html lang="ar" dir="rtl"><head><meta charset="utf-8"></head><body>',
     f'<!doctype html>\n<!-- السجل التفاعلي {VERSION} — {RIGHTS} -->\n'
     '<html lang="ar" dir="rtl"><head><meta charset="utf-8">\n'
     '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
     '<meta name="theme-color" content="#0f3d4a" media="(prefers-color-scheme: light)">\n'
     '<meta name="theme-color" content="#0b2e38" media="(prefers-color-scheme: dark)">\n'
     '<meta name="description" content="سجل الدرجات التفاعلي — مادة اللغة الإنجليزية">\n'
     f'<meta name="author" content="{AUTHOR}">\n'
     f'<meta name="copyright" content="{RIGHTS}">\n'
     '<link rel="manifest" href="manifest.json">\n'
     '<link rel="icon" type="image/png" sizes="192x192" href="icon-192.png">\n'
     '<link rel="apple-touch-icon" href="apple-touch-icon.png">\n'
     '<meta name="mobile-web-app-capable" content="yes">\n'
     '<meta name="apple-mobile-web-app-capable" content="yes">\n'
     '<meta name="apple-mobile-web-app-title" content="السجل التفاعلي">\n'
     '<meta name="apple-mobile-web-app-status-bar-style" content="default">\n'
     f'</head><body>\n{ICONS}'),
    ("transport",
     '  const run=(fn,...a)=>new Promise((res,rej)=>google.script.run.withSuccessHandler(res).withFailureHandler(e=>{\n'
     '    const m=String(e&&e.message||e||"");\n'
     '    rej({code:m.indexOf("DENIED")>=0?"invalid_argument":m.indexOf("AUTH")>=0?"auth":"unavailable",message:m.replace(/^.*?(DENIED|AUTH)\\s*/,"")});\n'
     '  })[fn](...a));\n',
     '  // 1.3: the page lives on its own site and talks to the same Apps Script server over fetch().\n'
     '  // text/plain = a "simple" request (no CORS preflight); Apps Script answers 302 and fetch follows it.\n'
     '  // credentials:"omit" keeps Google account cookies out, so phones with several accounts work.\n'
     f'  const API="{API_URL}";\n'
     '  const fail=(c,m)=>{m=String(m||"");return {code:c==="DENIED"||m.indexOf("DENIED")>=0?"invalid_argument":c==="AUTH"||m.indexOf("AUTH")>=0?"auth":"unavailable",message:m.replace(/^.*?(DENIED|AUTH)\\s*/,"")}};\n'
     '  const run=async(fn,...a)=>{\n'
     '    const body=fn==="login"?{action:fn,pin:a[0]}:{action:fn,token:a[0],args:a.slice(1)};\n'
     '    let j;\n'
     '    try{const r=await fetch(API,{method:"POST",headers:{"Content-Type":"text/plain;charset=utf-8"},body:JSON.stringify(body),redirect:"follow",credentials:"omit"});j=await r.json()}\n'
     '    catch(e){throw fail("",e&&e.message||e)}\n'
     '    if(!j||j.ok!==true)throw fail(j&&j.code,j&&j.error);\n'
     '    return j.result;\n'
     '  };\n'
     '  // 1.4: the signed session (valid 30 days on the server) is kept on this device until «خروج».\n'
     '  const TK="sijil.session",keep=t=>{try{t?localStorage.setItem(TK,t):localStorage.removeItem(TK)}catch(e){}};\n'),
    ("bolder digits (1.4)", 'IBM+Plex+Mono:wght@500&', 'IBM+Plex+Mono:wght@500;600;700&'),
    ("reminder link",
     'const GB_URL="https:/"+"/script.google.com/macros/s/AKfycbw1teaJAIh3yTue17qDwzBPDFU_TEYdE9pS1EZDUZIN7RVJ_wDD_JGuiZ0MVOzxYM4n/exec";',
     f'const GB_URL="{SITE_URL}";'),

    # ---------------- 1.4: remember the session ----------------
    ("keep token on login",
     '    async login(pin){const r=await run("login",pin);if(r.error)return r;token=r.token;\n',
     '    async login(pin){const r=await run("login",pin);if(r.error)return r;token=r.token;keep(token);\n'),
    ("forget token on logout",
     '    stop(){token=null;clearTimeout(pollT)},\n',
     '    stop(){token=null;keep(null);clearTimeout(pollT)},\n'
     '    saved(){try{return localStorage.getItem(TK)}catch(e){return null}},\n'
     '    async resume(){const t=this.saved();if(!t)return null;token=t;const d=await run("load",t);ver=d.ver;return {token:t,admin:!!d.admin,teacher:d.teacher||null,data:d}},\n'),
    ("enter the app from login or a kept session",
     '    $("#loginMsg").textContent="";$("#loginMsg").style.color="";\n'
     '    DB={demo:false,fileName:(r.data.config&&r.data.config.fileName)||null,wbB64:null,admin:(r.data.config&&r.data.config.admin)||null,teachers:(r.data.config&&r.data.config.teachers)||{},classes:[]};\n'
     '    UI.isAdmin=!!r.admin;UI.teacher=r.teacher||null;\n'
     '    GAS.start(r.data);openApp();\n'
     '    if(countCells(SH.cells))setTimeout(()=>flushShared(),500);\n',
     '    enterApp(r);\n'),
    ("enterApp + resumeSession",
     'window.gbSessionExpired=()=>',
     'function enterApp(r){\n'
     '  $("#loginMsg").textContent="";$("#loginMsg").style.color="";\n'
     '  DB={demo:false,fileName:(r.data.config&&r.data.config.fileName)||null,wbB64:null,admin:(r.data.config&&r.data.config.admin)||null,teachers:(r.data.config&&r.data.config.teachers)||{},classes:[]};\n'
     '  UI.isAdmin=!!r.admin;UI.teacher=r.teacher||null;\n'
     '  GAS.start(r.data);openApp();\n'
     '  if(countCells(SH.cells))setTimeout(()=>flushShared(),500);\n'
     '}\n'
     'async function resumeSession(){\n'
     '  if(!window.GAS||!GAS.saved||!GAS.saved()||loggingIn||$("#login").hidden)return;\n'
     '  loggingIn=true;$("#loginMsg").style.color="var(--ink-2)";$("#loginMsg").textContent="جارٍ فتح سجلك…";\n'
     '  try{const r=await GAS.resume();$("#loginMsg").textContent="";$("#loginMsg").style.color="";if(r)enterApp(r)}\n'
     '  catch(e){const auth=e&&e.code==="auth";if(auth)GAS.stop();$("#loginMsg").style.color="";\n'
     '    $("#loginMsg").textContent=auth?"انتهت الجلسة — ادخل برقمك السري مرة أخرى":"تعذّر الاتصال بالسجل — تحقق من الإنترنت وحاول مرة أخرى"}\n'
     '  finally{loggingIn=false}\n'
     '}\n'
     'window.addEventListener("online",()=>resumeSession());\n'
     'window.gbSessionExpired=()=>'),
    ("open a kept session at start",
     'load();buildPad();$("#demoNote").hidden=!DB.demo||!!window.claude;initShared();\n',
     'load();buildPad();$("#demoNote").hidden=!DB.demo||!!window.claude;initShared().then(()=>resumeSession());\n'),

    # ---------------- 1.4: the ledger look ----------------
    ("theme stylesheet",
     '@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}\n</style>',
     '@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}\n' + CSS + '</style>'),
    ("login heading: school band, then the title with the stamp",
     '    <div class="login-head">\n'
     '      <div class="ledger-mark" aria-hidden="true"><i style="height:40%"></i><i style="height:70%"></i><i style="height:55%"></i><i style="height:95%"></i><i style="height:80%;background:var(--accent)"></i></div>\n'
     '      <h1 style="font-size:24px">سجل الدرجات التفاعلي</h1>\n'
     '      <div class="muted small">مادة اللغة الإنجليزية · أدخل رقمك السري لفتح صفوفك</div>\n'
     '    </div>\n',
     LOGIN_HEAD),
    ("login credit",
     '    </div>\n  </div>\n</section>\n\n<!-- ================= APP ================= -->',
     '    </div>\n' + CREDIT + '  </div>\n</section>\n\n<!-- ================= APP ================= -->'),
    ("app credit",
     '    <div class="panel" id="panel"></div>\n  </main>\n</section',
     '    <div class="panel" id="panel"></div>\n  </main>\n'
     f'  <footer class="credit-app wrap"><span>{RIGHTS}</span><span class="sig" aria-hidden="true"></span></footer>\n</section'),
    # emoji -> drawn icons
    ("icon install", '>📲 أضِف السجل إلى الشاشة الرئيسية</button>', f'>{ic("phone")} أضِف السجل إلى الشاشة الرئيسية</button>'),
    ("icon install title", '<h3>📲 السجل كأنه تطبيق على هاتفك</h3>', '<h3>السجل كأنه تطبيق على هاتفك</h3>'),
    ("icon share", 'اضغط زر المشاركة ⬆️ أسفل الشاشة', f'اضغط زر المشاركة {ic("share")} أسفل الشاشة'),
    ("icon dashboard", '>📊 لوحة الرصد</button>', f'>{ic("board")} لوحة الرصد</button>'),
    ("icon photo title", '<h3>📷 نقل الدرجات من صورة الكشف الورقي</h3>', '<h3>نقل الدرجات من صورة الكشف الورقي</h3>'),
    ("icon photo pick", '>📷 تصوير / اختيار صورة<input', f'>{ic("cam")} تصوير / اختيار صورة<input'),
    ("icon photo", '>📷 من صورة الكشف</button>', f'>{ic("cam")} من صورة الكشف</button>'),
    ("icon voice", '>🔊 مراجعة صوتية</button>', f'>{ic("voice")} مراجعة صوتية</button>'),
    ("icon voice hint", '<div class="hint">🔊 «مراجعة صوتية»', '<div class="hint">«مراجعة صوتية»'),
    ("icon stop", '>⏹ إيقاف</button>', f'>{ic("stop")} إيقاف</button>'),
    ("icon fill", '>⬇ تعبئة العمود</button>', f'>{ic("fill")} تعبئة العمود</button>'),
    ("icon missing", '>⤓ أول خانة ناقصة</button>', f'>{ic("miss")} أول خانة ناقصة</button>'),
    ("icon undo", '>↶ تراجع</button>', f'>{ic("undo")} تراجع</button>'),
    ("icon whatsapp", '>📨 تذكير واتساب</button>', f'>{ic("msg")} تذكير واتساب</button>'),
    # warning sign as a text glyph, never a colour emoji
    ("warning glyph", '⚠', '⚠︎', 7),
]


def main():
    html = SRC.read_text(encoding="utf-8")
    for item in REPLACEMENTS:
        name, old, new = item[:3]
        want = item[3] if len(item) > 3 else 1
        n = html.count(old)
        if n != want:
            sys.exit(f"build: '{name}' matched {n} times in {SRC.name} (expected {want})")
        html = html.replace(old, new)
    for bad in ("google.script.run", "📷", "📲", "📊", "🔊", "📨", "⏹"):
        if bad in html:
            sys.exit(f"build: {bad!r} is still in the page")
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} {VERSION} ({len(html.encode('utf-8')):,} bytes)")


if __name__ == "__main__":
    main()
