"""Gemeinsame Farben und Bausteine für alle generierten SVGs."""
FONT = 'font-family="-apple-system,BlinkMacSystemFont,&quot;Segoe UI&quot;,&quot;Noto Sans&quot;,Helvetica,Arial,sans-serif"'
MONO = 'font-family="Consolas,Menlo,&quot;Courier New&quot;,monospace"'
A, C, P, G, V, M = "#f5a524", "#3fd0c9", "#a78bfa", "#4ade80", "#e6edf3", "#7d8b96"
BG = ('<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">'
      '<stop offset="0" stop-color="#0b1117"/><stop offset="1" stop-color="#0f1c24"/></linearGradient>')
GLOW = ('<filter id="glow" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="4" result="b"/>'
        '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')

def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;"))

def frame(w, h, inner, extra_defs="", style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" {FONT}>'
            f'<defs>{BG}{GLOW}{extra_defs}</defs><style>{style}</style>'
            f'<rect width="{w}" height="{h}" rx="14" fill="url(#bg)"/>'
            f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="14" fill="none" stroke="#22313c"/>'
            f'{inner}</svg>')
