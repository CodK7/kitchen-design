"""Build claude-design/viewer.html: one file, double-click to open (no server, no internet).

three.js 0.170 + the viewer code are bundled by esbuild (tools/node_modules) and inlined; kitchen-design.glb is inlined as
base64; the scene levels and camera views are read from render_blender.py, so the viewer and the Cycles renders agree.

  py -3.14 build_viewer.py
"""
from __future__ import annotations
import ast
import base64
import json
import math
import re
import subprocess
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
DESIGN = TOOLS.parent
D = json.loads((TOOLS / "_build" / "design.json").read_text(encoding="utf-8"))
CHK = json.loads((TOOLS / "_build" / "checks.json").read_text(encoding="utf-8"))


def literal(src, name):
    i = src.index(f"\n{name} = ") + len(name) + 4
    depth, j = 0, i
    while True:
        ch = src[j]
        depth += ch in "{([" and 1 or 0
        depth -= ch in "})]" and 1 or 0
        j += 1
        if depth == 0 and ch in "})]":
            break
    return ast.literal_eval(src[i:j])


def vfov(fov_h, aspect=16 / 10):
    return math.degrees(2 * math.atan(math.tan(math.radians(fov_h) / 2) / aspect))


def data():
    rb = (TOOLS / "render_blender.py").read_text(encoding="utf-8")
    levels = literal(rb, "SCENE_LEVEL")
    V = literal(rb, "VIEWS")
    pick = {"door4": "01-door4", "doorh": "02-door-h", "island": "03-island", "window": "04-window-wall", "farend": "05-far-end",
            "cooking": "09-cooking", "bench": "11-bench", "oblique": "10-oblique", "sink": "12-sink-wall", "corner": "13-corner"}
    views = {}
    for k, v in pick.items():
        pos, tgt, fov, sc, extra = V[v]
        views[k] = dict(pos=list(pos), target=list(tgt), fov=round(vfov(fov), 1), scene=None, cut=bool(extra.get("cutaway")))
    views["top"] = dict(pos=[3.63, 3.30, 12.5], target=[3.63, 3.26, 0.0], fov=40.0, scene=None, cut=True)
    p = D["painting"]
    return dict(
        levels=levels, views=views,
        painting_c=[(p["d0"] + p["d1"]) / 2, 5.53, (p["z0"] + p["z1"]) / 2],
        scene_notes={"cooking": "Cooking: every task light up, the room bright and even.",
                     "day": "Daytime: the north windows do the work; the glass display cabinet glows softly.",
                     "evening": "Evening: the glow over the 2.35 tops, the strips under the wall cupboards and the picture light carry the room."},
        scene_notes_ar={"cooking": "الطبخ: كل إضاءات العمل مشتعلة، والغرفة مضيئة ومتساوية.",
                        "day": "النهار: النوافذ الشمالية تقوم بالعمل، وخزانة العرض الزجاجية تتوهّج بهدوء.",
                        "evening": "المساء: التوهّج فوق الخزائن عند 2.35، والإضاءة تحت الكبتات العلوية، وإضاءة اللوحة تحمل الغرفة."},
    )


# the photo-real versions of the renders (renders-photo/, made by tools/photo_finish.py), shown in the Photos overlay;
# the last item is the saved view whose photo the overlay opens on.
PHOTOS = [("01-door4", "Entering from door 4", "الدخول من الباب 4", "door4"), ("02-door-h", "From door H", "من الباب H", "doorh"),
          ("03-island", "The island", "الجزيرة", "island"), ("04-window-wall", "The window wall", "حائط النافذة", "window"),
          ("09-cooking", "The hearth: hob, plaster hood, open shelves", "ركن الطبخ: الموقد والشفّاط الجبسي والرفوف المفتوحة", "cooking"),
          ("12-sink-wall", "The hall wall: wall cupboards over the sink", "حائط الصالة: الخزائن العلوية فوق المغسلة", "sink"),
          ("05-far-end", "The far end: corner unit, coffee counter, fridges", "الطرف البعيد: الخزانة الركنية وكاونتر القهوة والثلاجتان", "farend"),
          ("13-corner", "The corner unit, open (125°)", "الخزانة الركنية مفتوحة (125°)", "corner"),
          ("11-bench", "The bench at 1W", "الكنبة عند 1W", "bench"), ("07-evening", "Evening", "المساء", None),
          ("08-detail", "The island slab over its line of light", "لوح الجزيرة فوق خط ضوئه", None),
          ("08b-detail", "The lit glass display cabinet", "خزانة العرض الزجاجية المضاءة", None),
          ("10-oblique", "Overview from above", "منظر عام من الأعلى", "oblique"), ("06-cutaway", "Top-down cutaway", "مقطع من الأعلى", "top")]


