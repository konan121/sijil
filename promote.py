#!/usr/bin/env python3
"""Promote docs/beta/index.html to docs/index.html: undo only the beta isolation (storage keys, noindex, title, paths)."""
import pathlib, sys
R = pathlib.Path(__file__).resolve().parent
b = (R/"docs/beta/index.html").read_text(encoding="utf-8")
subs = [
 ("<!-- السجل التفاعلي 1.5 تجريبي (نسخة اختبار) —", "<!-- السجل التفاعلي 1.5 —", 1),
 ('<meta name="robots" content="noindex,nofollow">\n', '<link rel="manifest" href="manifest.json">\n', 1),
 ('href="../icon-192.png"', 'href="icon-192.png"', None),
 ('href="../apple-touch-icon.png"', 'href="apple-touch-icon.png"', None),
 ("url(../signature.png)", "url(signature.png)", 2),
 ("<title>السجل التفاعلي — تجريبي</title>", "<title>السجل التفاعلي</title>", 1),
 ('const TK="sijil.beta.session"', 'const TK="sijil.session"', 1),
 ('const STORE_KEY="gradebook.gas.beta";', 'const STORE_KEY="gradebook.gas";', 1),
 ('const PEND_KEY="gradebook.gas.beta.pending";', 'const PEND_KEY="gradebook.gas.pending";', 1),
]
for o,n,w in subs:
    c=b.count(o)
    if (w is not None and c!=w) or c==0: sys.exit(f"promote: {o!r} matched {c}")
    b=b.replace(o,n)
for bad in (".beta",'"../',"تجريبي","نسخة اختبار"):
    if bad in b: print("WARN leftover:",bad, [l.strip()[:120] for l in b.splitlines() if bad in l][:3])
(R/"docs/index.html").write_text(b,encoding="utf-8")
print("wrote docs/index.html",len(b.encode()))
