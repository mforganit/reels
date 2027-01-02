"""M for Ganit reel engine (rebuilt 2 Jan 2027).
A reel = list of timed HTML elements on a 1080x1920 page. render() screenshots every frame.
Element dict: id, at (s), end (s or None), html (must contain class "e" + absolute position), fx (none|rise|left|fade|pop)
Special JS hooks: timer ring (data-t0/data-t1 on element with class ring), countdown digit (class cd, data-t0)."""
import json, os, subprocess, sys
A = "/root/mfg/assets"; P = "/root/mfg/poses"

BASE_CSS = r"""
@import url('file:///dev/null');
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden}
body{font-family:'Poppins',sans-serif;color:#0B2A55;position:relative}
.bg{position:absolute;inset:0}
.bg.blue{background:radial-gradient(ellipse at 50% 30%,#1d4f9c 0%,#0f3477 55%,#0a2657 100%)}
.bg.blue::after{content:'';position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.06) 2px,transparent 2px),linear-gradient(90deg,rgba(255,255,255,.06) 2px,transparent 2px);background-size:90px 90px}
.bg.img{background-size:cover;background-position:center}
.e{position:absolute;opacity:0}
.logo{left:28px;top:22px;width:150px}
.pill{top:52px;right:36px;padding:12px 30px;border-radius:40px;font-weight:800;font-size:34px;letter-spacing:.5px;white-space:nowrap}
.pill.red{background:#C8392B;color:#fff;box-shadow:0 6px 0 #7a1d14}
.pill.gold{background:#F0D58E;color:#0B2A55;box-shadow:0 6px 0 #b8953a}
.card{left:40px;right:40px;top:170px;height:830px;background:#fff;border-radius:26px;border:10px solid #e8ecf3;box-shadow:0 20px 60px rgba(0,0,0,.35)}
.phead{left:0;right:0;text-align:center}
.phead span{display:inline-block;background:#0B2A55;color:#fff;font-weight:800;font-size:40px;padding:12px 36px;border-radius:40px;white-space:nowrap}
.phead span.pk{background:#E5457A}
.t{left:60px;right:60px;text-align:center;font-weight:800;color:#0B2A55}
.m{font-family:'Latin Modern Roman','LM Roman 10',serif;font-weight:700}
.opt{left:90px;right:90px;background:#f6f8fc;border:4px solid #d5dbe5;border-radius:18px;padding:14px 28px;font-size:52px;font-weight:800;white-space:nowrap}
.opt.ok{background:#E3F6EA;border-color:#1F8A4C;color:#1F8A4C}
.prow{left:80px;right:80px;background:#FDE8EF;border-left:12px solid #E5457A;border-radius:14px;padding:22px 26px;font-weight:800}
.cmt{left:90px;right:90px;background:#fff;border-radius:60px;padding:22px 30px;font-size:46px;font-weight:800;text-align:center;box-shadow:0 10px 40px rgba(0,0,0,.3)}
.cd{left:0;right:0;top:1080px;text-align:center;font-size:200px;font-weight:900;color:#C8392B;text-shadow:0 8px 0 rgba(0,0,0,.15)}
.kid{bottom:0}
.big{left:40px;right:40px;text-align:center;color:#fff;font-weight:800}
.gold{color:#F0D58E}
.qbox{left:40px;right:40px;background:#fff;border:8px solid #F0D58E;border-radius:26px;padding:26px 20px;text-align:center}
.copt{width:440px;height:150px;border-radius:22px;display:flex;align-items:center;justify-content:center;gap:16px;font-weight:900;color:#fff;background:rgba(255,255,255,.08);border:6px solid}
.copt b{display:inline-flex;align-items:center;justify-content:center;width:74px;height:74px;border-radius:50%;font-size:44px;color:#fff}
.copt.pick{background:rgba(200,57,43,.45)}
.bubble{background:#fff;border-radius:40px;padding:22px 34px;font-size:48px;font-weight:800;box-shadow:0 10px 40px rgba(0,0,0,.35);white-space:nowrap}
.ring{left:390px;width:300px;height:300px}
"""

JS = r"""
const EL = __ELS__;
function ease(x){return 1-Math.pow(1-x,3)}
function seek(t){
  for(const d of EL){
    const n=document.getElementById(d.id); if(!n) continue;
    const vis = t>=d.at && (d.end===null || t<d.end);
    if(!vis){n.style.opacity=0; continue}
    const p=ease(Math.min(1,(t-d.at)/0.35)); let tr='';
    if(d.fx==='rise') tr=`translateY(${(1-p)*40}px)`;
    else if(d.fx==='left') tr=`translateX(${(1-p)*-60}px)`;
    else if(d.fx==='pop') tr=`scale(${0.6+0.4*p})`;
    n.style.transform=tr; n.style.opacity = d.fx==='none'?1:p;
    if(n.classList.contains('ring')){
      const t0=+n.dataset.t0,t1=+n.dataset.t1,tot=t1-t0,left=Math.max(0,t1-t);
      n.querySelector('.num').textContent=Math.max(1,Math.ceil(left));
      const c=n.querySelector('circle.fg'); c.style.strokeDashoffset = 880*(1-left/tot);
    }
    if(n.classList.contains('cd')){const k=3-Math.floor(t-d.at); n.textContent=k>0?k:''}
    if(d.pick!==undefined){ n.classList.toggle('pick', t>=d.pick) }
  }
}
window.seek=seek;
"""

