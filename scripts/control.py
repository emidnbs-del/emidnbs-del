"""Verarbeitet einen Befehl aus einem Issue und zeichnet das virtuelle Gerät neu.

Aufruf in der Action:  python scripts/control.py "<issue-titel>" "<github-user>"
Ohne Argumente wird nur neu gezeichnet (z. B. für die Vorschau).
"""
import json, os, sys, datetime, math
sys.path.insert(0, os.path.dirname(__file__))
from common import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, "state", "device.json")
OUT = os.path.join(ROOT, "assets", "device.svg")

COLORS = {"rot": "#ff4d4f", "gruen": "#4ade80", "blau": "#3b82f6", "lila": "#a78bfa", "amber": "#f5a524", "aus": "#1b2630"}
DEFAULT = {"led": "amber", "fan": False, "count": 0, "log": []}

def load():
    try:
        with open(STATE) as f:
            return {**DEFAULT, **json.load(f)}
    except FileNotFoundError:
        return dict(DEFAULT)

def apply(state, title, user):
    """Titel-Format: cmd:led:blau | cmd:fan:an | cmd:fan:aus | cmd:ping"""
    parts = [p.strip().lower() for p in title.split(":")]
    if len(parts) < 2 or parts[0] != "cmd":
        return None, "Unbekanntes Format. Erwartet z. B. `cmd:led:blau`."
    cmd = parts[1]
    if cmd == "led" and len(parts) == 3 and parts[2] in COLORS:
        state["led"] = parts[2]; label = f"led → {parts[2]}"
    elif cmd == "fan" and len(parts) == 3 and parts[2] in ("an", "aus"):
        state["fan"] = parts[2] == "an"; label = f"fan → {parts[2]}"
    elif cmd == "ping":
        label = "ping → pong"
    else:
        return None, "Diesen Befehl kennt das Gerät nicht."
    state["count"] += 1
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%d.%m. %H:%M")
    state["log"] = ([{"user": user[:18], "cmd": label, "t": now}] + state["log"])[:6]
    return state, f"✅ Befehl `{label}` ausgeführt. Du bist Befehl Nr. {state['count']}. Schau aufs Profil!"

