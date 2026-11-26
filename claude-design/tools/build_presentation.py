"""Build claude-design/presentation.html: one self-contained page (images and fonts inlined) for the owner, in English and Arabic.

Reads the renders, drawings, materials board and checker results, so it always shows the current design.
Every text is written twice (data-l="en" / data-l="ar"); the switch at the top sets <html lang dir> and CSS shows one language.
The choice is remembered (localStorage, when the browser allows it) and can be forced with presentation.html?lang=ar.
  py -3.14 build_presentation.py
"""
from __future__ import annotations
import base64
import html
import io
import json
from pathlib import Path

from PIL import Image

TOOLS = Path(__file__).resolve().parent
DESIGN = TOOLS.parent
D = json.loads((TOOLS / "_build" / "design.json").read_text(encoding="utf-8"))
CHK = json.loads((TOOLS / "_build" / "checks.json").read_text(encoding="utf-8"))
R = DESIGN / "renders"
PH = DESIGN / "renders-photo"   # photo-real versions (tools/photo_finish.py); the render is used where none exists yet
FS = TOOLS / "node_modules" / "@fontsource"


def img(path, width=1800, q=84, trim=False):
    p = Path(path)
    if not p.exists():
        alt = p.with_name("_preview-" + p.name)
        if not alt.exists():
            return None
        p = alt
    im = Image.open(p).convert("RGB")
    if trim:   # drawing sheets: cut the empty paper margin so the drawing fills the slide
        from PIL import ImageChops
        bg = Image.new("RGB", im.size, im.getpixel((2, 2)))
        box = ImageChops.difference(im, bg).convert("L").point(lambda v: 255 if v > 18 else 0).getbbox()
        if box:
            pad = 24
            im = im.crop((max(0, box[0] - pad), max(0, box[1] - pad), min(im.width, box[2] + pad), min(im.height, box[3] + pad)))
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=q, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def shot(view):
    """The photo-real version of a render when there is one, else the Cycles render itself."""
    p = PH / f"{view}.jpg"
    return p if p.exists() else R / f"{view}.png"


GALLERY = [("01-door4", "Entering from door 4", "الدخول من الباب 4"), ("02-door-h", "From door H", "من الباب H"),
           ("03-island", "The island", "الجزيرة"), ("04-window-wall", "The window wall", "حائط النافذة"),
           ("05-far-end", "The far end", "الطرف البعيد"), ("13-corner", "The corner unit, open", "الخزانة الركنية مفتوحة"),
           ("09-cooking", "The hearth", "ركن الطبخ"), ("12-sink-wall", "The hall wall", "حائط الصالة"),
           ("11-bench", "The bench at 1W", "الكنبة عند 1W"), ("07-evening", "Evening", "المساء"),
           ("08-detail", "The island slab over its line of light", "لوح الجزيرة فوق خط ضوئه"),
           ("08b-detail", "The lit glass display cabinet", "خزانة العرض الزجاجية المضاءة"),
           ("10-oblique", "Overview from above", "منظر عام من الأعلى"), ("06-cutaway", "Top-down cutaway", "مقطع من الأعلى")]


def font(path, family, weight=400):
    b = base64.b64encode(path.read_bytes()).decode()
    kind = ("woff2", "woff2") if path.suffix == ".woff2" else ("ttf", "truetype")
    return (f"@font-face{{font-family:'{family}';font-weight:{weight};font-display:swap;"
            f"src:url(data:font/{kind[0]};base64,{b}) format('{kind[1]}')}}")


def arabic_fonts():
    """IBM Plex Sans Arabic (text) and Markazi Text (headings), Arabic subsets from @fontsource in tools/node_modules."""
    out = ""
    for w in (400, 600):
        out += font(FS / "ibm-plex-sans-arabic" / "files" / f"ibm-plex-sans-arabic-arabic-{w}-normal.woff2", "IBM Plex Sans Arabic", w)
    for w in (400, 500):
        out += font(FS / "markazi-text" / "files" / f"markazi-text-arabic-{w}-normal.woff2", "Markazi Text", w)
    return out


def t(en, ar):
    """One text in both languages (both may hold inline HTML). CSS hides the one that is not active."""
    return f'<span data-l="en">{en}</span><span data-l="ar">{ar}</span>'


def ltr(s):
    """Dimensions like 70 × 72 × 175 keep their left-to-right order inside Arabic text."""
    return f'<bdi dir="ltr">{s}</bdi>'


def fig(src, en, ar, cls=""):
    if not src:
        return ""
    return (f'<figure class="{cls}"><img src="{src}" alt="{html.escape(en)}" data-alt-ar="{html.escape(ar)}" loading="lazy">'
            f'<figcaption>{t(html.escape(en), html.escape(ar))}</figcaption></figure>')