def photos():
    import io
    from PIL import Image

    def enc(im, w, q):
        if im.width > w:
            im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        b = io.BytesIO()
        im.save(b, "JPEG", quality=q, optimize=True, progressive=True)
        return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()

    out = []
    for v, en, ar, key in PHOTOS:
        f = DESIGN / "renders-photo" / f"{v}.jpg"
        if f.exists():
            im = Image.open(f).convert("RGB")
            out.append(dict(v=v, en=en, ar=ar, key=key, src=enc(im, 1600, 82), th=enc(im, 200, 70)))
    return out


def font(path, family, style="normal", weight=400):
    b = base64.b64encode(path.read_bytes()).decode()
    kind = ("woff2", "woff2") if path.suffix == ".woff2" else ("ttf", "truetype")
    return (f"@font-face{{font-family:'{family}';font-style:{style};font-weight:{weight};font-display:swap;"
            f"src:url(data:font/{kind[0]};base64,{b}) format('{kind[1]}')}}")


def arabic_fonts():
    """IBM Plex Sans Arabic (interface) and Markazi Text (title), Arabic subsets from @fontsource in tools/node_modules."""
    fs = TOOLS / "node_modules" / "@fontsource"
    return (font(fs / "ibm-plex-sans-arabic" / "files" / "ibm-plex-sans-arabic-arabic-400-normal.woff2", "IBM Plex Sans Arabic")
            + font(fs / "ibm-plex-sans-arabic" / "files" / "ibm-plex-sans-arabic-arabic-600-normal.woff2", "IBM Plex Sans Arabic", weight=600)
            + font(fs / "markazi-text" / "files" / "markazi-text-arabic-500-normal.woff2", "Markazi Text", weight=500))