def render(state):
    col = COLORS.get(state["led"], A)
    on = state["led"] != "aus"
    W, H = 1200, 360
    o = []
    # --- Gerät links ---
    gx, gy = 70, 60
    o.append(f'<text x="{gx}" y="42" font-size="13" fill="{C}">Mein Gerät · online</text>')
    o.append(f'<rect x="{gx}" y="{gy}" width="460" height="260" rx="22" fill="#101a22" stroke="#2c3d4a" stroke-width="2"/>')
    o.append(f'<rect x="{gx+14}" y="{gy+14}" width="432" height="232" rx="14" fill="none" stroke="#1c2a34"/>')
    for i in range(4):
        o.append(f'<circle cx="{gx+30+(i%2)*400}" cy="{gy+30+(i//2)*200}" r="5" fill="#1c2a34" stroke="#2c3d4a"/>')
    # LED-Kuppel
    lx, ly = gx+130, gy+130
    o.append(f'<circle id="led-halo" cx="{lx}" cy="{ly}" r="95" fill="{col}" opacity="{.10 if on else 0}"><animate attributeName="r" values="80;100;80" dur="3s" repeatCount="indefinite"/></circle>')
    o.append(f'<circle cx="{lx}" cy="{ly}" r="62" fill="#0b1117" stroke="#2c3d4a" stroke-width="3"/>')
    o.append(f'<circle id="led-core" cx="{lx}" cy="{ly}" r="48" fill="{col}" {"filter=\"url(#glow)\"" if on else ""} opacity="{1 if on else .6}">' +
             ('<animate attributeName="opacity" values="1;.75;1" dur="2s" repeatCount="indefinite"/>' if on else '') + '</circle>')
    o.append(f'<ellipse cx="{lx-16}" cy="{ly-18}" rx="14" ry="9" fill="#fff" opacity=".25"/>')
    o.append(f'<text id="led-label" x="{lx}" y="{ly+90}" text-anchor="middle" font-size="12" fill="{M}">LED · {esc(state["led"])}</text>')
    # Lüfter
    fx, fy = gx+330, gy+100
    o.append(f'<circle cx="{fx}" cy="{fy}" r="52" fill="#0b1117" stroke="#2c3d4a" stroke-width="3"/>')
    blades = "".join(f'<path d="M0,0 C14,-10 30,-30 10,-44 C2,-30 -4,-14 0,0z" fill="{C if state["fan"] else "#2c3d4a"}" opacity=".9" transform="rotate({k*72})"/>' for k in range(5))
    spin = '<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur=".6s" repeatCount="indefinite" additive="sum"/>' if state["fan"] else ""
    o.append(f'<g transform="translate({fx},{fy})"><g id="fan-blades">{blades}{spin}</g><circle r="9" fill="#101a22" stroke="#2c3d4a" stroke-width="2"/></g>')
    o.append(f'<text id="fan-label" x="{fx}" y="{fy+75}" text-anchor="middle" font-size="12" fill="{M}">FAN · {"an" if state["fan"] else "aus"}</text>')
    # Display
    o.append(f'<rect x="{fx-70}" y="{gy+200}" width="140" height="36" rx="6" fill="#06100c" stroke="#1d3b2c"/>')
    o.append(f'<text id="cmd-count" x="{fx}" y="{gy+224}" text-anchor="middle" font-size="15" fill="{G}" {MONO}>CMD #{state["count"]:05d}</text>')
    # Statuslämpchen
    o.append(f'<circle cx="{gx+440}" cy="{gy+28}" r="5" fill="{G}"><animate attributeName="opacity" values="1;.2;1" dur="1s" repeatCount="indefinite"/></circle>')
    # --- Log rechts ---
    rx = 600
    o.append(f'<text x="{rx}" y="78" font-size="20" font-weight="700" fill="{V}">Steuere mein Profil</text>')
    o.append(f'<text x="{rx}" y="104" font-size="13" fill="{M}">Klick unten auf einen Befehl. Eine GitHub Action führt ihn aus</text>')
    o.append(f'<text x="{rx}" y="122" font-size="13" fill="{M}">und dieses Gerät ändert sich für alle Besucher.</text>')
    o.append(f'<rect x="{rx}" y="142" width="530" height="178" rx="10" fill="#0b1117" stroke="#22313c"/>')
    o.append(f'<text x="{rx+16}" y="166" font-size="12" fill="{A}" {MONO}>$ tail -f /var/log/befehle</text>')
    if not state["log"]:
        o.append(f'<text x="{rx+16}" y="194" font-size="13" fill="{M}">noch keine Befehle – sei der Erste!</text>')
    for i, e in enumerate(state["log"]):
        y = 194 + i*22
        o.append(f'<text x="{rx+16}" y="{y}" font-size="13" {MONO} xml:space="preserve" opacity="{1-i*0.12:.2f}">'
                 f'<tspan fill="{M}">{esc(e["t"])}</tspan>  <tspan fill="{C}">@{esc(e["user"])}</tspan>  <tspan fill="{V}">{esc(e["cmd"])}</tspan></text>')
    return frame(W, H, "".join(o))

def main():
    state = load()
    msg = ""
    if len(sys.argv) >= 3:
        new, msg = apply(state, sys.argv[1], sys.argv[2])
        if new:
            state = new
            with open(STATE, "w") as f:
                json.dump(state, f, indent=2, ensure_ascii=False)
    with open(OUT, "w") as f:
        f.write(render(state))
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"message={msg}\n")
    print(msg or "neu gezeichnet")

if __name__ == "__main__":
    main()