# Arabic names of the hard-rule checks (checks.json is written in English by check_rules.py). A check missing here stays English.
RULES_AR = {
    "Sink centred on the water point (w 2.15 ± 0.05)": "المغسلة في منتصف نقطة الماء (w 2.15 ± 0.05)",
    "Hob centred on the gas point (d 1.80 ASSUMED, ± 0.05)": "الموقد في منتصف نقطة الغاز (d 1.80 مفترضة، ± 0.05)",
    "Hood centred on the gas point (± 0.05)": "الشفّاط في منتصف نقطة الغاز (± 0.05)",
    "Duct reaches the existing duct hole (wall face, centre z 2.50, on the gas axis)":
        "مجرى الشفّاط يصل إلى فتحة التهوية الموجودة (على وجه الحائط، مركزها z 2.50، على محور الغاز)",
    "Nothing stands above the 2.35 line (hood/duct and lights excepted)": "لا شيء يتجاوز خط 2.35 (عدا الشفّاط ومجراه والإضاءة)",
    "Corner tall unit, heater unit, fridge-housing panels and wall cupboards stop at 2.35":
        "الخزانة الركنية الطويلة وخزانة السخان وألواح إطار الثلاجتين والخزائن العلوية لا تتجاوز 2.35",
    "Hood/duct top stays below every beam (no beam over the hob: none along old wall 2)":
        "أعلى الشفّاط ومجراه تحت كل جسر (لا جسر فوق الموقد، ولا جسر على امتداد الجدار القديم 2)",
    "Light line along B4 hangs below the beam and is not fixed to it": "خط الإضاءة بمحاذاة B4 معلّق تحت الجسر وغير مثبّت فيه",
    "No object or light enters a beam (B4 at worst-case 2.78, B2, B6)": "لا قطعة ولا إضاءة تدخل في أي جسر (B4 بأسوأ احتمال 2.78، وB2، وB6)",
    "Nothing in the 1.50-2.35 band over the big window or the hood":
        "لا شيء في النطاق 1.50-2.35 فوق النافذة الكبيرة أو الشفّاط",
    "Wall cupboards inside 1.50-2.35, 0.35 deep, on the window wall, the hall wall's sink run and the end-wall counter only (owner, 2026-11-20); none over the fridges":
        "الخزائن العلوية داخل النطاق 1.50-2.35 وبعمق 0.35، على حائط النافذة وفوق المغسلة في حائط الصالة وفوق كاونتر الحائط الطرفي فقط "
        "(المالك، 2026-11-20)، ولا شيء فوق الثلاجتين",
    "Wall cupboards over the slot window (owner's decision)": "خزائن علوية فوق النافذة الشريطية (قرار المالك)",
    "Island free-standing, clear on all four sides (≥ 0.90), never a peninsula":
        "الجزيرة قائمة بذاتها، والفراغ حولها من الجهات الأربع (≥ 0.90)، وليست شبه جزيرة",
    "Door H opening and its 1.29 m swing zone clear (opens fully either hand)":
        "فتحة الباب H ومسار فتحه 1.29 م خاليان (يُفتح بالكامل في أي اتجاه)",
    "Door 4 opening and its 1.21 m swing zone clear (opens fully either hand)":
        "فتحة الباب 4 ومسار فتحه 1.21 م خاليان (يُفتح بالكامل في أي اتجاه)",
    "Everything inside the kitchen walls; nothing projects into the passage": "كل شيء داخل جدران المطبخ، ولا شيء يبرز في الممر",
    "No small room inside the kitchen; not closed in by cabinets on all sides":
        "لا غرفة صغيرة داخل المطبخ، والخزائن لا تحيط به من كل الجهات",
    "Door H screen: the hob is NOT hidden from guests in the big hall (eye 1.60): the owner removed the lantern screen (1Z) on 2026-11-20":
        "حاجز الباب H: الموقد غير مخفي عن الضيوف في الصالة الكبيرة (العين على ارتفاع 1.60): أزال المالك حاجز الفانوس (1Z) في 2026-11-20",
    "Door H screen: the sink is hidden from guests in the big hall (eye 1.60)":
        "حاجز الباب H: المغسلة مخفية عن الضيوف في الصالة الكبيرة (العين على ارتفاع 1.60)",
}
STATUS_AR = {"PASS": "مطابق", "NOTE": "ملاحظة", "FAIL": "مخالف"}


def score_ar():
    return f"{CHK['passed']} مطابق · {CHK['failed']} مخالف · {CHK['notes']} ملاحظات"


def score_en():
    return f"{CHK['passed']} PASS · {CHK['failed']} FAIL · {CHK['notes']} NOTE"


