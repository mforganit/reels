#!/usr/bin/env python3
"""Countdown reel. usage: python3 cd.py DIR   (DIR has spec.json + lines/l1,l2,l3,l4,bk.wav)
spec: n (days left), next (end-card line, e.g. "🔔 Monday 7 AM: <span class='gold'>Board mein 44 din</span>"),
      els: [{id, at, end?, html, fx?}]  -- 'at'/'end' may be numbers or strings like "s.l2+0.6" (s = line start times).
Element html must use class "e" and absolute position inside the 1080x1920 page (card area: top 170..1000)."""
import json, sys, os, re
sys.path.insert(0, os.path.dirname(__file__))
from engine import E, pose, page, assemble, A

d = sys.argv[1]; sp = json.load(open(f"{d}/spec.json"))
S = assemble(d, ["l1", "l2", "l3", "l4", "bk"], gaps={"l2": 3.3})
class _S: pass
s = _S(); [setattr(s, k, v) for k, v in S.items()]
def T(x):
    if x is None or isinstance(x, (int, float)): return x
    return round(eval(x, {"s": s}), 2)
l1, l2, l3, l4, bk = S["l1"], S["l2"], S["l3"], S["l4"], S["bk"]
cd0 = l2 - 3.15  # 3-2-1 digits in the gap before l2
els = [
 E("logo", 0, f'<img class="e logo" id="logo" src="file://{A}/logo.png" style="z-index:3">'),
 E("pill", 0, f'<div class="e pill red" id="pill" style="z-index:3">⏳ BOARD 2027: {sp["n"]} DIN</div>', end=bk),
 E("card", 0, '<div class="e card" id="card" style="top:190px;height:1250px"></div>', end=bk),
 E("cd", cd0, '<div class="e cd" id="cd" style="top:1270px;z-index:4">3</div>', end=l2, fx="none"),
 pose("s1", "sir", "point", 0, l3, "right", 560, "z-index:2"),
 pose("p3", "pinki", "notebook", l3, l4, "right", 560, "z-index:2"),
 pose("s4", "sir", "point", l4, bk, "right", 560, "z-index:2"),
]
for e in sp["els"]:
    h = e["html"]
    if 'z-index' not in h: h = h.replace('style="', 'style="z-index:3;', 1)
    at = T(e["at"]); end = e.get("end")
    if end is None:  # default: element lives until the next segment starts
        a = str(e["at"]); nxt = {"s.l1": "s.l2", "s.l2": "s.l3", "s.l3": "s.l4", "s.l4": "s.bk"}
        end = next((v for k, v in nxt.items() if a.startswith(k)), "s.l2" if at == 0 else None)
    els.append(E(e["id"], at, h, T(end), e.get("fx", "none" if at == 0 else "rise")))
els += [
 E("bk1", bk, f'<img class="e" id="bk1" src="file://{A}/book.png" style="left:300px;top:150px;width:480px">', fx="pop"),
 E("bk2", bk + 0.3, f'<div class="e big" id="bk2" style="top:820px;font-size:54px;line-height:1.35">{sp["next"]}<br>📤 Share karo · 🔖 Save karo</div>', fx="rise"),
 E("bk3", bk + 0.6, '<div class="e" id="bk3" style="left:110px;right:110px;top:1060px;background:#F0D58E;color:#0B2A55;border-radius:60px;padding:24px 0;text-align:center;font-weight:900;font-size:46px;white-space:nowrap;box-shadow:0 0 50px rgba(240,213,142,.7)">📘 Maths Books (Vol 1 + 2) FREE: Bio 👆</div>', fx="pop"),
 E("bk4", bk + 0.9, '<div class="e big" id="bk4" style="top:1230px;font-size:44px">Follow <span class="gold">@mforganit</span> 🔔</div>', fx="fade"),
 pose("pF", "pinki", "notebook", bk, None, "left", 560),
 pose("gF", "gullu", "thumbsup", bk, None, "right", 560),
]
open(f"{d}/ov.html", "w").write(page(els, "blue"))
print(json.dumps(S))
