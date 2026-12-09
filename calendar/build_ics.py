#!/usr/bin/env python3
"""Build fetra.ics (iPhone subscription calendar) from the app's to-dos.
Usage: build_ics.py todos.json out.ics
todos.json = {"todos/<id>": {...}} (the app's to-do documents).
Picks the open wheat, potato and clover programme steps (sprays, fertiliser, irrigation)
dated today or later. Each event gets an alert 3 days before (9 AM) and on the day (8 AM)."""
import json, sys, re, os, datetime as dt, hashlib

SRC = {"wheatfert", "potfert", "clovfert", "potbio", "compost", "clovahmed"}
KEEP = re.compile(r"pile|irrigat|water|spray|nova|fertil|dose|compost|buy|cut \d|stand|seed", re.I)
BASE = "https://tamelasar-sketch.github.io/Fetra"
EVENTS = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "events.json")
DOT = {"high": "🔴", "med": "🟠", "low": "🟢"}
CROP = {"wheatfert": "Wheat", "potfert": "Potato", "potbio": "Potato", "clovfert": "Clover", "clovahmed": "Clover"}

def esc(s): return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")
def fold(line):
    b = line.encode("utf-8"); out = []
    while len(b) > 74:
        cut = 74
        while (b[cut] & 0xC0) == 0x80: cut -= 1
        out.append(b[:cut].decode()); b = b" " + b[cut:]
    out.append(b.decode()); return "\r\n".join(out)
def d(s): return dt.date.fromisoformat(s)

def events(todos, today):
    ev = []
    for k, t in todos.items():
        i = k.split("/", 1)[1]
        if t.get("done") or t.get("src") not in SRC or not t.get("due"): continue
        if re.search(r"confirm", t["title"], re.I) or (not KEEP.search(t["title"]) and t.get("kind") != "Buy"): continue
        if t.get("kind") == "Buy" and d(t["due"]) < today: continue
        if i == "clovfert-qrest":   # expand "every 15 days" into single sprays
            for n, day in enumerate(["2027-02-01","2027-02-16","2027-03-03","2027-03-18","2027-04-02","2027-04-17","2027-05-02","2027-05-17"], 5):
                ev.append(dict(uid=f"clovfert-q{n}", start=day, days=1, pri="low",
                    title=f"Clover Nova Q spray {n}: 3.3 L a feddan in 200 L water (6.3 L for 1.9 fd)",
                    note="Royal Green clover programme, every 15 days. If it falls in the week before a cut, spray just after the cut.",
                    ar=f"البرسيم رشة نوفاكيو {n}: 3.3 لتر للفدان على 200 لتر مية (6.3 لتر للـ1.9 فدان)"))
            continue
        if d(t["due"]) < today: continue
        days = 2 if re.search(r"towers side .* building side", t["title"]) else 1
        ev.append(dict(uid=i, start=t["due"], days=days, pri=t.get("pri", "med"), title=t["title"],
                       note=t.get("note", ""), ar=t.get("ar", "")))
    return ev

def extra():
    """Windows that T asked for (4 Dec) on top of the to-dos."""
    return [
        dict(uid="win-wheat-water1", start="2026-12-24", days=5, pri="high",
             title="Wheat first-water window (day 21–25), tiny Hag Ahmed plot: irrigate by Mon 28 Dec at the latest",
             note="Planted 3 Dec. T: first water 21–25 days at the most. Nova Plus 6 L + 14 kg nitrate go with it.", ar="القمح: أول رية بين يوم 21 و25 (24–28 ديسمبر)، مش بعد 28"),
        dict(uid="win-pot-water1-towers", start="2026-12-26", days=6, pri="high",
             title="Potato first-watering window, towers side (day 25–30): 26–31 Dec",
             note="Planted Tue 1 Dec. T: first watering 25–30 days after planting. Fertiliser plan: 31 Dec.", ar="البطاطس ناحية الأبراج: أول رية بين 26 و31 ديسمبر"),
        dict(uid="win-pot-water1-building", start="2026-12-27", days=6, pri="high",
             title="Potato first-watering window, building side incl. organic trial (day 25–30): 27 Dec–1 Jan",
             note="Planted Wed 2 Dec. Organic trial: water only, no chemical. Fertiliser plan on the conventional part: 1 Jan.", ar="البطاطس ناحية المبنى: أول رية بين 27 ديسمبر و1 يناير"),
    ]