CSS = r"""
:root{color-scheme:only light;--paper:#F4EEE5;--paper-a:rgba(244,238,229,.86);--ink:#2B2622;--muted:#7A6E62;--line:rgba(43,38,34,.14);
--bronze:#9C7A4F;--taupe:#8A715C;--stone:#EAE2D5;--on:#2B2622;--on-ink:#F4EEE5}
*{box-sizing:border-box}html,body{margin:0;height:100%;background:#1d2635;color:var(--ink);overflow:hidden;
font:14px/1.4 'Instrument Sans',system-ui,sans-serif;-webkit-font-smoothing:antialiased}
canvas{display:block;width:100vw;height:100vh;touch-action:none}
.card{position:fixed;background:var(--paper-a);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);
border:1px solid var(--line);border-radius:14px}
#title{top:16px;inset-inline-start:16px;padding:14px 18px 12px;max-width:min(380px,calc(100vw - 32px))}
#title h1{font:400 30px/1 'Instrument Serif',Georgia,serif;margin:0 0 6px;letter-spacing:-.01em}
#title p{margin:0;color:var(--muted);font-size:12.5px}
#title .mono{font:11px/1.5 'IBM Plex Mono',ui-monospace,monospace;color:var(--ink);margin-top:8px;letter-spacing:.02em}
#bar{left:50%;bottom:16px;transform:translateX(-50%);padding:10px;display:flex;flex-direction:column;gap:8px;
width:max-content;max-width:calc(100vw - 32px)}
.row{display:flex;gap:8px;flex-wrap:wrap;justify-content:center;align-items:center}
.seg{display:inline-flex;background:rgba(43,38,34,.06);border-radius:999px;padding:3px;gap:2px}
.lab{font:10.5px 'IBM Plex Mono',monospace;color:var(--muted);text-transform:uppercase;letter-spacing:.08em;margin-inline:6px 2px}
button{font:inherit;font-size:13px;border:0;background:transparent;color:var(--ink);padding:6px 12px;border-radius:999px;cursor:pointer;
white-space:nowrap;transition:background .15s,color .15s}
@media (hover:hover){button:not(.on):hover{background:rgba(43,38,34,.08)}}
button.on{background:var(--on);color:var(--on-ink);box-shadow:inset 0 0 0 2px var(--bronze);font-weight:600}
button:focus-visible{outline:2px solid var(--bronze);outline-offset:2px}
.views button{font-size:12px;padding:5px 10px}
#hint{top:16px;inset-inline-end:16px;padding:9px 13px;font-size:12px;color:var(--muted);max-width:280px}
#scene-note{font-size:12px;color:var(--muted);text-align:center}
#loading{position:fixed;inset:0;display:grid;place-items:center;background:var(--paper);font:400 26px 'Instrument Serif',Georgia,serif;
color:var(--ink);transition:opacity .6s;z-index:5}
#loading small{display:block;font:12px 'IBM Plex Mono',monospace;color:var(--muted);text-align:center;margin-top:8px}
#loading.done{opacity:0;pointer-events:none}
#pad{inset-inline-end:16px;bottom:180px;padding:6px;display:flex;flex-direction:column;gap:6px}
#pad[hidden]{display:none}#pad button{width:56px;height:56px;font-size:22px;background:rgba(43,38,34,.08)}
#title,#hint,#bar{transition:transform .38s cubic-bezier(.2,.75,.25,1),opacity .28s}
body.collapsed #title,body.collapsed #hint{transform:translateY(calc(-100% - 28px));opacity:0;pointer-events:none}
body.collapsed #bar{transform:translate(-50%,calc(100% + 28px));opacity:0;pointer-events:none}
#panels{position:fixed;top:50%;inset-inline-end:0;transform:translateY(-50%);z-index:4;width:36px;height:72px;padding:0;
display:grid;place-items:center;background:var(--paper-a);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);
border:1px solid var(--line);border-inline-end:0;border-radius:0;border-start-start-radius:16px;border-end-start-radius:16px;
box-shadow:0 4px 18px rgba(20,16,12,.22);color:var(--ink)}
#panels svg{width:18px;height:18px;transition:transform .3s;--f:1;transform:scaleX(var(--f))}
html[dir=rtl] #panels svg{--f:-1}body.collapsed #panels svg{transform:scaleX(calc(var(--f) * -1))}
@media (hover:hover){#panels:hover{background:var(--paper)}}
#title .head{display:flex;align-items:flex-start;justify-content:space-between;gap:12px}
#lang{flex:none;margin-top:2px}#lang button{padding:4px 10px;font-size:12px;font-weight:600}
#lang button[data-set=ar]{font-family:'IBM Plex Sans Arabic','Segoe UI',Tahoma,sans-serif;font-size:13px}
html[lang=ar] body{font-family:'IBM Plex Sans Arabic','Instrument Sans','Segoe UI',Tahoma,sans-serif}
html[lang=ar] #title h1,html[lang=ar] #loading{font-family:'Markazi Text','Instrument Serif',Georgia,serif;font-weight:500;letter-spacing:0}
html[lang=ar] #title h1{font-size:32px;line-height:1.15}
html[lang=ar] #title p,html[lang=ar] #scene-note,html[lang=ar] #hint{font-size:13px;line-height:1.7}
html[lang=ar] #title .mono{font-family:'IBM Plex Sans Arabic','Instrument Sans',sans-serif;font-size:12px}
html[lang=ar] .lab{font-family:'IBM Plex Sans Arabic','Instrument Sans',sans-serif;text-transform:none;letter-spacing:0;font-size:11.5px}
html[lang=ar] button{font-size:13.5px}html[lang=ar] .views button{font-size:13px}
html[lang=ar] #loading small{font-family:'IBM Plex Sans Arabic',sans-serif;font-size:13px}
@media (max-width:720px){#hint{display:none}#title h1{font-size:24px}#title{padding:10px 14px;inset-inline-start:12px;top:12px;
max-width:calc(100vw - 64px)}#title .mono{display:none}#title p{font-size:12px}
#bar{bottom:12px;padding:8px;gap:6px;max-width:calc(100vw - 24px)}
button{padding:6px 10px;font-size:12.5px}.lab{display:none}
.views{flex-wrap:nowrap;justify-content:flex-start;overflow-x:auto;scrollbar-width:none;-webkit-overflow-scrolling:touch;
max-width:calc(100vw - 44px);padding:2px;-webkit-mask-image:linear-gradient(90deg,transparent,#000 14px,#000 calc(100% - 14px),transparent)}
.views::-webkit-scrollbar{display:none}#scene-note{font-size:11.5px}}
#ph-open svg{width:15px;height:15px;vertical-align:-3px;margin-inline-end:6px}
#ph{position:fixed;inset:0;z-index:6;background:#16120F;display:flex;flex-direction:column;color:#F4EEE5}
#ph[hidden]{display:none}
#ph .top{display:flex;align-items:center;gap:12px;padding:12px 16px}
#ph .cap{flex:1;font-size:14px;min-width:0}#ph .cnt{font:12px 'IBM Plex Mono',monospace;color:rgba(244,238,229,.7)}
#ph .x{width:40px;height:40px;padding:0;font-size:24px;line-height:1;color:#F4EEE5;background:rgba(255,255,255,.12)}
#ph .stage{flex:1;min-height:0;position:relative;display:flex;align-items:center;justify-content:center;padding:0 64px}
#ph .stage img{max-width:100%;max-height:100%;object-fit:contain;border-radius:6px;user-select:none;-webkit-user-drag:none;touch-action:pan-y}
#ph .nav{position:absolute;top:50%;transform:translateY(-50%);width:44px;height:44px;padding:0;font-size:26px;line-height:1;
background:rgba(255,255,255,.14);color:#F4EEE5}
#ph .prev{inset-inline-start:12px}#ph .next{inset-inline-end:12px}
#ph .nav svg{width:22px;height:22px;display:block;margin:auto}html[dir=rtl] #ph .nav svg{transform:scaleX(-1)}
#ph .thumbs{display:flex;gap:6px;overflow-x:auto;padding:10px 16px 6px;scrollbar-width:thin}
#ph .thumbs button{padding:0;border-radius:4px;flex:none;opacity:.5;background:none}
#ph .thumbs button.on{opacity:1;background:none;box-shadow:0 0 0 2px var(--bronze)}
#ph .thumbs img{display:block;height:54px;width:auto;border-radius:4px}
#ph .note{font-size:11.5px;line-height:1.5;color:rgba(244,238,229,.62);margin:0;padding:4px 16px 12px;text-align:center}
@media (hover:hover){#ph .x:hover,#ph .nav:hover{background:rgba(255,255,255,.24)}#ph .thumbs button:hover{opacity:.85;background:none}}
html[lang=ar] #ph .cap{font-size:15px}html[lang=ar] #ph .note{font-size:12.5px;line-height:1.7}
@media (max-width:720px){#ph .stage{padding:0 6px}#ph .nav{width:38px;height:38px;background:rgba(20,16,13,.55)}
#ph .prev{inset-inline-start:10px}#ph .next{inset-inline-end:10px}#ph .thumbs img{height:42px}#ph .top{padding:10px 12px}}
"""