def build():
    E = lambda s: html.escape(s)
    tri = next(c for c in CHK["checks"] if c["rule"].startswith("Work triangle legs"))["measured"]
    tri_ar = tri.replace("sink", "المغسلة").replace("hob", "الموقد").replace("fridge", "الثلاجة").replace("-", "–").replace(", ", "، ")
    tot = next(c for c in CHK["checks"] if c["rule"].startswith("Work triangle total"))["measured"]
    sink_m = next(c for c in CHK["checks"] if "sink is hidden" in c["rule"])["measured"].split(";")[0]
    sink_hit, n_sink = E(sink_m.split(" of ")[0]), E(sink_m.split(" of ")[1].split(" ")[0])
    hob_m = next(c for c in CHK["checks"] if c["rule"].startswith("Door H screen: the hob"))["measured"].split(";")[0]
    hob_hit, n_hob = E(hob_m.split(" of ")[0]), E(hob_m.split(" of ")[1].split(" ")[0])
    bn = D["bench"]
    slides = []

    hero = img(shot('03-island'), 2400, 86)
    slides.append(f"""
<section class="cover" style="background-image:url('{hero}')">
  <div class="veil"></div>
  <div class="cover-text">
    <p class="label">{t('Kitchen · new design · 2026-11-20', 'المطبخ · تصميم جديد · ' + ltr('2026-11-20'))}</p>
    <h1>{t('North Lantern', 'فانوس الشمال')}</h1>
    <p class="lede">{t('A north-facing kitchen made into a lantern: warm materials, and light that seems to come out of the furniture.',
                      'مطبخ يطلّ على الشمال، صار فانوساً: خامات دافئة، وضوء يبدو كأنه ينبع من الأثاث نفسه.')}</p>
    <p class="mono">{t(f'{score_en()} &nbsp;·&nbsp; every hard rule measured on the model',
                      f'{score_ar()} &nbsp;·&nbsp; كل قاعدة ملزمة مُقاسة على النموذج نفسه')}</p>
  </div>
</section>""")

    slides.append(f"""
<section class="split">
  <div class="text">
    <p class="label">{t('01 · The idea', '01 · الفكرة')}</p>
    <h2>{t('The room faces north. So it has to glow from inside.', 'الغرفة تواجه الشمال، فلا بد أن تتوهّج من الداخل.')}</h2>
    <p>{t('From October to February no direct sun comes in. The light that does is cool and soft, and gone by late afternoon. '
          'A room like this can turn grey and flat, or it can become a lantern.',
          'من أكتوبر إلى فبراير لا تدخلها الشمس مباشرة. الضوء الذي يصلها بارد وناعم، ويغيب قبل آخر العصر. '
          'غرفة كهذه إما أن تصير رمادية باهتة، وإما أن تصير فانوساً.')}</p>
    <p>{t('Every surface is chosen to hold light: taupe that turns honey-coloured under warm light, cream gloss that catches the sky, '
          'a warm stone with gold veins, travertine underfoot, bronze in thin lines. The light sits inside the architecture: over every '
          '2.35 top, beside the old beam, under every wall cupboard, under the island and the bench.',
          'اخترنا كل سطح ليحتضن الضوء: لون التوب البني الرمادي الذي يصير عسلياً تحت الإضاءة الدافئة، والكريمي اللامع الذي يلتقط السماء، '
          'وحجر دافئ بعروق ذهبية، وترافرتين تحت القدم، وبرونز في خطوط رفيعة. والإضاءة مدمجة في المعمار نفسه: فوق كل خزانة تنتهي عند 2.35، '
          'وبجانب الجسر القديم، وتحت كل خزانة علوية، وتحت الجزيرة والكنبة.')}</p>
  </div>
  {fig(img(shot('04-window-wall')), 'Daytime. The window wall: cupboards to the hood, the hearth, the big window with herbs on the sill, then cupboards and the lit glass cabinet to the corner.',
       'نهاراً. حائط النافذة: خزائن حتى الشفّاط، وركن الطبخ، والنافذة الكبيرة والأعشاب على عتبتها، ثم خزائن وخزانة العرض الزجاجية حتى الزاوية.')}
</section>""")

    slides.append(f"""
<section class="split rev">
  {fig(img(shot('12-sink-wall')), 'Evening. Wall cupboards over the sink run to the corner, then along the window wall to the hood, a line of light under each.',
       'مساءً. خزائن علوية فوق المغسلة حتى الزاوية، ثم على حائط النافذة حتى الشفّاط، وتحت كل منها خط من الضوء.')}
  <div class="text">
    <p class="label">{t('02 · Cupboards on three walls', '02 · خزائن على ثلاثة جدران')}</p>
    <h2>{t('More storage, and still one calm line at 2.35.', 'تخزين أكثر، ويبقى خط واحد هادئ عند 2.35.')}</h2>
    <p>{t('As you asked: cream gloss wall cupboards over the sink, from the water-heater unit to the corner, then along the window wall '
          'up to the hood. After the big window they run on to the corner unit, with one lit glass display cabinet. On the end wall, '
          'a small cupboard over the counter where the picture was. Nothing over the big window, the hood or the fridges.',
          'كما طلبت: خزائن علوية كريمية لامعة فوق المغسلة، من خزانة السخان حتى الزاوية، ثم على حائط النافذة حتى الشفّاط. '
          'وبعد النافذة الكبيرة تكمل حتى الخزانة الركنية، ومعها خزانة عرض زجاجية مضاءة. وعلى الحائط الطرفي خزانة صغيرة فوق الكاونتر '
          'مكان اللوحة. ولا شيء فوق النافذة الكبيرة ولا الشفّاط ولا الثلاجتين.')}</p>
    <p class="stat"><b>{sink_hit}</b>{t(f'of {n_sink} sight lines from the big hall reach the sink: the tall water-heater unit hides it.',
                              f'من {n_sink} خط نظر من الصالة الكبيرة يصل إلى المغسلة: خزانة السخان الطويلة تخفيها.')}
    <span>{t(f'The screen beside door H came out as you asked (1Z), so the hob is now seen from the hall ({hob_hit} of {n_hob} lines). A slim fin would hide it again.',
             f'أُزيل الحاجز بجانب الباب H كما طلبت (1Z)، فصار الموقد يُرى من الصالة ({hob_hit} من {n_hob} خطاً). وزعنفة رفيعة تخفيه من جديد إن أردت.')}</span></p>
  </div>
</section>""")

    slides.append(f"""
<section class="split">
  <div class="text">
    <p class="label">{t("03 · One island on the window's axis", '03 · جزيرة واحدة على محور النافذة')}</p>
    <h2>{t('3.24 m of honed stone that seems to float.', '3.24 م من الحجر المطفأ، كأنها تطفو.')}</h2>
    <p>{t('Centred on the big window, a single 60 mm slab with soft corners sits on a fluted taupe body set back over a line of light. '
          'Fridge drawers face the hob and close the work triangle; five stools sit on the far side, out of the cooking aisle.',
          'في منتصف النافذة الكبيرة لوح واحد سماكته 60 مم بزوايا ناعمة، يرتكز على جسم مضلّع بلون التوب، مرتدّ إلى الداخل فوق خط من الضوء. '
          'أدراج التبريد تواجه الموقد وتُكمل مثلث العمل، والكراسي الخمسة في الجهة البعيدة، خارج ممر الطبخ.')}</p>
    <dl class="nums"><div><dt>{t('Triangle', 'مثلث العمل')}</dt><dd>{t(E(tri), E(tri_ar))}</dd></div>
    <div><dt>{t('Total', 'المجموع')}</dt><dd>{t(f'{E(tot)} m', f'{E(tot)} م')}</dd></div>
    <div><dt>{t('Aisles', 'الممرات')}</dt><dd>{t('1.20 hob · 1.22 sink · 1.41 fridges', 'الموقد 1.20 · المغسلة 1.22 · الثلاجتان 1.41')}</dd></div></dl>
  </div>
  {fig(img(shot('01-door4')), 'From door 4. The island, the hearth and the window on one axis.',
       'من الباب 4. الجزيرة وركن الطبخ والنافذة على محور واحد.')}
</section>""")

    slides.append(f"""
<section class="split rev">
  {fig(img(shot('09-cooking')), 'Cooking. The hob on the gas point under the plaster mantel, wall cupboards on its left, open stone shelves on its right, lit underneath.',
       'مشهد الطبخ. الموقد على نقطة الغاز تحت الغطاء الجبسي، وعلى يساره خزائن علوية، وعلى يمينه رفوف حجرية مفتوحة مضاءة من أسفل.')}
  <div class="text">
    <p class="label">{t('04 · The hearth', '04 · ركن الطبخ')}</p>
    <h2>{t("A plaster mantel that stops at the window's head.", 'غطاء جبسي يتوقف عند أعلى النافذة.')}</h2>
    <p>{t('The hob sits on the gas point under a cream plaster hood that ends at 2.70, the head of the big window, so the hood belongs '
          "to the wall's composition. On its left, cream wall cupboards run to the corner; on its right, three open stone shelves (from your video) "
          "carry a few ceramics and glow at night.",
          'الموقد على نقطة الغاز تحت شفّاط من الجبس الكريمي ينتهي عند 2.70، وهو مستوى أعلى النافذة الكبيرة، فيصير الشفّاط جزءاً من تكوين الحائط. '
          'وعلى يساره خزائن علوية كريمية حتى الزاوية، وعلى يمينه ثلاثة رفوف حجرية مفتوحة (كما في الفيديو الذي أرسلته) تحمل بعض الخزفيات وتتوهّج ليلاً.')}</p>
    <p>{t('On the hall wall: the sink on its water point, dishwasher and sorting bins either side, then the tall unit for the water heater, with wall cupboards over the whole run.',
          'وعلى حائط الصالة: المغسلة على نقطة الماء، وغسالة الصحون وسلال الفرز على جانبيها، ثم الخزانة الطويلة لسخان الماء، وفوق ذلك كله خزائن علوية.')}</p>
  </div>
</section>""")

    slides.append(f"""
<section class="wide">
  <div class="text narrow">
    <p class="label">{t('05 · The far end', '05 · الطرف البعيد')}</p>
    <h2>{t('Storage where the old wall stood.', 'تخزين حيث كان الجدار القديم.')}</h2>
    <p>{t('A thin line of light hangs beside beam B4 and a bronze line is set in the floor under it: the room remembers its old wall '
          'without being divided by it.',
          'خط رفيع من الضوء معلّق بجانب الجسر B4، وتحته خط برونزي مدمج في الأرضية: الغرفة تتذكّر جدارها القديم دون أن يقسمها.')}</p>
    <p>{t('Beyond it: the triangular corner unit with its diagonal door, the microwave drawer and coffee counter with a small cupboard '
          'over it, and the two fridges between taupe panels on the right, open above, exactly where you asked for them.',
          'وبعده: الخزانة الركنية المثلثة ببابها القطري، ودرج الميكروويف وكاونتر القهوة وفوقه خزانة صغيرة، والثلاجتان بين ألواح بلون التوب '
          'على اليمين، ولا شيء فوقهما، في المكان الذي طلبته تماماً.')}</p>
  </div>
  <div class="pair">{fig(img(shot('05-far-end')), 'The far end: the corner unit, the coffee counter and its small cupboard, the fridges open above.',
       'الطرف البعيد: الخزانة الركنية، وكاونتر القهوة وخزانته الصغيرة، والثلاجتان ولا شيء فوقهما.')}{fig(img(shot('13-corner')), 'The triangular corner unit, shown open: its diagonal door stands 50 mm proud of the worktop and folds back 125° on wide-angle corner hinges, clear of the end counter.',
       'الخزانة الركنية المثلثة مفتوحة: بابها القطري بارز 50 مم عن سطح العمل، ويُفتح 125° على مفصلات زاوية واسعة دون أن يصطدم بالكاونتر الطرفي.')}</div>
</section>""")

    slides.append(f"""
<section class="split rev">
  {fig(img(shot('11-bench')), 'Evening. The small bench sofa at 1W, with the horizon painting over it.',
       'مساءً. الكنبة الصغيرة عند 1W، وفوقها لوحة الأفق.')}
  <div class="text">
    <p class="label">{t('06 · Your bench at 1W', '06 · كنبتك عند 1W')}</p>
    <h2>{t('A place to keep the cook company.', 'مكان يؤنس من يطبخ.')}</h2>
    <p>{t('On the sitting-room wall, at the spot you marked 1W, stands the small built-in sofa from your photo: a taupe base with two pairs '
          'of doors and two drawers, an oiled walnut top, an oat velvet seat and four loose cushions.',
          'على حائط غرفة الجلوس، في الموضع الذي حدّدته بـ 1W، تقف الكنبة المدمجة الصغيرة كما في صورتك: قاعدة بلون التوب بزوجين من الأبواب '
          'ودرجين، وسطح من خشب الجوز المزيّت، ومقعد مخملي بلون الشوفان، وأربع وسائد منفصلة.')}</p>
    <dl class="nums"><div><dt>{t('Length', 'الطول')}</dt><dd>{t(f"{bn['d1'] - bn['d0']:.2f} m", f"{bn['d1'] - bn['d0']:.2f} م")}</dd></div>
    <div><dt>{t('Seat', 'ارتفاع المقعد')}</dt><dd>{t(f"{bn['seat']:.2f} m", f"{bn['seat']:.2f} م")}</dd></div>
    <div><dt>{t('To the island', 'إلى الجزيرة')}</dt><dd>{t('1.96 m', '1.96 م')}</dd></div></dl>
    <p class="small">{t('It sits between the two door swings; the walk from door 4 to door H bends gently in front of it.',
                        'تقع بين مساري فتح البابين، ويمرّ الطريق من الباب 4 إلى الباب H أمامها بانحناءة خفيفة.')}</p>
  </div>
</section>""")

    slides.append(f"""
<section class="wide">
  <div class="text narrow">
    <p class="label">{t('07 · Evening', '07 · المساء')}</p>
    <h2>{t('Three scenes, ten circuits, all warm.', 'ثلاثة مشاهد، وعشر دوائر إضاءة، وكلها دافئة.')}</h2>
    <p>{t('Cooking lights every task. Daytime lets the north windows work. Evening turns the room into the lantern: the glow over the '
          '2.35 tops, the strips under the wall cupboards, the lit glass cabinet, the picture light, the line under the island.',
          'مشهد الطبخ يضيء كل مهمة. مشهد النهار يترك النوافذ الشمالية تعمل. ومشهد المساء يحوّل الغرفة إلى فانوس: التوهّج فوق الخزائن عند 2.35، '
          'والإضاءة تحت الخزائن العلوية، وخزانة العرض الزجاجية المضاءة، وإضاءة اللوحة، والخط تحت الجزيرة.')}</p>
  </div>
  <div class="pair">{fig(img(shot('07-evening')), 'Evening, from the far end.', 'المساء، من الطرف البعيد.')}{fig(img(shot('08-detail')), 'Detail: the island slab over its line of light.', 'تفصيل: لوح الجزيرة فوق خط ضوئه.')}</div>
</section>""")

    photos = "".join(fig(img(shot(v), 1100, 84), en, ar) for v, en, ar in GALLERY)
    slides.append(f"""
<section class="wide">
  <div class="text narrow">
    <p class="label">{t('08 · As a photograph', '08 · كأنها صورة حقيقية')}</p>
    <h2>{t('The same kitchen, every view, photo-real.', 'المطبخ نفسه، من كل زاوية، بصورة واقعية.')}</h2>
    <p>{t('Every render was turned into a photograph by an AI image model (Google Gemini), told to keep the camera, the shapes and the colours. '
          'Its colours were then matched back to the renders, so the taupe, the cream, the stone and the bronze are the design’s own.',
          'حوّلنا كل صورة ثلاثية الأبعاد إلى صورة فوتوغرافية بنموذج ذكاء اصطناعي للصور (Google Gemini)، مع الطلب أن يُبقي زاوية الكاميرا والأشكال والألوان كما هي. '
          'ثم أعدنا ألوانها إلى ألوان الصور الأصلية، فلون التوب والكريمي والحجر والبرونز هي ألوان التصميم نفسه.')}</p>
    <p class="small">{t('The sizes and positions follow the renders and drawings, which stay the reference; small details such as a reflection may differ.',
                        'المقاسات والمواقع تتبع الصور الأصلية والمخططات، وهي المرجع؛ وقد تختلف تفاصيل صغيرة كانعكاس هنا أو هناك.')}</p>
  </div>
  <div class="grid3">{photos}</div>
</section>""")

    slides.append(f"""
<section class="wide">
  <div class="text narrow">
    <p class="label">{t('09 · Plan', '09 · المخطط')}</p>
    <h2>{t('Everything measured, nothing in the way.', 'كل شيء مُقاس، ولا شيء يعترض الطريق.')}</h2>
  </div>
  {fig(img(DESIGN / 'plan.png', 2400, 88, trim=True), 'Plan 1:25. Walkways, triangle, door swings, the path from door 4 to door H, landings and the checker results.',
       'المخطط بمقياس 1:25. الممرات، ومثلث العمل، ومسارات فتح الأبواب، والطريق من الباب 4 إلى الباب H، ومساحات الوضع، ونتائج الفحص.', 'sheet')}
</section>""")

    elev = "".join(fig(img(DESIGN / 'drawings' / f'elevation-{i}.png', 1600, 86, trim=True), en, ar, 'sheet') for i, en, ar in
                   ((1, "Window wall", "حائط النافذة"), (2, "Hall wall + end wall", "حائط الصالة والحائط الطرفي"),
                    (3, "South wall + corner unit", "الحائط الجنوبي والخزانة الركنية"), (4, "Island", "الجزيرة")))
    slides.append(f"""
<section class="wide">
  <div class="text narrow"><p class="label">{t('10 · Elevations', '10 · الواجهات')}</p><h2>{t('Every wall, one 2.35 line.', 'كل الجدران، وخط واحد عند 2.35.')}</h2>
  <p class="small">{t('Full dimensions in <code>elevations.pdf</code>.', 'الأبعاد الكاملة في <code>elevations.pdf</code>.')}</p></div>
  <div class="grid4">{elev}</div>
</section>""")

    slides.append(f"""
<section class="wide">
  <div class="text narrow"><p class="label">{t('11 · Materials', '11 · الخامات')}</p><h2>{t('Fewer, quieter materials.', 'خامات أقل، وأهدأ.')}</h2>
  <p>{t('Two cabinet colours, one stone, two tiles, one metal, and your bench in walnut and velvet. Nothing cold grey, chrome, black or pure white.',
        'لونان للخزائن، وحجر واحد، وبلاطتان، ومعدن واحد، وكنبتك من الجوز والمخمل. لا رمادي بارد، ولا كروم، ولا أسود، ولا أبيض ناصع.')}</p></div>
  {fig(img(DESIGN / 'materials-board.png', 2400, 88, trim=True), "Materials board. Confirm every finish with a sample in the kitchen's own north light.",
       'لوحة الخامات. اعتمد كل تشطيب بعيّنة حقيقية تحت ضوء المطبخ الشمالي نفسه.', 'sheet')}
</section>""")

    slides.append(f"""
<section class="wide">
  <div class="text narrow"><p class="label">{t('12 · Tiles and light', '12 · البلاط والإضاءة')}</p>
  <h2>{t('Joints on the axes, light on ten circuits.', 'فواصل البلاط على المحاور، والإضاءة على عشر دوائر.')}</h2></div>
  <div class="pair">{fig(img(DESIGN / 'tile-layout.png', 1800, 86, trim=True), 'Tile layout: the floor joint on the window axis, Tile 1 book-matched on the gas axis.',
                         'توزيع البلاط: فاصل الأرضية على محور النافذة، وعروق Tile 1 متناظرة كصفحتي كتاب على محور الغاز.', 'sheet')}
  {fig(img(DESIGN / 'drawings' / 'lighting-plan.png', 1800, 86, trim=True), 'Lighting plan: ten dimmable circuits, three scenes.',
       'مخطط الإضاءة: عشر دوائر قابلة للتعتيم، وثلاثة مشاهد.', 'sheet')}</div>
</section>""")

    rules = [c for c in CHK["checks"] if c["group"].startswith("Rule")]
    missing = [c["rule"] for c in rules if c["rule"] not in RULES_AR]
    if missing:
        print("no Arabic name yet (shown in English):", missing)
    rows = "".join(
        f"<tr><td>{t(E(c['group']), E(c['group'].replace('Rule', 'القاعدة')))}</td>"
        f"<td>{t(E(c['rule']), E(RULES_AR.get(c['rule'], c['rule'])))}</td>"
        f"<td class='m' dir='ltr'>{E(c['measured'])}</td>"
        f"<td class='st {c['status'].lower()}'>{t(c['status'], STATUS_AR.get(c['status'], c['status']))}</td></tr>"
        for c in rules)
    slides.append(f"""
<section class="wide">
  <div class="text narrow"><p class="label">{t('13 · The hard rules', '13 · القواعد الملزمة')}</p>
  <h2>{t(score_en(), score_ar())}</h2>
  <p>{t(f"A script reads the model itself and measures every rule. The hard-rule checks are below; all {len(CHK['checks'])} are in <code>compliance-report.md</code>.",
        f"برنامج يقرأ النموذج نفسه ويقيس كل قاعدة. فحوص القواعد الملزمة أدناه، والفحوص الـ {len(CHK['checks'])} كلها في <code>compliance-report.md</code>.")}</p></div>
  <div class="tablewrap"><table><thead><tr><th>{t('Rule', 'القاعدة')}</th><th>{t('Check', 'الفحص')}</th><th>{t('Measured', 'القيمة المقاسة')}</th><th></th></tr></thead>
  <tbody>{rows}</tbody></table></div>
</section>""")

    slides.append(f"""
<section class="wide end">
  <div class="text narrow">
    <p class="label">{t('14 · What we still need from you', '14 · ما نحتاجه منك بعد')}</p>
    <h2>{t('Six things to confirm on site.', 'ستة أمور للتأكيد في الموقع.')}</h2>
    <ol>
      <li>{t('<b>The gas point</b> along the window wall (drawn at d 1.80). The hob, hood and shelves move with it, and the wall cupboard beside the hood is made to fit.',
             '<b>نقطة الغاز</b> على حائط النافذة (مرسومة عند d 1.80). الموقد والشفّاط والرفوف تتحرك معها، والخزانة العلوية بجانب الشفّاط تُفصَّل على المقاس.')}</li>
      <li>{t("<b>The duct hole's</b> diameter and exact position (drawn Ø 125 at 2.50).",
             '<b>فتحة التهوية</b>: قطرها وموضعها الدقيق (مرسومة Ø 125 على ارتفاع 2.50).')}</li>
      <li>{t('<b>The water heater</b> model and size (drawn up to 60 L) and the pipe chase on the hall wall (read from the video at about 3.3-3.5 m).',
             '<b>سخان الماء</b>: موديله وحجمه (مرسوم حتى 60 لتراً)، ومجرى الأنابيب في حائط الصالة (قرأناه من الفيديو عند نحو 3.3-3.5 م).')}</li>
      <li>{t("<b>The two fridges'</b> models: the housing is drawn around 70 × 72 × 175 and 75 × 75 × 185.",
             f"<b>موديلا الثلاجتين</b>: الإطار مرسوم حول {ltr('70 × 72 × 175')} و{ltr('75 × 75 × 185')}.")}</li>
      <li>{t("<b>Tile 1's</b> size (drawn 60 × 120) and whether the supplier can book-match it.",
             f"<b>مقاس Tile 1</b> (مرسوم {ltr('60 × 120')})، وهل يستطيع المورّد ترتيب عروقه متناظرة.")}</li>
      <li>{t('<b>The bench at 1W</b>: that its place on your plan matches the drawn centre, and where you want the light keypads.',
             '<b>الكنبة عند 1W</b>: أن يطابق موضعها في مخططك المركزَ المرسوم، وأين تريد مفاتيح الإضاءة.')}</li>
    </ol>
    <dl class="nums files"><div><dt>{t('Walk through it', 'تجوّل فيه')}</dt><dd><a href="viewer.html" data-keep-lang>viewer.html</a></dd></div>
    <div><dt>{t('Drawings', 'المخططات')}</dt><dd>plan.pdf · elevations.pdf</dd></div>
    <div><dt>{t('Every check', 'كل الفحوص')}</dt><dd>compliance-report.md</dd></div><div><dt>{t('For the joiner', 'للنجّار')}</dt><dd>cabinet-schedule.md</dd></div></dl>
    <p class="small">{t('Open <code>viewer.html</code> to walk through the kitchen yourself: Orbit or Walk, Cooking / Daytime / Evening, shell on or off. All files are listed in <code>README.md</code>.',
                        'افتح <code>viewer.html</code> لتتجوّل في المطبخ بنفسك: دوران أو مشي، ومشهد الطبخ أو النهار أو المساء، والهيكل ظاهر أو مخفي. كل الملفات مذكورة في <code>README.md</code>.')}</p>
  </div>
</section>""")

    F = TOOLS / "fonts"
    fonts = font(F / "InstrumentSerif-Regular.ttf", "Instrument Serif") + font(F / "InstrumentSans.ttf", "Instrument Sans") + \
        font(F / "IBMPlexMono-Regular.ttf", "IBM Plex Mono") + arabic_fonts()
    page = HTML.replace("{fonts}", fonts).replace("{css}", CSS).replace("{slides}", "\n".join(slides))
    out = DESIGN / "presentation.html"
    out.write_text(page, encoding="utf-8")
    print("wrote", out, f"{len(page) / 1e6:.1f} MB")