def build(todos, today, arabic=False, name="Fetra"):
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Fetra//Farm calendar//EN", "CALSCALE:GREGORIAN",
         "METHOD:PUBLISH", "X-WR-CALNAME:" + name, "X-WR-TIMEZONE:Africa/Cairo", "X-APPLE-CALENDAR-COLOR:#2E7D32",
         "X-WR-CALDESC:" + ("شغل مزرعة فطرة: رش وتسميد وري وكمبوست" if arabic else "Fetra farm: sprays\\, fertiliser and irrigation (wheat\\, potato\\, clover)"),
         "REFRESH-INTERVAL;VALUE=DURATION:PT6H", "X-PUBLISHED-TTL:PT6H"]
    evs = sorted(events(todos, today) + extra(), key=lambda e: e["start"])
    for e in evs:
        s = d(e["start"]); end = s + dt.timedelta(days=e["days"])
        AD = ["الاتنين","التلات","الأربع","الخميس","الجمعة","السبت","الحد"]; AM = ["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"]
        e["when_ar"] = f"{AD[s.weekday()]} {s.day} {AM[s.month-1]} {s.year}" + (f" لحد {(end - dt.timedelta(days=1)).day} {AM[(end - dt.timedelta(days=1)).month-1]}" if e["days"] > 1 else "")
        e["when"] = f"{s:%a %d %b %Y}" + (f" – {end - dt.timedelta(days=1):%a %d %b}" if e["days"] > 1 else "")
        url = f"{BASE}/cal/{e['uid']}.html"
        e["desc"] = f"{e['ar']}\n\n{e['note']}\n\nProgramme page + highlighted step · صفحة البرنامج والخطوة متعلّمة:\n{url}".strip()
        head = e["ar"] if arabic and e.get("ar") else e["title"]
        title = f'{DOT.get(e["pri"], "🟠")} {head}'
        if arabic: url = f"{BASE}/cal/ar/{e['uid']}.html"
        desc = (f"{e['ar']}\n\nصفحة البرنامج والخطوة متعلّمة بالأصفر:\n{url}" if arabic else e["desc"])
        L += ["BEGIN:VEVENT", f'UID:fetra-{e["uid"]}@fetra.farm', f"DTSTAMP:{stamp}",
              f"DTSTART;VALUE=DATE:{s:%Y%m%d}", f"DTEND;VALUE=DATE:{end:%Y%m%d}",
              "SUMMARY:" + esc(title), "DESCRIPTION:" + esc(desc), "URL:" + url, "TRANSP:TRANSPARENT",
              "BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:" + esc(("بعد 3 أيام: " if arabic else "In 3 days: ") + head), "TRIGGER:-P2DT15H", "END:VALARM",
              "BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:" + esc(("النهارده: " if arabic else "Today: ") + head), "TRIGGER:PT8H", "END:VALARM",
              "END:VEVENT"]
    L.append("END:VCALENDAR")
    json.dump(evs, open(EVENTS, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    return "\r\n".join(fold(x) for x in L) + "\r\n"

if __name__ == "__main__":
    todos = json.load(open(sys.argv[1], encoding="utf-8"))
    today = dt.date.fromisoformat(sys.argv[3]) if len(sys.argv) > 3 else dt.date.today()
    # T, 5 Dec: every feed in Arabic only. fetra.ics keeps its link (T's phone) with the same Arabic content.
    open(sys.argv[2], "w", encoding="utf-8", newline="").write(build(todos, today, True, "فطرة"))
    # Arabic-first copy for the farm team (Baligh): same events, Arabic titles, separate link
    open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[2])), "fetra-farm-ar.ics"), "w", encoding="utf-8", newline="").write(build(todos, today, True, "مزرعة فطرة"))
