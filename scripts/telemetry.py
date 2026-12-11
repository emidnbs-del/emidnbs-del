"""Zeichnet den Contribution-Graph als IoT-Mesh mit Live-Telemetrie.

In der Action:  GH_TOKEN=... GH_USER=... python scripts/telemetry.py
Vorschau ohne Netz:  python scripts/telemetry.py --demo
"""
import json, os, sys, random, datetime, math, urllib.request
sys.path.insert(0, os.path.dirname(__file__))
from common import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "mesh.svg")

QUERY = """query($login:String!){user(login:$login){createdAt
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
 repositories(first:100,ownerAffiliations:OWNER,isFork:false){nodes{languages(first:6){edges{size node{name color}}}}}}}"""

def fetch(user, token):
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": user}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(req))["data"]["user"]
    weeks = [[x["contributionCount"] for x in w["contributionDays"]] for w in d["contributionsCollection"]["contributionCalendar"]["weeks"]]
    days = [(x["date"], x["contributionCount"]) for w in d["contributionsCollection"]["contributionCalendar"]["weeks"] for x in w["contributionDays"]]
    langs = {}
    for r in d["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]; langs[n] = langs.get(n, 0) + e["size"]
    return weeks, days, d["createdAt"][:10], d["contributionsCollection"]["contributionCalendar"]["totalContributions"], langs

def demo():
    random.seed(42)
    weeks, days = [], []
    start = datetime.date.today() - datetime.timedelta(days=370)
    for w in range(53):
        col = []
        for d in range(7):
            base = 0.5 + 0.5*math.sin(w/6)
            c = max(0, int(random.gauss(base*4, 2.5))) if random.random() < 0.72 else 0
            col.append(c); days.append(((start+datetime.timedelta(days=w*7+d)).isoformat(), c))
        weeks.append(col)
    return weeks, days, "2021-03-14", sum(c for _, c in days), {"Python": 50, "Dart": 30, "TypeScript": 20, "Dockerfile": 6}

def streak(days):
    cur = 0
    for _, c in reversed(days):
        if c > 0: cur += 1
        elif cur == 0: continue  # heute evtl. noch leer
        else: break
    return cur

def render(weeks, days, created, total, langs):
    W, H = 1200, 400
    x0, y0, s = 62, 150, 20.6
    mx = max([c for w in weeks for c in w] + [1])
    def lvl(c): return 0 if c == 0 else min(4, 1 + int(3*c/mx))
    cols = ["#16222b", "#0e4f4c", "#16807b", "#25b0a9", "#3fd0c9"]
    o = []
    # Kopf
    up = (datetime.date.today() - datetime.date.fromisoformat(created)).days
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:3]
    stats = [("UPTIME", f"{up:,} Tage".replace(",", "."), A), ("PAKETE / 365 T", f"{total:,}".replace(",", "."), C),
             ("STREAK", f"{streak(days)} Tage", G), ("PEAK", f"{mx} / Tag", P),
             ("KANÄLE", " · ".join(k for k, _ in top) or "–", V)]
    o.append(f'<text x="{x0}" y="46" font-size="20" font-weight="700" fill="{V}">Mein Netzwerk der letzten 365 Tage</text>')
    o.append(f'<text x="{x0}" y="68" font-size="12" fill="{M}">jeder Knoten ist ein Tag · jeder Commit ein Datenpaket · aktualisiert jede Nacht</text>')
    o.append(f'<circle cx="{W-74}" cy="42" r="5" fill="{G}"><animate attributeName="opacity" values="1;.2;1" dur="1s" repeatCount="indefinite"/></circle><text x="{W-84}" y="46" text-anchor="end" font-size="12" fill="{G}">LIVE</text>')
    sx = x0
    for i, (k, v, c) in enumerate(stats):
        w = 290 if k == "KANÄLE" else 190
        o.append(f'<rect x="{sx}" y="84" width="{w}" height="48" rx="8" fill="#101a22" stroke="{c}" stroke-opacity=".35"/>'
                 f'<text x="{sx+12}" y="102" font-size="10" fill="{M}" letter-spacing="1">{k}</text>'
                 f'<text x="{sx+12}" y="123" font-size="16" font-weight="700" fill="{c}">{esc(v)}</text>')
        sx += w + 14
    # Links zwischen aktiven Nachbarn
    links = []
    for wi, w in enumerate(weeks):
        for di, c in enumerate(w):
            if not c: continue
            if wi+1 < len(weeks) and di < len(weeks[wi+1]) and weeks[wi+1][di]: links.append((wi, di, wi+1, di))
            if di+1 < len(w) and w[di+1]: links.append((wi, di, wi, di+1))
    P0 = lambda wi, di: (x0 + wi*s, y0 + 18 + di*s)
    o.append('<g stroke="#1f3a44" stroke-width="1.3">' + "".join(
        f'<line x1="{P0(a,b)[0]:.1f}" y1="{P0(a,b)[1]:.1f}" x2="{P0(c,d)[0]:.1f}" y2="{P0(c,d)[1]:.1f}"/>' for a, b, c, d in links) + '</g>')
    # Pakete laufen über die Zeilen
    random.seed(1)
    for di in range(7):
        pts = [P0(wi, di) for wi in range(len(weeks)) if di < len(weeks[wi])]
        path = "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in pts)
        dur = random.uniform(7, 12)
        o.append(f'<circle r="3" fill="{A}" filter="url(#glow)"><animateMotion dur="{dur:.1f}s" begin="{random.uniform(0,5):.1f}s" repeatCount="indefinite" path="{path}"/></circle>')
    # Knoten
    for wi, w in enumerate(weeks):
        for di, c in enumerate(w):
            x, y = P0(wi, di); L = lvl(c); r = 3 + L*1.6
            anim = ""
            if L == 4:
                anim = f'<animate attributeName="opacity" values="1;.55;1" dur="{1.5+ (wi%5)*.3:.1f}s" repeatCount="indefinite"/>'
            f = ' filter="url(#glow)"' if L >= 3 else ""
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{cols[L]}"{f}>{anim}</circle>')
    # heute
    x, y = P0(len(weeks)-1, len(weeks[-1])-1)
    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="none" stroke="{A}"><animate attributeName="r" values="6;18" dur="1.6s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0" dur="1.6s" repeatCount="indefinite"/></circle>')
    o.append(f'<text x="{x:.0f}" y="{y+30:.0f}" text-anchor="end" font-size="11" fill="{A}">heute ↑</text>')
    # Legende
    lx = x0; ly = H - 22
    o.append(f'<text x="{lx}" y="{ly}" font-size="11" fill="{M}">weniger</text>')
    for i, c in enumerate(cols):
        o.append(f'<circle cx="{lx+70+i*18}" cy="{ly-4}" r="{3+i*1.6:.1f}" fill="{c}"/>')
    o.append(f'<text x="{lx+70+5*18+4}" y="{ly}" font-size="11" fill="{M}">mehr</text>')
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%d.%m.%Y %H:%M UTC")
    o.append(f'<text x="{W-62}" y="{ly}" text-anchor="end" font-size="11" fill="{M}">letzter Sync: {stamp}</text>')
    return frame(W, H, "".join(o))

if __name__ == "__main__":
    data = demo() if "--demo" in sys.argv else fetch(os.environ["GH_USER"], os.environ["GH_TOKEN"])
    with open(OUT, "w") as f:
        f.write(render(*data))
    print("mesh.svg geschrieben")