def page(els, bg="blue", extra_css=""):
    bgdiv = '<div class="bg blue"></div>' if bg == "blue" else f'<div class="bg img" style="background-image:url(file://{A}/{bg})"></div>'
    body = "\n".join(e["html"] for e in els)
    meta = [{k: e.get(k) for k in ("id", "at", "end", "fx", "pick")} for e in els]
    for m in meta:
        if m["fx"] is None: m["fx"] = "none"
        if m["pick"] is None: del m["pick"]
    return (f"<!doctype html><html><head><meta charset='utf-8'><style>{BASE_CSS}{extra_css}</style></head>"
            f"<body>{bgdiv}\n{body}\n<script>{JS.replace('__ELS__', json.dumps(meta))}</script></body></html>")

def E(id, at, html, end=None, fx="none", pick=None):
    d = {"id": id, "at": at, "end": end, "html": html, "fx": fx}
    if pick is not None: d["pick"] = pick
    return d

def pose(id, who, name, at, end, side="right", h=900, extra=""):
    pos = "right:10px" if side == "right" else "left:10px"
    return E(id, at, f'<img class="e kid" id="{id}" src="file://{P}/{who}/{who}-{name}.png" style="{pos};height:{h}px;{extra}">', end, "none" if at <= 0 else "rise")

def render(d, end, peek=None):
    """Render frames of d/ov.html to d/fr (30 fps) or peek images pk_<t>.jpg."""
    from playwright.sync_api import sync_playwright
    os.makedirs(f"{d}/fr", exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
        pg.goto(f"file://{os.path.abspath(d)}/ov.html"); pg.wait_for_timeout(1200)
        if peek:
            for t in peek:
                pg.evaluate(f"seek({t})"); pg.screenshot(path=f"{d}/pk_{t:05.2f}.jpg", type="jpeg", quality=85)
        else:
            n = int(round(end * 30))
            for i in range(n):
                pg.evaluate(f"seek({i/30:.4f})")
                pg.screenshot(path=f"{d}/fr/{i:05d}.jpg", type="jpeg", quality=90)
        b.close()

def assemble(d, order, gaps=None, lead=0.3, gap=0.35):
    """Concatenate d/lines/<id>.wav with gaps -> d/vo.wav ; returns/writes S.json of start times."""
    import wave, struct
    gaps = gaps or {}
    def dur(f):
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout
        return float(out)
    S = {}; t = lead; parts = []
    for i, lid in enumerate(order):
        if i: t += gaps.get(lid, gap)
        S[lid] = round(t, 2); f = f"{d}/lines/{lid}.wav"; parts.append((t, f)); t += dur(f)
    S["end"] = round(t + 0.6, 2)
    inputs = []; flt = []
    for k, (st, f) in enumerate(parts):
        inputs += ["-i", f]; flt.append(f"[{k}:a]aresample=44100,aformat=channel_layouts=mono,adelay={int(st*1000)}[a{k}]")
    flt.append("".join(f"[a{k}]" for k in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0,apad=whole_dur={S['end']}[o]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(flt), "-map", "[o]", "-t", str(S["end"]), f"{d}/vo.wav"], check=True)
    json.dump(S, open(f"{d}/S.json", "w")); return S

def sfx(d, ticks, total):
    """Soft ticks at given times -> d/sfx.wav"""
    import numpy as np, wave
    sr = 44100; a = np.zeros(int(total * sr) + sr, dtype=np.float32)
    tt = np.arange(int(0.06 * sr)) / sr; tick = (np.sin(2 * np.pi * 1800 * tt) * np.exp(-tt * 70)).astype(np.float32) * 0.5
    for t in ticks:
        i = int(t * sr); a[i:i + len(tick)] += tick[:len(a) - i]
    w = wave.open(f"{d}/sfx.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((np.clip(a, -1, 1) * 32767).astype("<i2").tobytes()); w.close()

def mux(d, out):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "30", "-i", f"{d}/fr/%05d.jpg", "-i", f"{d}/vo.wav", "-i", f"{d}/sfx.wav",
        "-filter_complex", "[1:a]volume=1.5[v];[2:a]volume=0.55[s];[v][s]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", f"{d}/{out}"], check=True)
