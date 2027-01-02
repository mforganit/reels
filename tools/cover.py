#!/usr/bin/env python3
"""Draft cover 1080x1920. usage: python3 cover.py spec.json out.jpg
spec: tag, tagstyle(red|gold), ch (banner text), chstyle(yellow|red), card_html, cta_html"""
import json, sys, os
A = "/root/mfg/assets"; P = "/root/mfg/poses"
s = json.load(open(sys.argv[1]))
tagcss = "background:#C8392B;color:#fff;box-shadow:0 8px 0 #7a1d14" if s.get("tagstyle", "red") == "red" else "background:#FFD23F;color:#0B2A55;box-shadow:0 8px 0 #b8860b"
chcss = "background:#FFD23F;color:#0B2A55;box-shadow:0 10px 0 #b8860b" if s.get("chstyle", "yellow") == "yellow" else "background:#C8392B;color:#fff;box-shadow:0 10px 0 #7a1d14"
html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}} body{{width:1080px;height:1920px;overflow:hidden;font-family:'Montserrat','Poppins',sans-serif;color:#0B2A55;
background:radial-gradient(ellipse at 50% 30%,#1d4f9c,#0f3477 55%,#0a2657);position:relative}}
body::after{{content:'';position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.06) 2px,transparent 2px),linear-gradient(90deg,rgba(255,255,255,.06) 2px,transparent 2px);background-size:90px 90px;pointer-events:none}}
.logo{{position:absolute;left:30px;top:24px;width:170px}}
.tag{{position:absolute;left:0;right:0;top:150px;text-align:center}} .tag span{{display:inline-block;{tagcss};font-weight:900;font-size:52px;padding:16px 40px;border-radius:24px}}
.ch{{position:absolute;left:0;right:0;top:270px;text-align:center}} .ch span{{display:inline-block;{chcss};font-weight:900;font-size:76px;padding:12px 40px;border-radius:18px;transform:rotate(-2deg)}}
.card{{position:absolute;left:60px;right:60px;top:430px;background:#fff;border:10px solid #F0D58E;border-radius:34px;padding:34px 30px;text-align:center;font-weight:900;box-shadow:0 20px 60px rgba(0,0,0,.4)}}
.card .l2 span{{background:#FFD23F;border-radius:14px;padding:0 18px}}
.cta{{position:absolute;left:60px;top:1330px;background:#1F8A4C;color:#fff;font-weight:900;font-size:56px;padding:20px 36px;border-radius:60px;border:5px solid #FFD23F}}
.s{{position:absolute;right:-30px;bottom:0;height:820px;transform:scaleX(-1)}}
.br{{position:absolute;left:60px;bottom:60px;color:#F0D58E;font-weight:900;font-size:46px}}
</style></head><body>
<img class="logo" src="file://{A}/logo.png">
<div class="tag"><span>{s['tag']}</span></div><div class="ch"><span>{s['ch']}</span></div>
<div class="card">{s['card_html']}</div><div class="cta" style="{s.get('cta_style','')}">{s['cta_html']}</div>
<img class="s" src="file://{P}/sir/sir-point.png"><div class="br">M for Ganit</div></body></html>"""
out = sys.argv[2]; h = out[:-4] + ".html"; open(h, "w").write(html)
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.goto("file://" + os.path.abspath(h)); pg.wait_for_timeout(800); pg.screenshot(path=out, type="jpeg", quality=92); b.close()
print(out)