PH_JS = r"""(function(){
const P=JSON.parse(document.getElementById('kd-photos').textContent);
const btn=document.getElementById('ph-open');
if(!P.length){btn.parentNode.remove();return;}
const box=document.getElementById('ph'),img=box.querySelector('.stage img'),cap=box.querySelector('.cap'),cnt=box.querySelector('.cnt'),th=box.querySelector('.thumbs'),st=box.querySelector('.stage');
let i=0,last=null,ret=null,sx=null;
const ar=()=>document.documentElement.lang==='ar';
P.forEach((p,k)=>{const b=document.createElement('button');b.type='button';const t=document.createElement('img');t.alt='';t.src=p.th;b.appendChild(t);b.addEventListener('click',()=>show(k));th.appendChild(b);});
function show(k){i=(k+P.length)%P.length;const p=P[i];img.src=p.src;img.alt=ar()?p.ar:p.en;cap.textContent=ar()?p.ar:p.en;cnt.textContent=(i+1)+' / '+P.length;
 [...th.children].forEach((b,n)=>{b.classList.toggle('on',n===i);b.setAttribute('aria-label',ar()?P[n].ar:P[n].en);b.setAttribute('aria-current',n===i);});
 th.children[i].scrollIntoView({block:'nearest',inline:'center'});}
function open(){ret=document.activeElement;const k=P.findIndex(p=>p.key===last);box.hidden=false;show(k<0?0:k);box.querySelector('.x').focus();}
function close(){box.hidden=true;if(ret&&ret.focus)ret.focus();}
btn.addEventListener('click',open);
document.querySelectorAll('[data-view]').forEach(b=>b.addEventListener('click',()=>{last=b.dataset.view;}));
box.querySelector('.x').addEventListener('click',close);
box.querySelector('.prev').addEventListener('click',()=>show(i-1));
box.querySelector('.next').addEventListener('click',()=>show(i+1));
addEventListener('keydown',e=>{if(box.hidden)return;e.stopImmediatePropagation();
 if(e.key==='Escape')close();else if(e.key==='ArrowRight'){e.preventDefault();show(ar()?i-1:i+1);}else if(e.key==='ArrowLeft'){e.preventDefault();show(ar()?i+1:i-1);}},true);
addEventListener('keyup',e=>{if(!box.hidden)e.stopImmediatePropagation();},true);
st.addEventListener('pointerdown',e=>{sx=e.clientX;});
st.addEventListener('pointerup',e=>{if(sx===null)return;const dx=e.clientX-sx;sx=null;if(Math.abs(dx)>40)show(i+(((dx<0)!==ar())?1:-1));});
document.querySelectorAll('#lang button').forEach(b=>b.addEventListener('click',()=>setTimeout(()=>{if(!box.hidden)show(i);},0)));
})();"""

