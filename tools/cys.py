#!/usr/bin/env python3
"""Can You Solve reel. usage: python3 cys.py DIR  (DIR has cfg.json + lines/l1,l2,l3,l4,bk.wav)
cfg: n, q1, q2, opts[4], gullu, chiku, gidx, gpose, cpose, optfont(56), qfont(56)"""
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from engine import E, pose, page, assemble, A

d = sys.argv[1]; c = json.load(open(f"{d}/cfg.json"))
S = assemble(d, ["l1", "l2", "l3", "l4", "bk"])
l1, l2, l3, l4, bk, end = S["l1"], S["l2"], S["l3"], S["l4"], S["bk"], S["end"]
col = [("#E0483D", "A"), ("#8B5CF6", "B"), ("#22A05A", "C"), ("#D4A017", "D")]
of, qf = c.get("optfont", 56), c.get("qfont", 56)
els = [
 E("logo", 0, f'<img class="e logo" id="logo" src="file://{A}/logo.png">'),
 E("pill", 0, f'<div class="e pill gold" id="pill">CAN YOU SOLVE? #{c["n"]} 🧠</div>', end=bk),
 E("s5", 0, '<div class="e big" id="s5" style="top:215px;font-size:58px">⏱️ Sirf <span class="gold">5 second!</span></div>', end=bk),
 E("q", 0, f'<div class="e qbox" id="q" style="top:300px"><div style="font-size:{qf}px;font-weight:900;white-space:nowrap;line-height:1.3">{c["q1"]}</div>'
           f'<div style="font-size:86px;font-weight:900;line-height:1.2">{c["q2"]}</div></div>', end=bk),
]
for i, (o, (cc, L)) in enumerate(zip(c["opts"], col)):
    x = 70 if i % 2 == 0 else 570; y = 690 if i < 2 else 890
    els.append(E(f"o{i}", 0, f'<div class="e copt" id="o{i}" style="left:{x}px;top:{y}px;border-color:{cc};font-size:{of}px">'
                 f'<b style="background:{cc}">{L}</b><span style="white-space:nowrap">{o}</span></div>', end=bk,
                 pick=(l2 + 0.4 if i == c["gidx"] else None)))
# timer 5 s ending at l2
t0, t1 = max(0.2, l2 - 5.25), l2
els.append(E("ring", t0, f'<div class="e ring" id="ring" data-t0="{t0}" data-t1="{t1}" style="top:1110px"><svg width="300" height="300" viewBox="0 0 300 300">'
             '<circle cx="150" cy="150" r="140" fill="rgba(11,42,85,.6)" stroke="rgba(255,255,255,.15)" stroke-width="16"/>'
             '<circle class="fg" cx="150" cy="150" r="140" fill="none" stroke="#F0D58E" stroke-width="16" stroke-dasharray="880" transform="rotate(-90 150 150)"/></svg>'
             '<div class="num" style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:130px;font-weight:900;color:#fff">5</div></div>',
             end=t1, fx="pop"))
els += [
 pose("s1", "sir", "point", 0, l2, "left", 700),
 pose("s1b", "sir", "thinking", l2 - 5.25 if False else 99, 99, "right", 600),
 E("bg", l2 + 0.2, f'<div class="e bubble" id="bg" style="left:330px;top:1080px">{c["gullu"]}</div>', end=l3, fx="pop"),
 pose("gu", "gullu", c.get("gpose", "laugh").replace("gullu-", "").replace(".png", ""), l2, l4, "left", 760),
 E("bc", l3 + 0.2, f'<div class="e bubble" id="bc" style="right:330px;top:1080px">{c["chiku"]}</div>', end=l4, fx="pop"),
 pose("ch", "chiku", c.get("cpose", "naughty").replace("chiku-", "").replace(".png", ""), l3, l4, "right", 700),
 E("cm", l4, '<div class="e cmt" id="cm" style="top:1110px">💬 Apna jawab comment karo:<br><span style="color:#E0483D">A</span> · '
             '<span style="color:#8B5CF6">B</span> · <span style="color:#22A05A">C</span> · <span style="color:#D4A017">D</span> 👇</div>', end=bk, fx="pop"),
 pose("s4", "sir", "point", l4, bk, "left", 620),
 E("bk1", bk, f'<img class="e" id="bk1" src="file://{A}/book.png" style="left:300px;top:150px;width:480px">', fx="pop"),
 E("bk2", bk + 0.3, '<div class="e big" id="bk2" style="top:820px;font-size:56px;line-height:1.35">✅ Answer: <span class="gold">kal 7 PM</span><br>🔔 Subscribe karo, miss na ho!</div>', fx="rise"),
 E("bk3", bk + 0.6, '<div class="e" id="bk3" style="left:110px;right:110px;top:1060px;background:#F0D58E;color:#0B2A55;border-radius:60px;padding:24px 0;text-align:center;font-weight:900;font-size:46px;white-space:nowrap;box-shadow:0 0 50px rgba(240,213,142,.7)">📘 Vol 1 + 2 FREE: Link Bio mein 👆</div>', fx="pop"),
 E("bk4", bk + 0.9, '<div class="e big" id="bk4" style="top:1230px;font-size:44px;line-height:1.3">🔔 Roz <span class="gold">7 PM</span>: nayi reel<br>Follow <span class="gold">@mforganit</span></div>', fx="fade"),
 pose("pF", "pinki", "notebook", bk, None, "left", 560),
 pose("gF", "gullu", "thumbsup", bk, None, "right", 560),
]
els = [e for e in els if e["at"] < 90]
open(f"{d}/ov.html", "w").write(page(els, "blue"))
print(json.dumps(S))
