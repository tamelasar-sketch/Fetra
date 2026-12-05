#!/usr/bin/env python3
"""Make one page per calendar step: English + Arabic step, notes, and a screen grab of the
Royal Green programme PDF with the step's lines highlighted. Output: cal/<uid>.html, cal/img/*.jpg
Usage: build_pages.py events.json   (events.json written by build_ics.py)"""
import json, os, re, subprocess, sys, html, tempfile
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import lookup
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D)
OUT = os.path.join(R, "cal"); IMG = os.path.join(OUT, "img"); os.makedirs(IMG, exist_ok=True)
DPI = 150; S = DPI / 72
NAME = {"wheat": ("Royal Green wheat programme (flood irrigation)", "برنامج رويال جرين لتسميد القمح بالري بالغمر"),
        "potato": ("Royal Green potato programme (flood irrigation)", "برنامج رويال جرين لتسميد البطاطس ري غمر"),
        "clover": ("Royal Green baladi clover programme (per feddan)", "برنامج رويال جرين لتسميد البرسيم البلدي للفدان")}
tmp = tempfile.mkdtemp(); lines = {}; pages = {}
for c in NAME:
    pdf = f"{D}/pdf/{c}.pdf"
    subprocess.run(["pdftoppm", "-r", str(DPI), "-png", pdf, f"{tmp}/{c}"], check=True)
    for n in (1, 2): pages[(c, n)] = Image.open(f"{tmp}/{c}-{n}.png").convert("RGB")
    bb = subprocess.run(["pdftotext", "-bbox-layout", pdf, "-"], capture_output=True, text=True).stdout
    for n, p in enumerate(re.split(r"<page ", bb)[1:], 1):
        lines[(c, n)] = [tuple(float(x) for x in m) for m in re.findall(r'<line xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">', p)]
    for n in (1, 2): pages[(c, n)].save(f"{IMG}/{c}-p{n}.jpg", quality=80)

def grab(uid, c, n, ranges):
    im = pages[(c, n)].copy(); ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    L = lines[(c, n)]; ys = []; xs = []
    for a, b in ranges:
        x0 = min(L[i][0] for i in range(a, b + 1)); x1 = max(L[i][2] for i in range(a, b + 1))
        y0 = min(L[i][1] for i in range(a, b + 1)); y1 = max(L[i][3] for i in range(a, b + 1))
        box = [(x0 - 8) * S, (y0 - 3) * S, (x1 + 8) * S, (y1 + 3) * S]
        d.rectangle(box, fill=(255, 220, 0, 90), outline=(220, 30, 30, 255), width=5); ys += [box[1], box[3]]; xs += [box[0], box[2]]
    im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    im.save(f"{IMG}/{uid}-page.jpg", quality=80)
    top = max(0, min(ys) - 90 * S); bot = min(im.height, max(ys) + 90 * S)
    im.crop((int(max(0, min(xs) - 40 * S)), int(top), int(min(im.width, max(xs) + 20 * S)), int(bot))).save(f"{IMG}/{uid}.jpg", quality=85)

CSS = """body{font:17px/1.5 -apple-system,system-ui,sans-serif;margin:0;padding:16px;background:#f6f7f4;color:#1d2a1d}
h1{font-size:1.25rem;margin:.2em 0}.ar{direction:rtl;text-align:right;font-size:1.1rem}.card{background:#fff;border-radius:14px;padding:14px;margin:12px 0;box-shadow:0 1px 3px #0002}
img{width:100%;border-radius:8px;border:1px solid #ccc}.muted{color:#667;font-size:.9rem}.date{font-weight:700;color:#2E7D32}"""
def page(e):
    u = e["uid"]; m = lookup(u); esc = html.escape
    grabhtml = ""
    if m:
        c, n, r = m; grab(u, c, n, r); en, ar = NAME[c]
        grabhtml = f"""<div class="card"><b>{esc(en)}</b> · page {n}<div class="ar">{ar} · صفحة {n}</div>
<p class="muted">The step to do now is highlighted in yellow. · الخطوة المطلوبة متعلّمة بالأصفر</p>
<img src="img/{u}.jpg" alt="programme step"><p><a href="img/{u}-page.jpg">Whole page · الصفحة كلها</a> · <a href="../calendar/pdf/{c}.pdf">PDF</a></p></div>"""
    note = esc(e.get("note", "")).replace("\n", "<br>")
    ar = esc(e.get("ar", ""))
    open(f"{OUT}/{u}.html", "w", encoding="utf-8").write(f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Fetra · {esc(e['title'][:60])}</title><style>{CSS}</style></head><body>
<div class="date">{esc(e['when'])}</div><h1>{esc(e['title'])}</h1>{f'<div class="ar card"><b>{ar}</b></div>' if ar else ''}
{grabhtml}<div class="card"><b>Notes</b><p>{note}</p></div><p class="muted">Fetra farm calendar · تقويم فطرة</p></body></html>""")
    # Arabic-only page for the farm team feed
    os.makedirs(f"{OUT}/ar", exist_ok=True)
    g = ""
    if m:
        g = f"""<div class="card"><b>{NAME[m[0]][1]} · صفحة {m[1]}</b><p class="muted">الخطوة المطلوبة متعلّمة بالأصفر</p>
<img src="../img/{u}.jpg" alt=""><p><a href="../img/{u}-page.jpg">الصفحة كلها</a> · <a href="../../calendar/pdf/{m[0]}.pdf">الملف الأصلي</a></p></div>"""
    open(f"{OUT}/ar/{u}.html", "w", encoding="utf-8").write(f"""<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>مزرعة فطرة</title><style>{CSS}body{{direction:rtl;text-align:right}}</style></head><body>
<div class="date">{esc(e.get('when_ar', ''))}</div><h1>{ar}</h1>{g}<p class="muted">تقويم مزرعة فطرة</p></body></html>""")
    return bool(m)

if __name__ == "__main__":
    ev = json.load(open(sys.argv[1], encoding="utf-8")); k = sum(page(e) for e in ev)
    print(len(ev), "pages,", k, "with a programme grab")