HTML = """<!doctype html>
<html lang="en" dir="ltr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="only light">
<title>North Lantern · 3D viewer</title>
<script>(function(){var l=null;try{l=new URLSearchParams(location.search).get('lang')}catch(e){}
if(l!=='ar'&&l!=='en'){try{l=localStorage.getItem('kd-lang')}catch(e){}}
if(l==='ar'){document.documentElement.lang='ar';document.documentElement.dir='rtl'}})();</script>
<style>{fonts}{css}</style></head>
<body>
<canvas id="c"></canvas>
<div id="loading"><div><span data-ar="فانوس الشمال">North Lantern</span><small data-ar="جارٍ فتح المطبخ…">opening the kitchen…</small></div></div>
<div id="title" class="card"><div class="head"><h1 data-ar="فانوس الشمال">North Lantern</h1>
<span id="lang" class="seg" role="group" aria-label="Language / اللغة"><button type="button" data-set="en" lang="en">EN</button><button type="button" data-set="ar" lang="ar">عربي</button></span></div>
<p data-ar="مطبخ يطلّ على الشمال صار فانوساً: خامات دافئة، وضوء من داخل الأثاث.">A north-facing kitchen made into a lantern: warm materials and light from inside the furniture.</p>
<div class="mono" data-ar="{chk_ar}">{chk}</div></div>
<div id="hint" class="card"></div>
<button id="panels" type="button" aria-controls="title hint bar" aria-expanded="true" aria-label="Hide the panels"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></button>
<div id="pad" class="card" hidden><button id="fwd" aria-label="Walk forward" data-ar-label="تقدّم">▲</button><button id="back" aria-label="Walk back" data-ar-label="تراجع">▼</button></div>
<div id="bar" class="card">
 <div class="row">
  <span class="lab" data-ar="الوضع">Mode</span><span class="seg"><button data-mode="orbit" data-ar="دوران">Orbit</button><button data-mode="walk" data-ar="مشي">Walk</button></span>
  <span class="lab" data-ar="المشهد">Scene</span><span class="seg"><button data-scene="cooking" data-ar="طبخ">Cooking</button><button data-scene="day" data-ar="نهار">Daytime</button><button data-scene="evening" data-ar="مساء">Evening</button></span>
  <span class="lab" data-ar="الهيكل">Shell</span><span class="seg"><button data-shell="full" data-ar="ظاهر">On</button><button data-shell="cut" data-ar="مقطوع">Cut</button><button data-shell="off" data-ar="مخفي">Off</button></span>
  <span class="seg"><button id="ph-open" type="button" aria-haspopup="dialog"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 7.5h3.2L9 5h6l1.8 2.5H20V19H4z"/><circle cx="12" cy="13" r="3.4"/></svg><span data-ar="صور واقعية">Photos</span></button></span>
 </div>
 <div class="row views"><span class="lab" data-ar="اللقطات">Views</span>
  <button data-view="oblique" data-ar="نظرة عامة">Overview</button><button data-view="top" data-ar="المخطط">Plan</button><button data-view="door4" data-ar="الباب 4">Door 4</button>
  <button data-view="doorh" data-ar="الباب H">Door H</button><button data-view="island" data-ar="الجزيرة">Island</button><button data-view="window" data-ar="حائط النافذة">Window wall</button>
  <button data-view="cooking" data-ar="الموقد">Hob</button><button data-view="farend" data-ar="الطرف البعيد">Far end</button>
  <button data-view="sink" data-ar="حائط المغسلة">Sink wall</button><button data-view="corner" data-ar="الكبت الركني">Corner unit</button><button data-view="bench" data-ar="كنبة 1W">1W bench</button>
 </div>
 <div id="scene-note"></div>
</div>
<div id="ph" hidden role="dialog" aria-modal="true" aria-label="Photo-real views" data-ar-label="صور واقعية">
 <div class="top"><span class="cap"></span><span class="cnt" dir="ltr"></span><button type="button" class="x" aria-label="Close" data-ar-label="إغلاق">×</button></div>
 <div class="stage"><img alt=""><button type="button" class="nav prev" aria-label="Previous photo" data-ar-label="الصورة السابقة"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></button><button type="button" class="nav next" aria-label="Next photo" data-ar-label="الصورة التالية"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></button></div>
 <div class="thumbs"></div>
 <p class="note" data-ar="صور واقعية صنعها نموذج ذكاء اصطناعي للصور (Google Gemini) من صور التصميم، ثم أُعيدت ألوانها إلى ألوان التصميم. المقاسات تتبع النموذج ثلاثي الأبعاد والمخططات.">Photo-real versions made by an AI image model (Google Gemini) from the design renders, with their colours matched back to the design. Sizes follow the 3D model and the drawings.</p>
</div>
<script id="kd-photos" type="application/json">{photos}</script>
<script id="kd-data" type="application/json">{data}</script>
<script id="kd-glb" type="text/plain">{glb}</script>
<script>{js}</script>
<script>{phjs}</script>
</body></html>
"""