CSS = r"""
:root{--paper:#F6F1EA;--raised:#FBF8F3;--ink:#2E2620;--muted:#6B5E52;--hair:#D6CBBD;--taupe:#8A715C;--cream:#E6D7C1;--stone:#EAE2D5;--bronze:#9C7A4F}
*{box-sizing:border-box}html{scroll-snap-type:y proximity;scroll-behavior:smooth}
body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.6 'Instrument Sans','Segoe UI',system-ui,sans-serif;-webkit-font-smoothing:antialiased}
section{min-height:100vh;scroll-snap-align:start;padding:64px clamp(16px,5vw,80px);display:flex;flex-direction:column;justify-content:center;gap:32px;border-top:1px solid var(--hair)}
h1,h2{font-family:'Instrument Serif',Georgia,serif;font-weight:400;letter-spacing:-.01em;margin:0}
h1{font-size:clamp(56px,9vw,128px);line-height:.92}
h2{font-size:clamp(30px,3.6vw,48px);line-height:1.05;margin-bottom:16px}
p{margin:0 0 14px;max-width:62ch}
.label{font:600 11px/16px 'Instrument Sans',sans-serif;letter-spacing:1.2px;text-transform:uppercase;color:var(--muted);margin-bottom:12px}
.mono,code{font-family:'IBM Plex Mono',Consolas,monospace;font-size:13px}
.small{font-size:14px;color:var(--muted)}
figure{margin:0}figure img{display:block;width:100%;height:auto;border-radius:6px;background:var(--stone)}
figcaption{font-size:13px;color:var(--muted);margin-top:8px;max-width:80ch}
.cover{position:relative;background-size:cover;background-position:center;color:var(--paper);justify-content:flex-end;border:0}
.cover .veil{position:absolute;inset:0;background:linear-gradient(180deg,rgba(30,24,20,0) 35%,rgba(30,24,20,.72) 100%)}
.cover-text{position:relative;max-width:900px}.cover .label,.cover .mono{color:rgba(246,241,234,.85)}
.lede{font-size:clamp(18px,1.6vw,22px);max-width:40ch;margin-top:16px}
.split{display:grid;grid-template-columns:minmax(280px,5fr) 7fr;align-items:center;gap:clamp(24px,4vw,64px)}
.split.rev{grid-template-columns:7fr minmax(280px,5fr)}
.stat{border-top:1px solid var(--hair);padding-top:16px;margin-top:24px}.stat b{font:400 56px/1 'Instrument Serif',serif;display:block;color:var(--bronze)}
.stat span span{display:inline}.stat>span{display:block;font-size:13px;color:var(--muted)}
.nums{display:flex;gap:32px;flex-wrap:wrap;border-top:1px solid var(--hair);padding-top:16px;margin:24px 0 0}
.nums dt{font:600 11px/16px 'Instrument Sans',sans-serif;letter-spacing:1.2px;text-transform:uppercase;color:var(--muted)}
.nums dd{margin:2px 0 0;font:400 24px/1.2 'Instrument Serif',serif}
.narrow{max-width:900px}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:32px}
.grid4{display:grid;grid-template-columns:1fr 1fr;gap:24px}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}.grid3 figcaption{margin-top:6px}
@media (max-width:1100px){.grid3{grid-template-columns:1fr 1fr}}
.sheet img{border:1px solid var(--hair);border-radius:0;width:auto;max-width:100%;max-height:calc(100vh - 260px);margin:0 auto;background:#fff}
.grid4 .sheet img{max-height:calc((100vh - 300px) / 2)}.pair .sheet img{max-height:calc(100vh - 300px)}
.sheet figcaption{text-align:center;margin-inline:auto}
.files{margin-top:32px}.files dd{font:13px 'IBM Plex Mono',monospace}.files a{color:var(--ink);text-underline-offset:3px}
td:first-child{white-space:nowrap}
.tablewrap{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:14px}
th{text-align:start;font:600 11px/16px 'Instrument Sans',sans-serif;letter-spacing:1.2px;text-transform:uppercase;color:var(--muted);border-bottom:1px solid var(--ink);padding:8px}
td{border-bottom:1px solid var(--hair);padding:8px;vertical-align:top}td.m{font-family:'IBM Plex Mono',monospace;font-size:12px;color:var(--muted)}
td.st{font:600 12px 'IBM Plex Mono',monospace;white-space:nowrap}td.pass{color:#4F6B3C}td.note{color:var(--bronze)}td.fail{color:#A2412C}
ol{padding-inline-start:22px;max-width:70ch}li{margin-bottom:10px}
.end{background:var(--raised)}
nav{position:fixed;inset-inline-end:16px;top:50%;transform:translateY(-50%);display:flex;flex-direction:column;gap:8px;z-index:3}
nav a{width:8px;height:8px;border-radius:50%;background:var(--hair);display:block}nav a.on{background:var(--bronze)}

/* language switch */
#lang{position:fixed;top:16px;inset-inline-end:16px;z-index:4;display:flex;gap:2px;padding:3px;border-radius:999px;
background:rgba(251,248,243,.84);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border:1px solid rgba(156,122,79,.45);
box-shadow:0 4px 18px rgba(30,24,20,.12)}
#lang button{border:0;background:transparent;color:var(--ink);cursor:pointer;border-radius:999px;padding:8px 14px;min-height:36px;
font:600 13px/1 'Instrument Sans','IBM Plex Sans Arabic','Segoe UI',sans-serif;transition:background .15s,color .15s}
#lang button[data-set=ar]{font-family:'IBM Plex Sans Arabic','Segoe UI',Tahoma,sans-serif;font-size:14px}
#lang button:hover{background:rgba(46,38,32,.07)}#lang button.on{background:var(--ink);color:var(--paper)}
#lang button:focus-visible{outline:2px solid var(--bronze);outline-offset:2px}

/* one language at a time */
html[lang=en] [data-l=ar],html[lang=ar] [data-l=en]{display:none!important}

/* Arabic typography: IBM Plex Sans Arabic for text, Markazi Text for headings; Latin names and numbers fall back to the English fonts */
html[lang=ar] body{font-family:'IBM Plex Sans Arabic','Instrument Sans','Segoe UI',Tahoma,sans-serif;font-size:17px;line-height:1.85}
html[lang=ar] h1,html[lang=ar] h2,html[lang=ar] .stat b,html[lang=ar] .nums dd{font-family:'Markazi Text','Instrument Serif',Georgia,serif;letter-spacing:0}
html[lang=ar] h1{font-weight:500;font-size:clamp(60px,8.4vw,120px);line-height:1.1}
html[lang=ar] h2{font-weight:500;font-size:clamp(32px,3.7vw,50px);line-height:1.3}
html[lang=ar] .nums dd{font-size:23px;line-height:1.4}
html[lang=ar] .label,html[lang=ar] .nums dt,html[lang=ar] th{font-family:'IBM Plex Sans Arabic','Instrument Sans',sans-serif;letter-spacing:0;text-transform:none;font-size:13px;line-height:20px}
html[lang=ar] .lede{font-size:clamp(19px,1.7vw,23px);max-width:36ch;line-height:1.75}
html[lang=ar] p{max-width:60ch}
html[lang=ar] figcaption,html[lang=ar] .stat>span,html[lang=ar] .small{font-size:14px;line-height:1.75}
html[lang=ar] table{font-size:14.5px}html[lang=ar] td.m{text-align:right}
html[lang=ar] td.st{font-family:'IBM Plex Sans Arabic','Instrument Sans',sans-serif;font-size:13px}
html[lang=ar] .cover .mono{font-family:'IBM Plex Sans Arabic','Instrument Sans',sans-serif;font-size:14px}

@media (max-width:860px){.split,.split.rev,.pair,.grid4,.grid3{grid-template-columns:1fr}.split.rev figure{order:2}nav{display:none}.sheet img,.grid4 .sheet img,.pair .sheet img{max-height:none;width:100%}section{min-height:auto;padding:48px 16px}.cover{min-height:100vh}
#lang{top:12px;inset-inline-end:12px}#lang button{padding:8px 12px}}
@media print{section{page-break-after:always;min-height:auto}nav,#lang{display:none}}
"""