def main():
    esb = TOOLS / "node_modules" / ".bin" / "esbuild.cmd"
    out = TOOLS / "_build" / "viewer.bundle.js"
    subprocess.run([str(esb), str(TOOLS / "viewer" / "main.js"), "--bundle", "--format=iife", "--minify", "--target=es2020",
                    f"--outfile={out}", "--log-level=warning"], check=True, cwd=TOOLS, shell=False)
    js = out.read_text(encoding="utf-8").replace("</script", "<\\/script")
    F = TOOLS / "fonts"
    fonts = (font(F / "InstrumentSerif-Regular.ttf", "Instrument Serif") + font(F / "InstrumentSans.ttf", "Instrument Sans")
             + font(F / "IBMPlexMono-Regular.ttf", "IBM Plex Mono") + arabic_fonts())
    glb = base64.b64encode((DESIGN / "kitchen-design.glb").read_bytes()).decode()
    chk = f"checker · {CHK['passed']} PASS · {CHK['failed']} FAIL · {CHK['notes']} NOTE"
    chk_ar = f"الفحص · {CHK['passed']} مطابق · {CHK['failed']} مخالف · {CHK['notes']} ملاحظات"
    ph = json.dumps(photos()).replace("</", "<\\/")
    html = (HTML.replace("{photos}", ph).replace("{phjs}", PH_JS).replace("{fonts}", fonts).replace("{css}", CSS).replace("{chk_ar}", chk_ar).replace("{chk}", chk)
            .replace("{data}", json.dumps(data()).replace("</", "<\\/")).replace("{glb}", glb).replace("{js}", js))
    (DESIGN / "viewer.html").write_text(html, encoding="utf-8")
    print("wrote", DESIGN / "viewer.html", f"{len(html) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