HTML = """<!doctype html>
<html lang="en" dir="ltr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>North Lantern · Kitchen presentation</title>
<script>(function(){var l=null;try{l=new URLSearchParams(location.search).get('lang')}catch(e){}
if(l!=='ar'&&l!=='en'){try{l=localStorage.getItem('kd-lang')}catch(e){}}
if(l==='ar'){document.documentElement.lang='ar';document.documentElement.dir='rtl'}})();</script>
<style>{fonts}{css}</style></head>
<body>
<div id="lang" role="group" aria-label="Language / اللغة"><button type="button" data-set="en" lang="en">English</button><button type="button" data-set="ar" lang="ar">العربية</button></div>
{slides}
<nav aria-label="Slides"></nav>
<script>
const S=[...document.querySelectorAll('section')],N=document.querySelector('nav');
S.forEach((s,i)=>{s.id='s'+i;const a=document.createElement('a');a.href='#s'+i;a.setAttribute('aria-label','Slide '+(i+1));N.appendChild(a)});
const A=[...N.children];
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){A.forEach(a=>a.classList.remove('on'));A[S.indexOf(e.target)].classList.add('on')}}),{threshold:.5});S.forEach(s=>io.observe(s));
addEventListener('keydown',e=>{if(e.target.closest&&e.target.closest('#lang'))return;const i=S.findIndex(s=>Math.abs(s.getBoundingClientRect().top)<innerHeight/2);
if(['ArrowDown','PageDown',' '].includes(e.key)){e.preventDefault();(S[i+1]||S[i]).scrollIntoView()}
if(['ArrowUp','PageUp'].includes(e.key)){e.preventDefault();(S[i-1]||S[i]).scrollIntoView()}});
const TITLE={en:'North Lantern · Kitchen presentation',ar:'فانوس الشمال · عرض المطبخ'};
function setLang(l,save){
  const h=document.documentElement;h.lang=l;h.dir=l==='ar'?'rtl':'ltr';document.title=TITLE[l];
  document.querySelectorAll('#lang button').forEach(b=>{const on=b.dataset.set===l;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on)});
  document.querySelectorAll('img[data-alt-ar]').forEach(i=>{if(!i.dataset.altEn)i.dataset.altEn=i.alt;i.alt=l==='ar'?i.dataset.altAr:i.dataset.altEn});
  document.querySelectorAll('a[data-keep-lang]').forEach(a=>{a.href=a.getAttribute('href').split('?')[0]+'?lang='+l});
  A.forEach((a,i)=>a.setAttribute('aria-label',(l==='ar'?'الشريحة ':'Slide ')+(i+1)));
  if(save){try{localStorage.setItem('kd-lang',l)}catch(e){}}
}
document.querySelectorAll('#lang button').forEach(b=>b.addEventListener('click',()=>{
  const cur=S.findIndex(s=>s.getBoundingClientRect().bottom>innerHeight*0.4);setLang(b.dataset.set,true);
  if(cur>0)S[cur].scrollIntoView({behavior:'instant'})}));
setLang(document.documentElement.lang==='ar'?'ar':'en',false);
</script>
</body></html>
"""

if __name__ == "__main__":
    build()
